# Procesdossier

Dit document beschrijft hoe ik het PixelPeak-lab opbouwde: in welke volgorde, welke keuzes ik maakte, wat er misliep en hoe ik bijstuurde. Het koppelt die keuzes aan de beslissingsnotities, de tests, de commits en het incidentrapport, zodat een lezer elke bewering kan natrekken. Ik voerde de opdracht alleen uit (zie [`005`](../architecture/decisions/005-solo-uitvoering-en-compensatie-voor-review.md)).

> Laatst bijgewerkt: 2026-12-11

## 1. Werkwijze

- **Alleen uitgevoerd.** De opdracht gaat uit van een team van drie. Ik deed alle onderdelen zelf: Proxmox en VM's, netwerk en Tailscale, Docker, Traefik, Authentik, Jellyfin, Minecraft, de kaart, de tests en de documentatie. Omdat een tweede reviewer ontbreekt, compenseer ik dat volgens [`005`](../architecture/decisions/005-solo-uitvoering-en-compensatie-voor-review.md): elke technische wijziging gaat via een branch en een pull request, met een vaste checklist (geen secrets, test uitgevoerd, documentatie bijgewerkt).
- **Branches en pull requests.** Op GitHub staan negen gesloten (samengevoegde) pull requests. Ik beoordeelde ze zelf, dus ze tonen de werkwijze maar vervangen geen onafhankelijke review. Documentatie en tests uit de laatste dagen (11 december) zette ik rechtstreeks op `main`.
- **Geen GitHub Issues.** Ik gebruikte geen Issues. De opvolging van open punten staat in plaats daarvan in drie documenten: het [`risicoregister`](../testing/risk-register.md) (risico's en hun status), de [`testmatrix`](../testing/acceptance-tests.md) (wat geslaagd, mislukt of geblokkeerd is) en de lijst met resterende beperkingen in het [`architectuuroverzicht`](../architecture/overview.md).
- **Tags per mijlpaal.** Ik plaatste de Git-tags achteraf, op 2026-12-11, op de commit waarin het resultaat van elke mijlpaal voor het eerst compleet was (zie sectie 3).
- **Eén notitie per beslissing.** Zie [`decisions/overview.md`](../architecture/decisions/overview.md).
- **Geheimen.** `.env` blijft buiten Git, alleen `.env.example` staat in de repository. Screenshots controleerde ik op wachtwoorden, tokens, persoonlijke e-mailadressen en publieke IP-adressen voor ik ze opsloeg.

## 2. Tijdlijn

| Datum | Wat ik deed | Notities en tests |
|---|---|---|
| 2026-11-27 | Eerste VM's in Proxmox; `media01` eerst als kloon, daarna verwijderd en vers geïnstalleerd; statische IP's | [`001`](../architecture/decisions/001-vers-installeren-in-plaats-van-klonen.md), [`002`](../architecture/decisions/002-statisch-ip-via-networkmanager.md); inventaris van luisterende poorten "voor" |
| 2026-11-28 | SSH met sleutels, Tailscale op de drie VM's met tags, solo-werkwijze vastgelegd | [`003`](../architecture/decisions/003-ssh-met-sleutels-en-hardening.md), [`004`](../architecture/decisions/004-tailscale-per-vm-met-tags.md), [`005`](../architecture/decisions/005-solo-uitvoering-en-compensatie-voor-review.md); `MGT-01` |
| 2026-12-04 tot 2026-12-07 | Geen werk mogelijk: op vrijdagavond sloot ik per vergissing de hele Proxmox-omgeving af (zie sectie 6). Op maandag 7 december herstartte de docent de omgeving na mijn mail. | Verklaart de onderbreking in de tijdlijn |
| 2026-12-07 | Docker Engine en Compose; Tailscale-policy met groepen en grants; netwerktests | [`006`](../architecture/decisions/006-docker-installeren-via-officiele-repository.md); `VPN-02`, `VPN-04`; inventaris "na" |
| 2026-12-08 | Minecraft op `game01`; interne DNS met Split DNS; Traefik met testbackend | [`007`](../architecture/decisions/007-minecraft-server-configuratie.md), [`008`](../architecture/decisions/008-interne-dns-met-split-dns.md), [`009`](../architecture/decisions/009-traefik-als-reverse-proxy.md); `VPN-02`, `VPN-03`, `MC-02`, `DNS-01` |
| 2026-12-09 | Jellyfin, Authentik, enrollment, lab-CA, Jellyfin-SSO, adminapp met forward auth | [`010`](../architecture/decisions/010-jellyfin-op-media01.md) t.e.m. [`015`](../architecture/decisions/015-adminapp-met-forward-auth.md); `IAM-01` t.e.m. `IAM-04`, `JEL-01`, `JEL-02` |
| 2026-12-10 | Firewallregels op de backendpoorten; wereldkaart op `game01`; toegangstests; incident met `media01`; levenscyclus van gebruikers | [`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md), [`017`](../architecture/decisions/017-wereldkaart-op-game01.md); `PRX-02`, `PRX-03`, `WEB-01`, `WEB-02`, `MAP-01` t.e.m. `MAP-03`, `FAIL-01`, `IAM-05`, `IAM-06`, `VPN-01`, `VPN-04`, `SEC-02`; [`incident-report.md`](incident-report.md) |
| 2026-12-11 | Metingen van geheugen, schijf en CPU; WebSocket en direct play; herstarttest van Compose; padanalyse van Tailscale; ARP-controle van het IP-plan; gebundelde `compose.yml` per VM; `healthcheck.sh` en `mc-status.py`; README, tags en dit dossier | `PRX-01` (onderdelen 9 en 10), `PVE-01`, `PVE-02`, `MC-01` deel 1 |

## 3. Mijlpalen, tags en commits

De tags wijzen naar de commit waarin het resultaat van de mijlpaal voor het eerst compleet was. De volgorde van de weken volgde niet altijd mijn werkvolgorde. Bijvoorbeeld de Tailscale-analyse (week 7) rondde ik af nadat de reverse proxy al stond.

| Mijlpaal | Tag | Commit | Inhoud |
|---|---|---|---|
| Week 1 | `week-01-baseline` | `b4e5638` | Baseline en projectcharter |
| Week 2 | `week-02-vm-netwerk` | `03f669f` | VM's en netwerkbasis |
| Week 3 | `week-03-securityarchitectuur` | `db852fe` | Securityarchitectuur |
| Week 4 | `week-04-beheer` | `bcd11e0` | Beheer en baselinebeveiliging |
| Week 5 | `week-05-vpn-baseline` | `c31d909` | VPN-baseline |
| Week 6 | `week-06-game-access` | `0ee20e0` | Directe game access |
| Week 7 | `week-07-vpn-analyse` | `b0567b2` | VPN-securityanalyse |
| Week 8 | `week-08-reverse-proxy` | `6684f5b` | Diensten via reverse proxy |
| Week 9 | `week-09-identiteit` | `feb0ba0` | Centrale identiteit |
| Week 10 | `week-10-identity-aware` | `d37bb78` | Identity-aware toegang |
| Week 11 | `week-11-integratie` | laatste commit vóór indienen | Finale integratie |

Een volledige lijst van alle commits met datum en boodschap toont `git log --oneline --decorate`. De commits waarin een beslissingsnotitie voor het eerst staat, vind je met:

```bash
git log --follow --format="%h %ad %s" --date=short -- docs/architecture/decisions/<bestand>.md
```

## 4. Van keuze naar bewijs

Per belangrijke keuze: de notitie waarin ik haar uitleg, de test die haar bevestigt en waar het resultaat staat. Het bewijs (screenshots) staat in [`../testing/evidence/`](../testing/evidence/).

| Keuze | Notitie | Test | Bewijs |
|---|---|---|---|
| Alleen Traefik is de ingang voor het web | [`009`](../architecture/decisions/009-traefik-als-reverse-proxy.md) | `PRX-01` | WebSocket `101` en direct play (`prx01-websocket-101.png`, `prx01-direct-play.png`) |
| Backends alleen bereikbaar vanaf `edge01` | [`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md), [`017`](../architecture/decisions/017-wereldkaart-op-game01.md) | `PRX-02`, `PRX-03`, `WEB-02`, `MAP-03` | Metingen voor en na de regel in de notities |
| Jellyfin via SSO met Authentik | [`014`](../architecture/decisions/014-jellyfin-sso-met-authentik.md) | `JEL-01`, `JEL-02` | [`acceptance-tests.md`](../testing/acceptance-tests.md), sectie 3f |
| Adminapp met TOTP als step-up | [`015`](../architecture/decisions/015-adminapp-met-forward-auth.md) | `IAM-01`, `IAM-02` | [`acceptance-tests.md`](../testing/acceptance-tests.md), secties 3g en 3h |
| Wereldkaart alleen voor `pp-map-viewers` | [`017`](../architecture/decisions/017-wereldkaart-op-game01.md) | `MAP-01`, `MAP-02`, `MAP-03` | `map01-kaart-pp-test-map.png`, `map02-*.png` |
| Gelaagde toegang: Tailscale plus Authentik | [`004`](../architecture/decisions/004-tailscale-per-vm-met-tags.md), [`014`](../architecture/decisions/014-jellyfin-sso-met-authentik.md) | `VPN-04`, `SEC-02` | `vpn04-authentik-deel-geweigerd.png`, `sec02-playtester-geen-beheer.png` |
| Dichtgaan bij uitval van Authentik | [`015`](../architecture/decisions/015-adminapp-met-forward-auth.md), [`017`](../architecture/decisions/017-wereldkaart-op-game01.md) | `FAIL-01` | `fail01-kaart-500-*.png` |
| Offboarden in twee stappen | [`enrollment-lifecycle.md`](../access/enrollment-lifecycle.md) | `IAM-06` | `iam06-3c`, `iam06-3d`, `iam06-3e` |
| Herstart van Compose zonder dataverlies | [`resource-budget.md`](../architecture/resource-budget.md) | `PVE-02` | [`acceptance-tests.md`](../testing/acceptance-tests.md), sectie 3m |
| Geheugenbudget en limieten | [`resource-budget.md`](../architecture/resource-budget.md) | `PVE-01` | Metingen in het budget en in sectie 3l |

## 5. Eerste commit per beslissingsnotitie (stand van 2026-12-11)

| Notitie | Eerste commit |
|---|---|
| `003`, `004`, `007` | `5975c97` (2026-12-09) |
| `009` | `b4be099` |
| `011` | `5be36b3` |
| `015` | `48b1113` |
| `017` | `db852fe` (2026-12-10) |

Voor de andere notities geeft het commando in sectie 3 de eerste commit.

## 6. Bijsturingen en wat ik ervan leerde

| Wat er gebeurde | Hoe ik het merkte | Wat ik deed | Waar |
|---|---|---|---|
| **Gateway fout.** Mijn eerste poging met `10.20.27.1` gaf geen internet. | `ping` naar het internet mislukte. | Ik gebruikte de door de docent opgegeven labgateway `10.20.0.1`. | [`installation-runbook.md`](installation-runbook.md), sectie 4 |
| **Kloon van `media01`.** Een kloon erft schijfgrootte, IP, machine-ID en SSH-hostsleutels. | De kloon erfde de schijf van 10 GB, terwijl `media01` 28 GB nodig had. Vergroten vraagt een aanpassing van partitie en bestandssysteem. | Ik verwijderde de kloon en installeerde vers. | [`001`](../architecture/decisions/001-vers-installeren-in-plaats-van-klonen.md) |
| **Proxmox-omgeving per vergissing afgesloten.** Op vrijdagavond 4 december zocht ik de hostnaam van `edge01` op en gaf daarna een `shutdown` in de verkeerde omgeving. Ik dacht dat ik `edge01` afsloot, maar ik legde de volledige Proxmox-omgeving stil. | Ik kon de VM's het hele weekend niet meer bereiken, en ook `https://10.20.27.11:8006` (de Proxmox-webinterface) niet, hoewel NetBird aanstond. | Ik mailde de docent dat ik de VM's en de webinterface niet meer bereikte. Op maandag 7 december herstartte de docent de omgeving. Daarna werkte ik verder. | Sectie 7 |
| **Eerste firewallregel dekte twee poorten.** | Bij het herlezen van de opdracht (`PRX-02`, `PRX-03`). | Ik breidde het script uit naar `8080`, `8081`, `8096` en `9000` voor ik het installeerde. | [`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md) |
| **Jellyfin weigerde het certificaat van Traefik.** | Logs met `RemoteCertificateNameMismatch` en `RemoteCertificateChainErrors`. | Ik maakte een eigen lab-CA en een certificaat met alle namen. | [`013`](../architecture/decisions/013-lab-ca-en-certificaten.md) |
| **De SSO-plugin bewaarde zijn instellingen niet.** `Provider does not exist`. | De fout in Jellyfin. | Ik vond `Enabled` en `EnableAuthorization` op `false` in `SSO-Auth.xml` en zette ze opnieuw aan. | [`014`](../architecture/decisions/014-jellyfin-sso-met-authentik.md) |
| **`Not Found` op de adminapp.** De provider bestond, de applicatie niet. | De melding op `admin.pixelpeak.test`. | Ik maakte de applicatie met de bestaande provider en de groepsbinding. | [`015`](../architecture/decisions/015-adminapp-met-forward-auth.md) |
| **Backends rechtstreeks bereikbaar vanaf `game01`.** | Meting: `200`, `200`, `302`, `302` op de vier poorten. | Firewallregel in `DOCKER-USER`, daarna gemeten met `000` vanaf `game01`. | [`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md) |
| **Kaart toonde bijna niets.** De wereld was nooit verkend. | De eerste generatie vond één chunk. | Ik liet de server met `forceload` 8×8 chunks genereren en hief dat weer op. | [`017`](../architecture/decisions/017-wereldkaart-op-game01.md) |
| **`media01` viel uit.** De host beëindigde het proces van de VM (OOM). | `ssh` en `ping` liepen vast, Tailscale toonde de VM offline. | Ik startte de VM, zocht de oorzaak in de syslog van de host en documenteerde het incident. De host heeft 11 GiB en geen swap, de opdracht noemt 15 GB. | [`incident-report.md`](incident-report.md), risico `R-08` |
| **Jellyfin-sessie bleef na deactiveren actief.** | Test `IAM-06`: bestaande sessie bleef werken. | Ik nam het verwijderen van het apparaat in Jellyfin op als tweede offboardingsstap. | [`enrollment-lifecycle.md`](../access/enrollment-lifecycle.md) |
| **Persoonlijke e-mailadressen in de geschiedenis.** Twee eerdere versies van het Tailscale-policybestand (commits `2e44f71` en `8b19f12`) bevatten de e-mailadressen van twee testaccounts. | Bij een controle van de Git-geschiedenis vóór het indienen (`git log --all -S`). | De adressen staan niet meer in de huidige versie. Het zijn geen geheimen: er stond geen wachtwoord, sleutel of token bij. Ik herschreef de geschiedenis niet, want dat zou alle commit-hashes, tags en pull requests ongeldig maken. Ik leg het hier vast als bewuste afweging. Elke commit toont bovendien mijn auteursadres. | Dit dossier |
| **Token zichtbaar in een screenshot.** De WebSocket-URL bevat `api_key=…`. | Bij het controleren van het screenshot. | Ik sloeg dat screenshot niet op, verkleinde de kolom en maakte een nieuw. Daarna verwijderde ik het apparaat in Jellyfin, waardoor het token ongeldig werd. | [`acceptance-tests.md`](../testing/acceptance-tests.md), sectie 3l |

## 7. Wat ik anders zou doen

- **Het geheugen van de host meten vóór ik de VM's toewijs.** Ik volgde de voorgeschreven toewijzing van 10,5 GiB en ontdekte pas na het incident dat de host maar 11 GiB heeft.
- **De Minecraft-licentie vroeger regelen.** Zonder gelicentieerd Java-account blijft `MC-01` deel 2 geblokkeerd: ik kan wel de bereikbaarheid van de poort bewijzen, niet de werking van de whitelist met een echte speler.
- **Bewaking toevoegen.** Ik merkte de uitval van `media01` pas rond 11:10, terwijl de laatste logregel van 10:32 was. Een eenvoudige controle met melding had dat vroeger getoond. Nu bestaat alleen `healthcheck.sh`, dat ik handmatig draai.
- **Eerst controleren op welke machine ik zit voor ik iets afsluit.** Op vrijdagavond 4 december legde ik per vergissing de volledige Proxmox-omgeving stil in plaats van alleen `edge01`. Ik verloor daardoor het weekend, tot de docent op maandag 7 december de omgeving herstartte na mijn mail. Voortaan lees ik eerst de hostnaam en de prompt en gebruik ik een herstart of afsluiting van de VM zelf (`sudo shutdown` binnen de VM) en niet het commando op de host. Omdat ik de omgeving niet zelf kon herstarten, hing ik af van de docent. Ik zou vooraf vragen hoe ik snel hulp krijg als de host uitvalt.
- **Tags en pull requests vanaf het begin per mijlpaal.** Ik plaatste de tags achteraf en werkte de laatste dagen deels rechtstreeks op `main`. Per mijlpaal een tag en een pull request had het koppelen van keuzes aan commits eenvoudiger gemaakt.

## 8. Mijn bijdrage

Ik voerde alle onderdelen van de opdracht alleen uit: de installatie en configuratie van de drie VM's, de netwerk- en Tailscale-instellingen, alle diensten, de tests en metingen, het incidentonderzoek en de documentatie. Alle opdrachten die in het dossier staan, voerde ik zelf uit op mijn eigen omgeving, en alle meetresultaten komen uit die omgeving.

Bij de uitleg van stappen, het nalezen van configuratie en het opstellen en verbeteren van documentatie gebruikte ik Claude van Anthropic als hulpmiddel. Ik voerde de voorgestelde commando's zelf uit, controleerde de uitvoer en nam niets over waarvan ik het resultaat niet zelf had gemeten. Het aangeleverde `app.py` en `index.html` paste ik niet aan.

## 9. Bronnen

De bronnen en hun gebruik staan in het README, sectie 10.

## 10. Eindvraag en antwoord

> Waarom hebben de publieke uitnodigingspagina, Jellyfin, de groepsgebonden wereldkaart en Minecraft verschillende beveiligingslagen nodig, en hoe voorkomen we dat registratie, VPN-toegang, een reverse proxy of een geslaagde login onbedoeld te veel vertrouwen geeft?

### 10.1 Kort antwoord

De vier diensten verschillen in wie ze moeten bereiken, wat er misgaat als de verkeerde persoon ze bereikt en welk protocol ze spreken. De beveiliging volgt dat verschil. Een uitnodigingspagina zonder login heeft andere lagen nodig dan een beheertool of een spelserver. Ik voorkom te veel vertrouwen door elke laag maar één ding te laten bewijzen en de volgende laag nooit te laten overslaan: het netwerk bewijst alleen dat je een pad hebt, Authentik bewijst wie je bent en of je in de juiste groep zit, en de backend vertrouwt alleen Traefik. Geen enkele laag mag de taak van een andere laag overnemen.

### 10.2 Waarom de vier diensten andere lagen krijgen

| Dienst | Wat er op het spel staat | Lagen die ik koos | Waarom niet meer of minder |
|---|---|---|---|
| Uitnodigingspagina (`join.pixelpeak.test`) | Niets gevoeligs: de pagina is statisch en toont alleen de weg naar de registratie. | Tailscale-toegang tot `edge01`, Traefik met beveiligingsheaders, backend `8081` alleen bereikbaar vanaf `edge01` (`WEB-01`, `WEB-02`). Geen login. | Een login zou de pagina onbruikbaar maken voor wie nog geen account heeft. Het risico zit in de registratie zelf, niet in de pagina (zie 10.3). |
| Jellyfin | Inhoud en accounts van gebruikers. | Tailscale (gast bereikt alleen `edge01:443`), Traefik, Authentik-SSO met een applicatiebinding op `pp-media-users` en `pp-it-admins`, en backend `8096` dicht voor alles behalve `edge01` (`VPN-01`, `JEL-01`, `JEL-02`, `PRX-02`). | Een tailnetlid mag het pad hebben zonder de inhoud te mogen zien. Daarom is een tweede, aparte controle nodig. |
| Wereldkaart (`map.pixelpeak.test`) | Informatie over de wereld, bedoeld voor een kleine groep. | Zoals Jellyfin, maar met forward auth in Traefik, een binding op alleen `pp-map-viewers` en verwijdering van zelf meegestuurde identiteitsheaders. Backend `8090` alleen vanaf `edge01` (`MAP-01`, `MAP-02`, `MAP-03`). | De kaart heeft zelf geen login. Alles wat de toegang bepaalt, moet dus vóór de applicatie zitten. |
| Minecraft | Een spelserver die ik niet kan laten praten met Authentik: het is geen HTTP. | Tailscale-regel alleen voor de Minecraft-groep naar `game01:25565`, online-mode (de server vraagt een versleutelde login), whitelist, RCON op drie plaatsen dicht (`VPN-02`, `VPN-03`, `MC-02`, `MC-01` deel 1). | Traefik en SSO helpen hier niet. Het netwerk en de eigen toegangslijst van de server zijn de enige lagen die passen. |

### 10.3 Waar vertrouwen onbedoeld te groot kan worden, en wat ik ertegen deed

1. **Registratie is geen toegang.** Wie zich via een uitnodiging registreert, komt alleen in `pp-pending-players`. Die groep is aan geen enkele toepassing gebonden. De uitnodiging is eenmalig en vervalt (`IAM-03`, `IAM-04`). Een geregistreerde gebruiker kreeg bij Jellyfin en Authentik-beheer `Toestemming geweigerd` (`JEL-02`, `SEC-02`, `IAM-05`). Pas wanneer een beheerder de gebruiker goedkeurt en aan een groep toevoegt, krijgt die gebruiker rechten.
2. **VPN-toegang is geen toegang tot de toepassing.** Tailscale bewijst dat een apparaat een pad heeft, niet dat de gebruiker iets mag. Een gast die alleen `edge01` ziet, bereikt `media01` en `game01` niet (`SEC-01`, `VPN-04` netwerkdeel). Komt hij wel bij Jellyfin of de kaart, dan houdt Authentik hem tegen als de groep ontbreekt (`VPN-04` Authentik-deel). De Tailscale-regels staan op tags, niet op adressen of personen ([`tailscale-policy.md`](../access/tailscale-policy.md)).
3. **Een reverse proxy is geen veiligheidsgrens als de achterkant open staat.** Als iemand op het labnetwerk rechtstreeks `media01:8096` of `game01:8090` aanspreekt, helpt de login op Traefik niet. Daarom staan de backendpoorten dicht voor alles behalve `edge01`. Docker omzeilt de gewone firewall, dus plaatste ik de regels in `DOCKER-USER` ([`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md); `PRX-02`, `PRX-03`, `WEB-02`, `MAP-03`). Traefik verwijdert ook identiteitsheaders die de client zelf meestuurt, zodat niemand zich kan voordoen als beheerder (`IAM-02`). Het dashboard staat uit.
4. **Een geslaagde login is geen autorisatie.** Inloggen bewijst wie je bent, niet wat je mag. Elke toepassing heeft daarom een eigen binding op een groep: Jellyfin op twee groepen, de kaart alleen op `pp-map-viewers`, de adminapp alleen op `pp-it-admins` met TOTP als extra stap (`IAM-01`). Een beheerder krijgt de kaart dus niet automatisch: `pp-test-it` kreeg daar `Toestemming geweigerd`. Dat is least privilege (`IAM-05`).

### 10.4 Principes die hieruit volgen

- **Eén taak per laag.** Netwerk: pad. Authentik: identiteit en groep. Traefik: routering en headers. Backend: alleen Traefik toelaten.
- **Weigeren als standaard.** Nieuwe gebruikers krijgen geen rechten, nieuwe poorten zijn dicht, onbekende hosts geven `404`.
- **Elke laag apart testen.** Ik test steeds met een identiteit die de ene laag wel en de volgende niet doorstaat, zodat ik zie welke laag weigert.
- **Uitval mag niet openen.** Bij uitval van Authentik falen de kaart en de adminapp en mislukt een nieuwe Jellyfin-login (`FAIL-01`).

### 10.5 Wat dit niet oplost

- Een bestaande Jellyfin-sessie blijft werken als Authentik uitvalt of als ik een gebruiker offboard (`FAIL-01`, `IAM-06`).
- SSH staat op elke interface open en valt buiten `DOCKER-USER` (flow F23); `avahi` luistert onnodig (`R-09`).
- Authentik draait op één VM: eigen uitval blokkeert nieuwe logins. Bij het geheugenincident van 2026-12-10 gebeurde dat ca. een uur (`R-08`).
- Minecraft: ik bewees de bereikbaarheid en online-mode, niet de whitelist met een echte speler, omdat ik geen Java-licentie heb (`MC-01` deel 2).
- De Tailscale-regels staan centraal in de adminconsole; een fout daar werkt door op alle VM's.
