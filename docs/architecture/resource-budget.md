# Resourcebudget

De buitenste Proxmox-machine is de harde resourcegrens van het project. Dit document toont hoe die resources over de drie VM's verdeeld zijn en waarom.

## Beschikbaar

| Resource | Maximum |
|---|---|
| CPU-kernen | 5 |
| RAM | 15 GB (15 360 MiB) |
| Opslag | 75 GB |

## Verdeling

| VM | vCPU | RAM (MiB) | RAM (GB) | Schijf (GB) |
|---|---:|---:|---:|---:|
| `edge01` | 1 | 1 536 | 1,5 | 10 |
| `media01` | 2 | 5 632 | 5,5 | 28 |
| `game01` | 2 | 3 584 | 3,5 | 12 |
| **Totaal toegewezen** | **5** | **10 752** | **10,5** | **50** |
| **Beschikbaar** | 5 | 15 360 | 15 | 75 |
| **Vrij voor Proxmox, overhead en logs** | 0 | 4 608 | 4,5 | 25 |

Er is geen afwijking van de richtwaarden uit de opdracht. (Verander je later iets, noteer dan hier wat, wanneer en waarom, en controleer opnieuw of de totalen binnen de grenzen blijven.)

## Motivatie per VM

**`edge01` (1 vCPU, 1,5 GB, 10 GB).**
De VM draait enkel Traefik, interne DNS en Tailscale. Dat zijn lichte diensten die vooral doorsturen en weinig rekenen. 10 GB volstaat voor het systeem, Docker-images en accesslogs.

**`media01` (2 vCPU, 5,5 GB, 28 GB).**
Dit is de zwaarste VM. Daarop draaien Authentik (server en worker), PostgreSQL, Jellyfin, de adminapp en de uitnodigingspagina. De Authentik-componenten en de database zijn de grootste verbruikers van geheugen. Jellyfin speelt de testbestanden af zonder transcoding, wat de belasting beperkt. De schijf bevat het systeem, de Docker-images, de PostgreSQL-data en maximaal 1 GB testmedia.

**`game01` (2 vCPU, 3,5 GB, 12 GB).**
De Minecraft-server gebruikt maximaal 2 GB Java-heap en heeft een containerlimiet van maximaal 2,5 GB. Daarbovenop komen het besturingssysteem, Tailscale en de wereldkaartcontainer (maximaal 256 MB). De schijf bevat de wereld, de gegenereerde kaart (maximaal 1 GB) en de Docker-images.

## Regels die we volgen

- Geheugen is vast toegewezen. Er is **geen overcommit** die de Proxmox-machine laat swappen.
- Er draaien geen applicatieworkloads op de Proxmox-host.
- Er blijft minstens **15 GB vrije opslagruimte** over voor Proxmox, tijdelijke bestanden en logs. Met 50 GB toegewezen aan virtuele disks blijft er 25 GB over.
- Er is maximaal één tijdelijke snapshot per VM, die na de test verwijderd wordt.
- Containerlimieten (CPU en geheugen) worden ingesteld in de Compose-bestanden voor Jellyfin en Minecraft.

## Meetresultaten (test `PVE-01`)

Vul dit aan tijdens de tests met Jellyfin en Minecraft.

| Moment | VM | CPU | RAM gebruikt | Schijf gebruikt | Opmerking |
|---|---|---|---|---|---|
| Na installatie, zonder diensten | `edge01` | `<…>` | `<…>` | `<…>` | |
| Na installatie, zonder diensten | `media01` | `<…>` | `<…>` | `<…>` | |
| Na installatie, zonder diensten | `game01` | `<…>` | `<…>` | `<…>` | |
| Tijdens Jellyfin-afspelen | `media01` | `<…>` | `<…>` | `<…>` | |
| Tijdens Minecraft-sessie | `game01` | `<…>` | `<…>` | `<…>` | |
| Met alle diensten actief | alle | `<…>` | `<…>` | `<…>` | |

Gebruikte meetcommando's:

```bash
top            # CPU en geheugen
free -m        # RAM
df -h          # opslag
docker stats --no-stream
```

## Resterend risico

De RAM-reserve van 4,5 GB moet voldoende zijn voor Proxmox en de overhead van de virtualisatie. Merken we swapgebruik of trage respons op de Proxmox-host, dan verlagen we de geheugenlimieten van de containers of de VM's, en noteren we dat als beslissing in [`decisions/`](decisions/).