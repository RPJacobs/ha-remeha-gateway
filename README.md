# Remeha Gateway

**English** · [Nederlands](README.nl.md) · [Deutsch](README.de.md)

Local monitoring and user controls for Remeha boilers over MQTT. The ESP32 reads the serial interface. Home Assistant adds history, diagnostics and a heating dashboard.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=remeha_gateway)
[![Remeha.tapp](https://img.shields.io/badge/ESP32-Remeha.tapp-176a98?logo=espressif)](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp)

[Home Assistant ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/remeha_gateway.zip) · [ESP32 .tapp](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp) · [HA + ESP32 ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha-Gateway.zip) · [SHA-256](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/SHA256SUMS.txt) · [Releases](https://github.com/RPJacobs/ha-remeha-gateway/releases)

**Start with compatibility.** The reference system is a Calenta 40L with PCU-03 P5. [25 DDR profiles](docs/profiles.md) are mapped. Other types were tested with simulated data only. This is an independent community project. It does not support Avanta, MCBA or every Remeha bus.

## 1. Prepare the ESP32

Use an ESP32-WROOM-32 with Tasmota, Berry, filesystem support and MQTT. The reference build uses Tasmota 16.0.0.8.

### Solder the ESP32 cable

**A · Calenta 40L reference build (PCU-03 P5).** The boiler’s DDR service port supplies the ESP32 directly through the cable to **VIN**. The supply return goes to GND. USB stays disconnected during operation. Disconnect the service cable before flashing over USB.

Check the exact board’s VIN range, port voltage, polarity, available current including Wi-Fi peaks, signal levels and isolation before using this arrangement. The modular connector type and contact numbering are unverified. Do not assume an RJ11 pinout or infer compatibility from the Smart Service Tool. If specifications are unavailable, use option B.

![Calenta VIN supply and isolated USB alternative](docs/uart.svg)

**B · Isolated UART adapter with USB power.** The soldering steps below apply to this alternative. Keep the port supply disconnected.

The diagram shows the **3.3 V logic side of an isolated DDR adapter**. It is a signal diagram. Connector orientation, wire colours and the voltage on a modular service plug cannot be determined from the plug shape. Do not connect a bare boiler port, RS-232 or 5 V logic directly to ESP32 GPIOs.

| Adapter, ESP side | ESP32 pad | Direction |
|---|---|---|
| TX / OUT | RX2 · GPIO16 | Into ESP32 |
| RX / IN | TX2 · GPIO17 | From ESP32 |
| GND (logic side) | GND | Common reference on the ESP side |
| Additional wire | Leave insulated | USB supplies the ESP32 |

1. Disconnect USB, adapter and cable at both ends. Use a multimeter in continuity mode on the loose cable. Label both ends of each core. Check that the adapter provides 3.3 V UART logic and that GPIO16 and GPIO17 are free on your board.
2. Slide heat shrink over each lead. Strip about 3 mm, twist and lightly tin the strands. Use a fine tip, flux and a ventilated workspace.
3. Locate the silkscreen labels with USB facing you. Solder GND first, then adapter TX to RX2 and adapter RX to TX2. Heat the pad and lead together, apply a little solder and hold still while it cools. Keep unused conductors individually insulated.
4. Check each joint for continuity and adjacent pads for bridges before applying power. Secure the cable jacket for strain relief. In option B, use USB as the only ESP32 supply. Leave VIN and 3V3 disconnected in this circuit. Never bridge the isolation barrier.
5. The [Berry source](tasmota/autoexec.be) selects GPIO16 for RX and GPIO17 for TX at 9600 8N1. Confirm the detected model and fresh readings before enabling controls.

[Espressif · ESP32](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) · [GPIO](https://docs.espressif.com/projects/esp-faq/en/latest/hardware-related/hardware-design.html) · [Berry UART](https://tasmota.github.io/docs/Berry/)

### Load the gateway

1. Back up Tasmota and your existing gateway. Stop any other serial client. Use a protected network, authenticated broker and restricted access to the Tasmota interface. The local controls have no separate PIN.
2. Connect Tasmota to the same MQTT broker as Home Assistant. Set a unique **Topic**, for example `boiler_main`. Use letters, digits, underscores or hyphens.
3. Download [Remeha.tapp](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp). Upload it unchanged to the root of **Tools → Manage File System** and restart the ESP32. This is a Berry app, not a firmware image.
4. Open the Tasmota main menu. Check the detected model, firmware, flow temperature and pressure before enabling controls. An unknown profile remains read-only.

## 2. Install Home Assistant

1. Configure MQTT and Recorder in Home Assistant. This release targets Home Assistant 2026.12 or newer.
2. Use **Open in HACS** above. If prompted, add `https://github.com/RPJacobs/ha-remeha-gateway` as a custom **Integration** repository. Download **Remeha Gateway** and restart Home Assistant. For manual installation, extract the Home Assistant ZIP directly into `config/custom_components/remeha_gateway/` so that folder contains `manifest.json`.
3. Use **Add integration** above, or select **Settings → Devices & services → Add integration → Remeha Gateway**. Enter the exact Tasmota Topic. Repeat for each gateway.
4. Monitoring works without a pairing file. To allow user settings from HA, copy just the displayed public key as one plain-text line into `remeha.pub` in the ESP32 filesystem root. Restart the ESP32 and enable user controls in HA. Save the public key during setup if you plan to pair later. Never share private keys.

## 3. Add the dashboard

`custom:remeha-gateway-ketel` builds the boiler and parameter views from the selected gateway. The analysis view appears when supported. The template includes no floor plan or home-specific entity IDs. Live readings and any linked household gas meter come from your Home Assistant instance.

![Sight glass and analysis card shown together with simulated readings](docs/dashboard.png)

*Sight glass and analysis card shown together with simulated readings.*

Select **Settings → Dashboards → Add dashboard** and choose the Remeha Gateway boiler dashboard. Refresh your browser after updates. For manual dashboard setup use:

```yaml
strategy:
  type: custom:remeha-gateway-ketel
```

With multiple gateways add `entry_id` under `strategy`. Copy the entry ID from the relevant integration menu. Under **Configure**, optionally select a cumulative household gas meter in m³. Supported profiles show daily burner starts, runtime, short heating cycles under three minutes, return temperature, temperature difference and 1/7/30-day charts. Gas includes all household use. Gaps in Recorder history reduce coverage. The analysis refreshes every two minutes.

## Limits and upgrades

The Calenta 40L reference supports P1–P8. Other profiles have different user settings. DHW temperature is limited to 60–65 °C where supported. Installer settings are read-only. Verify changes at the appliance. If confirmation fails, check the actual value before retrying.

This repository uses `remeha_gateway`. It does not overwrite or migrate the previous ESP-Link integration. Back up first, disconnect the old client and review dashboard and automation references after migration. Keep only one gateway on the serial interface. The integration includes English, Dutch and German translations. Some device labels, analysis cards and ESP32 screens are still in Dutch.

## Build and verification

Run `python3 tests/test_metrics.py` and `python3 tools/package.py` with Python 3.11+. The `dist/` directory contains the HACS archive, ESP32 application, complete package and checksums. Verify downloads with `sha256sum -c SHA256SUMS.txt` in a directory containing all three packages.

## MQTT discovery and multiple boilers

Give each ESP32 a different Tasmota Topic on the same broker. Use one ESP32 per boiler. After identification, each gateway announces itself on `tele/<topic>/remeha_gateway` once a minute. In **Settings → Devices & services → Discovered**, confirm each gateway separately. The manual topic wizard is still available. Keep each topic stable and use a separate pairing key for each ESP32. Use a separate dashboard entry ID and avoid assigning the same household gas meter to multiple boilers when comparing consumption.
