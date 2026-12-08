# 007 - Minecraft-server op game01: configuratie en beperkingen

- **Datum:** 2026-12-08
- **Status:** uitgerold en gecontroleerd op `game01` (versie `1.21.11`, image-tag `java21`)
- **Gerelateerd:** [`004-tailscale-per-vm-met-tags.md`](004-tailscale-per-vm-met-tags.md), [`006-docker-installeren-via-officiele-repository.md`](006-docker-installeren-via-officiele-repository.md), [`../../access/tailscale-policy.md`](../../access/tailscale-policy.md), [`../../testing/acceptance-tests.md`](../../testing/acceptance-tests.md), [`../../testing/risk-register.md`](../../testing/risk-register.md)

## Context

`game01` draait de Minecraft Java-server voor gecontroleerde playtests. De opdracht legt een kleine, vaste en beperkte opstelling op: vanilla, een vastgelegde en geteste serverversie, maximaal vijf spelers, maximaal 2 GB Java-heap, een containerlimiet van maximaal 2,5 GB RAM, `online-mode` en whitelist aan, RCON uit en een persistent volume voor de wereld. De VM heeft 3,5 GB RAM, waarvan een deel nodig is voor het besturingssysteem, Tailscale, Docker en later de wereldkaartservice.

## Beslissing

Ik draai de server met Docker Compose, met het image `itzg/minecraft-server`, `TYPE=VANILLA` en een vaste `VERSION`. De configuratie staat in [`game01/minecraft/compose.yaml`](../../../game01/minecraft/compose.yaml). Variabele waarden (versie, image-tag, adressen en whitelist) staan in een `.env` op `game01` die buiten Git blijft. In Git staat alleen `.env.example`.

### Gekozen versie en image-tag

| Keuze | Waarde | Reden |
|---|---|---|
| Minecraft-versie | `1.21.11` | De opdracht schrijft geen versie voor. Ik koos een recente, stabiele releasereeks (geen snapshot). Een client kan alleen verbinden met dezelfde versie, maar de launcher laat via een eigen installatie elke versie spelen, dus mijn client bepaalt de keuze niet. |
| Image-tag | `java21` | De 1.21-reeks draait op Java 21. In de documentatie van het image geeft het getal in de tag de Java-versie aan. De opstartlog bevestigde de combinatie: de server startte als versie `1.21.11` zonder Java-fout. |
| Niet gekozen | `latest`, `stable`, `java25` | `latest` en `stable` schuiven mee naar een nieuwere Java-versie. Dat strijdt met "geen gedachteloos gebruik van `latest`". |

De tag `java21` is een vaste tag en geen digest. De beheerder van het image kan hem herbouwen met nieuwere pakketten. Voor deze opdracht volstaat een vaste tag met vaste `VERSION`. Voor strikte reproduceerbaarheid zou ik het image vastpinnen op een digest (`itzg/minecraft-server@sha256:...`). Dat doe ik niet.

### Instellingen

| Eis uit de opdracht | Instelling | Reden |
|---|---|---|
| Vanilla, geen mods | `TYPE: VANILLA` | Kleinste aanvalsoppervlak en geen pluginbeheer |
| Vastgelegde versie | `VERSION` en `MC_IMAGE_TAG` uit `.env`, geen `latest` | Reproduceerbaar en getest |
| EULA expliciet aanvaard | `EULA: "TRUE"` in de Compose-file | De opdracht vraagt een expliciete, lokale aanvaarding |
| Maximaal vijf spelers | `MAX_PLAYERS: 5` | Past bij de kleine lab-VM |
| Maximaal 2 GB heap | `MEMORY: 2G` | Heap blijft onder het containerlimiet |
| Containerlimiet 2,5 GB | `mem_limit: 2560m`, `memswap_limit: 2560m` | Geen swap bovenop het geheugenlimiet |
| Beperkte afstanden | `VIEW_DISTANCE: 8`, `SIMULATION_DISTANCE: 6` | Minder CPU en RAM per speler |
| `online-mode` aan | `ONLINE_MODE: "TRUE"` | Spelers authenticeren met een echt Minecraft-account |
| Whitelist aan | `ENABLE_WHITELIST` en `ENFORCE_WHITELIST` aan, lijst uit `.env` | Tweede, applicatiespecifieke controle naast de Tailscale-policy |
| RCON uit | `ENABLE_RCON: "FALSE"`, geen RCON-poort gepubliceerd | Geen beheerpoort op de server |
| Persistente wereld | benoemd volume `mc-data` op `/data` | De wereld overleeft herstart en herstel |
| Geen publieke port forwarding | poort 25565 alleen gebonden aan het LAN-adres en het Tailscale-adres van `game01` | Geen binding op alle interfaces |
| Geen privileged container | `no-new-privileges:true`, geen extra capabilities | Minimale rechten |

