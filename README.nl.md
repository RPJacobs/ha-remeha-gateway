# Remeha Gateway

[English](README.md) · **Nederlands** · [Deutsch](README.de.md)

Lees je Remeha-ketel lokaal uit en bedien de gebruikersinstellingen via MQTT. De ESP32 verzorgt de seriële verbinding. Home Assistant voegt historie, diagnose en een verwarmingsdashboard toe.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RPJacobs&repository=ha-remeha-gateway&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=remeha_gateway)
[![Remeha.tapp](https://img.shields.io/badge/ESP32-Remeha.tapp-176a98?logo=espressif)](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp)

[Home Assistant ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/remeha_gateway.zip) · [ESP32 .tapp](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha.tapp) · [HA + ESP32 ZIP](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/Remeha-Gateway.zip) · [SHA-256](https://github.com/RPJacobs/ha-remeha-gateway/releases/latest/download/SHA256SUMS.txt) · [Releases](https://github.com/RPJacobs/ha-remeha-gateway/releases)

**Controleer de compatibiliteit.** De referentieketel is een Calenta 40L met PCU-03 P5. Er zijn [25 DDR-profielen](docs/profiles.md). De andere typen zijn alleen met simulaties getest. Dit onafhankelijke project ondersteunt geen Avanta of MCBA.

## ESP32 installeren

Gebruik een ESP32-WROOM-32 met Tasmota, Berry, bestandssysteem en MQTT. De referentieversie is Tasmota 16.0.0.8.

### Kabel aan de ESP32 solderen

**A · Referentieopstelling Calenta 40L (PCU-03 P5).** De DDR-servicepoort van de ketel voedt de ESP32 rechtstreeks via de kabel op **VIN**. De retour van de voeding loopt via GND. USB blijft tijdens gebruik los. Koppel de servicekabel los voordat je via USB flasht.

Controleer vooraf het VIN-bereik van je print, de poortspanning, polariteit, beschikbare stroom inclusief wifi-pieken, signaalniveaus en galvanische scheiding. Het exacte type modulaire stekker en de contactnummering zijn onbevestigd. Neem geen RJ11-pinbezetting aan. Dat de Smart Service Tool op de poort werkt, zegt niets over de belastbaarheid voor jouw ESP32. Gebruik bij ontbrekende specificaties optie B.

![VIN-voeding en geïsoleerd alternatief met USB](docs/uart.svg)

**B · Geïsoleerde UART-adapter met USB-voeding.** De soldeerstappen hieronder gelden voor deze variant. Laat de voeding uit de ketel losgekoppeld.

Het schema toont de **3,3V-logica aan de ESP-zijde van een galvanisch gescheiden DDR-adapter**. De stekkervorm vertelt je niets over de contactvolgorde, draadkleuren of spanning. Sluit een kale ketelpoort, RS-232 of 5V-logica nooit rechtstreeks aan op een ESP32-GPIO.

| Adapter aan ESP-zijde | Soldeerpunt ESP32 | Richting |
|---|---|---|
| TX / OUT | RX2 · GPIO16 | Naar de ESP32 |
| RX / IN | TX2 · GPIO17 | Vanaf de ESP32 |
| GND aan de logicazijde | GND | Gemeenschappelijke massa aan de ESP-zijde |
| Extra ader | Afzonderlijk isoleren | De ESP32 krijgt voeding via USB |

1. Koppel USB, adapter en beide kabeluiteinden los. Meet elke ader van de losse kabel door met de continuïteitsstand van een multimeter. Label beide uiteinden. Controleer of de adapter 3,3V-UART levert en GPIO16 en GPIO17 op jouw print beschikbaar zijn.
2. Schuif krimpkous over elke ader. Strip ongeveer 3 mm, draai de draadjes samen en vertin ze licht. Gebruik een fijne soldeerpunt, flux en goede ventilatie.
3. Houd de print met USB naar je toe en lees de opdruk naast de soldeerpads. Soldeer eerst GND, daarna TX van de adapter aan RX2 en RX van de adapter aan TX2. Verwarm pad en ader tegelijk, voeg een beetje tin toe en houd de draad stil tot het tin is gestold.
4. Controleer elke verbinding en meet of aangrenzende pads vrij zijn van tinbruggen. Isoleer ongebruikte aders en zet de kabelmantel vast als trekontlasting. Gebruik in dit schema uitsluitend USB als voeding. Laat VIN en 3V3 vrij. Overbrug de galvanische scheiding niet.
5. De [Berry-code](tasmota/autoexec.be) gebruikt GPIO16 voor RX en GPIO17 voor TX op 9600 8N1. Controleer na het opstarten het toesteltype en de actuele metingen voordat je bediening inschakelt.

[Espressif · ESP32](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) · [GPIO](https://docs.espressif.com/projects/esp-faq/en/latest/hardware-related/hardware-design.html) · [Berry UART](https://tasmota.github.io/docs/Berry/)

### Gateway laden

1. Maak een back-up. Stop andere seriële clients. Beveilig de MQTT-broker en de toegang tot Tasmota. De lokale bediening heeft geen afzonderlijke pincode.
2. Verbind Tasmota met dezelfde MQTT-broker als Home Assistant. Kies een uniek **Topic**, bijvoorbeeld `ketel_1`. Gebruik letters, cijfers, een liggend streepje of een koppelteken.
3. Download **Remeha.tapp** hierboven. Upload het bestand zonder uitpakken of hernoemen naar de hoofdmap via **Tools → Manage File System**. Herstart de ESP32. Dit is een Berry-app, geen firmwarebestand.
4. Open het Tasmota-hoofdmenu. Controleer toesteltype, firmware en metingen. Bij een onbekend profiel blijft schrijven uit.

## Home Assistant installeren

1. Configureer MQTT en Recorder in Home Assistant 2026.12 of nieuwer.
2. Klik op **Open in HACS**. Voeg zo nodig `https://github.com/RPJacobs/ha-remeha-gateway` toe als aangepaste repository van het type **Integratie**. Download **Remeha Gateway** en herstart Home Assistant. Handmatig installeren kan door de HA-zip uit te pakken in `config/custom_components/remeha_gateway/`. Daar moet `manifest.json` direct in staan.
3. Klik op **Add integration** of ga naar **Instellingen → Apparaten en diensten → Integratie toevoegen → Remeha Gateway**. Vul exact het Tasmota-topic in. Herhaal voor een tweede gateway.
4. Voor uitlezen is geen sleutel nodig. Voor bediening vanuit HA bewaar je alleen de getoonde publieke sleutel als één tekstregel in `remeha.pub` in de hoofdmap van de ESP32. Herstart de ESP32 en schakel gebruikersbediening in. Bewaar de publieke sleutel bij het instellen als je later wilt koppelen.

## Dashboard en analyse

`custom:remeha-gateway-ketel` bouwt de tabbladen Ketel en Parameters op met de entiteiten van de gekozen gateway. Als de ketel analyse ondersteunt, verschijnt ook Analyse. Het sjabloon bevat geen woningplattegrond of persoonlijke entiteits-ID’s. Je eigen Home Assistant levert de meetwaarden en eventueel het verbruik van de gekoppelde gasmeter.

![Kijkglas en analysekaart samen in beeld met fictieve meetwaarden](docs/dashboard.png)

*Kijkglas en analysekaart samen in beeld met fictieve meetwaarden.*

Kies **Instellingen → Dashboards → Dashboard toevoegen** en selecteer **Ketel · Remeha Gateway**. Ververs de browser. Voor handmatige configuratie:

```yaml
strategy:
  type: custom:remeha-gateway-ketel
```

Voeg bij meerdere ketels onder `strategy` de gewenste `entry_id` toe. Kies bij de integratieopties desgewenst een cumulatieve gasmeter in m³. Analyse toont bij geschikte profielen branderstarts, brandduur, cv-cycli korter dan drie minuten, retourtemperatuur en ΔT. De grafieken tonen vandaag, zeven of dertig dagen. Gas betreft de hele woning. Ontbrekende metingen beperken de dekking. De analyse ververst elke twee minuten.

De Calenta 40L ondersteunt P1–P8. Andere toestellen hebben eigen gebruikersvelden. Tapwatertemperatuur is waar ondersteund begrensd tot 60–65 °C. Installateurswaarden zijn alleen uitleesbaar. Controleer bij een onbevestigde opdracht eerst de ketel.

Deze integratie gebruikt `remeha_gateway`. De oude ESP-Link-integratie wordt niet overschreven of automatisch gemigreerd. Maak een back-up, stop de oude seriële koppeling en controleer verwijzingen in dashboards en automatiseringen.

## MQTT-discovery en meerdere ketels

Gebruik één ESP32 per ketel met een uniek Tasmota-topic op dezelfde broker. Na herkenning meldt de ESP32 zich iedere minuut via `tele/<topic>/remeha_gateway`. Bevestig iedere gateway onder **Instellingen → Apparaten en diensten → Ontdekt**. Handmatig toevoegen via het topic blijft mogelijk. Houd het topic vast en gebruik per ESP32 een eigen publieke koppelsleutel en per dashboard een eigen entry-ID. Een gedeelde gasmeter geeft geen afzonderlijk verbruik per ketel.
