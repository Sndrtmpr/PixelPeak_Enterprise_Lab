# Testmatrix - acceptatietests

Dit is de centrale testmatrix van mijn PixelPeak-lab. Alle verplichte tests uit de opdracht staan erin, ook die ik nog niet uitvoerde. Ik werk alleen, dus ik voer elke test zelf uit. Ik gebruik drie testidentiteiten met aliassen (`admin-test`, `playtester-test`, `media-test`). De echte e-mailadressen staan niet in Git.

> Laatst bijgewerkt: 2026-12-08

**Statussen.** `PASS` en `FAIL` gebruik ik alleen voor tests die ik uitvoerde. `BLOCKED` betekent dat een voorwaarde ontbreekt (met reden). `OPEN` betekent dat ik de test nog niet uitvoerde omdat de dienst nog niet bestaat of de week nog niet gepland is. Een `OPEN`-test is geen geslaagde test.

**Bewijs.** Per test noteer ik datum, uitvoerder, identiteit, actie, verwacht en werkelijk resultaat, en beknopt bewijs. Netwerktests vanaf mijn laptop controleer ik altijd met `Find-NetRoute` (interface `Tailscale` of niet) en met NetBird uit. Reden: het bereik `100.78.0.0/16` van NetBird overlapt met het Tailscale-adres van `game01` (zie [`../access/tailscale-policy.md`](../access/tailscale-policy.md), sectie 7).

## 1. Overzicht

| ID | Type | Status | Laatste uitvoering | Opmerking |
|---|---|---|---|---|
| `PVE-01` | resource | OPEN | - | Budget staat in [`resource-budget.md`](../architecture/resource-budget.md); echte meting volgt tijdens Jellyfin- en Minecrafttests. Eerste meting Minecraft: 644 MiB van 2,5 GiB bij een lege server. |
| `SEC-01` | negatief | OPEN | - | Guest-zone nog niet getest |
| `SEC-02` | negatief | OPEN | - | Volgt met Authentik en de adminapp |
| `MGT-01` | positief | **PASS** | 2026-12-07 | Zie sectie 2 |
| `VPN-01` | positief | OPEN | - | Wacht op Traefik, Authentik en Jellyfin |
| `VPN-02` | positief | **PASS** | 2026-12-08 | Herhaald met de echte Minecraft-container |
| `VPN-03` | negatief | **PASS** | 2026-12-08 | Herhaald met de echte Minecraft-container |
| `VPN-04` | gelaagd | BLOCKED (deel PASS) | 2026-12-07 | Netwerkdeel en SSH-deel geslaagd; Authentik-deel wacht op Jellyfin en Authentik |
| `DNS-01` | positief | **PASS** | 2026-12-08 | Split DNS via dnsmasq op `edge01`; getest met `playtester-test`, `media-test` en vanaf het labnetwerk. Zie notitie [`008`](../architecture/decisions/008-interne-dns-met-split-dns.md). |
| `PRX-01` | positief | BLOCKED | - | Traefik draait nog niet; `edge01:443` is nog dicht |
| `PRX-02` | negatief | OPEN | - | Jellyfin staat er nog niet |
| `PRX-03` | negatief | OPEN | - | Backends staan er nog niet |
| `WEB-01` | positief | OPEN | - | Uitnodigingspagina nog niet gepubliceerd |
| `WEB-02` | segmentatie | OPEN | - | Idem |
| `JEL-01` | positief | OPEN | - | Jellyfin en Authentik nog niet geïnstalleerd |
| `JEL-02` | negatief | OPEN | - | Idem |
| `IAM-01` | MFA | OPEN | - | Authentik nog niet geïnstalleerd |
| `IAM-02` | negatief | OPEN | - | Idem |
| `IAM-03` | enrollment | OPEN | - | Idem |
| `IAM-04` | negatief | OPEN | - | Idem |
| `IAM-05` | least privilege | OPEN | - | Idem |
| `IAM-06` | lifecycle | OPEN | - | Idem |
| `MAP-01` | positief | OPEN | - | Wereldkaart nog niet gebouwd |
| `MAP-02` | negatief | OPEN | - | Idem |
| `MAP-03` | segmentatie | OPEN | - | Idem |
| `FAIL-01` | uitval | OPEN | - | Volgt na Authentik, adminapp en kaart |
| `MC-01` | positief | BLOCKED | - | Ik heb geen gelicentieerd Java Edition-account. Ik bespreek met de docent een tester of een protocoltest. |
| `MC-02` | negatief | **PASS** | 2026-12-08 | Niet-toegelaten identiteit (`media-test`) bereikt Minecraft niet (zie `VPN-03`) en RCON is op drie plaatsen niet bereikbaar |

