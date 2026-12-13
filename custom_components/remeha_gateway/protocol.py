"""Read-only Calenta 40L status protocol from MQTT snapshots."""


import struct
from typing import Any

REQUEST = bytes.fromhex("02 FE 01 05 08 02 01 69 AB 03")
HEADER = bytes.fromhex("02 01 FE 06 48 02 01")
FRAME_SIZE = 74


class ProtocolError(Exception):
    """The response is not a valid Calenta status frame."""


def crc16(data: bytes) -> bytes:
    """Return the Modbus CRC in wire byte order."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xA001 if crc & 1 else 0)
    return crc.to_bytes(2, "little")


def decode_status(frame: bytes) -> dict[str, Any]:
    """Validate the address, message type and checksum before decoding."""
    if len(frame) != FRAME_SIZE or not frame.startswith(HEADER) or frame[-1] != 3:
        raise ProtocolError("Unexpected Calenta status frame")
    if crc16(frame[1:-3]) != frame[-3:-1]:
        raise ProtocolError("Invalid status frame checksum")

    def temperature(offset: int, *unavailable: int) -> float | None:
        (raw,) = struct.unpack_from("<h", frame, offset)
        return None if raw in (-32768, *unavailable) else raw / 100

    flow = temperature(7)
    return_temperature = temperature(9)
    return {
        "flow_temperature": flow,
        "return_temperature": return_temperature,
        "temperature_difference": round(flow - return_temperature, 2)
        if flow is not None and return_temperature is not None
        else None,
        "dhw_inlet_temperature": temperature(11),
        "outdoor_temperature": temperature(13),
        "cylinder_temperature": temperature(15, -3200),
        "boiler_temperature": temperature(19),
        "room_temperature": temperature(21),
        "ch_setpoint": temperature(23),
        "dhw_setpoint": temperature(25),
        "room_setpoint": temperature(27),
        "fan_setpoint": struct.unpack_from("<H", frame, 29)[0],
        "fan_speed": struct.unpack_from("<H", frame, 31)[0],
        "ionisation_current": frame[33] / 10,
        "internal_setpoint": temperature(34),
        "available_power": frame[36],
        "pump_speed": frame[37],
        "requested_power": frame[39] if frame[39] <= 100 else None,
        "modulating_demand": (frame[43] & 2) != 0,
        "ignition_active": (frame[45] & 4) != 0,
        "gas_valve_open": (frame[45] & 1) == 0,
        "pump_running": (frame[46] & 1) != 0,
        "dhw_eco": (frame[43] & 16) == 0,
        "modulating_controller": (frame[43] & 1) != 0,
        "frost_protection": (frame[43] & 8) != 0,
        "dhw_blocked": (frame[43] & 32) != 0,
        "legionella_cycle": (frame[43] & 64) != 0,
        "blocking_contact": (frame[44] & 1) == 0,
        "release_contact": (frame[44] & 2) == 0,
        "tap_contact": (frame[44] & 8) != 0,
        "gas_pressure_contact": (frame[44] & 32) != 0,
        "ch_enabled": (frame[44] & 64) != 0,
        "dhw_enabled": (frame[44] & 128) != 0,
        "external_diverter_contact": (frame[45] & 16) != 0,
        "external_gas_contact": (frame[45] & 64) != 0,
        "cylinder_pump_contact": (frame[46] & 2) != 0,
        "external_ch_pump": (frame[46] & 4) != 0,
        "status_contact": (frame[46] & 16) != 0,
        "ot_smart_power": (frame[46] & 128) != 0,
        "hru_contact": (frame[57] & 2) != 0,
        "burner_power": frame[40],
        "ch_demand": bool(frame[43] & 0x04),
        "dhw_demand": bool(frame[43] & 0x80),
        "burner": frame[47] in (3, 4),
        "flame_detected": bool(frame[44] & 0x04),
        "three_way_valve": "dhw" if frame[45] & 0x08 else "ch",
        "status_code": frame[47],
        "lockout_code": frame[48],
        "blocking_code": frame[49],
        "substatus_code": frame[50],
        "pressure": None if frame[56] == 255 else frame[56] / 10,
        "control_temperature": temperature(58),
        "dhw_flow_rate": temperature(60),
        "solar_temperature": temperature(63),
    }



# Smart Service 4.4.8, PCU-03 P5. Counter order follows byte offsets.
SERVICE_KEYS = ('pump_hours', 'valve_hours', 'burner_hours', 'dhw_hours', 'power_hours', 'pump_starts', 'valve_cycles', 'dhw_starts', 'burner_starts', 'failed_starts', 'flame_losses', 'pcu_profile', 'blocking_history', 'lockout_history')
SERVICE_SCALE = (2,2,2,1,2,8,8,8,8,1,1)

def decode_service(data):
    from .diagnostics import BLOCKING, LOCKOUT, STATUS, PHASES
    if not isinstance(data,dict):
        raise ValueError("Invalid service report")
    ident=bytes.fromhex(data["id"])
    if len(ident)!=11 or ident[0]!=10 or ident[7]!=5:
        raise ValueError("Unknown device profile")
    counts=bytes.fromhex(data["counts"])
    if len(counts)!=22 or counts==b'\xff'*22:
        raise ValueError("Invalid counters")
    result={k:v*scale for k,v,scale in zip(SERVICE_KEYS,struct.unpack(">11H",counts),SERVICE_SCALE)}
    result["pcu_profile"]="PCU-03 P5"
    result["pcu_profile_attrs"]={"toestelcode":ident[0],"parametertype":ident[7],"dF":ident[1],"dU":ident[2],
        "softwareversie_hex":f"0x{ident[5]:02X}","parameterversie_hex":f"0x{ident[6]:02X}","servicecode_ruw":ident[10]}
    for key,tag,number,table in (("blocking_history","b",ident[8],BLOCKING),("lockout_history","e",ident[9],LOCKOUT)):
        items=data[tag]
        if not isinstance(items,list) or len(items)!=min(number,16):
            raise ValueError("Incomplete history")
        rows=[]
        for i in range(len(items)):
            f=bytes.fromhex(items[(number-1-i)%16])
            if len(f)!=16 or f==b'\xff'*16:
                raise ValueError("Invalid event")
            def temp(j):
                return None if f[j]==128 else int.from_bytes(f[j:j+1],"big",signed=True)
            rows.append({"code":tag.upper()+str(f[0]).zfill(2),"melding":table.get(f[0],"Onbekende code"),
                "aantal":f[1],"bedrijfsuren":int.from_bytes(f[2:4],"big")*2,
                "status":f[4],"ketelbedrijf":STATUS.get(f[4]),"substatus":f[5],"fase":PHASES.get(f[5]),
                "aanvoer_C":temp(6),"retour_C":temp(7),"boilervat_C":temp(8),"buiten_C":None if f[9]==185 else temp(9),"buiten_ruw":f[9],
                "intern_setpunt_C":temp(10),"ionisatie_uA":f[11]/10,"ventilator_rpm":int.from_bytes(f[12:14],"big"),
                "waterdruk_bar":None if f[14]==255 else f[14]/10,"vermogen_pct":f[15]})
        result[key]=len(rows)
        result[key+"_attrs"]={"laatste":rows[0]["code"] if rows else None,"registraties":rows}
    return result
