# PixelPeak Enterprise Lab

Integratieopdracht **Enterprise Networks** (PixelPeak Studios): een kleine, samenhangende enterprise-labomgeving op Proxmox met VPN-toegang, reverse proxy, centrale identiteit en een gamedienst. Deze repository bevat de configuratie, de documentatie, de tests en het procesdossier.

> Laatst bijgewerkt: `<11/12/2026>`

---

## 1. Doel van het project

PixelPeak Studios heeft kantoormedewerkers, thuiswerkers, IT-beheerders en externe playtesters. Voor hen bouwen we vier diensten, elk met een eigen toegangspad en beveiligingslaag:

| Dienst | Toegangspatroon |
|---|---|
| Jellyfin (media) | Tailscale → Traefik → Jellyfin, aanmelden via Authentik (OIDC) |
| Minecraft Java-server | Rechtstreeks op het lab-IP; extern via Tailscale met beperkte policy; whitelist als tweede controle |
| Adminpagina | Traefik + Authentik forward auth + IT-groep + TOTP |
| Uitnodigingspagina | Publiek binnen het labbereik, zonder login, via Traefik naar een statische backend |
| Wereldkaart | Traefik + forward auth + groep `pp-map-viewers`, backend op `game01` |

De centrale gedachte van het project: **netwerkbereikbaarheid, authenticatie, autorisatie en applicatiespecifieke toegang zijn vier verschillende lagen.** Een gebruiker die ergens kan verbinden, mag niet automatisch overal binnen, en een geslaagde login betekent niet dat elke dienst gebruikt mag worden.


## 2. Architectuur in het kort

```text
                    Tailscale (externe toegang)
                              |
 lokaal labnet ---------+     |
                        v     v
                   +--------------+
                   |    edge01    |  Traefik, interne DNS, Tailscale
                   +------+-------+
              HTTP-routes |            \
              +-----------+             +-----------+
              v                                      v
      +---------------+                      +--------------+
      |    media01    |                      |    game01    |
      | Jellyfin      |                      | Minecraft    |
      | Authentik     |                      | Wereldkaart  |
      | PostgreSQL    |                      | Tailscale    |
      | Adminapp      |                      +--------------+
      | Join-pagina   |                             ^
      | Tailscale     |                             | TCP/25565
      +---------------+              spelers via Tailscale of lokaal
```

Een uitgebreider schema met zones en trust boundaries staat in [`docs/architecture/overview.md`](docs/architecture/overview.md).

### Virtuele machines

Alle VM's draaien binnen één Proxmox-machine (max. 5 cores, 15 GB RAM, 75 GB opslag), zijn Debian-VM's met één VirtIO-netwerkkaart op bridge `vmbr0` en gebruiken masker `/16`.

| VM | Rol | Resources | LAN-IP |
|---|---|---|---|
| `edge01` | Filtering, Tailscale, interne DNS, Traefik | 1 vCPU, 1536 MiB, 10 GB | 10.20.27.201 |
| `media01` | Tailscale, Jellyfin, Authentik, PostgreSQL, adminapp, uitnodigingspagina | 2 vCPU, 5632 MiB, 28 GB | 10.20.27.202 |
| `game01` | Tailscale, Minecraft, wereldkaartservice | 2 vCPU, 3584 MiB, 12 GB | 10.20.27.203 |

Details: [`docs/network/ip-plan.md`](docs/network/ip-plan.md), [`proxmox/vm-inventory.md`](proxmox/vm-inventory.md) en [`docs/architecture/resource-budget.md`](docs/architecture/resource-budget.md).

### Hostnames (voorzien)

| Hostname | Dienst |
|---|---|
| `jellyfin.pixelpeak.test` | Jellyfin |
| `auth.pixelpeak.test` | Authentik |
| `admin.pixelpeak.test` | Adminapp |
| `join.pixelpeak.test` | Uitnodigingspagina |
| `map.pixelpeak.test` | Wereldkaart |

### Authentik-groepen

`pp-pending-players`, `pp-playtesters`, `pp-map-viewers`, `pp-media-users`, `pp-it-admins`. Lidmaatschap van één groep geeft alleen de rechten die bij die groep horen. Minecraft-netwerktoegang volgt uit de Tailscale-groep en niet uit Authentik.

