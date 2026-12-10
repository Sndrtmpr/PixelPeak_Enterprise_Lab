# Testmatrix - acceptatietests

Dit is de centrale testmatrix van mijn PixelPeak-lab. Alle verplichte tests uit de opdracht staan erin, ook die ik nog niet uitvoerde. Ik werk alleen, dus ik voer elke test zelf uit. Ik gebruik drie testidentiteiten met aliassen (`admin-test`, `playtester-test`, `media-test`). De echte e-mailadressen staan niet in Git.

> Laatst bijgewerkt: 2026-12-09

**Statussen.** `PASS` en `FAIL` gebruik ik alleen voor tests die ik uitvoerde. `BLOCKED` betekent dat een voorwaarde ontbreekt (met reden). `OPEN` betekent dat ik de test nog niet uitvoerde omdat de dienst nog niet bestaat of de week nog niet gepland is. Een `OPEN`-test is geen geslaagde test.

**Bewijs.** Per test noteer ik datum, uitvoerder, identiteit, actie, verwacht en werkelijk resultaat, en beknopt bewijs. Netwerktests vanaf mijn laptop controleer ik altijd met `Find-NetRoute` (interface `Tailscale` of niet) en met NetBird uit. Reden: het bereik `100.78.0.0/16` van NetBird overlapt met het Tailscale-adres van `game01` (zie [`../access/tailscale-policy.md`](../access/tailscale-policy.md), sectie 7).

## 1. Overzicht

