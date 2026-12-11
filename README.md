# PixelPeak Enterprise Lab

Integratieopdracht **Enterprise Networks** (PixelPeak Studios): een kleine, samenhangende enterprise-labomgeving op Proxmox met VPN-toegang, reverse proxy, centrale identiteit en een gamedienst. Deze repository bevat de configuratie, de documentatie, de tests en het procesdossier.

> Laatst bijgewerkt: 11/12/2026

---

## 1. Doel van het project

PixelPeak Studios heeft kantoormedewerkers, thuiswerkers, IT-beheerders en externe playtesters. Voor hen bouw ik vijf diensten, elk met een eigen toegangspad en beveiligingslaag:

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

Alle VM's draaien binnen één Proxmox-machine (volgens de opdracht max. 5 cores, 15 GB RAM, 75 GB opslag), zijn Debian-VM's met één VirtIO-netwerkkaart op bridge `vmbr0` en gebruiken masker `/16`. Op de host mat ik 11 GiB RAM zonder swap, minder dan de opdracht vermeldt. Ik volgde de voorgeschreven verdeling. Daarover meer in [`docs/architecture/resource-budget.md`](docs/architecture/resource-budget.md) en risico `R-08`.

| VM | Rol | Resources | LAN-IP |
|---|---|---|---|
| `edge01` | Filtering, Tailscale, interne DNS, Traefik | 1 vCPU, 1536 MiB, 10 GB | 10.20.27.201 |
| `media01` | Tailscale, Jellyfin, Authentik, PostgreSQL, adminapp, uitnodigingspagina | 2 vCPU, 5632 MiB, 28 GB | 10.20.27.202 |
| `game01` | Tailscale, Minecraft, wereldkaartservice | 2 vCPU, 3584 MiB, 12 GB | 10.20.27.203 |

Details: [`docs/network/ip-plan.md`](docs/network/ip-plan.md), [`proxmox/vm-inventory.md`](proxmox/vm-inventory.md) en [`docs/architecture/resource-budget.md`](docs/architecture/resource-budget.md).

### Hostnames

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
  testing/           acceptatietests, risicoregister, luisterpoort-inventaris, evidence/ (geredigeerd bewijs)
proxmox/             VM-inventaris, netwerkplan
edge01/              compose.yml (samenvoeging), traefik/, dns/
media01/             compose.yml (samenvoeging), authentik/, jellyfin/, adminapp/, join-page/, firewall/
game01/              compose.yml (samenvoeging), minecraft/, world-map/, firewall/
scripts/             hulpscripts (poortcontrole, status-ping, healthcheck)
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
| [`docs/testing/listening-ports.md`](docs/testing/listening-ports.md) | Luisterende poorten op de drie VM's, voor en na de installatie van Docker |

## 5. De omgeving opnieuw opbouwen

De volledige, stapsgewijze procedure staat in [`docs/operations/installation-runbook.md`](docs/operations/installation-runbook.md). In grote lijnen:

1. Drie Debian-VM's aanmaken in Proxmox volgens het resourcebudget.
2. Statisch IP instellen (masker `/16`), hostname, niet-rootgebruiker met `sudo`, updates en tijdsynchronisatie.
3. SSH met sleutels; wachtwoordlogin en root-login uitschakelen.
4. Tailscale installeren op elke VM met een eigen tag (`tag:edge`, `tag:media`, `tag:game`).
5. Docker Engine en Docker Compose installeren.
6. Per dienst `.env` aanmaken op basis van `.env.example` (de echte `.env` staat nooit in Git) en de diensten starten met `docker compose up -d`, per map of voor de hele VM met het `compose.yml` bovenaan `edge01/`, `media01/` of `game01/`.
7. De lab-CA en het servercertificaat voor Traefik aanmaken, de firewallregels (`firewall/`) activeren en Authentik en Jellyfin instellen via hun beheerinterface. Die stappen staan in het runbook.

Secrets staan **nooit** in deze repository. Zie sectie 9.

## 6. Teststrategie

Alle verplichte acceptatietests (`PVE-`, `SEC-`, `MGT-`, `VPN-`, `DNS-`, `PRX-`, `WEB-`, `JEL-`, `IAM-`, `MAP-`, `FAIL-`, `MC-`) staan in één testmatrix: [`docs/testing/acceptance-tests.md`](docs/testing/acceptance-tests.md). Per test noteer ik:

- datum en uitvoerder;
- precondities en gebruikte identiteit;
- concrete actie;
- verwacht en werkelijk resultaat;
- status `PASS`, `FAIL` of `BLOCKED`;
- geredigeerd bewijs en bij afwijkingen een verwijzing naar het incidentrapport of het risicoregister.

Negatieve tests (geweigerde toegang) voer ik even zorgvuldig uit als positieve.

**Stand op 2026-12-11:** alle verplichte tests staan op `PASS`, behalve `MC-01`. Daarvan slaagt het eerste deel (bereikbaarheid en serverantwoord via Tailscale). Inloggen en het whitelistgedrag zijn geblokkeerd, omdat ik geen gelicentieerd Minecraft Java-account heb. `IAM-06` en `PVE-01` slagen met de beperkingen die in de testmatrix staan.

## 7. Projectstatus

