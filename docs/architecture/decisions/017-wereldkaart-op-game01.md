# 017 - Statische wereldkaart op game01 achter Authentik

- **Datum:** 2026-12-10
- **Status:** uitgerold en getest (`MAP-01`, `MAP-02`, `MAP-03`, `FAIL-01`, `IAM-05`, `PRX-03`)
- **Gerelateerd:** [`009-traefik-als-reverse-proxy.md`](009-traefik-als-reverse-proxy.md), [`011-authentik-op-media01.md`](011-authentik-op-media01.md), [`015-adminapp-met-forward-auth.md`](015-adminapp-met-forward-auth.md), [`016-firewall-op-backendpoorten-media01.md`](016-firewall-op-backendpoorten-media01.md)

## Context

De opdracht vraagt een wereldkaart voor de spelers. De kaart moet aantoonbaar uit de gebruikte labwereld komen, op `game01` draaien (niet op `edge01`), licht en statisch zijn, en alleen toegankelijk zijn voor leden van `pp-map-viewers` via `map.pixelpeak.test`. Eindgebruikers mogen de backend niet rechtstreeks bereiken. Als Authentik uitvalt, moet de kaart dicht blijven.

## Beslissing

Ik genereer de kaart eenmalig met een eigen script en serveer hem als statische bestanden.

- **Generator.** `game01/world-map/generate_map.py` leest alleen de regiobestanden van de overwereld en schrijft `map.png` en `index.html`. Het script gebruikt alleen de Python-standaardbibliotheek, dus er is geen extra pakket nodig. Het leest geen spelergegevens. De generator is een aparte service met `profiles: ["generate"]`: hij draait alleen op aanvraag, met het wereldvolume `:ro`, een limiet van 512 MB en 1 vCPU. Hij draait dus niet tijdens de performancetest of de verdediging.
- **Webcontainer.** `world-map` is `python:3.13-slim` met `http.server` op poort `8090`, alleen gebonden aan het LAN-adres `10.20.27.203`. De container draait als gebruiker `1000:1000`, met een read-only bestandssysteem, zonder capabilities en met een limiet van 128 MB en 0,25 vCPU (de opdracht staat 256 MB toe).
- **Toegang.** Traefik routeert `map.pixelpeak.test` naar `http://10.20.27.203:8090`, met dezelfde middlewareketen als de adminapp: `secure-headers`, `strip-identity-headers` en `authentik` (forward auth). Een aparte route `map-outpost` stuurt het pad `/outpost.goauthentik.io/` naar Authentik. In Authentik staan de provider `pp-map-proxy` (forward auth, single application, standaardflow met impliciete toestemming, zonder TOTP) en de applicatie `PixelPeak wereldkaart`, gebonden aan de groep `pp-map-viewers`. Ik voegde `pp-it-admins` niet toe, want beheerders hebben de kaart niet nodig voor hun taak.
- **Segmentatie.** Op `game01` staat een regel in `DOCKER-USER` die poort `8090` voor alles behalve `edge01` laat vallen, met dezelfde systemd-service als op `media01`. De Minecraft-poort `25565` valt niet onder de regel.
- **Geen wereld of kaart in Git.** De wereld blijft in het Docker-volume. De gegenereerde `site/`-map staat in `.gitignore`.

## Alternatieven

- **Live kaart (bijvoorbeeld Dynmap of BlueMap).** Dat is zwaarder (geheugen en processor tijdens de werking) en vraagt een plugin of mod. De opdracht wil een lichte, statische kaart, dus liet ik dit weg.
- **Bestaande renderer in een container.** Een extra afhankelijkheid van een derde partij voor één eenmalige afbeelding. Het eigen script is klein, controleerbaar en past in de limieten.
- **Kaart op `edge01`.** De opdracht wil de kaartservice op `game01`, dichtbij de wereld, en niet op de reverse proxy.
- **Toegang met een eigen wachtwoord in de webcontainer.** Dan heb je twee identiteitsstromen. De groepscontrole hoort in Authentik.

## Verificatie

- **Generatie.** De eerste generatie vond één volledige chunk, want mijn wereld was nog nooit verkend (geen speler, `MC-01` is geblokkeerd). Ik liet de server met `forceload` een vierkant van 8×8 chunks genereren en hief het weer op. De kaart bevat 144 chunks (blokken x `-96` tot `95`, z `-96` tot `95`). Ik zette voor het commando tijdelijk `CREATE_CONSOLE_IN_PIPE` aan met een extra bestand dat ik na afloop verwijderde. Zie sectie 3j van [`acceptance-tests.md`](../../testing/acceptance-tests.md).
- **Firewall.** Vanaf `media01`: voor de regel `200`, erna `000`.
- **`MAP-01`.** `pp-test-map` (alleen lid van `pp-map-viewers`) ziet de kaart op `https://map.pixelpeak.test`.
- **`MAP-02`.** `pp-test-media` en `pp-test-invited` krijgen de kaart niet.
- **`MAP-03`.** Zelf meegestuurde identiteitsheaders geven `302`. Poort `8090` is vanaf mijn laptop `000` en vanaf `edge01` `200`. De kaartservice draait op `game01` en niet op `edge01`.
- **`FAIL-01`.** Als Authentik uit staat, geeft de kaart `HTTP ERROR 500`, zowel in een bestaand als in een nieuw venster. Na het herstarten werkt hij weer. De kaart sluit dus bij uitval.

## Consequenties

- **Handmatig bijwerken.** De kaart is een momentopname. Na verkenning door spelers moet ik de generator opnieuw draaien. Daarvoor stop ik de Minecraft-server kort, zodat de wereld volledig is opgeslagen.
- **Verkende zone.** De zone die de kaart toont, ontstond door een server-side commando en niet door spelers. Dat noem ik expliciet in het dossier.
- **Eenvoudige renderer.** De kleuren komen uit een vaste tabel en een tint voor de hoogte. Het is geen volledige Minecraft-weergave. Dat volstaat voor "één beperkte verkende zone".
- **Resterend risico.** De regel in `DOCKER-USER` wordt door een systemd-service na Docker geladen (risico `R-07`). Hetzelfde korte venster geldt voor `game01`.
