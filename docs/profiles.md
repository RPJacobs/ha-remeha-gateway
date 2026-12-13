# Device profiles · Toestelprofielen · Geräteprofile

[English](../README.md) · [Nederlands](../README.nl.md) · [Deutsch](../README.de.md)

Source of the field definitions: Remeha Smart Service 4.4.8, DDR device configurations. The table counts mapped fields, not independent sensors. Serial recognition uses controller code and parameter type. Controller family alone does not establish the precise appliance variant.

| Family | Profile | Code | Live fields | Parameters | User controls |
|---|---|---:|---:|---:|---|
| Gas210 Eco Pro | PCU-01_P1 | 8 | 37 | 49 | P1, P2, P3, P4 |
| Gas210 Eco Pro | PCU-01_P2 | 8 | 37 | 48 | P1, P2, P3, P4 |
| Calenta | PCU-02_P1 | 9 | 52 | 98 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Calenta | PCU-02_P2 | 9 | 51 | 100 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Calenta | PCU-03_P1 | 10 | 52 | 104 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Calenta | PCU-03_P3 | 10 | 52 | 104 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Calenta | PCU-03_P4 | 10 | 52 | 105 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Calenta | PCU-03_P5 | 10 | 52 | 104 | P1, P2, P3, P4, P5, P6, P7, P8 |
| cMix | Cmix_P1 | 11 | 72 | 23 | — |
| cMix | Cmix_P2 | 11 | 72 | 27 | — |
| Quinta Pro | PCU-04_P1 | 12 | 50 | 76 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Quinta Pro | PCU-04_P2 | 12 | 50 | 81 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Quinta Pro | PCU-04_P3 | 12 | 53 | 79 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Tzerra | PCU-05_P1 | 13 | 62 | 97 | P1, P2, P3, P4, P5 |
| Tzerra | PCU-05_P2 | 13 | 62 | 97 | P1, P2, P3, P4, P5 |
| Gas 310 Eco Pro | PCU-06_P1 | 15 | 44 | 66 | P1, P2, P3, P4, P5 |
| Calora Tower | PCU-192_P1 | 192 | 56 | 109 | P1, P2, P3, P4, P5, P6, P7, P8 |
| Calora Tower | PCU-192_P2 | 192 | 56 | 110 | P1, P2, P3, P4, P5, P6, P7, P8 |
| PCU-193 | PCU-193_P1 | 193 | 44 | 64 | P1, P2, P3, P4, P5, P6, P7, P8 |
| PCU-193 | PCU-193_P2 | 193 | 45 | 65 | P1, P2, P3, P4, P5, P6, P7, P8 |
| PCU-194 | PCU-194_P1 | 194 | 44 | 61 | P4, P7, P8 |
| PCU-194 | PCU-194_P3 | 194 | 44 | 70 | P4, P7, P8, P12, P13, P14 |
| PCU-194 | PCU-194_P4 | 194 | 44 | 72 | P4, P7, P8, P12, P13, P14 |
| PCU-195 | PCU-195_P1 | 195 | 25 | 63 | P4, P5, P6 |
| PCU-195 | PCU-195_P2 | 195 | 25 | 64 | P4, P5, P6 |

## Validation

Live reference: Calenta 40L, PCU-03 P5. Other combinations are based on static mappings and simulated frames. The public installation flow uses a separate integration domain. Two invalid bit definitions were excluded. Advanced service data is conditional on the Calenta identification. The cMix profiles are read-only. PCU-194 and PCU-195 expose a limited set of user controls. The integration does not expose installer, specialist or factory settings for writing.

## Transport

Use a distinct Tasmota MQTT Topic for each ESP32. The gateway publishes data on `tele/<topic>/snapshot` and changes on `tele/<topic>/status` where supported. The Calenta service report uses `tele/<topic>/service`. Home Assistant subscribes locally and requests an initial snapshot. The gateway polls status approximately once per second and parameters every five minutes. Supported service counters refresh every fifteen minutes and after fault changes. Broker credentials, ESP32 settings, local logs and device backups are excluded from the release.
