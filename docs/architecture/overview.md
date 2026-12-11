# Architectuuroverzicht

Dit document geeft het geheel van mijn PixelPeak-lab op één plaats: de machines, de zones, het pad van een gebruiker naar een dienst en de plaatsen waar toegang wordt afgedwongen. De details staan in de documenten waarnaar ik verwijs. De keuzes met hun afwegingen staan in [`decisions/`](decisions/overview.md).

> Laatst bijgewerkt: 2026-12-11

## 1. Doel en uitgangspunten

PixelPeak Studios heeft één plek nodig waar externe playtesters en eigen medewerkers veilig bij een Minecraft-server, een mediaserver en een kleine beheerapp kunnen. Ik bouw dat in drie Debian-VM's op Proxmox, met deze uitgangspunten:

- **Eén ingang voor het web.** Gebruikers bereiken de webdiensten alleen via Traefik op `edge01`. De backends zijn voor niemand anders bereikbaar (firewallregel, zie [`016`](decisions/016-firewall-op-backendpoorten-media01.md) en [`017`](decisions/017-wereldkaart-op-game01.md)).
- **Eén identiteit.** Authentik is de enige plek waar accounts en groepen bestaan. Jellyfin, de adminapp en de wereldkaart vragen daar wie iemand is en of hij erbij mag.
- **Netwerktoegang en applicatietoegang zijn gescheiden.** Tailscale bepaalt wat een gebruiker kan bereiken, Authentik en de dienst zelf bepalen wat hij daar mag doen.
- **Minimale rechten.** Elke groep geeft één soort toegang. Een gebruiker die nergens in zit, bereikt niets.
- **Dicht bij uitval.** Valt Authentik uit, dan gaan de beveiligde routes dicht en niet open.
- **Reproduceerbaar.** Alles draait in Docker Compose. Config en documentatie staan in Git, geheimen niet.

## 2. Machines en diensten

| VM | Proxmox-ID | Resources | Diensten |
|---|---|---|---|
| `edge01` | 101 | 1 vCPU, 1,5 GB RAM, 10 GB schijf | Traefik, interne DNS (dnsmasq), Tailscale |
| `media01` | 102 | 2 vCPU, 5,5 GB RAM, 28 GB schijf | Jellyfin, Authentik (server, worker, PostgreSQL), adminapp, uitnodigingspagina, Tailscale |
| `game01` | 103 | 2 vCPU, 3,5 GB RAM, 12 GB schijf | Minecraft (vanilla), statische wereldkaart, Tailscale |

Adressen staan in [`ip-plan.md`](../network/ip-plan.md), de VM-instellingen in [`proxmox/vm-inventory.md`](../../proxmox/vm-inventory.md) en het geheugenbudget in [`resource-budget.md`](resource-budget.md).

## 3. Schema

```mermaid
flowchart LR
    subgraph buiten["Buitenzijde"]
        TN["Tailnet-gebruikers<br/>admin / playtester / media"]
        LAN["Andere machines<br/>op het labnetwerk"]
    end

    subgraph edge["edge01 - edge-zone"]
        TRF["Traefik<br/>443 (80 naar 443)"]
        DNS["dnsmasq<br/>dns-lan + dns-ts"]
    end

    subgraph media["media01 - media- en identiteitszone"]
        JF["Jellyfin :8096"]
        AK["Authentik :9000<br/>+ PostgreSQL (intern)"]
        ADM["adminapp :8080"]
        JOIN["uitnodigingspagina :8081"]
        FW1{{"DOCKER-USER<br/>alleen edge01"}}
    end

    subgraph game["game01 - gamezone"]
        MAP["wereldkaart :8090"]
        MC["Minecraft :25565<br/>whitelist, RCON uit"]
        FW2{{"DOCKER-USER<br/>8090 alleen edge01"}}
    end

    TN -->|"443, 53, 80"| TRF
    LAN -->|"443"| TRF
    TN -->|"25565 (group:minecraft)"| MC
    TRF --> FW1
    FW1 --> JF
    FW1 --> AK
    FW1 --> ADM
    FW1 --> JOIN
    TRF --> FW2
    FW2 --> MAP
    TRF -. "forward auth" .-> AK
    JF -. "OIDC (SSO-plugin)" .-> AK
```

Het schema laat de drie grenzen zien: eerst Tailscale en Traefik aan de buitenkant, dan de firewallregels voor de backends, en daarna de controle in Authentik, de Minecraft-whitelist en de applicaties zelf.

## 4. Zones en trust boundaries

| Zone | Machines | Wat er vertrouwd wordt |
|---|---|---|
| Buitenzijde: tailnet | Tailscale-gebruikers en hun toestellen | Niets vooraf. Wat ze zien, hangt af van hun identiteit in de Tailscale-policy ([`tailscale-policy.md`](../access/tailscale-policy.md)). |
| Buitenzijde: labnetwerk | Elke andere machine op `10.20.0.0/16` | Niets. Alleen poort 443 op `edge01` en SSH met sleutels. |
| Edge-zone | `edge01` | Traefik is het enige punt waar eindgebruikers de webdiensten bereiken. |
| Media- en identiteitszone | `media01` | Vertrouwt alleen verkeer van `edge01` op de backendpoorten. |
| Gamezone | `game01` | Vertrouwt alleen `edge01` op poort 8090, en de Tailscale-policy op poort 25565. |
| Beheerzone | Proxmox-host | Alleen voor mij als beheerder. |

