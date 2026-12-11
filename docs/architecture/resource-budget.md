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

## Wat de host echt heeft

De verdeling hierboven volgt de richtwaarden uit de opdracht. Op 2026-12-10 mat ik op de Proxmox-host, zelf een virtuele machine, minder geheugen dan de opdracht vermeldt.

| | Opdracht | Gemeten op de host (2026-12-10) |
|---|---|---|
| RAM | 15 GB | 11 GiB totaal (`free -h`) |
| Swap | niet vermeld | 0 B |
| ZFS-cache (ARC) | niet vermeld | ca. 1,3 GiB (`c_max` ca. 1,42 GB) |

Na aftrek van de ARC blijft er ongeveer 9,7 GiB over voor de drie VM's en Proxmox zelf, terwijl ik 10,5 GiB aan de VM's toewees. Op 2026-12-10 om 11:14 beëindigde de kernel van de host daardoor het kvm-proces van VM 102 (`media01`, `Out of memory: Killed process 13600 (kvm)`). Het volledige verloop staat in het [incidentrapport](../operations/incident-report.md).

Ik hield de toewijzing aan de opdracht gebonden en verkleinde de VM's niet. Het verschil tussen de 15 GB uit de opdracht en de gemeten 11 GiB bespreek ik tijdens de mondelinge verdediging.

## Motivatie per VM

**`edge01` (1 vCPU, 1,5 GB, 10 GB).**
De VM draait enkel Traefik, interne DNS en Tailscale. Dat zijn lichte diensten die vooral doorsturen en weinig rekenen. 10 GB volstaat voor het systeem, Docker-images en accesslogs.

**`media01` (2 vCPU, 5,5 GB, 28 GB).**
Dit is de zwaarste VM. Daarop draaien Authentik (server en worker), PostgreSQL, Jellyfin, de adminapp en de uitnodigingspagina. De Authentik-componenten en de database zijn de grootste verbruikers van geheugen. Jellyfin speelt de testbestanden af zonder transcoding, wat de belasting beperkt. De schijf bevat het systeem, de Docker-images, de PostgreSQL-data en maximaal 1 GB testmedia.

**`game01` (2 vCPU, 3,5 GB, 12 GB).**
De Minecraft-server gebruikt maximaal 2 GB Java-heap en heeft een containerlimiet van maximaal 2,5 GB. Daarbovenop komen het besturingssysteem, Tailscale en de wereldkaartcontainer (maximaal 256 MB). De schijf bevat de wereld, de gegenereerde kaart (maximaal 1 GB) en de Docker-images.

## Regels die we volgen

- Geheugen is vast toegewezen volgens de opdracht. Met de gemeten 11 GiB op de host blijft er weinig ruimte voor de ARC en Proxmox, en de host heeft geen swap. Dat is het risico `R-08`.
- Er draaien geen applicatieworkloads op de Proxmox-host.
- Er blijft minstens **15 GB vrije opslagruimte** over voor Proxmox, tijdelijke bestanden en logs. Met 50 GB toegewezen aan virtuele disks blijft er 25 GB over.
- Er is maximaal één tijdelijke snapshot per VM, die na de test verwijderd wordt.
- Containerlimieten (CPU en geheugen) worden ingesteld in de Compose-bestanden voor Jellyfin en Minecraft.

## Meetresultaten (test `PVE-01`)

**Meting 1: alle diensten actief, geen gebruikers (2026-12-11, ca. 08:50).** Alle waarden komen uit `free -m` en `uptime` op elke VM.

| VM | Uptime | RAM totaal (MiB) | Gebruikt (MiB) | Beschikbaar (MiB) | Swap gebruikt | Load (1 min) |
|---|---|---:|---:|---:|---|---:|
| `edge01` | 1 dag 22 u | 1 469 | 546 | 923 | 0 van 582 MiB | 0,09 |
| `media01` | 21 u 19 min (start na de OOM-kill) | 5 427 | 1 458 | 3 969 | 0 van 1 514 MiB | 0,11 |
| `game01` | 2 dagen 15 u | 3 417 | 1 298 | 2 119 | 0 van 686 MiB | 0,06 |

De totalen in `free` zijn iets kleiner dan de toegewezen waarden, omdat de kernel een deel reserveert.

**Containers op hetzelfde moment (`docker stats --no-stream`).**

