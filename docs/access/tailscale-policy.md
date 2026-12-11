# Tailscale-policy

Dit document beschrijft hoe ik Tailscale gebruik voor externe bereikbaarheid van het PixelPeak-lab, welke toegangsregels ik definieerde, waarom, en hoe ik ze testte. De testresultaten staan ook in de centrale testmatrix ([`docs/testing/acceptance-tests.md`](../testing/acceptance-tests.md)).

> Laatst bijgewerkt: 2026-12-11 · Status: policy actief, `VPN-01` tot `VPN-04`, `DNS-01`, `MGT-01`, `MC-02` en `PRX-01` geslaagd; `MC-01` gedeeltelijk (bereikbaarheid), inloggen geblokkeerd

## 1. Uitgangspunten

- Tailscale levert **externe netwerkbereikbaarheid**. Het geeft geen applicatierechten: Authentik beslist later over Jellyfin, de wereldkaart en de adminapp.
- Lidmaatschap van het tailnet betekent niet automatisch toegang tot alle nodes of poorten. Wat niet expliciet is toegestaan, is geweigerd (*deny by omission*).
- Minecraft is de enige dienst waarvoor de Tailscale-policy een functionele gebruikersautorisatie bevat: alleen leden van de Minecraft-groep bereiken TCP/25565 op `game01`.
- Er zijn **geen subnetroutes, geen exit nodes** en geen brede regels naar het groepsblok of het labnetwerk.
- Backends worden door Traefik bereikt via de LAN-adressen (`10.20.27.x`), niet via Tailscale. Daarom bevat de policy geen regels tussen de VM's onderling.

## 2. Nodes en tags

Elke VM is een eigen tailnet-node met een herkenbare hostname en een eigen tag. De tags zijn gedefinieerd in `tagOwners`, met `autogroup:admin` als eigenaar.

| VM | Hostname | Tag | Tailscale-IP |
|---|---|---|---|
| `edge01` | `edge01` | `tag:edge` | `100.121.49.89` |
| `media01` | `media01` | `tag:media` | `100.108.133.79` |
| `game01` | `game01` | `tag:game` | `100.78.172.19` |

Ik koppelde de VM's met `tailscale up --hostname=<naam> --advertise-tags=tag:<tag>`, zonder routes of exit node. Het installatiescript van tailscale.com las ik eerst na. De volledige stappen staan in [`installation-runbook.md`](../operations/installation-runbook.md), sectie 8.

## 3. Groepen en testidentiteiten

Tags horen bij nodes, niet bij gebruikers. Voor de gebruikersautorisatie van Minecraft gebruik ik daarom een Tailscale-gebruikersgroep.

| Groep of rol | Doel | Leden (alias) |
|---|---|---|
| `group:it-admins` | Beheer: SSH op de drie nodes | `admin-test` |
| `group:minecraft` | Minecraft-spelers: TCP/25565 op `game01` | `playtester-test` |
| `autogroup:member` | Alle leden van het tailnet: DNS en Traefik op `edge01` | `admin-test`, `playtester-test`, `media-test` |

Ik gebruik drie afzonderlijke identiteiten en deel nooit accounts. De echte e-mailadressen staan niet in Git.

| Alias | Rol | Verwacht |
|---|---|---|
| `admin-test` | Beheerder, eigenaar van het tailnet | SSH op alle nodes, geen Minecraft |
| `playtester-test` | Playtester in de Minecraft-groep | Traefik en DNS, Minecraft, geen SSH |
| `media-test` | Gewone mediagebruiker, in geen groep | Alleen Traefik en DNS |

Het tailnet heeft gebruikersgoedkeuring ingeschakeld: nieuwe gebruikers kunnen pas verbinden nadat een beheerder ze goedkeurt. Dit is een extra controle voor de enrollment (zie later in het dossier voor Authentik).

## 4. De policy

Dit is de actieve policy. In de console staan op de plaats van de aliassen de echte e-mailadressen; die neem ik niet op in Git.

