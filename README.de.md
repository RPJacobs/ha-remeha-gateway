# Remeha Gateway

[English](README.md) · [Nederlands](README.nl.md) · **Deutsch**

Lokale Überwachung und Bedienung von Remeha-Heizgeräten über MQTT. Der ESP32 liest die serielle Schnittstelle. Home Assistant ergänzt Verlauf, Diagnose und ein Heizungsdashboard.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=remeha_gateway)
[![Remeha.tapp](https://img.shields.io/badge/ESP32-Remeha.tapp-176a98?logo=espressif)](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp)

[Home Assistant ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/remeha_gateway.zip) · [ESP32 .tapp](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp) · [HA + ESP32 ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha-Gateway.zip) · [SHA-256](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/SHA256SUMS.txt) · [Releases](https://github.com/RPJacobs/ha-remeha-gateway/releases)

**Kompatibilität prüfen.** Referenzgerät ist eine Calenta 40L mit PCU-03 P5. [25 DDR-Profile](docs/profiles.md) sind hinterlegt. Weitere Geräte wurden nur mit simulierten Daten getestet. Dieses unabhängige Projekt unterstützt weder Avanta noch MCBA.

## ESP32 einrichten

Erforderlich sind Tasmota mit Berry, Dateisystem und MQTT. Referenzversion ist Tasmota 16.0.0.8. Die App erwartet eine geeignete galvanisch getrennte DDR-Schnittstelle an RX GPIO16 und TX GPIO17 mit 9600 8N1. ESP32-Pins niemals direkt an einen Kesselbus anschließen. Die Schnittstelle durch einen Fachbetrieb installieren lassen.

1. Konfiguration sichern und andere serielle Clients stoppen. MQTT-Broker und Tasmota-Zugriff absichern. Für die lokale Bedienung gibt es keine separate PIN.
2. Tasmota und Home Assistant mit demselben MQTT-Broker verbinden. Ein eindeutiges **Topic** wie `heizung_keller` festlegen. Buchstaben, Ziffern, Unterstriche und Bindestriche sind möglich.
3. **Remeha.tapp** oben herunterladen und unverändert über **Tools → Manage File System** ins Hauptverzeichnis hochladen. ESP32 neu starten. Die Datei ist eine Berry-App, kein Firmware-Image.
4. Im Tasmota-Hauptmenü Modell, Firmware und Messwerte prüfen. Für unbekannte Profile bleibt der Schreibzugriff gesperrt.

## Home Assistant installieren

1. MQTT und Recorder in Home Assistant ab 2026.12 einrichten.
2. **Open in HACS** wählen. Falls nötig `https://github.com/RPJacobs/ha-remeha-gateway` als benutzerdefiniertes Repository der Kategorie **Integration** hinzufügen. **Remeha Gateway** herunterladen und Home Assistant neu starten. Alternativ das HA-Archiv direkt nach `config/custom_components/remeha_gateway/` entpacken. Dort muss `manifest.json` liegen.
3. **Add integration** wählen oder **Einstellungen → Geräte & Dienste → Integration hinzufügen → Remeha Gateway** öffnen. Das exakte Tasmota-Topic eingeben. Für jedes weitere Gerät wiederholen.
4. Zum Lesen ist kein Schlüssel erforderlich. Für die Bedienung über HA den angezeigten öffentlichen Schlüssel als einzelne Textzeile in `remeha.pub` im Hauptverzeichnis des ESP32 speichern. ESP32 neu starten und Benutzersteuerung aktivieren. Den öffentlichen Schlüssel bei der Einrichtung für eine spätere Kopplung aufbewahren.

## Dashboard und Analyse

Unter **Einstellungen → Dashboards → Dashboard hinzufügen** das Dashboard **Heizkessel · Remeha Gateway** wählen. Browser neu laden. Manuelle Konfiguration:

```yaml
strategy:
  type: custom:remeha-gateway-ketel
```

Bei mehreren Gateways die passende `entry_id` unter `strategy` ergänzen. Optional einen kumulativen Gaszähler in m³ in den Integrationsoptionen auswählen. Unterstützte Profile zeigen Brennerstarts, Laufzeit, Heizzyklen unter drei Minuten, Rücklauftemperatur und ΔT für heute, sieben oder dreißig Tage. Der Gasverbrauch umfasst den gesamten Haushalt. Messlücken reduzieren die Abdeckung. Die Analyse wird alle zwei Minuten aktualisiert.

Die Calenta 40L unterstützt P1–P8. Andere Modelle haben eigene Benutzerparameter. Warmwasser ist je nach Unterstützung auf 60–65 °C begrenzt. Installateurwerte sind schreibgeschützt. Unbestätigte Änderungen zuerst am Gerät prüfen.

`remeha_gateway` überschreibt die bisherige ESP-Link-Integration nicht. Es gibt keine automatische Migration. Vorher sichern, die alte serielle Verbindung beenden und Verweise in Dashboards und Automatisierungen prüfen. Einige Anzeigen im Dashboard und auf dem ESP32 sind weiterhin auf Niederländisch.