## 3. Structuur van de repository

```text
README.md
docs/
  architecture/      overzicht, resourcebudget, beslissingen (decisions/)
  network/           IP-plan, zones en toegangsregelmatrix
  access/            Tailscale-policy, reverse proxy, identity-matrix, enrollment-lifecycle
  operations/        installatierunbook, procesdossier, incidentrapport
  testing/           acceptatietests, risicoregister
proxmox/             VM-inventaris, netwerkplan
edge01/              compose.yml, Traefik- en DNS-configuratie
media01/             compose.yml, Authentik, adminapp, uitnodigingspagina
game01/              compose.yml, Minecraft, wereldkaart
scripts/             hulpscripts
.env.example         voorbeeld van omgevingsvariabelen (zonder echte waarden)
.gitignore
```

## 4. Documentatie-index

| Document | Inhoud |
|---|---|
| [`docs/architecture/overview.md`](docs/architecture/overview.md) | Overkoepelend architectuurschema en trust boundaries |
| [`docs/architecture/resource-budget.md`](docs/architecture/resource-budget.md) | Verdeling van CPU, RAM en opslag met motivatie |
| [`docs/architecture/decisions/`](docs/architecture/decisions/) | Beslissingsnotities (context, keuze, alternatieven, gevolgen) |
| [`docs/network/ip-plan.md`](docs/network/ip-plan.md) | Adressen, masker, gateway, DNS en controle op conflicten |
| [`docs/network/zones-access-matrix.md`](docs/network/zones-access-matrix.md) | Zones en toegangsregelmatrix (min. 12 verkeersstromen) |
| [`docs/access/tailscale-policy.md`](docs/access/tailscale-policy.md) | Tags, groepen, policy en Split DNS |
| [`docs/access/reverse-proxy.md`](docs/access/reverse-proxy.md) | Traefik-routes, entrypoints en middleware |
| [`docs/access/identity-access-matrix.md`](docs/access/identity-access-matrix.md) | Wie mag waar, per Authentik-groep |
| [`docs/access/enrollment-lifecycle.md`](docs/access/enrollment-lifecycle.md) | Uitgenodigd → pending → goedgekeurd → gedeactiveerd |
| [`docs/operations/installation-runbook.md`](docs/operations/installation-runbook.md) | Reproduceerbare installatiestappen |
| [`docs/operations/process-log.md`](docs/operations/process-log.md) | Procesdossier: keuzes, fouten, bijsturingen |
| [`docs/operations/incident-report.md`](docs/operations/incident-report.md) | Incidentrapport over meerdere lagen |
| [`docs/testing/acceptance-tests.md`](docs/testing/acceptance-tests.md) | Testmatrix met context, resultaat en bewijs |
| [`docs/testing/risk-register.md`](docs/testing/risk-register.md) | Resterende risico's en verbetervoorstellen |

## 5. De omgeving opnieuw opbouwen

De volledige, stapsgewijze procedure staat in [`docs/operations/installation-runbook.md`](docs/operations/installation-runbook.md). In grote lijnen:

1. Drie Debian-VM's aanmaken in Proxmox volgens het resourcebudget.
2. Statisch IP instellen (masker `/16`), hostname, niet-rootgebruiker met `sudo`, updates en tijdsynchronisatie.
3. SSH met sleutels; wachtwoordlogin en root-login uitschakelen.
4. Tailscale installeren op elke VM met een eigen tag (`tag:edge`, `tag:media`, `tag:game`).
5. Docker Engine en Docker Compose installeren.
6. Per VM `.env` aanmaken op basis van `.env.example` en de diensten starten met `docker compose up -d`.

Secrets staan **nooit** in deze repository. Zie sectie 9.

## 6. Teststrategie

Alle verplichte acceptatietests (`PVE-`, `SEC-`, `MGT-`, `VPN-`, `DNS-`, `PRX-`, `WEB-`, `JEL-`, `IAM-`, `MAP-`, `FAIL-`, `MC-`) staan in één testmatrix: [`docs/testing/acceptance-tests.md`](docs/testing/acceptance-tests.md). Per test noteren we:

