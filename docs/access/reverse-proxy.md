# Reverse proxy (Traefik op `edge01`)

Hier beschrijf ik hoe Traefik de webdiensten ontsluit, wat de routes zijn en hoe ik de toegang afschermd heb. De motivatie van de keuzes staat in [`009`](../architecture/decisions/009-traefik-als-reverse-proxy.md) (Traefik zelf) en [`013`](../architecture/decisions/013-lab-ca-en-certificaten.md) (certificaten). De configuratie staat in [`edge01/traefik/`](../../edge01/traefik/). De bijbehorende tests staan als `PRX-01` tot `PRX-03` in [`acceptance-tests.md`](../testing/acceptance-tests.md).

## Rol

Traefik draait als container op `edge01` en is het enige normale toegangspunt voor de webdiensten. Gebruikers bereiken `edge01` via het Tailscale-adres (`100.121.49.89`) of, op het labnetwerk, via `10.20.27.201`. Traefik stuurt het verkeer door naar de backends op `media01` en `game01`. Eindgebruikers bereiken die backends niet rechtstreeks (zie "Backends afschermen").

## Opbouw

| Bestand | Inhoud |
|---|---|
| `compose.yaml` | de container, poortbindingen, limieten en healthcheck |
| `traefik.yml` | statische configuratie: entrypoints, provider, logging |
| `dynamic/routes.yml` | dynamische configuratie: routers, middleware en services |
| `dynamic/tls.yml` | het servercertificaat voor alle namen |
| `.env.example` | de adressen van `edge01` (de echte `.env` staat niet in Git) |

Statische en dynamische configuratie zijn gescheiden, zoals de opdracht vraagt. Traefik leest `dynamic/` en past wijzigingen toe zonder herstart (`watch: true`).

## Routes

| Hostnaam | Backend | Beveiliging |
|---|---|---|
| `jellyfin.pixelpeak.test` | `media01` `10.20.27.202:8096` | Jellyfin-login via SSO met Authentik (zie [`014`](../architecture/decisions/014-jellyfin-sso-met-authentik.md)) |
| `auth.pixelpeak.test` | `media01` `10.20.27.202:9000` | de loginpagina van Authentik zelf |
| `admin.pixelpeak.test` | `media01` `10.20.27.202:8080` | forward auth, groep `pp-it-admins` en TOTP |
| `join.pixelpeak.test` | `media01` `10.20.27.202:8081` | geen login (publieke uitnodigingspagina); de backend zelf blijft afgeschermd |
| `map.pixelpeak.test` | `game01` `10.20.27.203:8090` | forward auth, groep `pp-map-viewers` (zie [`017`](../architecture/decisions/017-wereldkaart-op-game01.md)) |

Een onbekende hostnaam geeft `404`. Elke route heeft een eigen router in de logs (`jellyfin@file`, `auth@file`, `admin@file`, `join@file`, `map@file`), wat het zoeken van fouten makkelijker maakt.

## Entrypoints en poorten

- Poort `80` en `443` zijn gepubliceerd op `10.20.27.201` en op `100.121.49.89`, dus niet op `0.0.0.0`. Beide adressen bieden dezelfde routes aan.
- HTTP wordt altijd doorgestuurd naar HTTPS (`308`).
- Een derde entrypoint (`:8082`) bestaat alleen voor de healthcheck binnen de container en is niet gepubliceerd.

## Forward auth en identiteitsheaders

De adminapp en de kaart zitten achter forward auth met de ingebouwde outpost van Authentik. De middleware `authentik` stuurt elk verzoek eerst naar `http://10.20.27.202:9000/outpost.goauthentik.io/auth/traefik`. Pas na een positief antwoord gaat het verzoek naar de backend.

- **Fail-closed.** Is Authentik niet bereikbaar, dan geeft Traefik een fout en gaat de route dicht. Gemeten bij `FAIL-01`: `HTTP ERROR 500` voor de kaart, een fout voor de adminapp.
- **Identiteitsheaders.** Bij succes geeft de outpost headers mee zoals `X-authentik-username` en `X-authentik-groups`. Vóór de forward auth staat de middleware `strip-identity-headers`, die zulke headers verwijdert als een client ze zelf meestuurt. Een zelf meegestuurde header komt dus nooit bij de backend. Bewijs: `IAM-02` en `MAP-03` (een verzoek met zelf toegevoegde headers gaf `302`).
- **Volgorde.** `secure-headers`, dan `strip-identity-headers`, dan `authentik`.
- **Outpostpad.** Voor het inloggen stuurt Authentik de browser naar het pad `/outpost.goauthentik.io/` op de domeinnaam van de app. Daarvoor heb ik per beschermde hostnaam een aparte router (`admin-outpost`, `map-outpost`) met hogere prioriteit, die naar Authentik wijst en niet naar de app.
- **Groepscontrole.** Welke groep een app mag gebruiken, stel ik in Authentik in, bij de applicatie. Gebruikers zonder die groep krijgen `Toestemming geweigerd` (`IAM-05`, `MAP-02`).