| ID | Type | Status | Laatste uitvoering | Opmerking |
|---|---|---|---|---|
| `PVE-01` | resource | OPEN | - | Budget staat in [`resource-budget.md`](../architecture/resource-budget.md); echte meting volgt tijdens Jellyfin- en Minecrafttests. Eerste meting Minecraft: 644 MiB van 2,5 GiB bij een lege server. Eerste meting Jellyfin: 299,4 MiB van 1 GiB en 0,94 % CPU tijdens het afspelen van één testbestand (2026-12-09). |
| `SEC-01` | negatief | **PASS** | 2026-12-10 | Een guest bereikt alleen `edge01:443`. Getest met een tailnetlid zonder groepen en met een toestel zonder Tailscale. Zie sectie 2 en 3i. |
| `SEC-02` | negatief | OPEN (deel PASS) | 2026-12-09 | Authentik-beheer is voor een gebruiker uit `pp-media-users` niet bereikbaar. De adminapp en de test met een playtester volgen. |
| `MGT-01` | positief | **PASS** | 2026-12-07 | Zie sectie 2 |
| `VPN-01` | positief | OPEN | - | Wacht op Traefik, Authentik en Jellyfin |
| `VPN-02` | positief | **PASS** | 2026-12-08 | Herhaald met de echte Minecraft-container |
| `VPN-03` | negatief | **PASS** | 2026-12-08 | Herhaald met de echte Minecraft-container |
| `VPN-04` | gelaagd | BLOCKED (deel PASS) | 2026-12-07 | Netwerkdeel en SSH-deel geslaagd; Authentik-deel wacht op Jellyfin en Authentik |
| `DNS-01` | positief | **PASS** | 2026-12-08 | Split DNS via dnsmasq op `edge01`; getest met `playtester-test`, `media-test` en vanaf het labnetwerk. Zie notitie [`008`](../architecture/decisions/008-interne-dns-met-split-dns.md). |
| `PRX-01` | positief | BLOCKED (deel PASS) | 2026-12-09 | Routering op beide adressen, redirect, 404, accesslog en herstart getest met de tijdelijke testbackend `whoami`. De route naar de echte backend Jellyfin werkt; de routes naar Authentik, de adminapp, de uitnodigingspagina en de kaart volgen. Zie sectie 3c en 3d en notitie [`009`](../architecture/decisions/009-traefik-als-reverse-proxy.md). |
| `PRX-02` | negatief | **PASS** | 2026-12-10 | Poort `8096` van Jellyfin is vanaf `game01` niet bereikbaar na de firewallregel; `edge01` bereikt ze wel. Zie sectie 2 en notitie [`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md). |
| `PRX-03` | negatief | OPEN (deel PASS) | 2026-12-10 | Database niet gepubliceerd, backendpoorten van `media01` en het Traefik-dashboard dicht. De kaartbackend op `game01` volgt. |
| `WEB-01` | positief | **PASS** | 2026-12-10 | Uitnodigingspagina zonder login via Tailscale (laptop) en vanaf het labnetwerk (`game01`) |
| `WEB-02` | segmentatie | **PASS** | 2026-12-10 | De pagina draait op `media01`; alleen `edge01` bereikt poort `8081` |
| `JEL-01` | positief | PASS | 2026-12-09 | `pp-test-media` logt in via Authentik (SSO-plugin 4.0.0.4) |
| `JEL-02` | negatief | PASS | 2026-12-09 | `pp-test-invited` (alleen `pp-pending-players`) krijgt `Toestemming geweigerd` |
| `IAM-01` | MFA | **PASS** | 2026-12-09 | Adminapp via forward auth: alleen `pp-it-admins`, TOTP als step-up. Zie sectie 2 en 3h. |
| `IAM-02` | negatief | **PASS** | 2026-12-09 | Zelf meegestuurde identiteitsheaders geven geen toegang tot de adminapp (`302` naar Authentik). Zie sectie 2 en 3h. |
| `IAM-03` | enrollment | PASS | 2026-12-09 | Uitnodiging via `PixelPeak enrollment`, gebruiker alleen in `pp-pending-players` |
| `IAM-04` | negatief | PASS | 2026-12-09 | Hergebruikte, ontbrekende en verlopen uitnodiging geweigerd (zie 3e) |
| `IAM-05` | least privilege | OPEN (deel PASS) | 2026-12-09 | Jellyfin-deel geslaagd; adminapp en kaart volgen |
| `IAM-06` | lifecycle | OPEN | - | Idem |
| `MAP-01` | positief | OPEN | - | Wereldkaart nog niet gebouwd |
| `MAP-02` | negatief | OPEN | - | Idem |
| `MAP-03` | segmentatie | OPEN | - | Idem |
| `FAIL-01` | uitval | OPEN (deel PASS) | 2026-12-10 | Adminapp dicht (`502` en `500`); nieuwe Jellyfin-login mislukt, bestaande sessie blijft werken; uitnodigingspagina blijft bereikbaar. De wereldkaart volgt. Zie sectie 3h en 3i. |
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
| `PRX-01` (deel 1: routering op beide adressen) | 2026-12-08 | ik | `admin-test`, SSH op `edge01`; Traefik en `whoami` draaien | `curl -k -H "Host: whoami.pixelpeak.test" https://10.20.27.201/` en idem met `https://100.121.49.89/` | `whoami`-uitvoer via beide adressen | beide gaven de `whoami`-uitvoer met `Host: whoami.pixelpeak.test` | **PASS** | curl-uitvoer, accesslog (`RouterName` `whoami-test@file`) |
| `PRX-01` (deel 2: onbekende host) | 2026-12-08 | ik | idem | `curl -kI -H "Host: onbekend.pixelpeak.test" https://10.20.27.201/` | `404` | `HTTP/2 404` | **PASS** | curl-uitvoer |
| `PRX-01` (deel 3: HTTP naar HTTPS) | 2026-12-08 | ik | idem | `curl -I http://10.20.27.201/` | redirect naar HTTPS | `308 Permanent Redirect`, `Location: https://10.20.27.201/` | **PASS** | curl-uitvoer |
| `PRX-01` (deel 4: vanaf een client via Tailscale) | 2026-12-09 | ik | `playtester-test`; `tailscale status` toont `edge01` en `game01`; NetBird uit | `curl.exe -k --resolve whoami.pixelpeak.test:443:100.121.49.89 https://whoami.pixelpeak.test/` | `whoami`-uitvoer met het adres van mijn laptop | `X-Real-Ip: 100.76.161.100`; accesslog `ClientAddr` `100.76.161.100` | **PASS** | curl-uitvoer, accesslog |
| `PRX-01` (deel 5: accesslog) | 2026-12-08 | ik | `admin-test`, SSH op `edge01` | `sudo docker compose logs traefik --tail 20` | JSON, zonder pad, headers en gebruikersnaam; met router- en servicenaam | `RequestPath`, `ClientUsername` en headers ontbreken; `RouterName` en `ServiceName` staan erin | **PASS** | logregels |
| `PRX-01` (deel 6: herstart van de VM) | 2026-12-09 | ik | `admin-test`, SSH op `edge01` | `sudo reboot`, daarna `uptime -s`, `docker compose ps`, `ss -tlnp` | Traefik terug met beide bindingen | `uptime -s` 10:12:08; `traefik` `Up 2 minutes (healthy)`; poort 80 en 443 op `10.20.27.201` en `100.121.49.89`. `whoami` stond op `Exited (2)` omdat zijn restart-policy `no` is; na `docker compose --profile test up -d` antwoordde hij weer. | **PASS** (voor Traefik) | `uptime -s`, `docker compose ps`, `ss`, `docker inspect` |
| `PRX-01` (dashboard dicht) | 2026-12-09 | ik | `admin-test`, SSH op `edge01` | `sudo ss -tlnp \| grep -E ':8080\|:8082'` en `curl -kI https://10.20.27.201/dashboard/` | niets luistert op 8080 en 8082; geen dashboard | `ss` gaf geen uitvoer; `/dashboard/` gaf `HTTP/2 404` (zwak bewijs op zichzelf, want voor dat host bestaat geen router). `dashboard: false` staat in `traefik.yml`. | **PASS** | uitvoer `ss`, curl-uitvoer |
| `PRX-01` (deel 7: route naar Jellyfin) | 2026-12-09 | ik | `admin-test`, Tailscale-profiel actief, Jellyfin `healthy` op `media01`, `jellyfin.pixelpeak.test` lost op naar `100.121.49.89` | Browser naar `https://jellyfin.pixelpeak.test`, setupwizard doorlopen, inloggen en het testbestand afspelen | Jellyfin bereikbaar via Traefik; afspelen zonder transcoding | De Jellyfin-pagina laadde (met certificaatwaarschuwing), inloggen en afspelen lukten; afspeelinformatie toonde afspeelmethode **Direct afspelen** | **PASS** | Schermweergave van de afspeelinformatie; `GET /System/Info/Public` toont `LocalAddress` `https://jellyfin.pixelpeak.test` |
| `SEC-02` (deel 1: Authentik-beheer) | 2026-12-09 | ik | `admin-test` voor de aanmaak; testgebruiker `pp-test-media` (alleen lid van `pp-media-users`) in een privévenster | inloggen op `https://auth.pixelpeak.test` en daarna `https://auth.pixelpeak.test/if/admin/` openen | geen toegang tot de beheeromgeving | doorgestuurd naar `https://auth.pixelpeak.test/if/user/library`; de beheeromgeving opende niet | **PASS** | adresbalk na de redirect; de aanmaak van de gebruiker staat in de Authentik-events |
| `IAM-03` | 2026-12-09 | ik | `pp-test-invited` (nieuw), uitnodiging `invite-test-1` (eenmalig, vervaldatum 1 uur), vers privévenster | Link openen, registreren (gebruikersnaam, wachtwoord, naam, e-mail) | Registratie lukt. Gebruiker zit alleen in `pp-pending-players`, type Intern. Uitnodiging verdwijnt. | Registratie gelukt. Alleen `pp-pending-players`, type Intern, uitnodiging verdwenen uit de lijst. | **PASS** | Gebruikersdetail, tabblad Groepen, lijst Uitnodigingen (zonder link of token) |
| `IAM-04` (a) | 2026-12-09 | ik | Verbruikte uitnodiging `invite-test-1`, vers privévenster | Dezelfde link opnieuw openen | Geweigerd | `Aanvraag is geweigerd` | **PASS** | Melding |
| `IAM-04` (b) | 2026-12-09 | ik | Geen sessie | Flow openen zonder `?itoken=` | Geweigerd | `Aanvraag is geweigerd` | **PASS** | Melding |
| `IAM-04` (c) | 2026-12-09 | ik | `invite-test-4`, vervaldatum in het verleden, enige privévenster | Link openen | Geweigerd | `Aanvraag is geweigerd` | **PASS** | Melding |
| `JEL-01` | 2026-12-09 | ik | `pp-test-media` (in `pp-media-users`), vers privévenster, lab-CA vertrouwd door Jellyfin | `https://jellyfin.pixelpeak.test/sso/OID/start/authentik`, inloggen bij Authentik | Terug in Jellyfin, ingelogd | Ingelogd als `pp-test-media` | **PASS** | Resultaat in browser, geen tokens in het bewijs |
| `JEL-02` | 2026-12-09 | ik | `pp-test-invited` (alleen `pp-pending-players`), vers privévenster | Zelfde start-URL, inloggen bij Authentik | Geen toegang tot Jellyfin | Authentik: `Toestemming geweigerd`, geen sessie in Jellyfin | **PASS** | Melding |
| `IAM-05` (deel 1: Jellyfin) | 2026-12-09 | ik | `pp-test-invited` | Zie `JEL-02` | Pending-gebruiker bereikt Jellyfin niet | Geweigerd door de applicatiebinding in Authentik | **PASS** | Melding |
| `IAM-01` | 2026-12-09 | ik | `pp-test-it` (in `pp-it-admins`, TOTP-apparaat) en `pp-test-media`, elk in een vers privévenster; adminapp op `media01`, route `admin.pixelpeak.test` met forward auth | `https://admin.pixelpeak.test` openen, inloggen, TOTP-code invullen; daarna hetzelfde met `pp-test-media` | `pp-test-it` komt na wachtwoord en TOTP bij de adminapp en de app toont gebruikersnaam en groep. `pp-test-media` komt er niet in. | Zoals verwacht: `pp-test-it` kreeg de adminapp na de TOTP-vraag, `pp-test-media` werd door Authentik geweigerd. | **PASS** | Screenshot adminapp (zonder code, QR of seed) en screenshot van de weigering |
| `IAM-02` | 2026-12-09 | ik | Laptop, zonder sessie | `curl.exe` naar `https://admin.pixelpeak.test/` met zelf meegestuurde `X-authentik-username` (`akadmin`) en `X-authentik-groups` (`pp-it-admins`) | Geen toegang: een redirect naar Authentik, geen app-inhoud. | Status `302` met een `Location` naar `auth.pixelpeak.test/application/o/authorize/`. Geen app-inhoud. | **PASS** | Statuscode en de eerste regel van de `Location` (de rest van het antwoord, met state en cookie, bewaar ik niet) |
| `FAIL-01` (adminapp) | 2026-12-09 | ik | `pp-test-it` ingelogd in een venster; Authentik-server gestopt (`docker compose stop server` op `media01`) | De adminapp herladen in het ingelogde venster; `admin.pixelpeak.test` openen in een nieuw venster; Authentik weer starten | De route gaat dicht: geen app-inhoud. Na het herstarten werkt het inloggen weer. | Ingelogd venster: `Bad Gateway`. Nieuw venster: `HTTP 500`. Beide zonder app-inhoud. Na het starten kon ik weer inloggen. | **PASS** (deel) | Screenshot van de foutpagina |
| `WEB-01` | 2026-12-10 | ik | Geen login. Via Tailscale: laptop op mijn tailnetaccount. Vanaf het labnetwerk: `game01` als testclient. | `https://join.pixelpeak.test` openen; vanaf `game01` een `curl` met `--resolve` naar het LAN-adres van `edge01` | De pagina verschijnt zonder login, via beide wegen. | Via Tailscale: de pagina met voorwaarden, gedragsregels en uitleg verscheen zonder login. Vanaf `game01`: status `200`. | **PASS** | Screenshot van de pagina en de statuscode van `game01` |
| `WEB-02` | 2026-12-10 | ik | Container `join-page` op `media01`, poort `8081` op `10.20.27.202`; firewallregel in `DOCKER-USER` (notitie `016`) | Vanaf `game01` en vanaf `edge01` een `curl` naar `http://10.20.27.202:8081/`, voor en na de firewallregel | Voor de regel bereikt elke labmachine de poort; na de regel alleen `edge01`. | Voor: `game01` `200`. Na: `game01` `000` (time-out), `edge01` `200`. | **PASS** | Vier statuscodes (twee voor, twee na) en `iptables -S DOCKER-USER` |
| `PRX-02` | 2026-12-10 | ik | Jellyfin op `10.20.27.202:8096`; firewallregel actief | `curl` naar `http://10.20.27.202:8096/` vanaf `game01` en `edge01`; Jellyfin via Traefik openen | Rechtstreeks niet bereikbaar voor een labmachine, via Traefik wel. | Voor de regel: `game01` `302`. Na de regel: `game01` `000`, `edge01` `302`. Via Traefik werkt Jellyfin (`JEL-01`). | **PASS** | Statuscodes voor en na, `ss -tulpn` op `media01` |
| `PRX-03` (media01 en edge01) | 2026-12-10 | ik | Alle containers op `media01` en `edge01` draaien | Luisterpoorten bekijken met `ss -tulpn`; `curl` naar `8080`, `8081` en `9000` op `media01` vanaf `game01`; Traefik-dashboard zoeken | Geen databasepoort op de host; backendpoorten alleen voor `edge01`; geen dashboard. | Poort `5432` staat niet in `ss` en alleen intern bij `docker compose ps`. `8080`, `8081`, `8096` en `9000` luisteren alleen op `10.20.27.202`. Vanaf `game01` `000` voor alle vier. `edge01` luistert niet op `8080` of `8081`. In `traefik.yml` staat `api.dashboard: false` en `api.insecure: false`. `100.121.49.89:8080/dashboard/` geeft `000`. | **PASS** (deel) | `ss`-uitvoer, statuscodes, regels uit `traefik.yml` |
| `FAIL-01` (Jellyfin en uitnodigingspagina) | 2026-12-10 | ik | `pp-test-media` ingelogd in Jellyfin; Authentik-server gestopt | Het Jellyfin-venster herladen en een bestand afspelen; een nieuwe login via `/sso/OID/start/authentik`; `join.pixelpeak.test` openen; inloggen met het lokale beheerdersaccount | Nieuwe login mislukt, bestaande sessie blijft werken, uitnodigingspagina blijft bereikbaar, break-glass werkt. | Bestaande sessie: herladen en afspelen lukte. Nieuwe login: `Error processing request`. Uitnodigingspagina: werkte. Lokaal beheerdersaccount: inloggen lukte. | **PASS** (deel) | Beschrijving; geen screenshot van het wachtwoordveld |
| `SEC-01` | 2026-12-10 | ik | Drie runs met `scripts/sec01-portcheck.ps1` vanaf mijn laptop: (a) beheerdersaccount als controle, (b) testaccount `media-test` (tailnetlid zonder groepen, het guestprofiel), (c) Tailscale uitgeschakeld (toestel zonder identiteit) | Per run de poorten van `edge01`, `media01` en `game01` controleren: `443`, `22`, `8080`, `8081`, `8096`, `9000`, `25565`, `25575` | Een guest bereikt geen interne of managementzone: alleen `edge01:443` is open voor een tailnetlid, en zonder Tailscale is niets bereikbaar. | (a) Beheerder: SSH open op de drie VM's (bedoeld, `MGT-01`), de backendpoorten en RCON dicht. (b) `media-test`: alleen `edge01:443` open, alle negen andere poorten gesloten; `tailscale status` toont alleen `edge01`. (c) Zonder Tailscale: alle tien poorten gesloten. | **PASS** | De drie uitvoeren van het script (alleen poort en `OPEN` of `GESLOTEN`) |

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

## 3c. Opmerkingen bij de Traefik-tests (2026-12-08 en 2026-12-09)

- **Bronadres.** Een request van mijn laptop (profiel `playtester-test`) kwam in de accesslog en in `X-Real-Ip` aan met het Tailscale-adres van mijn laptop (`100.76.161.100`). Traefik ziet dus het echte bronadres, ook al publiceert Docker de poort via `docker-proxy`. Voor requests die ik op `edge01` zelf uitvoerde, is het bronadres het adres van `edge01` zelf.
- **Accesslog.** Er stonden vier logregels voor vijf requests. De HTTP-redirect van het `web`-entrypoint staat er niet in. Ik ging dat niet verder na.
- **Tijdzone.** De logs staan in UTC, mijn lokale tijd is een uur later.
- **Testbackend.** `whoami` heeft bewust restart-policy `no`, want het is een tijdelijke testcontainer. Na de herstart gaf Traefik daarom `502 Bad Gateway`: de router werd gevonden, maar de backend draaide niet. Voor de echte backends zet ik `restart: unless-stopped`.
- **Waarschuwing bij het opstarten.** Traefik meldt dat het sommige gecodeerde tekens in het pad kan weigeren. Ik wijzig niets, maar ik let erop bij Jellyfin.

## 3d. Opmerkingen bij Jellyfin op `media01` (2026-12-09)

- **Rechtstreekse controles op `media01`.** De container was na ongeveer een minuut `healthy`. `ss -tlnp` toonde poort 8096 alleen op `10.20.27.202`. `docker exec jellyfin id` gaf `uid=1000 gid=1000`, dus niet root. Schrijven in `/media` gaf `Read-only file system`.
- **Backend vanaf `edge01`.** `curl http://10.20.27.202:8096/health` gaf `Healthy`, dus Traefik kan de backend bereiken.
- **Versie.** `GET /System/Info/Public` gaf `Version` `10.11.11`. Het image met tag `10.11` had digest `sha256:aefb67e6a7ff1debdd154a78a7bbb780fd0c873d8639210a7f6a2016ad2b35db`.
- **Setupwizard.** Voor de wizard was afgerond, antwoordde de server met `StartupWizardCompleted: false`. De wizard was in die tijd bereikbaar voor het labnetwerk. Ik doorliep hem direct na de uitrol. De isolatie van de backend (`PRX-03`) volgt nog.
- **Herstart van `media01`.** `sudo reboot`, `uptime -s` gaf 13:11:31. Daarna stond `jellyfin` op `Up 45 seconds (healthy)` en was de container niet opnieuw aangemaakt. Poort 8096 stond alleen op `10.20.27.202` en `/health` gaf `Healthy`. Het was één proefrun.
- **Meting (`PVE-01`).** `docker stats --no-stream jellyfin` gaf 0,94 % CPU en 299,4 MiB van 1 GiB (29,24 %), met 20 processen en geen `ffmpeg`-proces (`docker top jellyfin | grep -c ffmpeg` gaf `0`). Het testbestand speelde op dat moment af (ik hoorde de testtoon). Dit is een meting met één lichte stream zonder transcoding en geen belastingstest.
- **Nog open voor Jellyfin:** `PRX-02` (backend-isolatie) en `VPN-01`. De bekende proxy (`10.20.27.201`), `JEL-01` en `JEL-02` staan in sectie 3f.

## 3e. Opmerkingen bij de enrollment (2026-12-09)

- **Flow.** Ik maakte de flow `PixelPeak enrollment` (slug `enrollment-with-invitation`) met de wizard van Authentik. Stappen: `invitation-stage` (5), prompt gegevens voor inloggen (10), prompt naam en e-mail (15), User Write (20), User Login (100). In User Write staat `Create users group` op `pp-pending-players` en het gebruikerstype op Intern. In de uitnodigingsstage staat `Continue flow without invitation` uit.
- **Bestaande sessie.** Een ingelogde gebruiker (`pp-test-media`) kreeg `Flow is niet van toepassing op de huidige gebruiker`. Een bestaande, ingelogde gebruiker kan zich dus niet nogmaals via een uitnodiging registreren. Voor een zuivere test gebruik ik een vers privévenster, want alle privévensters van één browser delen de sessie.
- **Wachtwoordmelding.** Mijn eerste poging gaf `ongeldig wachtwoord` en het formulier toonde maar één wachtwoordveld. Na het sluiten van alle privévensters en opnieuw openen van de link kreeg ik het volledige formulier en lukte het. De oorzaak heb ik niet kunnen vaststellen. Er hangt geen validatiebeleid aan de stage.
- **Verlopen uitnodiging (`IAM-04` c).** Mijn eerste proeven met een korte vervaldatum gaven toch een registratieformulier. Eén uitnodiging stond per ongeluk op 11-12 in plaats van 9-12, en later kreeg ik nog een formulier terwijl andere privévensters openstonden. Met één vers venster en een vervaldatum ruim in het verleden (`invite-test-4`) kreeg ik wel `Aanvraag is geweigerd`. De link van `invite-test-3` had ik niet meer, dus die meting kon ik niet herhalen. Ik beschouw `IAM-04` als geslaagd, maar de eerdere afwijkende metingen blijven hier staan. Ik heb geen extra beleid gemaakt.
- **Nog open.** `IAM-05` (een pending-gebruiker bereikt niets), `IAM-01`, `IAM-02` en `IAM-06`.

## 3f. Opmerkingen bij Jellyfin-SSO en de lab-CA (2026-12-09)

- **Plugin.** Ik installeerde `SSO Authentication` versie 4.0.0.4 uit de 9p4-repository (catalogus van Jellyfin). Ik vroeg de docent welke versie goedgekeurd is en wacht op antwoord. Jellyfin draait op 10.11.11.
- **Authentik.** Applicatie `Jellyfin` met een OAuth2/OpenID-provider (confidential, impliciete toestemming, strikte redirect-URI voor `/sso/OID/redirect/authentik`). Alleen `pp-media-users` en `pp-it-admins` zijn aan de applicatie gebonden. De discovery bevat de claim `groups`.
- **Plugin-instellingen.** Provider `authentik`, endpoint op de issuer-URL, role claim `groups`, rollen `pp-media-users` en `pp-it-admins`, schema `https`, geen extra scopes. Traefik (`10.20.27.201`) staat als bekende proxy.
- **Fout 1: `Provider does not exist`.** `SSO-Auth.xml` toonde `Enabled` en `EnableAuthorization` op `false` en lege `AdminRoles`: het formulier had die waarden niet bewaard. Na opnieuw aanvinken en opslaan stonden ze op `true`.
- **Fout 2: certificaat.** Daarna faalde de discovery met `RemoteCertificateNameMismatch` en `RemoteCertificateChainErrors`. Traefik gebruikte `TRAEFIK DEFAULT CERT`, zonder naam voor `auth.pixelpeak.test`. `curl` in de container gaf `SSL certificate problem: self-signed certificate`, `curl -k` gaf `200`. Oplossing: een eigen CA en servercertificaat (zie [`013`](../architecture/decisions/013-lab-ca-en-certificaten.md)). Daarna gaf `curl` zonder `-k` `200` en lukte `JEL-01`.
- **Rechten van `pp-test-media` in Jellyfin.** Na het inloggen zag hij alleen de bibliotheek `Films` en in het menu geen sectie `Beheer`. Hij is dus geen beheerder en heeft alleen toegang tot de media.
- **Rechten van `pp-test-it` in Jellyfin.** `pp-test-it` zit in `pp-it-admins`. Na inloggen via SSO zag hij in het menu wel de sectie `Beheer`. De rolmapping (`AdminRoles`) werkt dus bij een eerste login met plugin 4.0.0.4 op Jellyfin 10.11.11. Er bestaat een bekend probleem op 10.11 waarbij rechten niet blijvend worden opgeslagen (zie [`014`](../architecture/decisions/014-jellyfin-sso-met-authentik.md)). Na een tweede login was `Beheer` er nog. Na een herstart van Jellyfin stond `Deze gebruiker mag de server beheren` nog aan (gecontroleerd met het lokale beheerdersaccount, vóór een nieuwe SSO-login), en `Beheer` was er ook na de volgende SSO-login. De rechten staan dus in de database en overleven een herstart.
- **Geen account voor een geweigerde gebruiker.** In Jellyfin (`Dashboard`, `Gebruikers`) staat geen account `pp-test-invited`. Authentik weigerde hem voordat hij Jellyfin bereikte, dus de plugin maakte niets aan. Dit versterkt `JEL-02` en `IAM-05`.

## 3g. TOTP voor `pp-test-it` (2026-12-09)

- Ik registreerde een TOTP-apparaat voor `pp-test-it` via de gebruikersinstellingen van Authentik (MFA-apparaten). De QR-code, de seed en eventuele herstelcodes bewaarde ik niet.
- Bij een nieuwe login vroeg Authentik na het wachtwoord om een TOTP-code. Een verkeerde code werd geweigerd, de juiste code gaf toegang.
- Dit is alleen de voorbereiding op `IAM-01`. De opdracht vraagt dat de adminapp de IT-groep en TOTP als step-up vereist. Dat test ik zodra de adminapp met forward auth draait.

## 3h. Opmerkingen bij de adminapp met forward auth (2026-12-09)

- **Opzet.** Traefik stuurt elk verzoek naar `admin.pixelpeak.test` eerst langs de ingebouwde outpost van Authentik. Eerst verwijdert een middleware alle `X-authentik-*`-headers die een client zelf meestuurt, daarna komt de forward auth. Zie notitie [`015`](../architecture/decisions/015-adminapp-met-forward-auth.md).
- **Incident: "Not Found".** Na het uitrollen toonde `admin.pixelpeak.test` een Authentik-pagina met `Not Found`. De applicatie `PixelPeak admin` bestond in Authentik nog niet (alleen de provider), dus kende de outpost de hostnaam niet. Ik maakte de applicatie aan, bond `pp-it-admins` eraan en koppelde ze aan de ingebouwde outpost. Een testverzoek naar het forward-auth-pad van de outpost gaf daarna `302` in plaats van `404`.
- **`IAM-02`.** De test bewijst dat een zelf meegestuurde identiteit zonder sessie geen toegang geeft. Ik testte nog niet dat de app een header van een niet-ingelogde client nooit te zien krijgt via een directe verbinding op poort 8080 (zie risico `R-06`).
- **`FAIL-01`.** Een al ingelogde sessie bleef niet werken zonder Authentik, want Traefik vraagt Authentik bij elk verzoek opnieuw. Dat is gewenst voor deze app.
- **Nog open voor `FAIL-01`.** De kaart (`game01`) en het inloggen op Jellyfin als Authentik uit staat.
- **Bewijs bewaren zonder geheimen.** In het antwoord van de redirect staan een `state`-waarde en een cookie. Die neem ik niet op in Git, screenshots of het dossier.

## 3i. Opmerkingen bij de uitnodigingspagina en de firewallregel (2026-12-10)

- **Publieke zijde.** Ik beschouw hier het labnetwerk `10.20.0.0/16` (testclient `game01`) en elke tailnetgebruiker als de publieke buitenzijde van de uitnodigingspagina. De pagina is zonder login bereikbaar vanaf beide. Voor `WEB-01` gebruikte ik de laptop (Tailscale) en `game01` (lab).
- **Probleem dat de firewall oplost.** Docker publiceerde de backendpoorten `8080`, `8081`, `8096` en `9000` op het LAN-adres van `media01`. Elke machine op het labnetwerk, ook `game01`, bereikte ze rechtstreeks en kon dus Traefik en Authentik omzeilen. Dat was risico `R-06`. Ik beperkte de poorten met een regel in de keten `DOCKER-USER` tot `edge01` en maakte de regel blijvend met een kleine systemd-service. Zie notitie [`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md).
- **Eerste versie van de regel.** De eerste versie bevatte alleen `8080` en `8081`. Bij het lezen van de opdracht zag ik dat `PRX-02` en `PRX-03` ook Jellyfin (`8096`) en Authentik (`9000`) vragen. Ik paste de regel aan voordat ik ze installeerde.
- **Jellyfin-login.** Het gewone loginformulier van Jellyfin kent alleen lokale accounts. Een Authentik-gebruiker typte zijn naam daar en kreeg `verkeerde gebruikersnaam of wachtwoord`. De SSO-login start via `https://jellyfin.pixelpeak.test/sso/OID/start/authentik`. De loginpagina toont geen knop voor SSO. Dat noteer ik in het runbook.
- **Break-glass.** Het lokale beheerdersaccount van de Jellyfin-wizard bleef werken terwijl Authentik uit stond. De gebruikersnaam en het wachtwoord staan niet in dit dossier.
- **Sessiegedrag bij uitval van Authentik.** Een bestaande Jellyfin-sessie blijft werken tot Jellyfin ze zelf beëindigt, want Jellyfin bewaart zijn eigen sessie. Alleen een nieuwe login mislukt. De adminapp gedraagt zich anders: die vraagt Authentik bij elk verzoek en sluit dus ook voor bestaande sessies.
- **`SEC-01`.** Ik definieer een guest als een niet-vertrouwd toestel zonder tailnet-identiteit, plus een tailnetlid zonder groepen als scherpste geval binnen Tailscale. Voor beide bereikt het toestel alleen `edge01:443`, of niets. Ik testte alleen de Tailscale-adressen. Op het labnetwerk is poort `22` van de VM's voor elk toestel bereikbaar. SSH blijft daar beveiligd met Linux-accounts en SSH-sleutels (notitie [`003`](../architecture/decisions/003-ssh-met-sleutels-en-hardening.md), `VPN-04`). Een guest op het labnetwerk zonder sleutel krijgt dus wel een SSH-aanbieding maar geen toegang. Dat noem ik als resterend risico.
- **Nog te doen.** Een herstarttest van `media01` om te bevestigen dat de regel na een herstart terugkomt, de kaartbackend op `game01` (`PRX-03`, `MAP-03`) en `SEC-01`.

## 4. Nog uit te voeren voor Minecraft

- `MC-01` en whitelistgedrag: wachten op een echt account of een afspraak met de docent.
- Geheugen- en CPU-meting met een verbonden speler.