| VM | Container | CPU | Geheugen | Limiet |
|---|---|---:|---:|---:|
| `media01` | `jellyfin` | 0,02 % | 436 MiB | 1 GiB |
| `media01` | `authentik-server-1` | 1,11 % | 294 MiB | 1 GiB |
| `media01` | `authentik-worker-1` | 0,27 % | 204 MiB | 768 MiB |
| `media01` | `authentik-postgresql-1` | 0,00 % | 98 MiB | 512 MiB |
| `media01` | `join-page` | 0,03 % | 25 MiB | 64 MiB |
| `media01` | `adminapp` | 0,03 % | 20 MiB | 128 MiB |
| `game01` | `minecraft` | 0,97 % | 693 MiB | 2,5 GiB |
| `game01` | `world-map` | 0,04 % | 16 MiB | 128 MiB |

**Metingen onder belasting.**

| Moment | VM | CPU | RAM gebruikt | Opmerking |
|---|---|---|---|---|
| Tijdens en vlak na het afspelen van een testbestand (direct play, ca. 1 minuut), 2026-12-11 | `media01` | Jellyfin 0,98 tot 3,18 % (rust 0,02 %) | VM: 1 559 tot 1 574 MiB gebruikt, 3 853 tot 3 868 MiB beschikbaar (rust 1 458 en 3 969 MiB); Jellyfin 459 tot 460 MiB (rust 436 MiB) | Geen transcodering, geen swap. Het fragment duurde maar ca. 1 minuut, dus dit is een lichte belasting. |
| Minecraft, zonder spelers (2026-12-11) | `game01` | Minecraft 0,97 % | VM: 1 183 tot 1 298 MiB gebruikt, 2 119 tot 2 234 MiB beschikbaar; Minecraft 693 MiB | Een sessie met een speler kon ik niet meten: ik heb geen gelicentieerd account (zie `MC-01`). |

**Schijf (`df -h /`, 2026-12-11).**

| VM | Grootte | Gebruikt | Vrij | Gebruik |
|---|---:|---:|---:|---:|
| `edge01` | 9,2 GB | 5,0 GB | 3,8 GB | 57 % |
| `media01` | 26 GB | 9,3 GB | 16 GB | 38 % |
| `game01` | 12 GB | 6,1 GB | 4,5 GB | 58 % |

**Wat de meting zegt.**
- In rust gebruiken de drie VM's samen ca. 3,3 GiB (546 + 1 458 + 1 298 MiB) van ca. 10 GiB, en geen enkele VM gebruikt swap. Binnen de VM's zit ik dus ruim binnen het budget.
- Elke VM heeft daarnaast 0,8 tot 1,3 GiB paginacache (`buff/cache`). De host rekent dat geheugen mee als bezet door het kvm-proces. Dat verklaart waarschijnlijk waarom het kvm-proces van `media01` op de host 5,4 GB bezette (`anon-rss`), terwijl `media01` zelf veel minder gebruikt. Dit is een hypothese: ik mat de host op dat moment niet per VM.
- Op alle VM's staat minstens 3,8 GB vrij. `edge01` en `game01` zitten rond 57 tot 58 %: voldoende voor de opdracht, maar niet ruim voor langdurig gebruik (accesslogs op `edge01`, de wereld en de kaart op `game01`).

Gebruikte meetcommando's:

```bash
top            # CPU en geheugen
free -m        # RAM
df -h          # opslag
docker stats --no-stream
```

## Monitoring

Een volledige monitoringstack (Prometheus, Grafana of vergelijkbaar) past niet binnen dit budget en zou meer geheugen verbruiken dan ze bespaart. Ik koos voor een lichte controle:

- [`scripts/healthcheck.sh`](../../scripts/healthcheck.sh) toont per VM uptime, geheugen, swap, schijf, de status van Docker en Tailscale en van elke container. Ik draaide het op 2026-12-11 op de drie VM's en het gaf overal `in orde`. Het script geeft exitcode 1 als een dienst of container niet in orde is en toont geen geheimen of publieke IP-adressen.
- `docker stats --no-stream` toont het gebruik per container. Alle containers hebben een geheugenlimiet.

Wat ontbreekt: er is geen historiek, geen alarmering en geen monitoring van de Proxmox-host. De OOM-kill van 2026-12-10 merkte ik zelf op doordat Jellyfin niet meer reageerde, en ik stelde de oorzaak achteraf vast met `journalctl` op de host. Met een melding bij laag beschikbaar geheugen had ik dat eerder gezien. Dat is een verbetering voor een echte omgeving.

## Resterend risico

De host heeft 11 GiB zonder swap en een ARC van ca. 1,3 GiB, terwijl de opdracht 10,5 GiB aan de VM's voorschrijft. Dat laat te weinig marge: dit gebeurde al één keer (zie `R-08` in het [risicoregister](../testing/risk-register.md) en het [incidentrapport](../operations/incident-report.md)). Opties na de opdracht zijn de ARC beperken, de VM's verkleinen of de host meer geheugen geven. Binnen de voorgeschreven toewijzing heb ik die niet uitgevoerd.
