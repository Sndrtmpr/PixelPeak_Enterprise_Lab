# 011 - Authentik op media01

- **Datum:** 2026-12-09
- **Status:** uitgerold op `media01` (2026-12-09); herstart en meting zijn gedaan, zie Verificatie
- **Gerelateerd:** [`009-traefik-als-reverse-proxy.md`](009-traefik-als-reverse-proxy.md), [`010-jellyfin-op-media01.md`](010-jellyfin-op-media01.md), [`../resource-budget.md`](../resource-budget.md), [`../../access/tailscale-policy.md`](../../access/tailscale-policy.md), [`../../testing/acceptance-tests.md`](../../testing/acceptance-tests.md)

## Context

Authentik is de identity provider van PixelPeak. Hij regelt de accounts, groepen, meervoudige authenticatie (MFA) en de toegang tot Jellyfin, de adminapp en de wereldkaart. Gebruikers bereiken hem alleen via `https://auth.pixelpeak.test`, achter Traefik. Eindgebruikers mogen niet rechtstreeks bij `media01`. Op `media01` (5,3 GiB RAM) draaien daarnaast Jellyfin (limiet 1 GiB), de adminapp en de uitnodigingspagina.

## Beslissing

Ik draai Authentik met Docker Compose in [`media01/authentik/`](../../../media01/authentik/). Ik nam het officiële `compose.yml` van versie 2026.11.0 als basis en wijk daar bewust op een aantal punten van af.

| Onderdeel | Keuze |
|---|---|
| Containers | `server`, `worker` en `postgresql` (PostgreSQL 16). Er is geen Redis meer nodig. |
| Versie | `2026.11.0`, vast in `.env` (`AUTHENTIK_TAG`) |
| Geheimen | `PG_PASS` en `AUTHENTIK_SECRET_KEY` genereer ik op `media01` met `openssl`; ze staan alleen in `.env` (rechten `600`), nooit in Git of in dit dossier |

### Afwijkingen van het officiële bestand

| Wat | Officieel | Bij mij | Reden |
|---|---|---|---|
| Poorten | `9000` en `9443` op alle adressen | alleen `10.20.27.202:9000` | TLS regelt Traefik. De poort is niet bereikbaar via `0.0.0.0` of Tailscale. |
| Docker-socket | `/var/run/docker.sock` in de worker | weggelaten | Toegang tot de socket komt neer op rootrechten op de host. Ik gebruik geen Docker-outposts. |
| Gebruiker van de worker | `user: root` | niet gezet (standaardgebruiker van het image) | Root was bedoeld voor de socket. |
| `./certs` | gemount in de worker | weggelaten | Ik gebruik geen certificaten uit die map. |
| Limieten | geen | `postgresql` 512 MB, `server` 1 GB en 1,5 CPU, `worker` 768 MB en 1 CPU | Samen ongeveer 2,25 GiB, naast Jellyfin binnen de 5,3 GiB. Dit is mijn begroting en geen meting. |
| Rechten | geen | `no-new-privileges` op alle drie | Voorkomt dat een proces extra rechten krijgt |
| Netwerken | één standaardnetwerk voor alles | `app` (server en worker, met de gepubliceerde poort) en `db` (`internal: true`, alleen PostgreSQL, server en worker) | De opdracht eist een apart databasenetwerk dat alleen met de Authentik-componenten gedeeld wordt. Jellyfin draait in een eigen Compose-project en dus in een ander netwerk. |

De database is niet gepubliceerd en staat in het interne netwerk `db`: alleen `server` en `worker` bereiken PostgreSQL.

## Alternatieven

- **Het officiële bestand ongewijzigd gebruiken.** Dat publiceert poort 9000 en 9443 op elk adres en geeft de worker rootrechten en de Docker-socket. Voor een lab werkt dat, maar het past niet bij de backendisolatie die ik nastreef.
- **Embedded of aparte outpost met Docker-integratie.** Een aparte outpost beheerd via de socket is niet nodig. Voor forward auth gebruik ik de ingebouwde outpost van de server, wat ik bij de uitwerking van de integratie controleer.

## Verificatie

| Controle | Verwacht | Resultaat |
|---|---|---|
| Containers | `postgresql`, `server` en `worker` actief, alle drie `healthy` | na 14 minuten alle drie `healthy` (2026-12-09) |
| Luisterpoorten op `media01` | alleen `10.20.27.202:9000`; niets op 9443 en niets voor PostgreSQL | `ss` toont alleen `10.20.27.202:9000`; PostgreSQL toont alleen `5432/tcp` zonder gepubliceerde poort |
| Worker zonder socket en root | start zonder `permission denied` | worker `healthy`; de migraties in de log slaagden |
| Eerste installatie | `akadmin` aangemaakt via de setupflow | aangemaakt en ingelogd |
| Via Traefik | `https://auth.pixelpeak.test` toont Authentik | ingelogd op `https://auth.pixelpeak.test/if/user/library` (certificaatwaarschuwing van Traefik) |
| Netwerken | PostgreSQL alleen in `authentik_db`; server en worker in `authentik_app` en `authentik_db` | `docker inspect`: `authentik-postgresql-1` alleen in `authentik_db`; `authentik-server-1` in `authentik_app` en `authentik_db`. De worker controleerde ik niet afzonderlijk. Na de herdeploy waren alle drie `healthy`. |
| Herstart van de VM | alles komt zelf terug | Na de uitval en herstart van `media01` op 2026-12-10 (VM gestart om 11:31) waren alle zes containers `healthy` ([`incident-report.md`](../../operations/incident-report.md)). Dat was geen geplande herstarttest. Op 2026-12-11 stopte en startte ik Authentik met Compose (`PVE-02`): `healthy`, gebruikers en groepen intact. |
| Geheugen en CPU | binnen de limieten (`PVE-01`) | In rust, 2026-12-11 (`docker stats`): `authentik-server-1` 294 MiB van 1 GiB, `authentik-worker-1` 204 MiB van 768 MiB, `authentik-postgresql-1` 98 MiB van 512 MiB. Zie [`resource-budget.md`](../resource-budget.md). |

## Gevolgen en aandachtspunten

- **Eerste installatie.** De setupflow voor `akadmin` is open voor iedereen die de poort bereikt, tot ik hem afrond. Ik doorloop hem direct na de uitrol.
- **Geheugen.** Authentik is de zwaarste dienst op `media01`. Ik controleer met `docker stats` of de limieten volstaan, en pas ze aan als de container door een te lage limiet wordt gestopt.
- **Back-up.** De data zit in het volume `database` en in `./data`. Ik maakte in dit lab geen back-up van die volumes en ze horen niet in de repository. Bij verlies bouw ik Authentik opnieuw op volgens het [runbook](../../operations/installation-runbook.md). In productie zou ik de database dumpen en buiten de VM bewaren.
- **Versies.** Een nieuwe Authentik-versie vraagt een nieuw officieel `compose.yml` en een controle van mijn afwijkingen.
- **Tests:** `IAM-01` tot en met `IAM-06`, `JEL-01`, `JEL-02`, `SEC-01`, `SEC-02`, `VPN-01` en `VPN-04`.
