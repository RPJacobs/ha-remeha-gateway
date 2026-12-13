"""Read-only heating analytics from HA Recorder and the household gas meter."""
import logging
from datetime import datetime,time,timedelta,timezone
from homeassistant.components.sensor import SensorEntity
from homeassistant.components.binary_sensor import BinarySensorEntity,BinarySensorDeviceClass
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util
from .metrics import aggregate
_LOGGER=logging.getLogger(__name__)
FIELDS={
    "starts":("Branderstarts vandaag",None,"counter"),
    "on":("Branderduur vandaag","h","timer-outline"),
    "cv":("Branderduur cv vandaag","h","radiator"),
    "ww":("Branderduur tapwater vandaag","h","water-boiler"),
    "avg":("Gemiddelde branderduur vandaag","min","timer-sand"),
    "short":("Korte cv-cycli vandaag",None,"timer-alert-outline"),
    "ret":("Gemiddelde retour tijdens cv vandaag","°C","thermometer"),
    "diff":("Gemiddelde temperatuurspreiding cv vandaag","°C","delta"),
    "cover":("Meetdekking vandaag","%","chart-timeline-variant"),
    "gas":("Gasverbruik woning vandaag","m³","meter-gas"),
    "latest":("Laatste registratie ketelgeheugen",None,"history"),
    "report":("Ketelanalyse",None,"chart-box-outline"),
}

def identity(e):
    return DeviceInfo(identifiers={(e.domain,e.entry_id)})

def source_keys(entry):
    primary=dict(flame="flame_detected",mode="status_code",ret="return_temperature",flow="flow_temperature")
    if entry.runtime_data.generic:
        from .ddr import MODELS,BANK
        indexes=MODELS[entry.runtime_data.generic][2]
        if not set(i for i in MODELS["10-5"][2] if BANK[i][0] in ("Status","Ionisatie","Aanvoer temp.","Retour temp.")).issubset(indexes):return {}
        primary=dict(flame="2_37_2_",mode="2_40_-1_",ret="2_2_-1_",flow="2_0_-1_")
    return primary

class Link(BinarySensorEntity):
    _attr_has_entity_name=True
    _attr_name="Gateway verbonden"
    _attr_device_class=BinarySensorDeviceClass.CONNECTIVITY
    _attr_should_poll=False
    def __init__(self,e):
        self._attr_unique_id=e.entry_id+"_gateway_online"
        self._attr_device_info=identity(e)
        self.c=e.runtime_data
    @property
    def is_on(self):
        from time import monotonic
        return self.c.last_update_success and monotonic()-self.c.parameter_port.at<20
    async def async_added_to_hass(self):
        self._previous=self.is_on
        self.async_on_remove(async_track_time_interval(self.hass,self._refresh,timedelta(seconds=10)))
    @callback
    def _refresh(self,now):
        state=self.is_on
        if state!=self._previous:
            self._previous=state
            self.async_write_ha_state()

class Metric(SensorEntity):
    _attr_has_entity_name=True
    _attr_should_poll=False
    _unrecorded_attributes=frozenset({"days","hours","sources"})
    def __init__(self,a,k):
        self.a=a;self.k=k
        self._attr_unique_id=a.e.entry_id+"_analysis_"+k
        self._attr_device_info=identity(a.e)
        self._attr_name,self._attr_native_unit_of_measurement,icon=FIELDS[k]
        self._attr_icon="mdi:"+icon
    @property
    def native_value(self):return self.a.values.get(self.k)
    @property
    def extra_state_attributes(self):
        if self.k=="report":return self.a.info
        if self.k=="gas":return {"bron":self.a.gas,"bereik":"Hele woning"}
        if self.k=="short":return {"grens_seconden":180,"afgeronde_cv_cycli":self.a.values.get("cycles")}
        return None

