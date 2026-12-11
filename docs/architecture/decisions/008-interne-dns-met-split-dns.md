# 008 - Interne DNS met Split DNS op edge01

- **Datum:** 2026-12-08
- **Status:** uitgerold en gecontroleerd op `edge01` (`DNS-01` geslaagd)
- **Gerelateerd:** [`004-tailscale-per-vm-met-tags.md`](004-tailscale-per-vm-met-tags.md), [`006-docker-installeren-via-officiele-repository.md`](006-docker-installeren-via-officiele-repository.md), [`007-minecraft-server-configuratie.md`](007-minecraft-server-configuratie.md), [`../../access/tailscale-policy.md`](../../access/tailscale-policy.md), [`../../testing/acceptance-tests.md`](../../testing/acceptance-tests.md)

## Context

De opdracht vraagt interne DNS op `edge01` en Split DNS voor minstens Jellyfin, de wereldkaart en Minecraft. Dezelfde hostnamen moeten op het labnetwerk naar de labadressen wijzen en via Tailscale naar de Tailscale-adressen. Iedere tailnetgebruiker mag DNS en Traefik op `edge01` bereiken, maar dat geeft geen applicatierechten. Authentik beslist later over Jellyfin, de wereldkaart en de adminapp.

## Beslissing

Ik draai twee dnsmasq-instanties in Docker op `edge01`, met dezelfde image maar een andere configuratie en een ander luisteradres. De view hangt af van het adres waarop de vraag binnenkomt:

| Instantie | Luistert op | Antwoordt met |
|---|---|---|
| `dns-lan` | `10.20.27.201:53` (UDP en TCP) | LAN-adressen |
| `dns-ts` | `100.121.49.89:53` (UDP en TCP) | Tailscale-adressen |

| Naam | LAN-view | Tailscale-view |
|---|---|---|
| `jellyfin`, `auth`, `admin`, `join`, `map` (`.pixelpeak.test`) | `10.20.27.201` | `100.121.49.89` |
| `mc.pixelpeak.test` | `10.20.27.203` | `100.78.172.19` |

In de Tailscale-console voegde ik een eigen nameserver `100.121.49.89` toe, **beperkt tot het domein `pixelpeak.test`** (Split DNS). Alleen vragen voor dat domein gaan naar `edge01`. Ik stelde geen globale nameserver in, zodat gewone DNS ongemoeid blijft. De bestaande Tailscale-policy staat tcp/udp 53 naar `tag:edge` al toe voor alle leden, dus de policy hoefde niet te wijzigen.

Overige keuzes:
- **Domein `.test`.** Gereserveerd voor testen, dus geen botsing met echte DNS.
- **`no-resolv` en `no-hosts`.** De server beantwoordt alleen `pixelpeak.test` en is geen open resolver.
- **`host-record` in plaats van `address=`.** Zie het incident hieronder.
- **Eigen image.** Ik bouw de image zelf op `debian:trixie-slim` met het pakket `dnsmasq` (zie [`edge01/dns/Dockerfile`](../../../edge01/dns/Dockerfile)), zodat ik geen onbekend image van derden vertrouw.
- **Resourcelimiet.** 64 MB per container, omdat `edge01` maar 1,5 GB RAM heeft en Traefik er nog bij komt.

## Alternatieven

- **Eén dnsmasq die op alle interfaces luistert.** dnsmasq kent geen views per client. Met één instantie krijgen LAN- en Tailscale-clients hetzelfde antwoord. Dat voldoet niet aan Split DNS.
- **CoreDNS of BIND met views.** Kan per bron-IP verschillende antwoorden geven, maar de configuratie is zwaarder voor twee kleine zones.
- **Alleen de MagicDNS-namen van Tailscale.** Die geven alleen Tailscale-adressen en kennen het domein `pixelpeak.test` niet.
- **Bestanden `hosts` op elke client.** Werkt niet schaalbaar en bewijst geen DNS.

## Incident: `NXDOMAIN` op de IPv6-vraag

Mijn eerste configuratie gebruikte `address=/naam/IP`. De A-vraag gaf het juiste adres, maar de AAAA-vraag gaf `status: NXDOMAIN`. Windows vraagt beide types op en las het foutantwoord als "de naam bestaat niet". `Resolve-DnsName` meldde `DNS-naam bestaat niet`, ook nadat ik de DNS-cache leegde en de Split DNS-routes correct stonden (`tailscale dns status` en `Get-DnsClientNrptPolicy` waren in orde). De oorzaak vond ik pas met `dig @100.121.49.89 AAAA jellyfin.pixelpeak.test`.

Oplossing: ik verving `address=` door `host-record=` (naam, adres). Daarna geeft de AAAA-vraag `NOERROR` zonder antwoorden en lossen de namen op. Mijn eerdere `dig ... +short` toonde alleen het IPv4-antwoord en liet het probleem dus niet zien.

## Verificatie (2026-12-08)

| Controle | Resultaat |
|---|---|
| Containers (`docker compose ps`) | `dns-lan` en `dns-ts` draaien |
| Luisterpoorten (`ss -tulpn`) | poort 53 alleen op `10.20.27.201` en `100.121.49.89` |
| LAN-view (`dig @10.20.27.201`) | `10.20.27.201` en `10.20.27.203` |
| AAAA na de aanpassing | `NOERROR`, `ANSWER: 0` |
| Tailscale-view, `playtester-test` | zes namen correct opgelost |
| Tailscale-view, `media-test` | zes namen correct opgelost |
| Onbekende naam | `DNS-naam bestaat niet` (gewenst) |
| Gewone DNS | `google.com` loste op; geen globale override |
| Herstart van de VM (`sudo reboot`) | `uptime -s`: 22:10:18. Containers `StartedAt`: 21:10:41 UTC, dus 22:10:41 lokale tijd (23 s na het opstarten). Beide containers `Up`, poort 53 weer op `10.20.27.201` en `100.121.49.89`, beide views antwoorden. |

Details staan in de [testmatrix](../../testing/acceptance-tests.md) (`DNS-01`).

## Gevolgen en aandachtspunten

- **De namen verwijzen naar `edge01`, ook toen Traefik er nog niet stond.** Poort 443 bleef dicht tot Traefik draaide ([`009`](009-traefik-als-reverse-proxy.md)). `PRX-01` slaagde daarna.
- **Toegang blijft apart.** `mc.pixelpeak.test` lost voor iedere tailnetgebruiker op naar `game01`, maar alleen de Minecraft-groep bereikt TCP/25565. De naam geeft dus geen toegang.
- **Lokale clients.** Een client op het labnetwerk gebruikt deze DNS alleen als ik hem expliciet instel op `10.20.27.201`.
- **Opstartvolgorde.** De DNS-poort is gebonden aan het Tailscale-adres. Als Docker start voordat `tailscaled` dat adres heeft, kan de binding mislukken. Dit valt onder risico `R-01` in het [risicoregister](../../testing/risk-register.md). Ik testte één herstart van `edge01` en zag geen probleem. Ik stelde geen vaste opstartvolgorde in.
- **TTL.** `host-record` geeft TTL 0 in mijn tests. Dat is handig tijdens het testen. In een productieomgeving zou ik een hogere waarde instellen.
- **Geen DNSSEC en één DNS-server.** Uitval van `edge01` stopt de naamresolutie voor het domein. Dat is geaccepteerd voor het lab.