- datum en uitvoerder;
- precondities en gebruikte identiteit;
- concrete actie;
- verwacht en werkelijk resultaat;
- status `PASS`, `FAIL` of `BLOCKED`;
- geredigeerd bewijs en een verwijzing naar een issue bij afwijkingen.

Negatieve tests (geweigerde toegang) worden even zorgvuldig uitgevoerd als positieve.

## 7. Projectstatus

| Week | Mijlpaal | Status | Tag |
|---|---|---|---|
| 1 | Baseline en projectcharter | `<…>` | `<…>` |
| 2 | VM- en netwerkbasis | `<…>` | `<…>` |
| 3 | Securityarchitectuur | `<…>` | `<…>` |
| 4 | Beheer en baselinebeveiliging | `<…>` | `<…>` |
| 5 | VPN-baseline | `<…>` | `<…>` |
| 6 | Directe game access | `<…>` | `<…>` |
| 7 | VPN-securityanalyse | `<…>` | `<…>` |
| 8 | Diensten via reverse proxy | `<…>` | `<…>` |
| 9 | Centrale identiteit | `<…>` | `<…>` |
| 10 | Identity-aware toegang | `<…>` | `<…>` |
| 11 | Finale integratie | `<…>` | `<…>` |
| 12 | Verdediging | `<…>` | `<…>` |

Gebruik hier een korte statusaanduiding (bijvoorbeeld *klaar*, *bezig*, *gepland*) en verwijs naar de Git-tag van de mijlpaal.

## 8. Secrets, privacy en veiligheid

Dit komt **nooit** in Git, screenshots of het dossier:

- wachtwoorden;
- Tailscale auth keys of loginlinks;
- Authentik-uitnodigingslinks of -tokens;
- OIDC client secrets, cookies of volledige tokens;
- TOTP-seeds, QR-codes of herstelcodes;
- ongeredigeerde publieke IP-adressen;
- mediabestanden, VM-images, Docker-volumes, databases of Minecraft-werelden.

Hoe we dit afdwingen:

- een volledige `.gitignore`;
- `.env.example` met lege of fictieve waarden, en lokale `.env`-bestanden buiten Git;
- testaccounts en testdata;
- geredigeerde logs en screenshots.

Belandt er toch een secret in Git, dan is verwijderen uit het laatste bestand onvoldoende: we stoppen, melden het, trekken het secret in, maken een nieuw aan en documenteren het incident zonder het secret te herhalen.

## 9. Werkafspraken

- **Branches en pull requests:** wijzigingen gaan via een branch (`docs/…`, `feat/…`, `fix/…`) en een pull request die een ander teamlid goedkeurt voor het naar `main` gaat.
- **Commits:** klein en betekenisvol, met een bericht dat uitlegt wat en waarom.
- **Issues:** taken, fouten, risico's en beslissingen worden als issue bijgehouden en in het procesdossier en de testmatrix aangehaald.
- **Tags:** elke weekmijlpaal eindigt met een Git-tag.
- **Documentatie:** één levend dossier. Wijzigt de omgeving, dan wordt de documentatie in dezelfde pull request bijgewerkt.

## 10. Bronnen en hergebruikt materiaal

| Bron | Gebruikt voor | Aangepast aan deze architectuur? |
|---|---|---|
| Officiële Tailscale-documentatie | Installatie en policy | `<…>` |
| Officiële Docker-documentatie | Installatie van Engine en Compose | `<…>` |
| Workshopmateriaal van het vak | `<…>` | `<…>` |
| `media01/adminapp/app.py` | Header-inspectie voor de adminapp | `<…>` |
| `media01/join-page/index.html` | Statische uitnodigingspagina | `<…>` |

Vermeld hier duidelijk wat is hergebruikt, wat is aangepast en hoe het werkt, zoals de opdracht vraagt.

## 11. Eindvraag

> Waarom hebben de publieke uitnodigingspagina, Jellyfin, de groepsgebonden wereldkaart en Minecraft verschillende beveiligingslagen nodig, en hoe voorkomen we dat registratie, VPN-toegang, een reverse proxy of een geslaagde login onbedoeld te veel vertrouwen geeft?

Het onderbouwde antwoord komt in het afsluitende deel van het procesdossier (`docs/operations/process-log.md`).