Ik koos `cpus: 1.5` zodat de server de twee vCPU's van `game01` niet volledig bezet en SSH, Tailscale en de latere kaartservice bereikbaar blijven. Een healthcheck met `mc-health` en `restart: unless-stopped` zorgen voor herstel na een crash of herstart van de VM.

## Verificatie (2026-12-08)

| Controle | Resultaat |
|---|---|
| Containerstatus | `Up (healthy)`, versie `1.21.11` |
| Poortbinding (`ss -tlnp`) | alleen `10.20.27.203:25565` en `100.78.172.19:25565`, geen `0.0.0.0` |
| Geheugen (`docker stats`) | 644 MiB van 2,5 GiB bij een lege server |
| Herstart van de container | wereld behouden (geen `creating new world`, `Done` in ongeveer 2 s) |
| Herstart van de VM | container kwam zelf terug, beide poortbindingen aanwezig, wereld behouden |
| `VPN-02` en `VPN-03` met de echte server | geslaagd, zie de [testmatrix](../../testing/acceptance-tests.md) |

## Alternatieven

- **Paper of een andere lichte variant.** Meer prestaties en instelbaarheid, maar de opdracht vraagt vanilla tenzij de docent een variant goedkeurt. Ik hou het bij vanilla.
- **Poort publiceren op alle interfaces (`25565:25565`).** Eenvoudiger, maar Docker opent dan de poort voor elke interface. Binden aan twee expliciete adressen volgt de opdracht (lokaal en via Tailscale) en voorkomt onbedoelde bereikbaarheid.
- **Whitelist in Git.** Handig, maar gebruikersnamen horen bij personen. Ik zet de lijst in `.env`.
- **Image vastpinnen op een digest.** Strikter, maar moeilijker te onderhouden. Ik gebruik een vaste tag.

## Gevolgen en aandachtspunten

- **Opstartvolgorde.** De poort is gebonden aan het Tailscale-adres. Als Docker start voordat `tailscaled` het adres heeft, kan de binding mislukken. Ik testte één herstart van de VM en zag geen probleem. Ik stelde geen vaste opstartvolgorde in. Dit staat als risico in het [risicoregister](../../testing/risk-register.md).
- **Geheugenbudget.** Het budget van `game01` is krap: 2,5 GB voor Minecraft, 256 MB voor de kaartwebcontainer en de rest voor het besturingssysteem. Ik meet het gebruik opnieuw met een verbonden speler.
- **Docker en de firewall.** Docker opent gepubliceerde poorten zelf in de firewall, dus een host-firewall beperkt dit niet. De binding aan twee expliciete adressen en de Tailscale-policy zijn de eigenlijke beperkingen (zie [`006`](006-docker-installeren-via-officiele-repository.md)).
- **Account voor `MC-01`.** Ik heb geen gelicentieerd Java Edition-account. Ik bespreek met de docent een tester of een protocoltest. Zonder echte login test ik de whitelist niet; `MC-01` blijft `BLOCKED`.
- **Open tests:** `MC-01`, `MC-02` (RCON niet bereikbaar) en een meting met een verbonden speler.