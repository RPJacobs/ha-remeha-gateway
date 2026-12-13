# Remeha Gateway

**English** · [Nederlands](README.nl.md) · [Deutsch](README.de.md)

Local monitoring and user controls for Remeha boilers over MQTT. The ESP32 reads the serial interface. Home Assistant adds history, diagnostics and a heating dashboard.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=remeha_gateway)
[![Remeha.tapp](https://img.shields.io/badge/ESP32-Remeha.tapp-176a98?logo=espressif)](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp)

[Home Assistant ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/remeha_gateway.zip) · [ESP32 .tapp](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp) · [HA + ESP32 ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha-Gateway.zip) · [SHA-256](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/SHA256SUMS.txt) · [Releases](https://github.com/RPJacobs/ha-remeha-gateway/releases)

**Start with compatibility.** The reference system is a Calenta 40L with PCU-03 P5. [25 DDR profiles](docs/profiles.md) are mapped. Other types were tested with simulated data only. This is an independent community project. It does not support Avanta, MCBA or every Remeha bus.

## 1. Prepare the ESP32

Use an ESP32 with Tasmota, Berry, filesystem support and MQTT. The reference build runs Tasmota 16.0.0.8. The app expects an appropriate isolated DDR serial interface on RX GPIO16 and TX GPIO17 at 9600 8N1. Verify compatibility before connecting equipment. Do not connect ESP32 pins directly to a boiler bus. Have the interface installed by a qualified professional.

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