## 2. Uitgevoerde tests

| ID | Datum | Uitvoerder | Identiteit en preconditie | Actie | Verwacht | Werkelijk | Status | Bewijs |
|---|---|---|---|---|---|---|---|---|
| `MGT-01` | 2026-12-07 | ik | `admin-test`, Tailscale-profiel actief, NetBird uit | `Test-NetConnection 100.78.172.19 -Port 22` (en SSH met sleutel naar de VM's) | Verbinding lukt | `TcpTestSucceeded : True` | **PASS** | Uitvoer `Test-NetConnection`, interface `Tailscale` |
| `VPN-02` | 2026-12-07 | ik | `playtester-test`, tijdelijke `nc`-luisteraar op `game01` | `Test-NetConnection 100.78.172.19 -Port 25565` | `True` | `TcpTestSucceeded : True`, interface `Tailscale` | **PASS** | Uitvoer `Test-NetConnection` |
| `VPN-02` (herhaling) | 2026-12-08 | ik | `playtester-test`, echte Minecraft-container (`1.21.11`, `healthy`) | `Test-NetConnection 100.78.172.19 -Port 25565` | `True` | `TcpTestSucceeded : True`, interface `Tailscale`, bronadres `100.76.161.100` | **PASS** | Uitvoer `Test-NetConnection` |
| `VPN-03` | 2026-12-08 | ik | `media-test`, NetBird uit, `tailscale status` toont enkel `edge01` | `Test-NetConnection 100.78.172.19 -Port 25565` met luisteraar actief | `False` | `TcpTestSucceeded : False`, interface `Wi-Fi` (geen route, `game01` niet zichtbaar) | **PASS** | `tailscale status`, `Test-NetConnection`, `Find-NetRoute` |
| `VPN-03` (herhaling) | 2026-12-08 | ik | `media-test`, NetBird uit, echte Minecraft-container | Idem | `False` | `TcpTestSucceeded : False`, interface `Wi-Fi`, `Find-NetRoute` geeft `Wi-Fi` | **PASS** | `tailscale status`, `Test-NetConnection`, `Find-NetRoute` |
| `VPN-03` (ongeldige poging) | 2026-12-08 | ik | `media-test`, NetBird **aan** | Idem | `False` | `False`, maar interface `wt0` (NetBird) | **Telt niet mee** | Test liep niet via Tailscale; zie incident in de policy |
| `MC-02` (deel 1: geen Minecraft via Tailscale) | 2026-12-08 | ik | `media-test`, NetBird uit | zie `VPN-03` (herhaling met de echte container) | `False` | `TcpTestSucceeded : False`, interface `Wi-Fi` | **PASS** | zie `VPN-03` |
| `MC-02` (deel 2a: RCON vanaf playtester) | 2026-12-08 | ik | `playtester-test`, NetBird uit | `Test-NetConnection 100.78.172.19 -Port 25575` en ter controle `-Port 25565` | 25575 `False`, 25565 `True` | 25575 `TcpTestSucceeded : False`; 25565 `True`; beide interface `Tailscale`, bronadres `100.76.161.100` | **PASS** | Uitvoer `Test-NetConnection` |
| `MC-02` (deel 2b: RCON op de host) | 2026-12-08 | ik | `admin-test`, SSH op `game01` | `sudo ss -tlnp \| grep -E "25575\|25565"` en `grep -E "enable-rcon\|rcon" /data/server.properties` in de container | alleen 25565; `enable-rcon=false` | alleen `10.20.27.203:25565` en `100.78.172.19:25565`; `enable-rcon=false` | **PASS** | Uitvoer `ss` en `server.properties` |
| `MC-02` (deel 2c: RCON vanaf het labnetwerk) | 2026-12-08 | ik | `admin-test`, SSH op `edge01` | `bash -c '</dev/tcp/10.20.27.203/25575'` en ter controle `/25565` | 25575 gesloten, 25565 open | 25575 `Connection refused`; 25565 `open` | **PASS** | Uitvoer van `edge01` |
| `DNS-01` (Tailscale-view, playtester) | 2026-12-08 | ik | `playtester-test`; `tailscale status` toont `edge01` en `game01`; NetBird uit; cache geleegd | `Resolve-DnsName <naam>.pixelpeak.test -Type A -DnsOnly` voor `jellyfin`, `auth`, `admin`, `join`, `map`, `mc` | web-namen naar `100.121.49.89`, `mc` naar `100.78.172.19` | precies die waarden | **PASS** | Uitvoer `Resolve-DnsName` |
| `DNS-01` (Tailscale-view, media) | 2026-12-08 | ik | `media-test`; `tailscale status` toont enkel `edge01`; NetBird uit; cache geleegd | idem | idem | precies die waarden (ook `mc`, hoewel `game01` voor dit profiel niet zichtbaar is) | **PASS** | Uitvoer `Resolve-DnsName` |
| `DNS-01` (LAN-view) | 2026-12-08 | ik | `admin-test`, SSH op `edge01` | `dig @10.20.27.201 jellyfin.pixelpeak.test +short` en `... mc.pixelpeak.test +short` | `10.20.27.201` en `10.20.27.203` | precies die waarden | **PASS** | Uitvoer `dig` |
| `DNS-01` (negatieve controle) | 2026-12-08 | ik | `playtester-test` en `media-test` | `Resolve-DnsName bestaatniet.pixelpeak.test -Type A -DnsOnly` | `DNS-naam bestaat niet` | `DNS_ERROR_RCODE_NAME_ERROR` | **PASS** | Uitvoer `Resolve-DnsName` |
| `DNS-01` (geen globale override) | 2026-12-08 | ik | `playtester-test` en `media-test` | `Resolve-DnsName google.com -Type A` | lost normaal op | `google.com` loste op | **PASS** | Uitvoer `Resolve-DnsName` |
| `VPN-04` (netwerkdeel) | 2026-12-07 | ik | `playtester-test` | `tailscale status` | `media01` niet zichtbaar | `media01` ontbreekt | **PASS** | `tailscale status` |
| `VPN-04` (SSH-deel) | 2026-12-07 | ik | `playtester-test` | `Test-NetConnection 100.78.172.19 -Port 22` | `False` | `TcpTestSucceeded : False` | **PASS** | Uitvoer `Test-NetConnection` |

**Opmerking bij `VPN-03`.** `game01` is voor `media-test` niet zichtbaar, dus er is geen route en het verkeer verlaat de laptop via Wi-Fi. Dat is een sterkere vorm van weigeren dan een firewall die een poort laat vallen. Het contrast met `VPN-02` (zelfde poort, zelfde server, interface `Tailscale`) bewijst dat de policy het verschil maakt.

**Opmerking bij `MC-02`.** Vanaf mijn laptop (via Tailscale) liep de verbinding naar poort 25575 in een time-out, vanaf `edge01` (labnetwerk) kreeg ik `Connection refused`. Dat verschil is verwacht: op het labnetwerk bereikt het pakket de VM en weigert Docker het omdat er niets op die poort luistert, via Tailscale laat de policy het pakket niet toe en komt er geen antwoord. Voor RCON gelden dus twee lagen: de poort is niet gepubliceerd (`enable-rcon=false`) en de Tailscale-policy staat hem niet toe.

**Opmerking bij `DNS-01`.** Mijn eerste versie van de DNS-configuratie gebruikte `address=` in dnsmasq. Daardoor gaf `edge01` op de IPv6-vraag (AAAA) een `NXDOMAIN`, en Windows las dat als "de naam bestaat niet", ook al was het IPv4-antwoord goed. Dat zag ik pas via `dig ... AAAA` (`status: NXDOMAIN`). Na de overstap naar `host-record` geeft dezelfde vraag `NOERROR` zonder antwoorden en lossen de namen op. Dit staat als incident in [`008`](../architecture/decisions/008-interne-dns-met-split-dns.md).

De controle met `example.com` mislukte op mijn thuismodem (`192.168.128.1`, `Non-existent domain`), terwijl dezelfde vraag aan `8.8.8.8` wel antwoordde. Dat ligt aan het modem en niet aan Tailscale of `edge01`. Ik gebruik daarom `google.com` als controle voor gewone DNS.

## 3. Aanvullende controles Minecraft (geen verplichte test-ID)

Uitgevoerd op 2026-12-08 op `game01`, als bewijs voor de beperkingen uit de opdracht.

| Controle | Resultaat |
|---|---|
| Containerstatus | `Up (healthy)`, image `itzg/minecraft-server:java21`, serverversie `1.21.11` |
| Poortbinding (`ss -tlnp`) | alleen `10.20.27.203:25565` en `100.78.172.19:25565`, geen `0.0.0.0` |
| Geheugen (`docker stats`) | 644 MiB van 2,5 GiB (lege server) |
| Wereld bij de eerste start | `No existing world data, creating new world` om 17:09; `Done (47.339s)` |
| Herstart van de container (`docker compose restart`, 17:36) | Server stopte gecontroleerd (`Saving worlds`, `All dimensions are saved`). Bij de start geen `creating new world`; `Done (2.087s)` om 17:37. **Wereld behouden.** |
| Herstart van de VM (`sudo reboot`) | `uptime -s`: 17:40:12. Container `StartedAt`: 16:40:44 UTC, dus 17:40:44 lokale tijd (32 s na het opstarten). Geen tweede `creating new world`; `Done (2.211s)` om 17:42. **Wereld behouden.** |
| Poortbinding na de VM-herstart (`ss -tlnp`) | alleen `10.20.27.203:25565` en `100.78.172.19:25565`; de binding op het Tailscale-adres lukte (het risico uit [`007`](../architecture/decisions/007-minecraft-server-configuratie.md) deed zich niet voor) |
| Docker bij het opstarten | `systemctl is-enabled docker`: `enabled`; container kwam zelf terug door `restart: unless-stopped` |

Het bewijs voor het behoud van de wereld is indirect: in de volledige log staat één keer `creating new world` (de eerste start) en daarna alleen korte `Done`-tijden van ongeveer 2 seconden. De VM-herstart voerde ik één keer uit. Een andere opstartvolgorde van Docker en `tailscaled` kan het resultaat in theorie veranderen; ik neem dat op in het risicoregister.

## 3b. Luisterpoorten na de DNS-installatie op `edge01` (2026-12-08)

`sudo ss -tulpn | grep ':53 '` toont poort 53 (UDP en TCP) uitsluitend op `10.20.27.201` en `100.121.49.89`, afkomstig van `docker-proxy`. Er luistert niets op `0.0.0.0`.

Na een herstart van de VM (`sudo reboot`, 2026-12-08): `uptime -s` gaf 22:10:18 en de containers startten om 22:10:41 lokale tijd (`StartedAt` 21:10:41 UTC). Beide containers draaiden weer en poort 53 stond opnieuw alleen op `10.20.27.201` en `100.121.49.89`. Beide views antwoordden (`dig`). Het was één proefrun.

## 4. Nog uit te voeren voor Minecraft

- `MC-01` en whitelistgedrag: wachten op een echt account of een afspraak met de docent.
- Geheugen- en CPU-meting met een verbonden speler.
