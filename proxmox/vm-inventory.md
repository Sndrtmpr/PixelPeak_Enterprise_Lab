# VM-inventaris

Overzicht van de drie Debian-VM's die in de buitenste Proxmox-machine draaien. IP-adressen, gateway en Tailscale-gegevens staan in [`docs/network/ip-plan.md`](../docs/network/ip-plan.md) en worden hier bewust niet herhaald.

> Laatst gecontroleerd: 2026-12-11

## Hardware per VM

| Eigenschap | `edge01` | `media01` | `game01` |
|---|---|---|---|
| Rol | Traefik, interne DNS, Tailscale | Jellyfin, Authentik, PostgreSQL, adminapp, uitnodigingspagina, Tailscale | Minecraft, wereldkaartservice, Tailscale |
| Proxmox VM-ID | `101` | `102` | `103` |
| CPU (cores / sockets) | 1 / 1 | 2 / 1 | 2 / 1 |
| Geheugen (MiB) | 1536 | 5632 | 3584 |
| Schijf (GB) | 10 | 28 | 12 |
| Opslag in Proxmox | `local-zfs` | `local-zfs` | `local-zfs` |
| Processortype | `x86-64-v2-AES` | `x86-64-v2-AES` | `x86-64-v2-AES` |
| Aangemaakt | ca. 2026-11-26 | ca. 2026-11-26 | ca. 2026-11-26 |
| Netwerkkaart | VirtIO | VirtIO | VirtIO |
| Bridge | `vmbr0` | `vmbr0` | `vmbr0` |
| Proxmox-firewall op de NIC | uit | uit | uit |
| Interfacenaam in Debian | `ens18` | `ens18` | `ens18` |

## Software

| Eigenschap | Waarde |
|---|---|
| Besturingssysteem | Debian 13 "Trixie", versie `13.8` (gecontroleerd op `edge01`) |
| Kernel | `6.12.118+deb13-amd64` (gecontroleerd op `edge01` op 2026-12-10) |
| Installatiemedium | Debian-ISO van de docent (`debian-13.7.0-amd64-netinst.iso`). Ik installeerde vanaf versie 13.7 en werkte daarna bij naar 13.8 met de pakketbeheerder. |
| Installatiewijze | Handmatige installatie per VM, zonder desktopomgeving, met SSH-server en standaardsysteemhulpmiddelen |
| Beheergebruiker | `sander` (niet-root, lid van groep `sudo`) |
| Netwerkbeheer | NetworkManager (`nmcli`) |
| Tailscale | Installatiescript van tailscale.com, daarna `tailscale up` met hostname en tag |
| Docker Engine en Compose v2 | `Docker version 29.10.1, build c48360f` |

## Aandachtspunten

- De VM's gebruiken **geen** extra bridge of VLAN, zoals de opdracht vereist.
- Er wordt **geen** applicatieworkload op de Proxmox-host zelf uitgevoerd.
- Geheugen is vast toegewezen en er is geen overcommit (zie [`resource-budget.md`](../docs/architecture/resource-budget.md)).
- In Proxmox staat ook VM `100` (`Website`). Mijn docent maakte die tijdens de uitleg van Proxmox aan als voorbeeld. Ik gebruik hem niet en heb hem niet aangepast. Hij staat uit en hoort niet bij mijn opdracht.

## Controleopdrachten

```bash
# in elke VM
hostnamectl
cat /etc/debian_version
nproc
free -m
lsblk
ip -br a
```

Aan de Proxmox-kant staat dezelfde informatie onder **VM → Hardware** en **VM → Summary**.