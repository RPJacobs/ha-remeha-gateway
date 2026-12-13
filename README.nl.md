# Remeha Gateway

[English](README.md) · **Nederlands** · [Deutsch](README.de.md)

Lees je Remeha-ketel lokaal uit en bedien de gebruikersinstellingen via MQTT. De ESP32 verzorgt de seriële verbinding. Home Assistant voegt historie, diagnose en een verwarmingsdashboard toe.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=remeha_gateway)
[![Remeha.tapp](https://img.shields.io/badge/ESP32-Remeha.tapp-176a98?logo=espressif)](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp)

[Home Assistant ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/remeha_gateway.zip) · [ESP32 .tapp](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp) · [HA + ESP32 ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha-Gateway.zip) · [SHA-256](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/SHA256SUMS.txt) · [Releases](https://github.com/RPJacobs/ha-remeha-gateway/releases)

**Controleer de compatibiliteit.** De referentieketel is een Calenta 40L met PCU-03 P5. Er zijn [25 DDR-profielen](docs/profiles.md). De andere typen zijn alleen met simulaties getest. Dit onafhankelijke project ondersteunt geen Avanta of MCBA.

## ESP32 installeren

Gebruik een ESP32 met Tasmota, Berry, bestandssysteem en MQTT. De referentieversie is Tasmota 16.0.0.8. De app verwacht een geschikte geïsoleerde DDR-interface op RX GPIO16 en TX GPIO17, 9600 8N1. Sluit de ESP32 nooit rechtstreeks aan op een ketelbus. Laat de interface door een vakman installeren.

1. Maak een back-up. Stop andere seriële clients. Beveilig de MQTT-broker en de toegang tot Tasmota. De lokale bediening heeft geen afzonderlijke pincode.
2. Verbind Tasmota met dezelfde MQTT-broker als Home Assistant. Kies een uniek **Topic**, bijvoorbeeld `ketel_kelder`. Gebruik letters, cijfers, een liggend streepje of een koppelteken.
3. Download **Remeha.tapp** hierboven. Upload het bestand zonder uitpakken of hernoemen naar de hoofdmap via **Tools → Manage File System**. Herstart de ESP32. Dit is een Berry-app, geen firmwarebestand.
4. Open het Tasmota-hoofdmenu. Controleer toesteltype, firmware en metingen. Bij een onbekend profiel blijft schrijven uit.

## Home Assistant installeren

1. Configureer MQTT en Recorder in Home Assistant 2026.12 of nieuwer.
2. Klik op **Open in HACS**. Voeg zo nodig `https://github.com/RPJacobs/ha-remeha-gateway` toe als aangepaste repository van het type **Integratie**. Download **Remeha Gateway** en herstart Home Assistant. Handmatig installeren kan door de HA-zip uit te pakken in `config/custom_components/remeha_gateway/`. Daar moet `manifest.json` direct in staan.
3. Klik op **Add integration** of ga naar **Instellingen → Apparaten en diensten → Integratie toevoegen → Remeha Gateway**. Vul exact het Tasmota-topic in. Herhaal voor een tweede gateway.
4. Voor uitlezen is geen sleutel nodig. Voor bediening vanuit HA bewaar je alleen de getoonde publieke sleutel als één tekstregel in `remeha.pub` in de hoofdmap van de ESP32. Herstart de ESP32 en schakel gebruikersbediening in. Bewaar de publieke sleutel bij het instellen als je later wilt koppelen.

## Dashboard en analyse

Kies **Instellingen → Dashboards → Dashboard toevoegen** en selecteer **Ketel · Remeha Gateway**. Ververs de browser. Voor handmatige configuratie:

```yaml
strategy:
  type: custom:remeha-gateway-ketel
```

Voeg bij meerdere ketels onder `strategy` de gewenste `entry_id` toe. Kies bij de integratieopties desgewenst een cumulatieve gasmeter in m³. Analyse toont bij geschikte profielen branderstarts, brandduur, cv-cycli korter dan drie minuten, retourtemperatuur en ΔT. De grafieken tonen vandaag, zeven of dertig dagen. Gas betreft de hele woning. Ontbrekende metingen beperken de dekking. De analyse ververst elke twee minuten.

De Calenta 40L ondersteunt P1–P8. Andere toestellen hebben eigen gebruikersvelden. Tapwatertemperatuur is waar ondersteund begrensd tot 60–65 °C. Installateurswaarden zijn alleen uitleesbaar. Controleer bij een onbevestigde opdracht eerst de ketel.

Deze integratie gebruikt `remeha_gateway`. De oude ESP-Link-integratie wordt niet overschreven of automatisch gemigreerd. Maak een back-up, stop de oude seriële koppeling en controleer verwijzingen in dashboards en automatiseringen.
