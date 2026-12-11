# 016 - Firewallregel op de backendpoorten van media01

- **Datum:** 2026-12-10
- **Status:** uitgerold en getest (`WEB-02`, `PRX-02`, deel van `PRX-03`); de regel kwam terug na de herstart van `media01` op 2026-12-10
- **Gerelateerd:** [`009-traefik-als-reverse-proxy.md`](009-traefik-als-reverse-proxy.md), [`010-jellyfin-op-media01.md`](010-jellyfin-op-media01.md), [`011-authentik-op-media01.md`](011-authentik-op-media01.md), [`015-adminapp-met-forward-auth.md`](015-adminapp-met-forward-auth.md)

## Context

De opdracht eist dat alleen `edge01` de webbackends op `media01` bereikt en dat Jellyfin niet rechtstreeks via `8096` bereikbaar is voor eindgebruikers. Ik publiceerde de backends op het LAN-adres van `media01` (`10.20.27.202`), omdat Traefik op `edge01` ze daar bereikt. Maar dat adres ligt op het gedeelde labnetwerk. Elke machine daar, ook `game01`, bereikte de poorten rechtstreeks. Een rechtstreekse verbinding omzeilt Traefik en Authentik. Bij de adminapp is dat extra gevaarlijk, omdat ze identiteitsheaders vertrouwt (risico `R-06`).

Ik mat dit voor ik iets veranderde: vanaf `game01` gaven `8081`, `8080`, `8096` en `9000` de codes `200`, `200`, `302` en `302`.

## Beslissing

| Onderdeel | Keuze |
|---|---|
| Plaats van de regel | De keten `DOCKER-USER`. Docker laat die keten met rust en verwerkt haar vóór zijn eigen regels. Een regel in de gewone `INPUT`-keten zou gepubliceerde containerpoorten niet raken. |
| Regel | Op interface `ens18` verkeer naar TCP `8080`, `8081`, `8096` en `9000` weigeren, behalve vanaf `10.20.27.201` (`edge01`) |
| Poorten | `8080` adminapp, `8081` uitnodigingspagina, `8096` Jellyfin, `9000` Authentik |
| Blijvend maken | Een script `pp-docker-user.sh` dat de regel idempotent toevoegt, en een systemd-service die na `docker.service` start en bij een herstart van Docker opnieuw draait |
| Plaats in de repo | `media01/firewall/` |
| Niet geraakt | Verkeer tussen containers, en verkeer van de host zelf, omdat de regel alleen verkeer op `ens18` weigert |

## Alternatieven

- **Poorten binden op `127.0.0.1`.** Dat sluit alles voor `edge01` ook af, want Traefik draait op een andere VM.
- **Een firewall op `edge01` of het netwerk.** De opdracht vraagt geen wijziging van campusrouters of centrale firewalls, en de VM's delen één laag-2-netwerk.
- **`ufw`.** `ufw` en Docker verstoren elkaar bij gepubliceerde poorten. Een directe regel in `DOCKER-USER` is voorspelbaarder.
- **Een `nftables`-tabel buiten Docker.** Dat zou de regel vóór de containers laden. Dat is beter voor productie (risico `R-07`), maar meer werk voor dit lab.

## Verificatie

| Meting | Voor de regel | Na de regel |
|---|---|---|
| `game01` naar `8081` | `200` | `000` (time-out) |
| `game01` naar `8080` (`/healthz`) | `200` | `000` |
| `game01` naar `8096` | `302` | `000` |
| `game01` naar `9000` | `302` | `000` |
| `edge01` naar dezelfde vier poorten | - | `200`, `200`, `302`, `302` |

Daarna werkten de uitnodigingspagina, Authentik, de adminapp en Jellyfin (inloggen via Authentik) nog via Traefik. `iptables -S DOCKER-USER` toont de ene regel. De service staat op `enabled` en `active (exited)`.

## Incidenten tijdens de uitrol

1. **Eerste versie met twee poorten.** Mijn eerste regel beperkte alleen `8080` en `8081`. Bij het herlezen van de opdracht zag ik dat `PRX-02` en `PRX-03` ook `8096` en `9000` vragen. Ik paste het script aan vóór ik het installeerde.
2. **Bestand niet gekopieerd.** Eén `scp` naar `media01` mislukte omdat ik het commando vanuit de verkeerde map draaide. De installatie begon daardoor niet met een onvolledig script, want het script ontbrak op de machine zelf.

## Gevolgen

- **Na een herstart.** Na de uitval en herstart van `media01` op 2026-12-10 stond de regel er weer en waren alle zes containers `healthy` ([`incident-report.md`](../../operations/incident-report.md)). Dat was geen geplande herstarttest en ik mat het korte opstartvenster niet. De service is `enabled` en hangt aan `docker.service`.
- **Kort venster bij het opstarten.** Containers die voor de regel draaien, zijn kort bereikbaar (risico `R-07`).
- **Elke nieuwe backendpoort.** Voeg ik later een backend op `media01` toe, dan moet ik de poort aan het script toevoegen. Voor de kaartbackend op `game01` komt een aparte, gelijkaardige regel.
- **Tailscale.** De poorten zijn alleen op het LAN-adres gebonden, dus de regel op `ens18` raakt het Tailscale-verkeer niet. Gebruikers bereiken de webdiensten altijd via Traefik.