```json
{
	"groups": {
		"group:it-admins": ["<admin-test>"],
		"group:minecraft": ["<playtester-test>"],
	},

	"tagOwners": {
		"tag:edge":  ["autogroup:admin"],
		"tag:media": ["autogroup:admin"],
		"tag:game":  ["autogroup:admin"],
	},

	"grants": [
		// Alle tailnetgebruikers: alleen DNS en Traefik op edge01
		{"src": ["autogroup:member"], "dst": ["tag:edge"], "ip": ["tcp:53", "udp:53", "tcp:80", "tcp:443"]},

		// Alleen de Minecraft-groep: TCP/25565 op game01
		{"src": ["group:minecraft"], "dst": ["tag:game"], "ip": ["tcp:25565"]},

		// Beheerders: SSH op de drie nodes
		{"src": ["group:it-admins"], "dst": ["tag:edge", "tag:media", "tag:game"], "ip": ["tcp:22"]},
	],

	"tests": [
		{
			"src":    "<admin-test>",
			"accept": ["tag:edge:443", "tag:game:22", "tag:media:22"],
			"deny":   ["tag:game:25565", "tag:media:8096"],
		},
		{
			"src":    "<playtester-test>",
			"accept": ["tag:edge:443", "tag:game:25565"],
			"deny":   ["tag:game:22", "tag:media:22", "tag:media:8096"],
		},
		{
			"src":    "<media-test>",
			"accept": ["tag:edge:443"],
			"deny":   ["tag:game:25565", "tag:game:22", "tag:media:22", "tag:media:8096"],
		},
	],
}
```

Ik verwijderde de standaardregel `{"src": ["*"], "dst": ["*"], "ip": ["*"]}` en ook het standaardblok voor Tailscale SSH, omdat ik die functie niet gebruik. SSH blijft apart beveiligd met Linux-accounts en SSH-sleutels. Het `tests`-blok wordt bij elke opslag uitgevoerd, zodat een foute wijziging niet kan worden opgeslagen. Het derde testitem (`media-test`) voegde ik toe nadat ik `VPN-03` met dat account uitvoerde.

## 5. Toegangsregels en motivatie

| # | Bron | Doel | Poort | Actie | Reden | Enforcement | Test-ID |
|---|---|---|---|---|---|---|---|
| T1 | Alle leden | `tag:edge` | tcp 53, 80, 443; udp 53 | Toestaan | Interne DNS en Traefik moeten extern bereikbaar zijn. Authentik beslist daarna over de dienst. | Tailscale-policy | `DNS-01`, `PRX-01` |
| T2 | `group:minecraft` | `tag:game` | tcp 25565 | Toestaan | Externe playtesters bereiken enkel de Minecraft-poort. | Tailscale-policy | `VPN-02` |
| T3 | `group:it-admins` | alle drie de tags | tcp 22 | Toestaan | Beheer is beperkt tot de beheerdersrol. | Tailscale-policy | `MGT-01` |
| T4 | Alle leden buiten de Minecraft-groep | `tag:game` | tcp 25565 | Weigeren (omissie) | Media-only gebruikers mogen niet op de gameserver. | Tailscale-policy | `VPN-03` |
| T5 | `group:minecraft` | `tag:game` | tcp 22 | Weigeren (omissie) | Een playtester krijgt geen SSH op de gamehost. | Tailscale-policy | `VPN-02` |
| T6 | Playtester en media-only | `tag:media` | elke poort | Weigeren (omissie) | Playtesters mogen niet automatisch bij Jellyfin, SSH of beheer. | Tailscale-policy | `VPN-04` |

## 6. Testresultaten

Alle tests voerde ik uit vanaf mijn laptop, telkens met één actief Tailscale-profiel en met NetBird uitgeschakeld (zie sectie 7 voor de reden). Als bewijs gebruik ik de uitvoer van `Test-NetConnection`, `Find-NetRoute` en `tailscale status`, zonder publieke IP-adressen.

### Opstelling

Op 2026-12-07 draaide op `game01` tijdelijk een luisterend proces op het Tailscale-adres, omdat de Minecraft-server er toen nog niet stond:

```bash
nohup nc -lk 100.78.172.19 25565 > /dev/null 2>&1 &
```

Daardoor kan ik de poortuitkomst per identiteit vergelijken: dezelfde luisteraar, dezelfde poort, andere identiteit. Op 2026-12-08 draaide de echte Minecraft-container (`itzg/minecraft-server:java21`, versie `1.21.11`, zie [`007-minecraft-server-configuratie.md`](../architecture/decisions/007-minecraft-server-configuratie.md)) op `game01`, met poort 25565 gebonden aan `10.20.27.203` en `100.78.172.19`. Daarmee herhaalde ik `VPN-02` en `VPN-03`, zodat de resultaten niet meer afhangen van de tijdelijke luisteraar.

