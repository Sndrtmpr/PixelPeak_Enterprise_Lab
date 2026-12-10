# Incidentrapport

## Samenvatting

Op 2026-12-10 om 11:14 beëindigde de kernel van de Proxmox-host het proces van VM `102` (`media01`) omdat het geheugen van de host op was (`Out of memory: Killed process … (kvm)`). Op die VM draaien Jellyfin, Authentik, PostgreSQL, de adminapp en de uitnodigingspagina. De VM bleef daarna uit tot ik hem om 11:31 zelf opnieuw startte. De oorzaak is dat de host minder geheugen heeft (11 GiB, zonder swap) dan de 15 GB die de opdracht als maximum noemt, terwijl ik de VM's volgens de opdracht 10,5 GiB gaf. Ik volgde de voorgeschreven toewijzing en controleerde het werkelijke geheugen van de host pas na het incident.

Dit is het enige incident met echte impact op de diensten. Daarnaast beschrijf ik de kleinere incidenten die ik tegenkwam en waar ik uit leerde (sectie "Andere incidenten").

## Tijdlijn (2026-12-10, lokale tijd)

| Tijd | Wat gebeurde er |
|---|---|
| 10:32:44 | Laatste logregel van `media01` voor de stop (een gewone `anacron`-regel, zonder fout). |
| 11:10 (ca.) | Ik merkte dat `media01` niet meer reageerde: `ssh` naar het Tailscale-adres gaf een time-out, `tailscale status` toonde de VM als offline en `ping` naar het labadres gaf 100 % verlies. |
| 11:14:00 | Syslog van de host: `kvm invoked oom-killer`, daarna `Out of memory: Killed process 13600 (kvm)` met als geheugengroep `/qemu.slice/102.scope`. Dat is VM `102`. |
| 11:31:00 | Ik startte VM `102` in Proxmox (taak `VM 102 - Start`, door `root@pam`, afgerond om 11:31:03). |
| 11:31:59 | Eerste logregel van de nieuwe boot van `media01`. `ssh sander@10.20.27.202` lukte kort daarna, `uptime` gaf 0 minuten en alle zes containers waren `healthy`. De `DOCKER-USER`-regel stond er weer. |

## Impact

- Jellyfin, Authentik, de adminapp en de uitnodigingspagina waren niet beschikbaar tot ik de VM opnieuw startte. Vanaf het einde van de log (10:32) tot 11:31 is dat ongeveer een uur. Ik merkte het zelf pas rond 11:10 en mat niet of de diensten tussen 10:32 en 11:10 al onbereikbaar waren.
- Omdat de kaart en de adminapp via forward auth op Authentik steunen, waren die ook niet bruikbaar. Dat verwachtte ik op basis van `FAIL-01`. Ik mat het toen zelf niet.
- Er ging geen data verloren: de Docker-volumes en de databases waren intact na de start.
- `edge01` en `game01` bleven draaien. Er waren op dat moment geen echte gebruikers.

## Detectie

Ik merkte het zelf, doordat mijn SSH-verbinding en `ping` vastliepen en Tailscale de VM als offline toonde. Er is geen automatische bewaking. Dat is een bekende beperking van dit labproject.

## Diagnose

1. Ik controleerde eerst of het aan mijn laptop lag. `tailscale status` toonde alleen `media01` als offline.
2. `ping` naar het labadres `10.20.27.202` gaf ook 100 % verlies, dus het was geen Tailscale-probleem.
3. Via NetBird kwam ik op het labnetwerk en in Proxmox. De VM stond daar als gestopt.
4. Op `media01` zelf vond ik na de start geen aanwijzing: `last -x` toonde dat de vorige boot zonder `shutdown`-record eindigde (`crash`), `journalctl -b -1` eindigde zonder foutmelding, en een zoekopdracht naar `oom` of `panic` in de log van de VM gaf niets. De oorzaak zat dus buiten de VM.
5. In de taakgeschiedenis van VM `102` stond alleen mijn `Start` van 11:31, geen `Stop`, `Shutdown` of `Reset`.
6. In de syslog van de Proxmox-host, in een shell op de node, vond ik de oom-melding van 11:14. Het geheugenverbruik van de host bevestigde de oorzaak (zie hieronder).

