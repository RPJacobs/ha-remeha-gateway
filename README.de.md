# Remeha Gateway

[English](README.md) · [Nederlands](README.nl.md) · **Deutsch**

Lokale Überwachung und Bedienung von Remeha-Heizgeräten über MQTT. Der ESP32 liest die serielle Schnittstelle. Home Assistant ergänzt Verlauf, Diagnose und ein Heizungsdashboard.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=remeha_gateway)
[![Remeha.tapp](https://img.shields.io/badge/ESP32-Remeha.tapp-176a98?logo=espressif)](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp)

[Home Assistant ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/remeha_gateway.zip) · [ESP32 .tapp](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp) · [HA + ESP32 ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha-Gateway.zip) · [SHA-256](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/SHA256SUMS.txt) · [Releases](https://github.com/RPJacobs/ha-remeha-gateway/releases)

**Kompatibilität prüfen.** Referenzgerät ist eine Calenta 40L mit PCU-03 P5. [25 DDR-Profile](docs/profiles.md) sind hinterlegt. Weitere Geräte wurden nur mit simulierten Daten getestet. Dieses unabhängige Projekt unterstützt weder Avanta noch MCBA.

## ESP32 einrichten

Verwende einen ESP32-WROOM-32 mit Tasmota, Berry, Dateisystem und MQTT. Die Referenzversion ist Tasmota 16.0.0.8.

### Kabel am ESP32 anlöten

**A · Referenzaufbau Calenta 40L (PCU-03 P5).** Der DDR-Serviceanschluss versorgt den ESP32 über das Kabel direkt an **VIN**. Die Rückleitung liegt an GND. USB bleibt im Betrieb getrennt. Vor dem Flashen über USB das Servicekabel abziehen.

Vorher den VIN-Bereich der Platine, Spannung, Polarität, Stromreserve für WLAN-Spitzen, Signalpegel und galvanische Trennung prüfen. Steckertyp und Kontaktbelegung sind unbestätigt. Keine RJ11-Belegung voraussetzen. Das Smart Service Tool belegt keine ausreichende Stromreserve für einen ESP32. Bei fehlenden Angaben Variante B verwenden.

![Anschlussplan für ESP32 und isolierten Adapter](docs/uart.svg)

**B · Isolierter UART-Adapter mit USB-Versorgung.** Die folgenden Lötschritte gelten für diese Variante. Die Stromversorgung vom Heizgerät bleibt getrennt.

Der Plan zeigt die **3,3-V-Logikseite eines galvanisch getrennten DDR-Adapters**. Die Steckerform gibt keine Auskunft über Pinbelegung, Aderfarben oder Spannung. Kesselanschluss, RS-232 und 5-V-Logik niemals direkt mit ESP32-GPIOs verbinden.

| Adapter auf der ESP-Seite | ESP32-Lötpad | Richtung |
|---|---|---|
| TX / OUT | RX2 · GPIO16 | Zum ESP32 |
| RX / IN | TX2 · GPIO17 | Vom ESP32 |
| GND der Logikseite | GND | Gemeinsame Masse auf der ESP-Seite |
| Weitere Ader | Einzeln isolieren | Versorgung über USB |

1. USB und Adapter trennen und das Kabel beidseitig abziehen. Jede Ader mit einem Durchgangsprüfer zuordnen und beide Enden beschriften. Prüfen, ob der Adapter 3,3-V-UART liefert und GPIO16 und GPIO17 frei sind.
2. Schrumpfschlauch aufschieben. Etwa 3 mm abisolieren, Litzen verdrillen und leicht verzinnen. Mit feiner Spitze, Flussmittel und guter Belüftung arbeiten.
3. USB zum Körper ausrichten und die Aufdrucke prüfen. Zuerst GND, dann Adapter-TX an RX2 und Adapter-RX an TX2 löten. Pad und Ader gleichzeitig erwärmen, wenig Lot zuführen und bis zum Erstarren ruhig halten.
4. Verbindungen auf Durchgang und benachbarte Pads auf Lötbrücken prüfen. Freie Adern isolieren und eine Zugentlastung am Kabelmantel anbringen. Bei USB-Versorgung VIN und 3V3 frei lassen. Die galvanische Trennung nicht überbrücken.
5. Die [Berry-Software](tasmota/autoexec.be) verwendet GPIO16 als RX und GPIO17 als TX bei 9600 8N1. Nach dem Start Gerätetyp und Messwerte vor der Bedienung prüfen.

[Espressif · ESP32](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) · [GPIO](https://docs.espressif.com/projects/esp-faq/en/latest/hardware-related/hardware-design.html) · [Berry UART](https://tasmota.github.io/docs/Berry/)

### Gateway laden

1. Konfiguration sichern und andere serielle Clients stoppen. MQTT-Broker und Tasmota-Zugriff absichern. Für die lokale Bedienung gibt es keine separate PIN.
2. Tasmota und Home Assistant mit demselben MQTT-Broker verbinden. Ein eindeutiges **Topic** wie `heizung_1` festlegen. Buchstaben, Ziffern, Unterstriche und Bindestriche sind möglich.
3. **Remeha.tapp** oben herunterladen und unverändert über **Tools → Manage File System** ins Hauptverzeichnis hochladen. ESP32 neu starten. Die Datei ist eine Berry-App, kein Firmware-Image.
4. Im Tasmota-Hauptmenü Modell, Firmware und Messwerte prüfen. Für unbekannte Profile bleibt der Schreibzugriff gesperrt.

## Home Assistant installieren

1. MQTT und Recorder in Home Assistant ab 2026.12 einrichten.
2. **Open in HACS** wählen. Falls nötig `https://github.com/RPJacobs/ha-remeha-gateway` als benutzerdefiniertes Repository der Kategorie **Integration** hinzufügen. **Remeha Gateway** herunterladen und Home Assistant neu starten. Alternativ das HA-Archiv direkt nach `config/custom_components/remeha_gateway/` entpacken. Dort muss `manifest.json` liegen.
3. **Add integration** wählen oder **Einstellungen → Geräte & Dienste → Integration hinzufügen → Remeha Gateway** öffnen. Das exakte Tasmota-Topic eingeben. Für jedes weitere Gerät wiederholen.
4. Zum Lesen ist kein Schlüssel erforderlich. Für die Bedienung über HA den angezeigten öffentlichen Schlüssel als einzelne Textzeile in `remeha.pub` im Hauptverzeichnis des ESP32 speichern. ESP32 neu starten und Benutzersteuerung aktivieren. Den öffentlichen Schlüssel bei der Einrichtung für eine spätere Kopplung aufbewahren.

## Dashboard und Analyse

`custom:remeha-gateway-ketel` erstellt die Kessel- und Parameteransicht für das gewählte Gateway. Bei unterstützten Geräten kommt die Analyse hinzu. Die Vorlage enthält weder einen Hausgrundriss noch persönliche Entitäts-IDs. Messwerte und optionale Gaszählerdaten stammen aus der eigenen Home-Assistant-Instanz.

![Schauglas und Analysekarte zusammen mit simulierten Messwerten](docs/dashboard.png)

*Schauglas und Analysekarte zusammen mit simulierten Messwerten.*

Unter **Einstellungen → Dashboards → Dashboard hinzufügen** das Dashboard **Heizkessel · Remeha Gateway** wählen. Browser neu laden. Manuelle Konfiguration:

```yaml
strategy:
  type: custom:remeha-gateway-ketel
```

Bei mehreren Gateways die passende `entry_id` unter `strategy` ergänzen. Optional einen kumulativen Gaszähler in m³ in den Integrationsoptionen auswählen. Unterstützte Profile zeigen Brennerstarts, Laufzeit, Heizzyklen unter drei Minuten, Rücklauftemperatur und ΔT für heute, sieben oder dreißig Tage. Der Gasverbrauch umfasst den gesamten Haushalt. Messlücken reduzieren die Abdeckung. Die Analyse wird alle zwei Minuten aktualisiert.

Die Calenta 40L unterstützt P1–P8. Andere Modelle haben eigene Benutzerparameter. Warmwasser ist je nach Unterstützung auf 60–65 °C begrenzt. Installateurwerte sind schreibgeschützt. Unbestätigte Änderungen zuerst am Gerät prüfen.

`remeha_gateway` überschreibt die bisherige ESP-Link-Integration nicht. Es gibt keine automatische Migration. Vorher sichern, die alte serielle Verbindung beenden und Verweise in Dashboards und Automatisierungen prüfen. Einige Anzeigen im Dashboard und auf dem ESP32 sind weiterhin auf Niederländisch.

## MQTT-Erkennung und mehrere Heizgeräte

Für jedes Gerät einen ESP32 mit eigenem Tasmota-Topic am selben Broker verwenden. Nach der Identifikation meldet sich jedes Gateway einmal pro Minute unter `tele/<topic>/remeha_gateway`. Unter **Einstellungen → Geräte & Dienste → Entdeckt** einzeln bestätigen. Die manuelle Einrichtung bleibt verfügbar. Topic beibehalten, pro ESP32 einen eigenen öffentlichen Schlüssel und pro Dashboard eine eigene Eintrags-ID verwenden. Ein gemeinsamer Gaszähler zeigt keinen Einzelverbrauch je Gerät.
