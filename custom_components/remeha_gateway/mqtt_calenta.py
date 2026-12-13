"""Receive Calenta telemetry and issue one non-retained request per action."""
import asyncio
from hashlib import sha256
import hmac
import json
import secrets
from time import monotonic

from cryptography.hazmat.primitives.asymmetric import ec
from homeassistant.components import mqtt
from homeassistant.core import callback

from .parameters import WriteError, validate_changes
from .protocol import ProtocolError, crc16, decode_status



def derive(key, peer):
    private = ec.derive_private_key(int(key, 16), ec.SECP256R1())
    public = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), bytes.fromhex(peer))
    return private.exchange(ec.ECDH(), public)


def sign(key, message):
    return hmac.new(key, message.encode("ascii"), sha256).hexdigest().upper()


class Gateway:
    def __init__(self, coordinator, cfg):
        self.c = coordinator
        self.hass = coordinator.hass
        self.cfg = cfg
        self.topic="tele/"+cfg["topic"]+"/"
        self.request_topic=cfg["topic"]+"/request"
        self.generic=coordinator.generic
        self.last = {}
        self.at = self.sync_at = float("-inf")
        self.arrived = asyncio.Event()
        self.pending = None
        self.recent = None
        self.pages = self.status = None
        self.enabled = False
        self.checked = False

        self.service_data={}
        self.service_session=None
        self.service_stamp=None

    @callback
    def service_report(self,msg):
        if msg.retain:
            return
        try:
            from .protocol import decode_service
            p=json.loads(msg.payload)
            if not isinstance(p,dict) or not isinstance(p.get("session"),str) or p.get("error") or not 0<=p["age"]<1050:
                return
            data=decode_service(p["data"])
            self.service_session=p["session"]
            data["_service_rev"]=p.get("rev")
            self.service_data=data
            self.service_stamp=monotonic()-p["age"]
        except (ValueError,TypeError,KeyError,IndexError):
            return

    async def start(self):
        for topic, fn in (("service",self.service_report),("snapshot",self.snapshot),("result",self.result)):
            unsub = await mqtt.async_subscribe(self.hass, self.topic+topic, fn, qos=0)
            self.c.config_entry.async_on_unload(unsub)
        await self.sync()

    async def sync(self):
        if monotonic()-self.sync_at > 3:
            self.sync_at = monotonic()
            await mqtt.async_publish(self.hass,self.request_topic,"sync",qos=0,retain=False)

    @callback
    def snapshot(self, msg):
        if msg.retain:
            return
        try:
            p = json.loads(msg.payload)
            if not isinstance(p,dict) or not 0 <= p["age"] < 15:
                return
            if p.get("full"):
                if self.cfg.get("gateway_id") and p.get("gateway_id")!=self.cfg["gateway_id"]:return
                if p.get("salt") != self.cfg["salt"]:
                    return
                d = p
            elif p.get("session")==self.last.get("session") and p["seq"]==self.last.get("seq",-2)+1:
                d = {**self.last,**p}
            else:
                self.last = {}
                self.hass.async_create_task(self.sync())
                return
            from .ddr import identify,valid_frame
            if self.generic:
                if identify(d)!=self.generic or d["device_id"]!=self.cfg["device_id"]:return
                frame=bytes.fromhex(d["frame"])
                valid_frame(frame)
                status={"sample":frame[7:71]}
            else:
                if identify(d)!="10-5" or d["device_id"]!=self.cfg["device_id"]:return
                status=decode_status(bytes.fromhex(d["frame"]))
            if self.service_session==d.get("session") and self.service_stamp is not None:
                if "service_age" in p and 0<=p["service_age"]<1050 and p.get("service_rev")==self.service_data.get("_service_rev"):
                    self.service_stamp=monotonic()-p["service_age"]
                if monotonic()-self.service_stamp<1050:
                    status.update(self.service_data)
            pages = None
            if "pages_age" in p and 0 <= p["pages_age"] < 330:
                pages = bytes.fromhex(d["pages"])
                if len(pages)!=128 or any(crc16(pages[i:i+62])!=pages[i+62:i+64] for i in (0,64)):
                    raise ValueError("Invalid pages")
            changed = pages!=self.pages or status!=self.status
            self.pages,self.status,self.last,self.at = pages,status,d,monotonic()-p["age"]
            self.arrived.set()
            if self.enabled and not self.c.serial_lock.locked() and (changed or not self.c.last_update_success) and (not self.pages or self.checked):
                self.c.async_set_updated_data(self.apply())
        except (ValueError,TypeError,KeyError,ProtocolError,IndexError):
            return

    def apply(self):
        self.c.parameter_page=self.pages[:64] if self.pages else None
        self.c.extended_parameter_page=self.pages[64:] if self.pages else None
        return self.status

    async def current(self):
        if monotonic()-self.at>=15:
            self.arrived.clear()
            await self.sync()
            await asyncio.wait_for(self.arrived.wait(),12)
        self.checked=True
        self.enabled=True
        return self.apply()

    @callback
    def result(self,msg):
        if msg.retain or not self.pending:
            return
        req,secret,future=self.pending
        if future.done():
            return
        try:
            event=json.loads(msg.payload)
            if not isinstance(event,dict) or any(req[k]!=event.get(k) for k in ("id","client","session","item","op","value")):
                return
            phase=event["state"]
            if phase in ("queued","started"):
                return
            valid=hmac.compare_digest(sign(secret,req["sig"]+"|"+phase),event.get("sig",""))
            if valid:
                future.set_result(phase)
            elif phase in ("denied","stale","expired","unavailable","expired_session"):
                future.set_exception(WriteError("Opdracht geweigerd: "+phase))
        except (TypeError,KeyError,ValueError):
            pass

    async def change(self,changes,expected,level,preview=False):
        if self.generic:
            from .ddr import validate
            validate(self.generic,changes)
            if not self.cfg.get("key"):raise WriteError("Geen koppeling voor bediening")
        else:validate_changes(changes,1)
        if len(changes)!=1:
            raise ValueError("Kies één gebruikersparameter")
        item,v=next(iter(changes.items()))
        index=int(item[1:])-1
        d=self.last
        image=self.pages
        if (image is None or monotonic()-self.at>=12 or d.get("blocked",True)
                or not d.get("challenge") or image[index]!=expected[item]):
            raise WriteError("Geen actuele of vrije gateway. Ververs de parameters.")
        if image[index]==v and not preview:
            return image[:64]
        op="preview" if preview else "change"
        n=secrets.randbelow(2147483645)+1
        secret=await self.hass.async_add_executor_job(derive,self.cfg["key"],d["ephemeral"])
        signature=sign(secret,"|".join(("ha",d["session"],d["challenge"],str(n),op,item,str(v),d["pages"])))
        req=dict(client="ha",session=d["session"],id=n,op=op,item=item,value=v,
                 revision=d["pages"][124:128]+d["pages"][252:],sig=signature)
        future=asyncio.get_running_loop().create_future()
        self.pending=(req,secret,future)
        try:
            await mqtt.async_publish(self.hass,self.request_topic,json.dumps(req,separators=(",",":")),qos=0,retain=False)
            phase=await asyncio.wait_for(future,52)
            if preview and phase=="preview":
                return image[:64]
            if phase!="applied":
                raise WriteError("Ketelopdracht: "+phase,uncertain=phase not in ("unchanged","expired","cancelled","duplicate","busy","stale"))
            target=bytearray(image)
            target[index]=v
            target[62:64]=crc16(target[:62])
            async with asyncio.timeout(12):
                while self.pages!=target:
                    self.arrived.clear()
                    await self.arrived.wait()
            self.apply()
            return self.pages[:64]
        except (TimeoutError,asyncio.CancelledError) as err:
            raise WriteError("Uitkomst onbekend. Controleer de ketel.",uncertain=True) from err
        finally:
            self.pending=None