### Resultaten

| ID | Datum | Identiteit | Actie | Verwacht | Werkelijk | Status |
|---|---|---|---|---|---|---|
| `VPN-02` | 2026-12-07 | `playtester-test` | `Test-NetConnection 100.78.172.19 -Port 25565` (interface `Tailscale`) | `True` | `TcpTestSucceeded : True` | **PASS** |
| `VPN-02` (extra) | 2026-12-07 | `playtester-test` | `Test-NetConnection 100.78.172.19 -Port 22` (interface `Tailscale`) | `False` | `TcpTestSucceeded : False` | **PASS** |
| `VPN-03` (voorlopig) | 2026-12-07 | `admin-test` | `Test-NetConnection 100.78.172.19 -Port 25565` (interface `Tailscale`) | `False` | `TcpTestSucceeded : False` | **PASS** (vervangen door de test met `media-test`) |
| `MGT-01` (via Tailscale) | 2026-12-07 | `admin-test` | `Test-NetConnection 100.78.172.19 -Port 22` | `True` | `TcpTestSucceeded : True` | **PASS** |
| `VPN-03` | 2026-12-08 | `media-test` | `Test-NetConnection 100.78.172.19 -Port 25565` | `False` | `TcpTestSucceeded : False`, interface `Wi-Fi` (geen route, `game01` niet zichtbaar) | **PASS** |
| `VPN-03` (extra) | 2026-12-08 | `media-test` | `ssh sander@100.78.172.19` | geen verbinding | `Connection timed out` | **PASS** |
| `VPN-02` (herhaling) | 2026-12-08 | `playtester-test` | `Test-NetConnection 100.78.172.19 -Port 25565` met de echte Minecraft-container | `True` | `TcpTestSucceeded : True`, interface `Tailscale`, bronadres `100.76.161.100` | **PASS** |
| `VPN-03` (herhaling) | 2026-12-08 | `media-test` | `Test-NetConnection 100.78.172.19 -Port 25565` met de echte Minecraft-container, NetBird uit | `False` | `TcpTestSucceeded : False`, interface `Wi-Fi`, `Find-NetRoute` geeft `Wi-Fi`; `tailscale status` toont enkel `edge01` | **PASS** |
| `VPN-04` (netwerkdeel) | 2026-12-07 | `playtester-test` | `tailscale status`: `media01` niet zichtbaar | geen toegang | `media01` ontbreekt in de lijst | **PASS** (zie opmerking) |
| `PRX-01` (netwerkdeel) | – | `media-test` | `Test-NetConnection 100.121.49.89 -Port 443` | `True` | – | **PASS** (zie `PRX-01` deel 4, 2026-12-09; destijds geblokkeerd omdat Traefik nog niet draaide) |
| `MC-01` (deel 1) | 2026-12-11 | `playtester-test` | `python scripts\mc-status.py 100.78.172.19` (status-ping, geen account nodig) | antwoord van de server | Versie `1.21.11`, spelers `0/5`, MOTD `PixelPeak Studios - playtest` | **PASS** (alleen bereikbaarheid) |

**Opmerking bij `VPN-03`.** Ik testte met het account `media-test`. `tailscale status` toont enkel `edge01`. `game01` is voor dit account niet zichtbaar, dus er is geen route en het verkeer ging via `Wi-Fi` in plaats van via Tailscale. Ik controleerde vooraf dat NetBird uit stond, zodat de overlappende `100.78.0.0/16`-range het resultaat niet beïnvloedde. Dit is geen poort die door een firewall wordt geweigerd, maar een node die voor dit account niet bestaat, wat een sterkere vorm van weigeren is. Ter vergelijking: het playtester-account bereikt dezelfde poort wel, via de Tailscale-interface.

**Opmerking bij `VPN-04`.** Een `Test-NetConnection` naar `media01` toonde interface `Wi-Fi` en bronadres `192.168.129.55`. Er bestaat voor de playtester geen route naar `media01`, dus het pakket verliet de laptop via de gewone internetverbinding en bereikte `media01` niet. Dit toont geen pakket dat de policy laat vallen, maar dat `media01` voor de playtester niet bestaat in het tailnet. Het bewijs is daarom `tailscale status` zonder `media01`. De tweede helft van `VPN-04` (Authentik weigert Jellyfin) volgt later.