## Security headers

Eén middleware (`secure-headers`) zet voor alle routes `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin` en `X-Frame-Options: SAMEORIGIN`. HSTS en een strikte CSP laat ik bewust weg, omdat die Jellyfin of de zelfondertekende labcertificaten kunnen breken.

## Certificaten

De certificaten komen van een eigen lab-CA (`PixelPeak Lab CA`, 365 dagen), met één servercertificaat voor alle vijf de hostnamen. Mijn laptop vertrouwt die CA niet vanzelf, dus de browser toont "Niet beveiligd". Dat zegt niets over de beveiliging van het verkeer zelf. Een certificaat verloopt na 365 dagen (risico `R-04`). Zie [`013`](../architecture/decisions/013-lab-ca-en-certificaten.md).

## Logging

De accesslog staat in JSON-formaat. Alle request-headers (cookies, `Authorization`), het pad (bij Jellyfin kan dat tokens bevatten) en de gebruikersnaam laat ik weg. `RouterName` en `ServiceName` blijven staan. Gecontroleerd bij `PRX-01` (deel 5).

## WebSockets en direct play

Traefik stuurt WebSocket-verbindingen en grote mediastromen door zonder extra instellingen. Ik controleerde beide via `jellyfin.pixelpeak.test` (`PRX-01`, deel 9 en 10):

- Jellyfin opent na het inloggen een WebSocket naar `/socket`. In de ontwikkelaarstools van Chrome staat die verbinding met status `101 Switching Protocols`.
- Een testbestand speelt af met afspeelmethode `Direct afspelen`: de client krijgt het bestand zoals het is en `media01` hoeft niet te transcoderen.

Opvallend: Jellyfin zet het sessietoken in de query van de WebSocket-URL (`socket?api_key=…`). Daarom laat de accesslog van Traefik het pad weg (zie Logging), en neem ik geen schermafbeeldingen op waarop die URL volledig zichtbaar is.

## Dashboard

Het dashboard en de API staan uit (`dashboard: false`, `insecure: false`) en er luistert niets op 8080 of 8082 buiten de container (`PRX-01`). Als ik het later nodig heb, zet ik het achter forward auth en `pp-it-admins`.

## Containerrechten

Traefik draait met een vaste image-tag (`traefik:v3.7.9`), `cap_drop: ALL` met alleen `NET_BIND_SERVICE`, `no-new-privileges`, `read_only` en een geheugenlimiet van 256 MB. Er is geen koppeling met de Docker-socket, want ik gebruik alleen de file provider.

## Backends afschermen

Eindgebruikers mogen de backends niet rechtstreeks bereiken. Dat regel ik op twee manieren:

- De Tailscale-policy laat gasten alleen `edge01:443` bereiken (`SEC-01`).
- Op `media01` en `game01` staat een `DOCKER-USER`-regel die de backendpoorten (`8080`, `8081`, `8096`, `9000` en `8090`) alleen toelaat vanaf `edge01` (zie [`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md)). Bewijs: `PRX-02` en `PRX-03`.

## Tests

| Test | Resultaat |
|---|---|
| `PRX-01` routering, redirect, `404`, accesslog, herstart, routes naar alle backends, WebSocket (`101`) en direct play | PASS |
| `PRX-02` en `PRX-03` backends zijn niet rechtstreeks bereikbaar | PASS |
| `IAM-02` en `MAP-03` zelf meegestuurde identiteitsheaders helpen niet | PASS |
| `FAIL-01` Authentik valt uit | PASS (de routes gaan dicht) |

## Beperkingen

- De certificaten zijn van een eigen CA en geen publieke. Een gebruiker moet de CA vertrouwen of een waarschuwing wegklikken.
- Er is één Traefik-instantie op één VM. Valt `edge01` uit, dan zijn alle webdiensten weg. Dat is een bekende beperking van dit lab.
- Het dashboard is uit. Voor het zoeken van fouten gebruik ik de accesslog.
