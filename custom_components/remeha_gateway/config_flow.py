"""Manage paired Calenta MQTT settings."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import SelectSelector, SelectSelectorConfig

from . import CONTROL_ENABLED, DOMAIN, POLL_ERRORS
from .parameter_catalog import LEVELS, PARAMETER_LEVEL, parameter_level



class RemehaConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure a gateway via MQTT."""

    VERSION = 1
    MINOR_VERSION = 4

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return RemehaOptionsFlow()

    async def async_step_mqtt(self, discovery_info):
        """One discovery flow per physical ESP, also after a topic rename."""
        import json
        import re
        try:
            prefix,topic,suffix=discovery_info.topic.split("/")
            data=json.loads(discovery_info.payload)
            if (prefix!="tele" or suffix!="remeha_gateway" or data["schema"]!=1
                    or data["topic"]!=topic or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",topic)
                    or not re.fullmatch(r"[A-F0-9]{12}",data["gateway_id"])):
                raise ValueError
        except (ValueError,TypeError,KeyError,AttributeError):
            return self.async_abort(reason="invalid_discovery")
        from .ddr import MODELS
        if data.get("profile") not in MODELS:
            return self.async_abort(reason="invalid_discovery")
        self.detected=data
        await self.async_set_unique_id("remeha-"+data["gateway_id"])
        self._abort_if_unique_id_configured()
        if any(e.data.get("topic")==topic for e in self._async_current_entries()):
            return self.async_abort(reason="already_configured")
        self.context["title_placeholders"]={"name":"Remeha "+MODELS[data["profile"]][0]+" · "+topic}
        return await self.async_step_confirm()

    async def async_step_confirm(self,user_input=None):
        from .ddr import MODELS
        info=self.detected
        if user_input is not None:
            return await self.async_step_user({"topic":info["topic"]})
        return self.async_show_form(step_id="confirm",data_schema=vol.Schema({}),description_placeholders={
            "model":MODELS[info["profile"]][1].replace("_"," "),"topic":info["topic"]})

    async def async_step_user(self,user_input=None):
        import re
        from .ddr import discover,MODELS,MAPS
        errors={}
        if user_input is not None:
            topic=user_input["topic"].strip()
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",topic):
                errors["topic"]="bad_topic"
            elif any(e.data.get("topic")==topic for e in self._async_current_entries()):
                return self.async_abort(reason="already_configured")
            else:
                try:self.gateway=await discover(self.hass,topic)
                except TimeoutError:errors["base"]="cannot_connect"
                else:
                    gid=self.gateway.get("gateway_id")
                    if gid and not re.fullmatch(r"[A-F0-9]{12}",str(gid)):
                        return self.async_abort(reason="invalid_discovery")
                    detected=getattr(self,"detected",None)
                    if detected and (gid!=detected["gateway_id"] or self.gateway["profile"]!=detected["profile"]):
                        return self.async_abort(reason="invalid_discovery")
                    if not detected:
                        await self.async_set_unique_id("remeha-"+gid if gid else "remeha-mqtt-"+topic)
                        self._abort_if_unique_id_configured()
                    if MAPS[self.gateway["profile"]] and self.gateway["salt"]=="DDR1":
                        from cryptography.hazmat.primitives.asymmetric import ec
                        from cryptography.hazmat.primitives import serialization
                        k=ec.generate_private_key(ec.SECP256R1())
                        self.gateway["key"]=f"{k.private_numbers().private_value:064x}"
                        self.pub=k.public_key().public_bytes(serialization.Encoding.X962,serialization.PublicFormat.UncompressedPoint).hex()
                        return await self.async_step_pair()
                    return self.finish_gateway(False)
        return self.async_show_form(step_id="user",data_schema=vol.Schema({vol.Required("topic"):str}),errors=errors)

    def finish_gateway(self,enable):
        from .ddr import MODELS
        return self.async_create_entry(title="Remeha "+MODELS[self.gateway["profile"]][0]+" · "+self.gateway["topic"],data=self.gateway,options={PARAMETER_LEVEL:LEVELS[0],CONTROL_ENABLED:enable})

    async def async_step_pair(self,user_input=None):
        if user_input is not None:return self.finish_gateway(user_input[CONTROL_ENABLED])
        return self.async_show_form(step_id="pair",description_placeholders={"public":self.pub},data_schema=vol.Schema({vol.Required(CONTROL_ENABLED,default=False):bool}))

class RemehaOptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self,user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        opts=self.config_entry.options
        fields={vol.Required(PARAMETER_LEVEL,default=LEVELS[parameter_level(opts)-1]):SelectSelector(SelectSelectorConfig(options=list(LEVELS),translation_key=PARAMETER_LEVEL))}
        if "key" in self.config_entry.data:
            fields[vol.Required(CONTROL_ENABLED,default=opts.get(CONTROL_ENABLED,False))]=bool
        from homeassistant.helpers.selector import EntitySelector,EntitySelectorConfig
        fields[vol.Optional("gas_entity",**({"default":opts["gas_entity"]} if opts.get("gas_entity") else {}))]=EntitySelector(EntitySelectorConfig(domain="sensor",device_class="gas"))
        return self.async_show_form(step_id="init",data_schema=vol.Schema(fields))