**Opmerking bij ping.** Een geslaagde ping naar `game01` bij de playtester zegt niets over de poort. Tailscale beantwoordt een ping zodra de identiteit minstens één toegestane route naar die node heeft. Ik gebruik daarom alleen `TcpTestSucceeded` als bewijs.

### Zichtbaarheid per identiteit

`tailscale status` toont per identiteit welke nodes zichtbaar zijn:

| Identiteit | Ziet |
|---|---|
| `admin-test` | `edge01`, `media01`, `game01` |
| `playtester-test` | `edge01`, `game01` |
| `media-test` | `edge01` |

Dit past bij de policy: een node is alleen zichtbaar als er een toegestane regel naar bestaat.

### Bereikbaarheid per identiteit

Afgeleid uit de policy van sectie 4 en gecontroleerd met de tests van deze sectie, `SEC-01` en de `tests`-blokken in de policy.

| Identiteit | `edge01` 53/80/443 | `edge01` 22 | `media01` 22 | `media01` overige poorten | `game01` 25565 | `game01` 22 | `game01` 25575 (RCON) |
|---|---|---|---|---|---|---|---|
| `admin-test` | ja | ja | ja | nee | nee | ja | nee |
| `playtester-test` | ja | nee | nee, node onzichtbaar | nee, node onzichtbaar | ja | nee | nee |
| `media-test` | ja | nee | nee, node onzichtbaar | nee, node onzichtbaar | nee, node onzichtbaar | nee, node onzichtbaar | nee, node onzichtbaar |

`admin-test` bereikt `game01:25565` bewust niet: beheer en Minecraft-toegang zijn gescheiden rechten (zie de `deny`-regel in de policytests). De webdiensten bereikt elke identiteit alleen via `edge01:443`. Wie er daarna in mag, beslist Authentik.

### Padanalyse

Tailscale kiest per node een direct pad (peer-to-peer) of een relay (DERP). Dat bepaalt de vertraging en of een firewall tussen twee punten het verkeer blokkeert. Ik meet het met het account `admin-test`, dat alle drie de nodes ziet:

`tailscale ping -c 5 100.121.49.89`

`tailscale ping -c 5 100.108.133.79`

`tailscale ping -c 5 100.78.172.19`

Een antwoord zegt `via DERP(<regio>)` bij een relay of `via <adres:poort>` bij een direct pad. Directe adressen zijn publieke IP-adressen en neem ik niet over.

| Node | Pad | Vertraging | Opmerking |
|---|---|---|---|
| `edge01` | direct | 29 ms | Meteen een direct pad. |
| `media01` | eerst relay (DERP, regio Amsterdam), daarna direct | 44 tot 45 ms via relay, 27 ms direct | De eerste drie antwoorden kwamen via de relay. Daarna schakelde Tailscale naar een direct pad. |
| `game01` | direct | 22 ms | Meteen een direct pad. |

Gemeten op 2026-12-11 vanaf mijn laptop met `tailscale ping -c 5`. Het commando stopt zodra een direct pad bestaat. De publieke adressen en poorten in de uitvoer laat ik weg.

**Wat dit betekent.**
- Een nieuwe verbinding begint bij een relay en schakelt daarna naar een direct pad (NAT-traversal). Dat gebeurde bij `media01` binnen enkele seconden. Het verkeer van een playtester naar `game01` gaat dus normaal rechtstreeks, met lage vertraging.
- Het gaat bij beide paden om versleuteld WireGuard-verkeer. Een relay ziet alleen versleutelde pakketten, maar zorgt wel voor extra vertraging (hier ca. 17 ms).
- De meting geldt voor één locatie en één moment. Op een netwerk waar directe verbindingen geblokkeerd zijn (bijvoorbeeld een strenge firewall), blijft het verkeer via de relay lopen. Voor Minecraft is de vertraging dan merkbaar hoger, maar het blijft werken.

## 7. Incidenten en bijsturingen