| Week | Mijlpaal | Status | Tag |
|---|---|---|---|
| 1 | Baseline en projectcharter | klaar (2026-12-03) | `week-01-baseline` |
| 2 | VM- en netwerkbasis | klaar (2026-12-04) | `week-02-vm-netwerk` |
| 3 | Securityarchitectuur | klaar (2026-12-10) | `week-03-securityarchitectuur` |
| 4 | Beheer en baselinebeveiliging | klaar (2026-12-10) | `week-04-beheer` |
| 5 | VPN-baseline | klaar (2026-12-08) | `week-05-vpn-baseline` |
| 6 | Directe game access | klaar (2026-12-08) | `week-06-game-access` |
| 7 | VPN-securityanalyse | klaar (2026-12-11) | `week-07-vpn-analyse` |
| 8 | Diensten via reverse proxy | klaar (2026-12-10) | `week-08-reverse-proxy` |
| 9 | Centrale identiteit | klaar (2026-12-09) | `week-09-identiteit` |
| 10 | Identity-aware toegang | klaar (2026-12-10) | `week-10-identity-aware` |
| 11 | Finale integratie | klaar (2026-12-11) | `week-11-integratie` |
| 12 | Verdediging | gepland (dinsdag 15/12/2026) | geen tag |

Ik werkte de mijlpalen niet in weekvolgorde af maar vooral parallel in december. Elke tag staat daarom op de commit waarin het resultaat van die mijlpaal compleet was, en ik plaatste de tags achteraf op 2026-12-11.

## 8. Secrets, privacy en veiligheid

Dit komt **nooit** in Git, screenshots of het dossier:

- wachtwoorden;
- Tailscale auth keys of loginlinks;
- Authentik-uitnodigingslinks of -tokens;
- OIDC client secrets, cookies of volledige tokens;
- TOTP-seeds, QR-codes of herstelcodes;
- ongeredigeerde publieke IP-adressen;
- mediabestanden, VM-images, Docker-volumes, databases of Minecraft-werelden.

Hoe ik dit afdwing:

- een volledige `.gitignore`;
- `.env.example` met lege of fictieve waarden, en lokale `.env`-bestanden buiten Git;
- testaccounts en testdata;
- geredigeerde logs en screenshots.

Belandt er toch een secret in Git, dan is verwijderen uit het laatste bestand onvoldoende: ik stop, meld het, trek het secret in, maak een nieuw aan en documenteer het incident zonder het secret te herhalen.

## 9. Werkafspraken

- **Solo-uitvoering:** ik voer de opdracht alleen uit. Er is geen tweede reviewer. Hoe ik dat compenseer, staat in [`005`](docs/architecture/decisions/005-solo-uitvoering-en-compensatie-voor-review.md).
- **Branches en pull requests:** technische wijzigingen maakte ik op een branch (`feat/…`) en voegde ik samen via een pull request (9 samengevoegde pull requests), die ik zelf nakeek. De documentatie- en testupdates van de laatste dagen commit ik rechtstreeks op `main`.
- **Commits:** per dienst of per test, met een bericht dat uitlegt wat er veranderde.
- **Opvolging:** taken, fouten, risico's en beslissingen houd ik niet in GitHub Issues bij maar in het procesdossier, het incidentrapport, het risicoregister en de testmatrix. Elk daarvan verwijst naar de commits en tests.
- **Tags:** elke mijlpaal uit sectie 7 heeft een Git-tag. Ik plaatste die tags achteraf op de commit waarin de mijlpaal klaar was.
- **Documentatie:** één levend dossier. Wijzigt de omgeving, dan werk ik de documentatie in dezelfde commit bij.

## 10. Bronnen en hergebruikt materiaal

| Bron | Gebruikt voor | Aangepast aan deze architectuur? |
|---|---|---|
| Officiële Tailscale-documentatie | Installatie, tags, grants en policytests | Ja: ik schreef eigen tags, groepen en grants voor drie nodes en testte ze met drie identiteiten ([`tailscale-policy.md`](docs/access/tailscale-policy.md)). |
| Officiële Docker-documentatie | Installatie van Docker Engine en Compose via de officiële repository | Ik volgde de installatiestappen ([`006`](docs/architecture/decisions/006-docker-installeren-via-officiele-repository.md)). De Compose-bestanden zijn van mij. |
| Officiële Authentik-documentatie en het `compose.yml` van versie 2026.11.0 | Basis voor `media01/authentik/compose.yaml` | Ja: aparte netwerken met een interne databasenetwerk, geen `docker.sock`, geheugen- en CPU-limieten en een poort die alleen op het LAN-adres luistert ([`011`](docs/architecture/decisions/011-authentik-op-media01.md)). |
| Plugin van een derde partij voor Jellyfin-SSO | Jellyfin heeft geen eigen OIDC-koppeling | Ik koppelde de plugin aan Authentik met groepsgebonden toegang ([`014`](docs/architecture/decisions/014-jellyfin-sso-met-authentik.md)). Het risico staat in het register (`R-03`). |
| Workshopmateriaal van het vak | Eerste opzet van Tailscale en de bereikbaarheidstests | Ja: ik werkte het uit met eigen tags, groepen en testidentiteiten. |
| `media01/adminapp/app.py` | Header-inspectie voor de adminapp | Aangeleverd bij de opdracht. Ik gebruik de code ongewijzigd en stel alleen de omgevingsvariabelen in via `compose.yaml` ([`015`](docs/architecture/decisions/015-adminapp-met-forward-auth.md)). |
| `media01/join-page/index.html` | Statische uitnodigingspagina | Aangeleverd bij de opdracht. Ik gebruik de pagina ongewijzigd; de container serveert ze alleen ([`016`](docs/architecture/decisions/016-firewall-op-backendpoorten-media01.md)). |

## 11. Eindvraag

> Waarom hebben de publieke uitnodigingspagina, Jellyfin, de groepsgebonden wereldkaart en Minecraft verschillende beveiligingslagen nodig, en hoe voorkomen we dat registratie, VPN-toegang, een reverse proxy of een geslaagde login onbedoeld te veel vertrouwen geeft?

Het onderbouwde antwoord staat in het afsluitende deel van het procesdossier: [sectie 10 van `process-log.md`](docs/operations/process-log.md#10-eindvraag-en-antwoord).