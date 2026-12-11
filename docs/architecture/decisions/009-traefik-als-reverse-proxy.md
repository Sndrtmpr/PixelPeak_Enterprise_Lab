# 009 - Traefik als reverse proxy op edge01

- **Datum:** 2026-12-08
- **Status:** uitgerold op `edge01` en getest met een tijdelijke testbackend (2026-12-08 en 2026-12-09); alle vijf de backends draaien sindsdien achter Traefik (`PRX-01` deel 8, 2026-12-10)
- **Gerelateerd:** [`008-interne-dns-met-split-dns.md`](008-interne-dns-met-split-dns.md), [`006-docker-installeren-via-officiele-repository.md`](006-docker-installeren-via-officiele-repository.md), [`../../access/tailscale-policy.md`](../../access/tailscale-policy.md), [`../../testing/acceptance-tests.md`](../../testing/acceptance-tests.md)

## Context

Traefik draait op `edge01` en is het enige normale toegangspunt voor de webdiensten. De opdracht vraagt onder meer:
- het lokale en het Tailscale-entrypoint bieden dezelfde routes aan;
- statische en dynamische configuratie zijn gescheiden;
- host-based routing voor Jellyfin, Authentik, de adminapp, de uitnodigingspagina en de wereldkaart;
- Traefik bereikt de backends op `media01` en `game01`, maar eindgebruikers niet rechtstreeks;
- security headers centraal, accesslogging zonder gevoelige gegevens, en geen onbeveiligd dashboard.

Authentik, Jellyfin, de uitnodigingspagina en de kaartbackend bestonden op dat moment nog niet. Daarom begon ik met de routering zelf en test ik die met een tijdelijke testbackend (`whoami`, na de tests uit de bestanden verwijderd).

## Beslissing

Ik draai Traefik v3.7.9 in Docker Compose, met een vaste image-tag. De opstelling staat in [`edge01/traefik/`](../../../edge01/traefik/):

| Bestand | Inhoud |
|---|---|
| `compose.yaml` | de container, poortbindingen, limieten en healthcheck |
| `traefik.yml` | **statische** configuratie: entrypoints, providers, logging |
| `dynamic/routes.yml` | **dynamische** configuratie: routers, services en middleware |
| `.env.example` | de adressen van `edge01` (de echte `.env` blijft buiten Git) |

### Hostnames en backends

| Hostname | Backend | Beveiliging (nu) | Beveiliging (later) |
|---|---|---|---|
| `jellyfin.pixelpeak.test` | `media01` `10.20.27.202:8096` | alleen via Traefik | Authentik OIDC |
| `auth.pixelpeak.test` | `media01` `10.20.27.202:9000` | alleen via Traefik | login- en enrollmentflows |
| `admin.pixelpeak.test` | `media01` `10.20.27.202:8080` | alleen via Traefik | forward auth, IT-groep en TOTP |
| `join.pixelpeak.test` | `media01` `10.20.27.202:8081` | geen login | geen login (publieke pagina) |
| `map.pixelpeak.test` | `game01` `10.20.27.203:8090` | alleen via Traefik | forward auth en `pp-map-viewers` |

De backendpoorten zijn mijn plan. Ik houd ze gelijk met de Compose-bestanden op `media01` en `game01` zodra die er staan.

### Keuzes

| Onderwerp | Keuze | Reden |
|---|---|---|
| Entrypoints | één container met poort 80 en 443, gepubliceerd op `10.20.27.201` én `100.121.49.89` | Zo zijn de routes op het labadres en het Tailscale-adres identiek, en niet gebonden aan `0.0.0.0` |
| HTTP | altijd doorsturen naar HTTPS | Eén veilige ingang per dienst |
| TLS | het automatisch gegenereerde zelfondertekende standaardcertificaat van Traefik | Voor `.test` bestaat geen publieke CA. De browser toont een waarschuwing. Dit is later vervangen door een eigen lab-CA, zie [`013`](013-lab-ca-en-certificaten.md). |
| Provider | alleen de `file`-provider | Geen koppeling met de Docker-socket nodig |
| Dashboard en API | uitgeschakeld (`dashboard: false`, `insecure: false`) | Niet onbeveiligd bereikbaar |
| Accesslog | JSON, alle headers weggelaten, pad en gebruikersnaam weggelaten | Geen cookies, `Authorization`-headers of Jellyfin-tokens in logs. `RouterName` en `ServiceName` blijven staan voor het onderzoeken van routes. |
| Security headers | `contentTypeNosniff`, `referrerPolicy: same-origin`, `X-Frame-Options: SAMEORIGIN`, via één middleware voor alle routes | Centraal toegepast. Ik laat HSTS en een strikte CSP weg, omdat die Jellyfin of de labocertificaten kunnen breken. |
| Containerrechten | `cap_drop: ALL` met enkel `NET_BIND_SERVICE`, `no-new-privileges`, `read_only`, geheugenlimiet 256 MB | Minimale rechten op een VM met 1,5 GB RAM |
| Forwarded headers | niet vertrouwd (standaard) | Een client kan geen `X-Forwarded-*`-headers meegeven die Traefik zou overnemen |