| Datum | Symptoom | Oorzaak | Oplossing |
|---|---|---|---|
| 2026-12-07 | Beide poorttests gaven `False` bij elke identiteit | NetBird gebruikt `100.78.0.0/16`, en het Tailscale-adres van `game01` (`100.78.172.19`) valt daarbinnen. Windows koos de specifiekere NetBird-route (`InterfaceAlias: wt0`). | NetBird tijdelijk uitgezet tijdens de tests. `Find-NetRoute` controleert vooraf dat de interface `Tailscale` is. |
| 2026-12-07 | Het testaccount zag geen peers en de test liep via `Wi-Fi` | Het testaccount hoorde bij meer dan één tailnet en de client gebruikte het eigen, lege tailnet (andere MagicDNS-naam). | `tailscale logout` en opnieuw aanmelden met keuze van het juiste tailnet. Gecontroleerd met `tailscale switch --list`. |
| 2026-12-07 | De luisterende `nc` stopte onverwacht | `nc` liep in de voorgrond van een SSH-sessie via NetBird. Het uitzetten van NetBird sloot de sessie. | `nc` opnieuw gestart met `nohup ... &` via SSH over Tailscale. |
| 2026-12-07 | Het eerder aangemaakte tag `tag:egde` en een uitgecommentarieerd `tagOwners`-blok gaven *requested tags are invalid or not permitted* | Typefout in de tag en een blok dat in commentaar stond | `tagOwners` geactiveerd en de tag correct opgegeven |
| 2026-12-08 | Eerste herhaling van `VPN-03` (17:27) toonde interface `wt0`, bronadres uit het NetBird-bereik | NetBird stond nog aan en `100.78.0.0/16` overlapt met het Tailscale-adres van `game01`, dus de test liep via NetBird in plaats van Tailscale | Die poging is ongeldig en telt niet mee. NetBird uitgezet (`netbird down`) en de test herhaald; `Find-NetRoute` toonde daarna `Wi-Fi` en `tailscale status` alleen `edge01`. |
| 2026-12-08 | SSH naar `game01` mislukte (timeout) terwijl mijn laptop met het media-account verbonden was | Het media-account ziet `game01` niet, dus er is geen route. Dit is het verwachte gedrag. | Terugschakelen naar het admin-profiel met `tailscale switch` voor beheer van `game01`. |

## 8. Nog uit te voeren

- [x] `VPN-03` met `media-test`, een echt tweede testaccount zonder beheerdersrechten, uitgevoerd op 2026-12-08.
- [ ] Het `media-test`-item in het `tests`-blok van de console opslaan en controleren dat de policy zonder fouten opslaat.
- [x] `VPN-02` en `VPN-03` herhaald met de echte Minecraft-container (2026-12-08).
- [ ] Opruimen na de tests: bevestigen dat de tijdelijke `nc`-luisteraar op `game01` weg is (`ss -tln | grep 25565` toont enkel de Docker-binding), terugschakelen naar het admin-profiel en NetBird terug aanzetten.
- [x] `DNS-01`: Split DNS voor `jellyfin`, `map` en de andere namen getest (zie de testmatrix, `PASS` op 2026-12-08).
- [x] `edge01:443` getest met `PRX-01` (`PASS`, 2026-12-08 tot 2026-12-10).
- [x] `MC-02`: RCON is op drie plaatsen niet bereikbaar (`PASS`, 2026-12-08).
- [x] `MC-01` deel 1: bereikbaarheid en serverantwoord getoond met `scripts/mc-status.py` (2026-12-11).
- [ ] `MC-01` deel 2: inloggen en de whitelist blijven geblokkeerd zonder gelicentieerd account.
- [x] Padanalyse met `tailscale ping` en de zichtbaarheids- en bereikbaarheidstabellen: zie sectie 6.
- [ ] Opruimprocedure voor de testidentiteiten, testdevices en tijdelijke rechten na de opdracht.

## 9. Resterende risico's

- Een test controleert alleen wat ik vooraf bedacht. Ik werk alleen en heb geen onafhankelijke review (zie [`005-solo-uitvoering-en-compensatie-voor-review.md`](../architecture/decisions/005-solo-uitvoering-en-compensatie-voor-review.md)).
- Het tailnet heeft één eigenaar en één beheerdersidentiteit. Verlies van die identiteit blokkeert het beheer. Een reservebeheerder is een productieverbetering.
- De NetBird-overlap met het Tailscale-bereik geldt alleen voor mijn testtoestel, maar kan in een echte omgeving ook voor gebruikers gelden. Het is een bekend risico van CGNAT-bereiken.
- Geen centrale logging van weigeringen. Tailscale-flowlogs zijn niet geactiveerd.

## 10. Hergebruikte bronnen

- Officiële Tailscale-documentatie voor tags, grants en policy tests (gebruikt voor de syntaxis van de policy).
- De opdrachttekst (hoofdstuk 6.4 en testmatrix) voor de eisen aan de policy.