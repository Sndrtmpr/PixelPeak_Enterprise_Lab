# IP-plan

## Basisgegevens
- Labnetwerk: `10.20.0.0/16`, bridge `vmbr0`, alle VM's met masker `/16`
- Labgateway: `10.20.0.1`
- Groepsblok (van de docent): `10.20.27.201` t.e.m. `10.20.27.210`
- Datum laatste controle: 2026-11-28

## Adressen

| Machine | Hostname | Rol | LAN-IP | Interface | Tailscale-IP | Tailscale-tag |
|---|---|---|---|---|---|---|
| Proxmox (buitenste VM) | – | Hypervisor | 10.20.27.11/16 | – | – | – |
| edge01 | edge01 | Traefik, DNS, Tailscale | 10.20.27.201/16 | ens18 | 100.121.49.89 | tag:edge |
| media01 | media01 | Jellyfin, Authentik, adminapp, join-pagina | 10.20.27.202/16 | ens18 | 100.108.133.79 | tag:media |
| game01 | game01 | Minecraft, wereldkaart | 10.20.27.203/16 | ens18 | 100.78.172.19 | tag:game |

## DNS
- Tijdelijk: `8.8.8.8` op alle VM's.
- Gepland: interne DNS op `edge01` voor `*.pixelpeak.test` (Split DNS via Tailscale).

## Controle op adresconflicten
| Adres | Datum | Commando | Resultaat |
|---|---|---|---|
| 10.20.27.201 | … | `arping -I ens18 -c 3 10.20.27.201` | 0 responses |
| 10.20.27.202 | 2026-11-27 | `arping -I ens18 -c 3 10.20.27.202` | 0 responses |
| 10.20.27.203 | … | … | … |

## Opmerkingen
- Statisch ingesteld met NetworkManager (`nmcli`).
- Geen subnetroutes of exit nodes in Tailscale.