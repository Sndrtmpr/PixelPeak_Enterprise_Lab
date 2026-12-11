# IP-plan

## Basisgegevens
- Labnetwerk: `10.20.0.0/16`, bridge `vmbr0`, alle VM's met masker `/16`
- Labgateway: `10.20.0.1`
- Groepsblok (van de docent): `10.20.27.201` t.e.m. `10.20.27.210`
- Datum laatste controle: 2026-12-11

## Adressen

| Machine | Hostname | Rol | LAN-IP | Interface | Tailscale-IP | Tailscale-tag |
|---|---|---|---|---|---|---|
| Proxmox (buitenste VM) | – | Hypervisor | 10.20.27.11/16 | – | – | – |
| edge01 | edge01 | Traefik, DNS, Tailscale | 10.20.27.201/16 | ens18 | 100.121.49.89 | tag:edge |
| media01 | media01 | Jellyfin, Authentik, adminapp, join-pagina | 10.20.27.202/16 | ens18 | 100.108.133.79 | tag:media |
| game01 | game01 | Minecraft, wereldkaart | 10.20.27.203/16 | ens18 | 100.78.172.19 | tag:game |

## DNS
- Tijdelijk: `8.8.8.8` op alle VM's.
- Interne DNS op `edge01` voor `*.pixelpeak.test` (dnsmasq in twee containers, `dns-lan` en `dns-ts`; Split DNS via Tailscale). Zie [`008`](../architecture/decisions/008-interne-dns-met-split-dns.md).

## Controle op adresconflicten

Bij de installatie controleerde ik of een adres vrij was vóór ik het instelde. Op 2026-12-11 controleerde ik de adressen in gebruik. Daarvoor stuurde ik een ARP-vraag (`arping`) vanaf een andere VM naar het adres en vergeleek ik het MAC-adres van het antwoord met dat van de VM zelf (`ip -br link show ens18`).

| Adres | Datum | Commando | Resultaat |
|---|---|---|---|
| 10.20.27.202 | 2026-11-27 | `arping -I ens18 -c 3 10.20.27.202` (vóór het instellen) | 0 responses |
| 10.20.27.202 | 2026-12-11 | vanaf `edge01`: `sudo arping -I ens18 -c 3 10.20.27.202` | 3 van 3 antwoorden, alle van één MAC (`BC:24:11:…:9B:75`), gelijk aan het MAC van `ens18` op `media01` |
| 10.20.27.201 | 2026-12-11 | vanaf `media01`: `sudo arping -I ens18 -c 3 10.20.27.201` | 3 van 3 antwoorden, alle van één MAC (`BC:24:11:…:FB:F5`), gelijk aan het MAC van `ens18` op `edge01` |
| 10.20.27.203 | 2026-12-11 | vanaf `media01`: `sudo arping -I ens18 -c 3 10.20.27.203` | 3 van 3 antwoorden, alle van één MAC (`BC:24:11:…:1D:69`), gelijk aan het MAC van `ens18` op `game01` |

Op elk van de drie adressen antwoordt dus één apparaat en dat is de verwachte VM. Ik geef alleen het begin en einde van de MAC-adressen weer.

## Opmerkingen
- Statisch ingesteld met NetworkManager (`nmcli`).
- Geen subnetroutes of exit nodes in Tailscale.