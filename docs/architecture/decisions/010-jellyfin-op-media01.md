# 010 - Jellyfin op media01

- **Datum:** 2026-12-09
- **Status:** uitgerold en getest op `media01` (2026-12-09); de bekende proxy (`10.20.27.201`) staat ingesteld, zie [`014`](014-jellyfin-sso-met-authentik.md)
- **Gerelateerd:** [`009-traefik-als-reverse-proxy.md`](009-traefik-als-reverse-proxy.md), [`006-docker-installeren-via-officiele-repository.md`](006-docker-installeren-via-officiele-repository.md), [`../resource-budget.md`](../resource-budget.md), [`../../access/tailscale-policy.md`](../../access/tailscale-policy.md), [`../../testing/acceptance-tests.md`](../../testing/acceptance-tests.md)

## Context

Jellyfin speelt de testbestanden af en is de eerste echte backend achter Traefik. Gebruikers bereiken hem alleen via `https://jellyfin.pixelpeak.test`. Eindgebruikers mogen niet rechtstreeks bij `media01`: dat regel ik met de Tailscale-policy (geen grant op `tag:media` voor gewone leden) en later met `DOCKER-USER`-regels. `media01` heeft 5,3 GiB RAM, waarvan 4,5 GiB beschikbaar was op 2026-12-09, en 21 GB vrije schijf. Op dezelfde VM komen later Authentik, PostgreSQL, de adminapp en de uitnodigingspagina.

## Beslissing

Ik draai het officiële image `jellyfin/jellyfin` in Docker Compose. De opstelling staat in [`media01/jellyfin/`](../../../media01/jellyfin/).

| Onderwerp | Keuze | Reden |
|---|---|---|
| Image | `jellyfin/jellyfin` met een vaste minor-tag (`10.11`) | Officieel image van het project. Met een minor-tag krijg ik patches zonder onverwachte sprongen naar een nieuwe minor-versie. Na de uitrol: versie `10.11.11`, image-digest `sha256:aefb67e6a7ff1debdd154a78a7bbb780fd0c873d8639210a7f6a2016ad2b35db`. |
| Gebruiker | `user: 1000:1000` (de eigenaar van `./data`) | Jellyfin draait niet als root in de container |
| Poort | `10.20.27.202:8096`, niet op `0.0.0.0` en niet op het Tailscale-adres | Alleen Traefik op `edge01` bereikt hem. Er is geen directe route voor gewone Tailscale-leden. |
| Opslag | bind mounts `./data/config` en `./data/cache`; testmedia in `./media` als **alleen-lezen** | De container kan de media niet wijzigen. `data/` en `media/` staan niet in Git. |
| Limieten | `mem_limit: 1g`, `cpus: 1.5` | Houdt ruimte over voor Authentik en de rest. Dit is mijn begroting, geen meting: ik controleer hem met `PVE-01`. |
| Rechten | `cap_drop: ALL`, `no-new-privileges` | Jellyfin heeft geen extra capabilities nodig op poort 8096 |
| Herstart | `restart: unless-stopped` | Voorkomt het `502` na een herstart (zie `R-02` in het risicoregister) |
| Transcoding | niet gebruikt | De testbestanden moeten zonder transcoding afspelen. Geen hardwareversnelling in de VM. |

## Alternatieven

- **`linuxserver/jellyfin`.** Werkt ook, maar gebruikt een s6-init en eigen `PUID`/`PGID`. Ik kies het officiële image: minder lagen en rechtstreeks van het project.
- **Standaard als root draaien.** Het image doet dat zonder `user:`. Ik kies een vaste gebruiker, zodat een kwetsbaarheid in Jellyfin geen rootproces oplevert in de container.
- **Media schrijfbaar mounten.** Niet nodig, want Jellyfin bewaart metadata in `/config`. Alleen-lezen beperkt de schade bij een misbruik.
- **Poort op `0.0.0.0`.** Dan zou Jellyfin op elk netwerk van de VM bereikbaar zijn, ook rechtstreeks via Tailscale als de policy ooit verandert.

## Verificatie

| Controle | Verwacht | Resultaat |
|---|---|---|
| Container | `healthy` na het opstarten | `Up About a minute (healthy)` |
| Luisterpoort op `media01` | alleen `10.20.27.202:8096` | `10.20.27.202:8096` via `docker-proxy`, niets anders |
| Gebruiker in de container | niet root (`id`) | `uid=1000 gid=1000` |
| Media alleen-lezen | schrijven in `/media` mislukt | `touch: cannot touch '/media/test.txt': Read-only file system` |
| Backend vanaf `edge01` | `curl http://10.20.27.202:8096/health` geeft `Healthy` | `Healthy` (uitgevoerd op `edge01`) |
| Via Traefik | `https://jellyfin.pixelpeak.test` toont de Jellyfin-pagina (`PRX-01`) | wizard doorlopen, ingelogd en testbestand afgespeeld met afspeelmethode Direct afspelen |
| Herstart van de VM | container komt zelf terug | na de herstart van 2026-12-09 (`uptime -s` 13:11:31): `Up 45 seconds (healthy)`, container niet opnieuw aangemaakt, poort 8096 alleen op `10.20.27.202`, `/health` gaf `Healthy`. Eén proefrun. |
| Geheugen en CPU | binnen de limiet, gemeten tijdens afspelen (`PVE-01`) | `docker stats` (2026-12-09): 0,94 % CPU, 299,4 MiB van 1 GiB (29,24 %), 20 processen, geen `ffmpeg`-proces. Gemeten terwijl het testbestand afspeelde (ik hoorde de testtoon). |

## Gevolgen en aandachtspunten

- **Eerste installatie.** De setupwizard van Jellyfin is open tot er een beheerder bestaat. Ik doorloop hem direct na de uitrol, vanaf mijn laptop met het admin-profiel.
- **Vertrouwde proxy.** Jellyfin moet het adres van Traefik (`10.20.27.201`) als bekende proxy kennen, anders ziet het alle clients met dat adres. Ik controleer waar die instelling staat bij de uitrol.
- **Inloggen met Authentik.** Jellyfin ondersteunt OIDC niet standaard. Dat werk ik uit bij de Authentik-stap (`IAM-*`, `JEL-*`), waarschijnlijk met een plugin. Tot dan gebruik ik lokale gebruikers.
- **Backendisolatie.** Dat alleen Traefik bij `10.20.27.202:8096` kan, regelde ik daarna met `DOCKER-USER` ([`016`](016-firewall-op-backendpoorten-media01.md), `PRX-02` en `PRX-03`). Vóór die regel stond de poort open op het hele labnetwerk.
- **Opstartvolgorde.** Jellyfin bindt aan het LAN-adres. Dat bestaat al bij het opstarten, dus de opstartvolgorde met Tailscale (`R-01`) speelt hier niet.
- **Tests:** `PRX-01` (route naar een echte backend), `PRX-02`, `VPN-01`, `JEL-01`, `JEL-02` en de meting `PVE-01`.