## Alternatieven

- **Docker provider met labels.** Praktisch, maar dan moet Traefik `/var/run/docker.sock` kunnen lezen. Dat is in feite rootrechten op de host. Bovendien draaien de backends op andere VM's, dus de labels kunnen daar niet gelezen worden. Ik gebruik de file provider.
- **Dashboard met `insecure: true`.** Handig voor het zoeken van fouten, maar de opdracht verbiedt een onbeveiligd dashboard. Ik gebruik de accesslog en later zo nodig het dashboard achter forward auth.
- **Let's Encrypt.** Niet mogelijk voor `.test`-domeinen zonder publieke bereikbaarheid.
- **Eén Traefik-instantie per entrypoint.** Meer onderhoud en geen voordeel, want de routes zijn identiek.

## Verificatie

| Controle | Verwacht | Resultaat |
|---|---|---|
| Luisterpoorten op `edge01` (`ss -tlnp`) | poort 80 en 443 alleen op `10.20.27.201` en `100.121.49.89`, niet op `0.0.0.0`, en niets op 8080 of 8082 | Na de uitrol en na een herstart (2026-12-09): poort 80 en 443 alleen op `10.20.27.201` en `100.121.49.89`, `docker-proxy`, niet op `0.0.0.0`. Poort 8080 en 8082: `ss` gaf geen uitvoer (2026-12-09). |
| Testroute via het LAN-adres | `whoami` antwoordt via `https://10.20.27.201` met `Host: whoami.pixelpeak.test` | `whoami`-uitvoer (2026-12-08) |
| Testroute via het Tailscale-adres | idem via `100.121.49.89` | `whoami`-uitvoer; ook vanaf mijn laptop met `playtester-test`, bronadres `100.76.161.100` zichtbaar (2026-12-09) |
| HTTP naar HTTPS | `http://...` geeft een redirect naar `https://...` | `308 Permanent Redirect` met `Location: https://10.20.27.201/` |
| Onbekende host | `404` van Traefik | `HTTP/2 404` |
| Dashboard | geen antwoord op `/dashboard/` en poort 8080 gesloten | `/dashboard/` gaf `404`, maar dat bewijst weinig omdat er voor dat host geen router bestaat. Configuratie: `dashboard: false`. `ss` toont niets op 8080 en 8082 (2026-12-09). |
| Accesslog | geen headers, geen pad, wel router- en servicenaam | JSON-regels zonder `RequestPath`, `ClientUsername` en headers; `RouterName` en `ServiceName` aanwezig |
| Herstart van de VM | container komt terug met beide bindingen | na de herstart van 2026-12-09 (`uptime -s` 10:12:08): `healthy` en beide bindingen aanwezig. Het was één proefrun. |

## Gevolgen en aandachtspunten

- **Opstartvolgorde.** Ook Traefik bindt aan het Tailscale-adres. Dit valt onder risico `R-01` in het [risicoregister](../../testing/risk-register.md).
- **Routes zonder backend.** Een route naar een dienst die nog niet draait geeft 502 of 504. Dat is een verwachte tussenstand en geen fout. Dat zag ik ook na de herstart van `edge01`: de testbackend `whoami` heeft restart-policy `no` en draaide niet meer, dus Traefik gaf 502. Voor de echte backends gebruik ik `restart: unless-stopped`.
- **Bronadres.** Traefik logt het echte Tailscale-adres van de client, ook via `docker-proxy`. De accesslog toont de HTTP-redirect van het `web`-entrypoint niet.
- **Waarschuwing over gecodeerde tekens.** Traefik v3 meldt bij het opstarten dat het sommige gecodeerde tekens in het pad kan weigeren. Ik wijzig niets, maar ik let erop bij Jellyfin.
- **Certificaatwaarschuwing.** Met het zelfondertekende standaardcertificaat toont de browser een waarschuwing. Voor tests gebruikte ik eerst `curl -k`. Daarna maakte ik een eigen lab-CA, zie [`013`](013-lab-ca-en-certificaten.md).
- **Backendisolatie.** Dat Traefik de backends bereikt, maar eindgebruikers niet rechtstreeks, regel ik op `media01` en `game01` met de gepubliceerde poorten en `DOCKER-USER`-regels (zie [`006`](006-docker-installeren-via-officiele-repository.md)). Dat werk ik uit bij de backendisolatie (`PRX-02`, `PRX-03`).
- **Authentik.** Forward auth, OIDC en de groepscontroles voeg ik toe bij de Authentik-stap. Tot dan is alleen `join.pixelpeak.test` bedoeld als publieke route.
- **Tests:** `PRX-01` (routering), `VPN-01` en `PRX-03` (dashboard en backends niet breed bereikbaar).