Er zijn drie trust boundaries:

1. **Buitenzijde naar edge-zone.** Tailscale-grants en tags beslissen wat een identiteit kan bereiken. Traefik beslist welke host-routes bestaan.
2. **Edge-zone naar de backends.** De regel in `DOCKER-USER` laat alleen het adres van `edge01` door. Daarnaast verwijdert Traefik zelf meegestuurde identiteitsheaders.
3. **Geslaagde login naar de applicatie.** Authentik-groepen, TOTP voor de adminapp en de Minecraft-whitelist bepalen wat een geauthenticeerde gebruiker mag.

De volledige regelmatrix (23 stromen met enforcement point en test-ID) staat in [`zones-access-matrix.md`](../network/zones-access-matrix.md).

## 5. Het pad van een gebruiker

**Webdienst (bijvoorbeeld Jellyfin).** De gebruiker typt `https://jellyfin.pixelpeak.test`. Split DNS ([`008`](decisions/008-interne-dns-met-split-dns.md)) geeft het adres van `edge01`: het labadres op het labnetwerk, het Tailscale-adres via het tailnet. Traefik ([`009`](decisions/009-traefik-als-reverse-proxy.md)) kiest de route op basis van de hostnaam en stuurt door naar `media01`. Jellyfin stuurt de gebruiker naar Authentik voor de login ([`014`](decisions/014-jellyfin-sso-met-authentik.md)). Alleen leden van `pp-media-users` komen binnen.

**Beveiligde route (adminapp en wereldkaart).** Traefik verwijdert eerst alle identiteitsheaders die de client zelf meestuurt, en vraagt daarna aan Authentik of de gebruiker mag (forward auth). De adminapp ([`015`](decisions/015-adminapp-met-forward-auth.md)) vraagt `pp-it-admins` en TOTP, de kaart ([`017`](decisions/017-wereldkaart-op-game01.md)) vraagt `pp-map-viewers`. Antwoordt Authentik niet, dan krijgt de gebruiker een fout en blijft de route dicht.

**Nieuwe speler.** Een speler krijgt van mij een eenmalige uitnodiging ([`012`](decisions/012-enrollment-met-uitnodiging.md)), registreert zich en staat dan alleen in `pp-pending-players`, zonder toegang. Ik keur hem handmatig goed. De stappen staan in [`enrollment-lifecycle.md`](../access/enrollment-lifecycle.md).

**Minecraft.** Een speler in `group:minecraft` bereikt poort 25565 van `game01` rechtstreeks via Tailscale. Daarna beslist de whitelist. Het netwerkdeel bewees ik (`MC-01` deel 1); het deel met een echt spelersaccount kan ik niet bewijzen, omdat ik geen gelicentieerd Java-account heb.

## 6. Waar wordt toegang afgedwongen

| Laag | Waar | Wat |
|---|---|---|
| Netwerkbereikbaarheid | Tailscale-policy | Tags, groepen en grants; geen subnetroutes of exit nodes |
| Netwerkbereikbaarheid | `DOCKER-USER` op `media01` en `game01` | Backendpoorten alleen voor `edge01` |
| Routering | Traefik | Host-routes, `strip-identity-headers`, forward auth, accesslog zonder headers en paden |
| Authenticatie | Authentik | Accounts, uitnodigingen, TOTP |
| Autorisatie | Authentik-groepen per applicatie | `pp-media-users`, `pp-it-admins`, `pp-map-viewers` |
| Applicatie | Minecraft | `online-mode`, whitelist, RCON uit |
| Beheer | SSH | Sleutels, geen wachtwoordlogin, geen root ([`003`](decisions/003-ssh-met-sleutels-en-hardening.md)) |

## 7. Resterende beperkingen

- De Proxmox-host heeft 11 GiB geheugen zonder swap, terwijl de opdracht 15 GB noemt. Dat veroorzaakte het incident van 2026-12-10 ([`incident-report.md`](../operations/incident-report.md), risico `R-08`).
- Er is geen automatische bewaking of waarschuwing. Ik controleer met [`scripts/healthcheck.sh`](../../scripts/healthcheck.sh).
- De firewallregel komt na het opstarten van Docker, dus er is een kort venster (`R-07`).
- SSH is zichtbaar op het labnetwerk (flow F23).
- `MC-01` deel 2 (login met whitelist) is geblokkeerd door het ontbreken van een licentie.
- Het lab-CA-certificaat verloopt na 365 dagen (`R-04`).

Alle risico's en hun status staan in [`risk-register.md`](../testing/risk-register.md). De tests en het bewijs staan in [`acceptance-tests.md`](../testing/acceptance-tests.md).
