# Zones en toegangsregelmatrix

Dit document toont welke verkeersstromen in mijn PixelPeak-lab zijn toegestaan of geweigerd, waarom, waar dat wordt afgedwongen en met welke test ik het controleerde. Ik denk in vier lagen: netwerkbereikbaarheid, authenticatie, autorisatie en applicatiespecifieke toegang. Een stroom kan op één laag toegestaan zijn en op een andere laag toch worden geweigerd. Daarom noteer ik per stroom het **enforcement point**.

> Laatst bijgewerkt: 2026-12-10

## 1. Zones

| Zone | Wat erin zit | Adressen |
|---|---|---|
| **Buitenzijde: labnetwerk** | Elke andere machine op het labnetwerk, ook de testclient `game01` wanneer ik die als gewone client gebruik | `10.20.0.0/16` |
| **Buitenzijde: tailnet** | Gebruikers en toestellen in mijn Tailscale-tailnet. Wat ze zien, hangt af van hun identiteit (zie [`tailscale-policy.md`](../access/tailscale-policy.md)). | `100.x.x.x` |
| **Edge-zone** | `edge01`: Traefik, interne DNS en Tailscale. Dit is het enige punt waar eindgebruikers de webdiensten bereiken. | `10.20.27.201` (LAN), `100.121.49.89` (Tailscale) |
| **Media- en identiteitszone** | `media01`: Jellyfin, Authentik, PostgreSQL, adminapp en uitnodigingspagina | `10.20.27.202`, `100.108.133.79` |
| **Gamezone** | `game01`: Minecraft en de statische wereldkaart | `10.20.27.203`, `100.78.172.19` |
| **Beheerzone** | De Proxmox-host (`10.20.27.11`), alleen voor mij als beheerder | `10.20.27.11` |

**Trust boundaries.** Er zijn drie grenzen: tussen buitenzijde en edge-zone (Tailscale-policy en Traefik), tussen edge-zone en de backends (firewallregel in `DOCKER-USER` en de middleware van Traefik) en tussen een geslaagde login en de applicatie zelf (Authentik-groepen, TOTP en de Minecraft-whitelist).

## 2. Enforcement points