## Oorzaak

De kernel van de Proxmox-host beëindigde het `kvm`-proces van VM `102` door een tekort aan geheugen op de host. Dat blijkt uit de syslog van de host (`journalctl`):

- `kvm invoked oom-killer` om 11:14:00, met `global_oom`.
- `Out of memory: Killed process 13600 (kvm) … anon-rss:5479416kB`, in de groep `/qemu.slice/102.scope`. Dat is bijna 5,5 GB aan geheugen van de VM.
- `102.scope: Failed with result 'oom-kill'`.

Het geheugen van de host (gemeten na het incident, met de drie VM's draaiend):

| Meting | Waarde |
|---|---|
| Totaal geheugen van de host (`free -h`) | 11 GiB |
| In gebruik | 8,2 GiB |
| Vrij | 3,8 GiB |
| Swap | 0 B |
| ZFS-cache (`size` en `c_max` in `arcstats`) | ca. 1,3 GiB (maximaal) |

De opdracht noemt 15 GB als maximum voor het project en schrijft de toewijzing per VM voor (1,5 GB voor `edge01`, 5,5 GB voor `media01`, 3,5 GB voor `game01`). Ik volgde dat, en mijn budget in [`resource-budget.md`](../architecture/resource-budget.md) liet daardoor 4,5 GB vrij voor Proxmox en overhead. De host ziet echter 11 GiB. De drie VM's samen krijgen 10,5 GiB, en daarbovenop komen de ZFS-cache (ca. 1,3 GiB), de overhead van elk `kvm`-proces en Proxmox zelf. Dat is meer dan er is. Zolang de VM's hun geheugen niet vol gebruikten, merkte ik daar niets van. Een gast gebruikt na verloop van tijd steeds meer geheugen (bijvoorbeeld voor zijn bestandscache), tot de host zonder swap geen ruimte meer heeft. De kernel kiest dan het grootste proces, en dat was de VM met de meeste RAM: `media01`.

Een verschil dat ik niet kan verklaren: de VM stopte met loggen om 10:32, terwijl de oom-melding om 11:14 staat. Mogelijk liep `media01` onder druk van geheugentekort op de host al vast voordat de kernel hem beëindigde. Dat is een hypothese en geen bewijs.

## Herstel

De VM was gestopt, dus ik startte hem in Proxmox. Daarna controleerde ik dat:

- alle containers `healthy` waren;
- de `DOCKER-USER`-regel van `pp-docker-user.service` er weer stond;
- Tailscale op de VM verbonden was.

## Wat werkte en wat niet

**Wat werkte**
- Na de start kwam alles zonder ingreep terug: containers, firewallregel en Tailscale. Daarmee is `R-07` gedeeltelijk gemeten (zie [`risk-register.md`](../testing/risk-register.md)).
- Het tweede beheerpad (NetBird naar het labnetwerk en Proxmox) bleef bruikbaar toen Tailscale op `media01` wegviel.

**Wat niet werkte**
- Het totale geheugen van de host klopte niet met het maximum uit de opdracht, en ik controleerde dat niet met `free -h` voordat ik de VM's volgens de voorgeschreven toewijzing aanmaakte. De ZFS-cache en de overhead van `kvm` nam ik niet mee in het budget.
- Er is geen bewaking, dus ik merkte de uitval alleen omdat ik toevallig aan het werk was.
- Een kort venster net na het opstarten van de VM (containers die draaien vóór de firewallregel) mat ik niet (`R-07`).

## Wat ik hieruit haal

1. Een voorgeschreven resourcegrens op papier hoeft niet gelijk te zijn aan wat de machine werkelijk heeft. Ik controleer voortaan het werkelijke geheugen van de host (`free -h`) voordat ik VM's aanmaak, en ik reken de cache en overhead mee.
2. Een beheerpad dat helemaal van Tailscale afhangt, is een enkel punt van falen. Het tweede pad was onmisbaar.
3. Een gast die uit zichzelf stopt, terwijl zijn eigen logs niets tonen, wijst naar de host.

## Acties

| Actie | Status |
|---|---|
| Het gemeten geheugen van de host (11 GiB, geen swap) opnemen in [`resource-budget.md`](../architecture/resource-budget.md) en het nieuwe risico opnemen in het risicoregister | Open |
| Het verschil tussen het opgegeven (15 GB) en het gemeten geheugen van de host (11 GiB) bespreken tijdens de mondelinge verdediging, met de oom-melding en de waarde van `free -h` als bewijs. Ik pas de toewijzing niet zelf aan, want de opdracht schrijft ze voor. | Open |
| Maatregelen binnen de voorgeschreven toewijzing onderzoeken, na het meten van het werkelijke gebruik per VM (`PVE-01`) | Open |
| Eventueel de ZFS-cache van de host beperken | Open, afhankelijk van de uitkomst van de meting |
| Bewaking en een melding bij uitval | Niet gedaan, buiten de scope van dit lab |

## Andere incidenten

Deze kleinere incidenten kostte me tijd, maar ze raakten geen gebruikers. De volledige beschrijving staat in de aangegeven documenten.

| Datum | Symptoom | Oorzaak | Oplossing | Waar beschreven |
|---|---|---|---|---|
| 2026-12-07 en 2026-12-08, opnieuw op 2026-12-10 | Poorttests gaven `False` of liepen via de interface `wt0` | NetBird gebruikt `100.78.0.0/16`, en dat overlapt met het Tailscale-adres van `game01` | NetBird uitzetten en vooraf de interface controleren; ongeldige metingen tellen niet mee | [`tailscale-policy.md`](../access/tailscale-policy.md), `IAM-06` in [`acceptance-tests.md`](../testing/acceptance-tests.md) |
| 2026-12-10 | Tailscale weigerde het opslaan van de policy | In het `tests`-blok stond een regel met `tag:game:25565` onder `accept` voor het beheerdersaccount. Dat account zit niet in `group:minecraft`. | Het testblok gecorrigeerd. De policy wijst zelf een onjuiste verwachting af, wat de bedoeling is. | `IAM-06` in [`acceptance-tests.md`](../testing/acceptance-tests.md) |
| 2026-12-10 | Een sessie in Jellyfin bleef werken na het deactiveren van een gebruiker | Jellyfin geeft na de SSO-login een eigen sessietoken uit, dat Authentik niet kan intrekken | Offboarding bestaat uit twee stappen: deactiveren in Authentik en het apparaat in Jellyfin verwijderen | [`enrollment-lifecycle.md`](../access/enrollment-lifecycle.md) |
| 2026-12-09 | `admin.pixelpeak.test` toonde `Not Found` | De applicatie bestond nog niet in Authentik, alleen de provider | Applicatie gemaakt en aan `pp-it-admins` gebonden | sectie 3h in [`acceptance-tests.md`](../testing/acceptance-tests.md) |
| 2026-12-09 | Jellyfin-SSO gaf `Provider does not exist` | De pluginconfiguratie had `Enabled` en `EnableAuthorization` op `false` en `AdminRoles` leeg | Instellingen opnieuw aangezet en het bestand gecontroleerd | [`014`](../architecture/decisions/014-jellyfin-sso-met-authentik.md) |
| 2026-12-08 | De DNS gaf op de IPv6-vraag `NXDOMAIN`, en Windows las dat als "de naam bestaat niet" | Mijn eerste dnsmasq-configuratie gebruikte `address=` | Configuratie aangepast en met `dig ... AAAA` gecontroleerd | sectie 3 in [`acceptance-tests.md`](../testing/acceptance-tests.md) |

## Geheimen

In dit rapport staan geen wachtwoorden, tokens, uitnodigingslinks of publieke IP-adressen. Zou er ooit een geheim in Git terechtkomen, dan stop ik, meld ik het, trek ik het in, maak ik een nieuw geheim en documenteer ik het incident zonder het geheim te herhalen.
