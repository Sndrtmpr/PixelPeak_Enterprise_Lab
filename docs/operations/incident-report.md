# Incidentrapport

## Samenvatting

Op 2026-12-10 hield `media01` om 10:32 lokaal op met loggen (ik merkte de uitval rond 11:10) en kwam hij rond 11:31 terug met een uptime van 0 minuten. Op die VM draaien Jellyfin, Authentik, PostgreSQL, de adminapp en de uitnodigingspagina. Zowel de dienst als mijn beheerpad via Tailscale vielen dus tegelijk weg. Ik bereikte de VM weer via NetBird en het labnetwerk, en na de herstart waren alle containers `healthy` en stond de firewallregel er weer. De vorige boot eindigde zonder normale shutdown (`last` markeert hem als `crash`). De oorzaak is nog niet bevestigd (zie "Oorzaak").

Dit is het enige incident met echte impact op de diensten. Ik beschrijf daarnaast de kleinere incidenten die ik tijdens het project tegenkwam en waar ik uit leerde (sectie "Andere incidenten").

## Tijdlijn (2026-12-10)

| Tijd | Wat gebeurde er |
|---|---|
| 10:32:44 (lokaal) | Laatste logregel van de vorige boot op `media01` (een normale `anacron`-regel, zonder fout of afsluiting). |
| ca. 11:10 | Ik merkte dat `media01` niet meer reageerde. `ssh` naar het Tailscale-adres gaf een time-out. |
| kort daarna | `tailscale status` toonde `media01` als offline (laatst gezien ongeveer 15 minuten eerder). `ping 10.20.27.202` gaf 100 % verlies. |
| daarna | Ik zette NetBird aan en bereikte zo het labnetwerk en de Proxmox-webinterface. De VM stond daar als draaiend. |
| 11:31 (lokaal) | De VM startte opnieuw (eerste logregel van de nieuwe boot 11:31:59). `ssh sander@10.20.27.202` lukte kort daarna. `uptime` gaf 0 minuten. `docker ps` toonde alle zes containers als `healthy`. `sudo iptables -S DOCKER-USER` toonde de regel op `8080,8081,8096,9000`. |
| na het herstel | Tailscale op `media01` was weer verbonden en de diensten antwoordden weer. |

## Impact

- Jellyfin, Authentik, de adminapp en de uitnodigingspagina waren vermoedelijk ongeveer een uur niet beschikbaar: van de laatste logregel (10:32) tot de herstart (11:31). Ik merkte het zelf pas rond 11:10. Of de diensten tussen 10:32 en 11:10 al onbereikbaar waren, mat ik niet.
- Omdat de kaart en de adminapp via forward auth op Authentik steunen, waren die in dat venster ook niet bruikbaar. Dat verwachtte ik op basis van `FAIL-01`. Ik mat het toen zelf niet.
- Er ging geen data verloren: de Docker-volumes en databases bleven intact.
- Er waren op dat moment geen echte gebruikers. De impact bleef beperkt tot mijn eigen tests.

## Detectie

Ik merkte het zelf: mijn SSH-verbinding en `ping` liepen vast en Tailscale toonde de VM als offline. Er is geen automatische bewaking. Dat is een bekende beperking van dit labproject.

## Diagnose

1. Eerst keek ik of het aan mijn laptop lag. `tailscale status` met het beheerdersaccount toonde `media01` als offline, de andere twee VM's niet.
2. Daarna keek ik of Tailscale het enige probleem was. `ping` naar het labadres `10.20.27.202` gaf ook 100 % verlies, dus het was geen Tailscale-probleem.
3. Via NetBird kwam ik op het labnetwerk en in Proxmox. Daar zag ik dat de VM bestond en draaide. Een draaiende VM zonder netwerk past bij een herstart, en dat bevestigde de uptime van 0 minuten.

## Herstel

Er was geen ingreep nodig. De VM was op eigen kracht teruggekomen. Ik controleerde na het herstel dat:

- alle containers `healthy` waren;
- de `DOCKER-USER`-regel van `pp-docker-user.service` er weer stond;
- Tailscale op de VM verbonden was.

## Oorzaak

De oorzaak is niet bevestigd, maar mijn onderzoek sluit enkele verklaringen uit. De systeemklok van `media01` staat op UTC (lokale tijd is UTC+1).

- `last -x reboot shutdown`: voor de vorige boot staat geen `shutdown`-record, en `last` markeert die sessie als `crash`. Bij mijn geplande herstart van 2026-12-09 om 13:11 UTC staat er wel een `shutdown`-record.
- `sudo journalctl -b -1 -e`: de laatste regels (tot 09:32:44 UTC, dus 10:32:44 lokaal) zijn gewone meldingen van Tailscale, `sudo` en `anacron`. Er staat geen afsluiting, fout of waarschuwing bij. De log houdt gewoon op.
- `sudo journalctl -b -1 -k | grep -i -E "oom|out of memory|panic"`: geen resultaat. Een tekort aan geheugen of een kernelcrash in de VM zie ik dus niet in de log.
- De nieuwe boot begon op 10:31:59 UTC (11:31:59 lokaal). Er zit dus ongeveer een uur zonder logregels tussen de twee boots.

Dit past bij een stop van buitenaf of een vastgelopen VM zonder tijd om iets te loggen, en niet bij een normale herstart of een geheugentekort binnen de VM. Welke van de twee het was, weet ik niet: ik heb de taaklog van Proxmox voor VM `102` nog niet bekeken, en ik heb de reden van de herstart ook niet kunnen vaststellen.

Opmerking over mijn eerste meting: `journalctl --list-boots` zonder `sudo` toonde als laatste regel 10:30 lokaal. Dat klopte niet helemaal, want ik zit niet in de groepen `adm` of `systemd-journal` en zie zonder `sudo` alleen mijn eigen meldingen. Met `sudo` is het einde van de vorige boot 10:32:44 lokaal.

Wat ik nog kan nakijken: de taaklog van Proxmox voor VM `102` rond 10:30 tot 11:30 lokaal, en de logs van de Proxmox-host zelf.

## Wat werkte en wat niet

**Wat werkte**
- De firewallregel stond er na de herstart weer, dankzij de systemd-service. Daarmee is `R-07` gedeeltelijk gemeten (zie [`risk-register.md`](../testing/risk-register.md)).
- Alle containers kwamen op eigen kracht terug.
- Het tweede beheerpad (NetBird naar het labnetwerk) bleef bruikbaar toen Tailscale op `media01` wegviel.

**Wat niet werkte**
- Een kort venster net na het opstarten van de VM, waarin containers draaien vóór de regel, heb ik niet gemeten. Ik zag alleen dat de regel er bij mijn eerste controle al stond.
- Er is geen bewaking. Ik merkte de uitval alleen omdat ik toevallig aan het werk was.

## Wat ik hieruit haal

1. Een beheerpad dat helemaal van Tailscale afhangt, is een enkel punt van falen. Het tweede pad (NetBird naar het labnetwerk) was onmisbaar.
2. Mijn aanname dat de VM-herstart geen blijvende schade doet, klopte: de volumes, de firewall en de containers kwamen terug. Dat is bewijs voor `R-07`, maar het is geen volledige test van een geplande herstart.
3. Een onverklaarde herstart noteer ik als onopgelost in plaats van een oorzaak te raden.

## Acties

| Actie | Status |
|---|---|
| De Proxmox-taaklog van VM `102` nakijken (zie "Oorzaak") | Open |
| Een geplande herstart van `media01` testen en het venster tussen het opstarten van de containers en het laden van de firewallregel meten (`R-07`) | Open |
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