class Analysis:
    def __init__(self,hass,e,keys):
        self.h=hass;self.e=e;self.keys=keys
        self.gas=e.options.get("gas_entity","")
        if self.gas and hass.states.get(self.gas) and hass.states.get(self.gas).attributes.get("unit_of_measurement") not in ("m³","m3",None):self.gas=""
        self.values={};self.info={};self.running=False;self.closed=False
        self.sensors=[Metric(self,k) for k in FIELDS if (k!="gas" or self.gas) and (k!="latest" or not e.runtime_data.generic)]
        self.store=Store(hass,1,"remeha_analysis_"+e.entry_id)
        self.cache=None
        self.window=None

    def sources(self):
        reg=er.async_get(self.h)
        r={x.unique_id.removeprefix(self.e.entry_id+"_"):x.entity_id for x in er.async_entries_for_config_entry(reg,self.e.entry_id) if not x.disabled}
        return r

    def history(self,day,now,ids):
        from homeassistant.components.recorder.history import get_significant_states
        zone=now.tzinfo
        start=datetime.combine(day,time.min,zone).astimezone(timezone.utc)
        stop=min(datetime.combine(day+timedelta(days=1),time.min,zone).astimezone(timezone.utc),now.astimezone(timezone.utc))
        if stop<=start:return {},[]
        current=day==now.date()
        window=self.window if current else None
        resume=bool(window and window[0]==day and window[1]==ids and start<window[2]<=stop)
        since=max(start,window[2]-timedelta(minutes=3)) if resume else start
        previous=[r for r in window[3] if r[0]<since.timestamp()] if resume and since>start else []
        states=get_significant_states(self.h,since,stop,list(ids.values()),include_start_time_state=not previous,significant_changes_only=False,no_attributes=True)
        rows=previous+[(s.last_changed.timestamp(),k,s.state) for k,sid in ids.items() for s in states.get(sid,())]
        if current:self.window=(day,ids,stop,rows)
        edges=[start.timestamp()]
        while edges[-1]+3600<stop.timestamp():edges.append(edges[-1]+3600)
        edges.append(stop.timestamp())
        daily,hours=aggregate(rows,edges)
        for t,r in zip(edges,hours):r['date']=datetime.fromtimestamp(t,zone).strftime("%H:%M")
        return daily,hours

    def gas_days(self,now):
        from homeassistant.components.recorder.statistics import statistics_during_period
        start=datetime.combine(now.date()-timedelta(days=32),time.min,now.tzinfo)
        stats=statistics_during_period(self.h,start.astimezone(timezone.utc),now.astimezone(timezone.utc),{self.gas},"hour",None,{"sum"})
        days={};prev=None
        for row in stats.get(self.gas,[]):
            t=row['start'];value=row.get('sum')
            if isinstance(t,datetime):t=t.timestamp()
            if t>1e11:t/=1000
            if value is not None and prev and 0<t-prev[0]<=3700 and value>=prev[1]:
                key=datetime.fromtimestamp(t,now.tzinfo).date().isoformat()
                days[key]=days.get(key,0)+value-prev[1]
            prev=(t,value) if value is not None else None
        return {k:round(v,3) for k,v in days.items()}

    async def refresh(self,*_):
        if self.running or self.closed:return
        self.running=True
        try:
            from homeassistant.components.recorder import get_instance
            call=get_instance(self.h).async_add_executor_job
            now=dt_util.now()-timedelta(seconds=7)
            r=self.sources()
            if not all(v in r for v in self.keys.values()):return
            ids={k:r[v] for k,v in self.keys.items()}
            if self.gas:ids["gas"]=self.gas
            if self.cache is None:self.cache=await self.store.async_load() or {}
            if self.cache.get("ids")!=ids:self.cache={"ids":ids,"days":{}}
            cache=self.cache["days"];today=now.date()
            daily,hours=await call(self.history,today,now,ids)
            if self.closed or not daily:return
            gas={}
            dirty=False
            if self.gas and (not cache or (today-timedelta(days=1)).isoformat() not in cache):
                try:gas=await call(self.gas_days,now)
                except Exception:_LOGGER.exception("Remeha gas statistics")
            days=[]
            for n in range(29,0,-1):
                day=today-timedelta(days=n);key=day.isoformat()
                if key not in cache:
                    past,_=await call(self.history,day,now,ids)
                    if self.closed:return
                    if past.get('gas') is None:past['gas']=gas.get(key)
                    cache[key]=past
                    dirty=True
                days.append(dict(cache[key],date=key))
            days.append(dict(daily,date=today.isoformat()))
            self.cache["days"]={x['date']:cache[x['date']] for x in days[:-1]}
            if dirty:self.store.async_delay_save(lambda:self.cache,15)
            self.info={"days":days,"hours":hours,"sources":{k:v for k,v in r.items() if k.startswith("analysis_") or k in ("power_hours","burner_hours","burner_starts","failed_starts","flame_losses","valve_cycles","gateway_online","status_code","blocking_history","lockout_history")},"meter":self.gas,"model":self.e.runtime_data.parameter_port.last.get("model","DDR")}
            self.values=dict(daily,report=now.strftime("%H:%M"))
            if not self.e.runtime_data.generic:
                events=[]
                for name in ("blocking_history","lockout_history"):
                    st=self.h.states.get(r[name]) if name in r else None
                    if st and st.state not in ("unknown","unavailable"):events.extend(st.attributes.get("registraties",[])[:1])
                if events:
                    last=max(events,key=lambda x:x["bedrijfsuren"])
                    self.values["latest"]=last["code"]+" · "+last["melding"]
                elif all(name in r and self.h.states.get(r[name]) and self.h.states.get(r[name]).state=="0" for name in ("blocking_history","lockout_history")):self.values["latest"]="Geen registraties"
            for sensor in self.sensors:
                if sensor.hass and sensor.entity_id:sensor.async_write_ha_state()
        except Exception:_LOGGER.exception("Remeha analytics update")
        finally:self.running=False

    def start(self):
        @callback
        def launch(*args):
            if not self.closed:self.h.async_create_background_task(self.refresh(),"Remeha analysis")
        @callback
        def close():self.closed=True
        self.e.async_on_unload(close)
        self.e.async_on_unload(async_track_time_interval(self.h,launch,timedelta(minutes=2)))
        self.e.async_on_unload(async_at_started(self.h,launch))

def setup(hass,e,add):
    keys=source_keys(e)
    if not keys:return
    a=Analysis(hass,e,keys)
    add(a.sensors)
    a.start()