| Afkorting | Wat | Waar |
|---|---|---|
| **TS** | Tailscale-grants en tags | Tailnet (policy-bestand) |
| **FW** | Regel in de keten `DOCKER-USER` met een systemd-service ([`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md), [`017`](../architecture/decisions/017-wereldkaart-op-game01.md)) | `media01` en `game01` |
| **TRF** | Traefik: routes, `strip-identity-headers` en forward auth | `edge01` |
| **AK** | Authentik: applicatiebindingen op groepen en TOTP-stage | `media01` |
| **WL** | Minecraft-whitelist en `online-mode` | `game01` |
| **SSH** | SSH met sleutels, zonder wachtwoordlogin | alle VM's |

## 3. Toegangsregelmatrix

| # | Bron | Doel | Protocol en poort | Actie | Reden | Enforcement | Test-ID |
|---|---|---|---|---|---|---|---|
| F1 | Elke tailnetgebruiker | `edge01` | tcp 443 | Toestaan | Alle webdiensten zijn alleen via Traefik bereikbaar. De dienst zelf beslist daarna wie erin mag. | TS | `PRX-01`, `SEC-01` |
| F2 | Elke tailnetgebruiker | `edge01` | tcp en udp 53 | Toestaan | Interne DNS voor `*.pixelpeak.test` (split DNS) | TS | `DNS-01` |
| F3 | Elke tailnetgebruiker | `edge01` | tcp 80 | Toestaan, daarna doorverwijzen naar 443 | Een gebruiker die `http://` typt, komt op HTTPS uit. | TS, TRF | `PRX-01` |
| F4 | Tailnetgebruiker zonder beheerdersgroep | `media01` | elke poort | Weigeren | Er is geen grant en dus geen route. Voor een gewone gebruiker bestaat `media01` niet in het tailnet. | TS | `VPN-04`, `SEC-01` |
| F5 | `group:minecraft` | `game01` | tcp 25565 | Toestaan | Externe playtesters bereiken alleen de Minecraft-poort. | TS | `VPN-02` |
| F6 | Tailnetgebruiker buiten `group:minecraft` | `game01` | tcp 25565 en 22 | Weigeren | Een mediagebruiker mag niet op de gameserver of de gamehost. | TS | `VPN-03` |
| F7 | `group:it-admins` | `edge01`, `media01`, `game01` | tcp 22 | Toestaan | Beheer is beperkt tot de beheerdersrol. Daarna volgen SSH-sleutels. | TS, SSH | `MGT-01` |
| F8 | Andere machine op het labnetwerk | `media01` | tcp 8080, 8081, 8096, 9000 | Weigeren | Zonder deze regel bereikt elke labmachine de backends rechtstreeks en omzeilt Traefik en Authentik (risico `R-06`). | FW | `PRX-02`, `PRX-03`, `WEB-02` |
| F9 | `edge01` (Traefik) | `media01` | tcp 8080, 8081, 8096, 9000 | Toestaan | Traefik moet de backends kunnen bereiken. Alleen het bronadres `10.20.27.201` wordt toegelaten. | FW | `PRX-01`, `PRX-03` |
| F10 | Andere machine op het labnetwerk | `game01` | tcp 8090 | Weigeren | De kaartbackend mag alleen via Traefik en dus via de groepscontrole bereikt worden. | FW | `MAP-03`, `PRX-03` |
| F11 | `edge01` (Traefik) | `game01` | tcp 8090 | Toestaan | Traefik stuurt `map.pixelpeak.test` door naar de statische kaartservice. | FW | `MAP-03` |
| F12 | Willekeurige gebruiker (zonder login) | `join.pixelpeak.test` via `edge01` | tcp 443 | Toestaan | De uitnodigingspagina is publiek en statisch. Registratie gebeurt alleen met een uitnodiging in Authentik. | TRF | `WEB-01` |
| F13 | Gebruiker met `pp-media-users` | `jellyfin.pixelpeak.test` | tcp 443, OIDC | Toestaan | Jellyfin-SSO met Authentik. Een gebruiker zonder die groep krijgt `Toestemming geweigerd`. | TRF, AK | `JEL-01`, `JEL-02`, `IAM-05` |
| F14 | Gebruiker met `pp-it-admins` | `admin.pixelpeak.test` | tcp 443, forward auth, TOTP | Toestaan | Alleen beheerders met TOTP. Iedereen anders wordt geweigerd. | TRF, AK | `IAM-01`, `IAM-05` |
| F15 | Gebruiker met `pp-map-viewers` | `map.pixelpeak.test` | tcp 443, forward auth | Toestaan | Alleen leden van de kaartgroep zien de kaart. De andere groepen worden geweigerd. | TRF, AK | `MAP-01`, `MAP-02` |
| F16 | Client met zelf toegevoegde identiteitsheaders | adminapp en kaart | tcp 443 | Weigeren (headers worden verwijderd) | De adminapp vertrouwt de headers van Traefik. Een client mag ze niet zelf kunnen instellen. | TRF | `IAM-02`, `MAP-03` |
| F17 | Gebruiker, tijdens een uitval van Authentik | adminapp, kaart en nieuwe Jellyfin-login | tcp 443 | Weigeren (sluit bij uitval) | De routes gaan dicht in plaats van open. De uitnodigingspagina blijft bereikbaar. | TRF | `FAIL-01` |
| F18 | Playtester | Minecraft op `game01` | tcp 25565 | Alleen toestaan voor spelers op de whitelist | Tweede controle naast het netwerk. Dat `online-mode` aan staat, bewees ik met een login zonder account (Encryption Request). Zonder gelicentieerd account kan ik de whitelist zelf niet bewijzen. | WL | `MC-01` (deel 1b geslaagd, rest geblokkeerd) |
| F19 | Andere machine | `game01` | tcp 25575 (RCON) | Weigeren | RCON is uitgeschakeld en niet gepubliceerd. | Containerconfiguratie, TS | `MC-02` |
| F20 | Elke host | PostgreSQL van Authentik | tcp 5432 | Weigeren | De database wordt niet op de host gepubliceerd. Alleen de Authentik-containers bereiken ze via het interne Docker-netwerk. | Containerconfiguratie | `PRX-03` |
| F21 | Elke host | Traefik-dashboard | tcp 8080 op `edge01` | Weigeren | Het dashboard is uitgeschakeld (`api.dashboard: false`, `api.insecure: false`) en niet gepubliceerd. | TRF-configuratie | `PRX-03` |
| F22 | Andere machine op het labnetwerk | `edge01` | tcp 443 | Toestaan | Lokale testclients bereiken Traefik ook via het LAN-adres. De groepscontrole blijft in Authentik. | TRF, AK | `WEB-01` |
| F23 | Andere machine op het labnetwerk | alle VM's | tcp 22 | Toestaan, daarna SSH-sleutels | Beheer vanaf het lab. Een machine zonder sleutel krijgt geen toegang. Dit is een resterend risico: de poort is wel zichtbaar. | SSH | `SEC-01` |

## 4. Hoe ik deze matrix lees

- **Eén laag volstaat niet.** F13 en F15 laten zien dat Tailscale een gebruiker op `edge01` laat komen (F1), maar dat Authentik beslist wie de dienst mag gebruiken. Een geslaagde login (authenticatie) geeft dus geen toegang tot elke dienst (autorisatie).
- **Netwerk en applicatie zijn afzonderlijk gecontroleerd.** F5 en F18 gelden allebei voor Minecraft. Tailscale beslist wie TCP/25565 bereikt, de whitelist wie in de wereld mag.
- **Alleen Traefik bereikt de backends.** F8 tot en met F11 zorgen dat een gebruiker niet via een rechtstreeks adres langs Authentik kan gaan.
- **Resterende risico's.** F23 (SSH zichtbaar op het labnetwerk) en het korte venster bij het opstarten van de firewallregel (`R-07`) staan in het [`risicoregister`](../testing/risk-register.md).

## 5. Beperkingen

- De firewallregels in `DOCKER-USER` gelden voor poorten die Docker publiceert. Ze beperken geen poorten die rechtstreeks door een proces op de host worden geopend (zoals SSH).
- Ik testte vanaf het labnetwerk met `game01` en mijn laptop (via NetBird op het lab), en vanaf het tailnet met drie testidentiteiten (`admin-test`, `playtester-test`, `media-test`). Een toestel zonder tailnet-identiteit testte ik bij `SEC-01` met Tailscale uitgeschakeld: daar was geen enkele poort bereikbaar.
- `F18` is maar gedeeltelijk bewezen: `online-mode` staat aan (login zonder account kreeg een Encryption Request, `MC-01` deel 1b), maar de whitelist met een echte speler kon ik niet testen, want ik heb geen gelicentieerd Minecraft Java-account (`MC-01` deel 2 is geblokkeerd).
