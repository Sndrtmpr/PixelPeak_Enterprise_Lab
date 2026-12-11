# Installatierunbook

Reproduceerbare stappen om de drie VM's (`edge01`, `media01`, `game01`) van nul op te bouwen en te beheren. Voor elke stap staat een **controle** waarmee je weet dat je naar de volgende stap kan. Secties 1 t.e.m. 9 bouwen de basis (VM, netwerk, SSH, Tailscale). Secties 10 t.e.m. 18 bouwen de diensten en beschrijven het beheer. De afwegingen achter elke keuze staan in [`../architecture/decisions/overview.md`](../architecture/decisions/overview.md).


**Gebruikte gegevens** (zie [`docs/network/ip-plan.md`](../network/ip-plan.md)):

| VM | LAN-IP | Tailscale-tag |
|---|---|---|
| `edge01` | `10.20.27.201/16` | `tag:edge` |
| `media01` | `10.20.27.202/16` | `tag:media` |
| `game01` | `10.20.27.203/16` | `tag:game` |

Gateway: `10.20.0.1`. Tijdelijke DNS: `8.8.8.8`.

---

## 1. VM aanmaken in Proxmox

Gedaan voor elke VM, met de waarden uit [`proxmox/vm-inventory.md`](../../proxmox/vm-inventory.md).

1. Debian-ISO uploaden naar de Proxmox-opslag (indien nog niet aanwezig).
2. Rechtsboven klikken op **Create VM**.
3. **General:** naam (`edge01`, `media01` of `game01`).
4. **OS:** Debian-ISO kiezen.
5. **System:** standaardwaarden laten staan.
6. **Disk:** 10 GB (`edge01`), 28 GB (`media01`) of 12 GB (`game01`).
7. **CPU:** *Cores* = 1 (`edge01`) of 2 (`media01`, `game01`), *Sockets* = 1.
8. **Memory:** het veld is in **MiB**: `1536`, `5632` of `3584`.
9. **Network:** bridge `vmbr0`, model **VirtIO**, firewall uit.
10. Afronden en de VM starten.

**Controle:** de VM verschijnt in de boomstructuur en de console toont het Debian-installatiemenu.

> Elke VM wordt vers geïnstalleerd en niet gekloond. Zie beslissing [001](../architecture/decisions/001-vers-installeren-in-plaats-van-klonen.md).

## 2. Debian installeren

Open **Console** van de VM en kies **Install** (tekstversie).

| Vraag | Keuze |
|---|---|
| Hostname | `edge01`, `media01` of `game01` |
| Domain name | leeg laten |
| Root-wachtwoord | leeg laten, zodat de eerste gebruiker `sudo`-rechten krijgt |
| Gebruiker | `sander` met een labwachtwoord dat nergens anders gebruikt wordt |
| Partitionering | *Guided – use entire disk*, alle bestanden in één partitie |
| HTTP proxy | leeg laten |
| Software selection | **uitvinken:** desktopomgeving. **Aanlaten:** SSH server en standard system utilities |

Na de installatie herstart de VM. Haal daarna de ISO weg onder **Hardware → CD/DVD Drive**, of zorg onder **Options → Boot Order** dat de schijf eerst start.

**Controle:** je kan inloggen als `sander` in de console.

## 3. Basisconfiguratie

Controleer of `sudo` werkt:

```bash
sudo whoami
```

Het antwoord moet `root` zijn. Zo niet, voeg dan de gebruiker toe aan de groep `sudo` (als root: `usermod -aG sudo sander`), log uit en weer in.

Updates en tijd:

```bash
sudo apt update
sudo apt upgrade -y
timedatectl
```

**Controle:** `timedatectl` toont *System clock synchronized: yes*.

Optioneel, handig in Proxmox:

```bash
sudo apt install -y qemu-guest-agent
```

Daarna in Proxmox bij **Options → QEMU Guest Agent** de optie aangezet.

## 4. Statisch IP-adres (NetworkManager)

Op deze installatie beheert **NetworkManager** het netwerk. Het bestand `/etc/network/interfaces` bevat alleen `lo` en wordt niet gebruikt voor de netwerkkaart. Controle:

```bash
systemctl is-active NetworkManager systemd-networkd networking
ip -br a
```

**4.1 Controleer dat het adres vrij is** (vooraf):

```bash
sudo apt install -y iputils-arping
sudo arping -I ens18 -c 3 <ip>
```

Het goede resultaat is `Received 0 response(s)`.

**4.2 Adres ingesteld:**

```bash
nmcli con show
sudo nmcli con mod "Wired connection 1" \
  ipv4.method manual \
  ipv4.addresses <ip>/16 \
  ipv4.gateway 10.20.0.1 \
  ipv4.dns 8.8.8.8
sudo nmcli con up "Wired connection 1"
```

- Het masker is **`/16`**, geen `/24` of `/28`.
- Uitgevoerd in de Proxmox-console. Via SSH valt de verbinding weg omdat het IP verandert.

**Controle:**

```bash
ip -br a
ip route
ping -c 2 10.20.0.1
ping -c 2 deb.debian.org
```

Je ziet het statische IP met `/16`, een `default via 10.20.0.1`-route, en beide pings slagen.

> De gateway moet de door de docent opgegeven labgateway zijn. Een eerste poging met `10.20.27.1` gaf geen internet. Zie [`process-log.md`](process-log.md).

## 5. Hostname gecontroleerd

```bash
hostnamectl
```

Is de naam fout, herstel die dan:

```bash
sudo hostnamectl set-hostname edge01
sudo nano /etc/hosts      
```

**Controle:** `hostname` toont de juiste naam na een nieuwe login.

## 6. SSH met sleutels

**6.1 Op eigen pc** (Windows PowerShell), één keer:

```powershell
ssh-keygen -t ed25519 -C "sander-pixelpeak"
```

Passphrase gekozen. Het sleutelpaar komt in `C:\Users\<naam>\.ssh\`. De private sleutel verlaat de pc nooit.

**6.2 Publieke sleutel op elke VM zetten:**

```powershell
type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh sander@<vm-ip> "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
```

Hierbij vraagt de VM nog het wachtwoord van de VM-gebruiker. Herhaal dit voor `10.20.27.201`, `.202` en `.203`.

**6.3 Test:**

```powershell
ssh sander@10.20.27.201
```

**Controle:** je wordt alleen om de passphrase van de sleutel gevraagd, niet om het VM-wachtwoord (test `MGT-01`).

> Draait SSH niet op een VM (`systemctl is-active ssh` toont `inactive`), installeer en start het dan: `sudo apt install -y openssh-server && sudo systemctl enable --now ssh`.

## 7. SSH-hardening

Uitgevoerd nadat de sleutelaanmelding werkt, en een tweede sessie opengehouden tijdens het testen.

```bash
sudo nano /etc/ssh/sshd_config
```

In file onderstaande regels "uncomment" gemaakt en op "no" gezet.

```text
PasswordAuthentication no
PermitRootLogin no
```


```bash
sudo sshd -t
sudo systemctl reload ssh
sudo sshd -T | grep -E "passwordauthentication|permitrootlogin"
```

`sshd -t` toonde niets. `sshd -T` moet beide instellingen op `no` tonen.

**Negatieve test vanaf pc:**

```powershell
ssh -o PubkeyAuthentication=no sander@10.20.27.201
```

**Controle:** het resultaat is `Permission denied (publickey)` en er verschijnt geen wachtwoordprompt.

> Doe geen `restart` van SSH zolang `sshd -t` een fout meldt. Een foute configuratie die herstart wordt, sluit je buiten. Via de Proxmox-console kom je er dan nog in.

## 8. Tailscale

**8.1 Eenmalig in de Tailscale-adminconsole** (*Access controls → JSON editor*): zorg dat het blok `tagOwners` actief is (niet uitgecommentarieerd):

```json
"tagOwners": {
    "tag:edge":  ["autogroup:admin"],
    "tag:media": ["autogroup:admin"],
    "tag:game":  ["autogroup:admin"]
},
```

Opgeslaan met save. Alleen een admin mag de tags toewijzen.

**8.2 Installeren op elke VM:**

```bash
sudo apt install -y curl
curl -fsSL https://tailscale.com/install.sh -o install-tailscale.sh
less install-tailscale.sh        # script nalezen
sh install-tailscale.sh
systemctl is-active tailscaled
tailscale version
```

**8.3 Koppelen aan het tailnet:**

```bash
sudo tailscale up --hostname=<hostname> --advertise-tags=tag:<tag>
```

Een login-URL verscheen. Ik opende die in een browser en keurde de node goed. Ik kopieerde het commando uit het document in plaats van het over te typen: een typefout in de tag (`tag:egde`) geeft de fout *requested tags are invalid or not permitted*.

> Verbind **niet** met `--advertise-routes` of `--advertise-exit-node`: subnetroutes en exit nodes zijn niet toegestaan.

**Controle:**

```bash
tailscale status
tailscale ip -4
tailscale ping <andere-node>
```

In de adminconsole onder **Machines** staan drie nodes met de juiste naam en tag. Noteer de `100.x`-adressen in het IP-plan.

## 9. Basisinventaris van luisterende poorten ("voor")

Op elke VM, voor de installatie van Docker en de diensten:

```bash
sudo ss -tulpn
```

Uitvoer bewaard (zonder publieke IP-adressen) in `docs/testing/Luisterpoort-inventaris-voor/`. Na de installatie van Docker maak je dezelfde inventaris opnieuw (`docs/testing/Luisterpoort-inventaris-na/`) en vergelijk je. De vergelijking en de bevindingen staan in [`../testing/listening-ports.md`](../testing/listening-ports.md).

## 10. Docker Engine en Compose

Op elke VM, volgens beslissing [`006`](../architecture/decisions/006-docker-installeren-via-officiele-repository.md). Ik installeer uit de officiële Docker-repository en voeg mijn gebruiker niet toe aan de groep `docker`: alle Docker-opdrachten gaan met `sudo`.

Eerst controleren dat er niets conflicteert:

```bash
dpkg -l | grep -E "docker|podman|containerd|runc"
systemctl is-active ufw firewalld
sudo ss -tulpn
```

Daarna de repository toevoegen en installeren met de stappen uit `006` (sleutel in `/etc/apt/keyrings`, `docker.sources`, dan `docker-ce`, `docker-ce-cli`, `containerd.io`, `docker-buildx-plugin`, `docker-compose-plugin`).

**Controle:**

```bash
sudo systemctl is-active docker
sudo docker --version
sudo docker compose version
```

Docker is `active` en beide versies verschijnen.

## 11. Repository en geheimen op de VM's

Elke dienst heeft een eigen map in de repository en draait als eigen Compose-project vanuit `/home/sander/<dienst>`:

| VM | Mappen (Compose-projecten) |
|---|---|
| `edge01` | `dns`, `traefik` |
| `media01` | `authentik`, `jellyfin`, `adminapp`, `join-page` |
| `game01` | `minecraft`, `world-map` |

1. Kopieer de map van de dienst naar de VM (met `scp` of `git clone`). Over Tailscale of het labadres, met mijn SSH-sleutel.
2. Maak in elke map de `.env` uit het voorbeeld: `cp .env.example .env`.
3. Vul de waarden in. Geheimen (zoals `PG_PASS` en `AUTHENTIK_SECRET_KEY`) genereer ik op de VM met `openssl rand`. Ze komen alleen in `.env` met rechten `600`.
4. Controleer dat `.env` niet in Git staat.

```bash
chmod 600 .env
git check-ignore -v .env
```

**Controle:** `git check-ignore` toont de regel uit `.gitignore` die `.env` uitsluit. In de repository staat alleen `.env.example`.

Naast de losse projecten staat per VM een `compose.yml` die alle diensten van die VM bundelt (`include:`). Daarmee controleer ik de volledige configuratie zonder iets te starten:

```bash
sudo docker compose -f compose.yml config -q
```

De uitvoer is leeg en de exitcode is `0`. Start dit gebundelde bestand niet naast de losse projecten: de containernamen zijn vast en zouden botsen.

## 12. `edge01`: DNS, certificaten en Traefik

**12.1 Interne DNS** ([`008`](../architecture/decisions/008-interne-dns-met-split-dns.md)). In `edge01/dns` staan twee dnsmasq-containers: `dns-lan` (labadres) en `dns-ts` (Tailscale-adres). Daarna in de Tailscale-adminconsole de Split DNS-regel voor `pixelpeak.test` naar het Tailscale-adres van `edge01` zetten.

```bash
cd ~/dns
sudo docker compose up -d --build
sudo docker compose ps
```

**Controle:** beide containers draaien en `dig @10.20.27.201 jellyfin.pixelpeak.test` geeft `10.20.27.201` (test `DNS-01`).

**12.2 Lab-CA en servercertificaat** ([`013`](../architecture/decisions/013-lab-ca-en-certificaten.md)). Op `edge01` maak ik met `openssl` een kleine CA (`PixelPeak Lab CA`) en een servercertificaat voor `pixelpeak.test` met SAN-namen voor `jellyfin`, `auth`, `admin`, `join` en `map`. De map `certs/` staat niet in Git. Alleen het publieke `ca.crt` wordt verspreid.

**12.3 Traefik** ([`009`](../architecture/decisions/009-traefik-als-reverse-proxy.md)):

```bash
cd ~/traefik
sudo docker compose up -d
sudo docker compose ps
```

**Controle:**

```bash
curl -sk -o /dev/null -w "%{http_code}\n" https://jellyfin.pixelpeak.test --resolve jellyfin.pixelpeak.test:443:10.20.27.201
```

Het dashboard is uitgeschakeld en poort 8080 is niet gepubliceerd. Een code `302` of `502` bevestigt dat Traefik antwoordt. `502` betekent dat de backend nog niet draait.

## 13. `media01`: Authentik, Jellyfin, adminapp en uitnodigingspagina

Start de diensten in deze volgorde, elk vanuit zijn eigen map:

```bash
cd ~/authentik && sudo docker compose up -d
cd ~/jellyfin  && sudo docker compose up -d
cd ~/adminapp  && sudo docker compose up -d
cd ~/join-page && sudo docker compose up -d
```

**Controle:** `sudo docker ps` toont zes containers (`authentik-server`, `authentik-worker`, `authentik-postgresql`, Jellyfin, adminapp, uitnodigingspagina), allemaal `healthy`. Authentik ([`011`](../architecture/decisions/011-authentik-op-media01.md)) luistert alleen op `10.20.27.202:9000` en PostgreSQL staat alleen in het interne netwerk `authentik_db`.

## 14. Firewallregels op de backendpoorten

Voorkomt dat een andere machine de backends rechtstreeks bereikt en Traefik en Authentik omzeilt ([`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md), [`017`](../architecture/decisions/017-wereldkaart-op-game01.md)). Gedaan op `media01` (poorten 8080, 8081, 8096, 9000) en op `game01` (poort 8090), met het bestand uit de map `firewall/` van de betreffende VM:

```bash
sudo install -m 0755 pp-docker-user.sh /usr/local/sbin/pp-docker-user.sh
sudo install -m 0644 pp-docker-user.service /etc/systemd/system/pp-docker-user.service
sudo systemctl daemon-reload
sudo systemctl enable --now pp-docker-user.service
```

**Controle:**

```bash
sudo iptables -S DOCKER-USER
systemctl is-enabled pp-docker-user.service
```

De keten toont één `DROP`-regel voor de poorten, met uitzondering van `10.20.27.201`. Meet daarna vanaf een andere machine: `curl` naar de poorten geeft `000` (time-out), vanaf `edge01` geeft het de normale codes (tests `PRX-02`, `PRX-03`, `WEB-02`).

## 15. Authentik instellen (via de webinterface)

Voor deze stappen log ik in als `akadmin` op `https://auth.pixelpeak.test`. De precieze instellingen staan in de beslissingsnotities. Dit is de volgorde:

1. **Groepen** aanmaken: `pp-pending-players`, `pp-playtesters`, `pp-map-viewers`, `pp-media-users`, `pp-it-admins`.
2. **Enrollment** ([`012`](../architecture/decisions/012-enrollment-met-uitnodiging.md)): de flow `PixelPeak enrollment` met een uitnodigingsstage (`Continue flow without invitation` uit) en `User Write` met `Create users group` = `pp-pending-players`. Uitnodigingen zijn eenmalig en krijgen een korte vervaldatum.
3. **Jellyfin** ([`014`](../architecture/decisions/014-jellyfin-sso-met-authentik.md)): applicatie `Jellyfin` met een OAuth2/OpenID-provider (confidential, strikte redirect-URI), gebonden aan `pp-media-users` en `pp-it-admins`. In Jellyfin installeer ik de plugin `SSO Authentication` en vul ik de provider in. Het client secret blijft in de pluginconfiguratie op `media01` en komt niet in Git.
4. **Adminapp** ([`015`](../architecture/decisions/015-adminapp-met-forward-auth.md)): een forward-auth-provider (*single application*) voor `https://admin.pixelpeak.test`, een applicatie `PixelPeak admin` gebonden aan `pp-it-admins`, gekoppeld aan de ingebouwde outpost, met een eigen autorisatieflow die TOTP afdwingt.
5. **Wereldkaart** ([`017`](../architecture/decisions/017-wereldkaart-op-game01.md)): provider `pp-map-proxy` (forward auth, *single application*, zonder TOTP) en applicatie `PixelPeak wereldkaart` gebonden aan `pp-map-viewers`.

Vervolgens de testgebruikers aanmaken ([`identity-access-matrix.md`](../access/identity-access-matrix.md)) en de toegang controleren met `IAM-01` t.e.m. `IAM-05`.

**Controle:** `pp-test-media` komt in Jellyfin en niet op de adminapp of de kaart. `pp-test-it` komt op de adminapp na TOTP. `pp-test-map` ziet de kaart. Een gebruiker in alleen `pp-pending-players` bereikt niets (`IAM-05`).

## 16. `game01`: Minecraft en wereldkaart

Bij een nieuwe VM bestaat het volume met de wereld nog niet. De kaartgenerator leest dat volume en definieert het als extern, dus maak het eerst:

```bash
sudo docker volume create minecraft_mc-data
cd ~/minecraft && sudo docker compose up -d
cd ~/world-map && sudo docker compose up -d
```

De configuratie van de server (versie `1.21.11`, maximaal vijf spelers, `online-mode`, whitelist aan, RCON uit) staat in [`007`](../architecture/decisions/007-minecraft-server-configuratie.md).

**Controle:** beide containers zijn `healthy` en het statusbericht van de server komt terug:

```bash
python3 scripts/mc-status.py <adres-van-game01>
```

De uitvoer toont de versie, het aantal spelers (`0/5`) en de MOTD, zonder spelersnamen.

**De kaart genereren** (alleen op aanvraag, na verkenning van de wereld):

```bash
cd ~/world-map
sudo docker compose --profile generate run --rm map-generator
```

De kaart is een momentopname. Is de wereld nog nooit verkend, dan toont ze bijna niets. Ik liet de server toen met `forceload` een klein gebied genereren en hief dat daarna op (zie [`017`](../architecture/decisions/017-wereldkaart-op-game01.md)). Stop de Minecraft-server kort voor het genereren, zodat de wereld volledig is opgeslagen.

## 17. Beheer

**Controle van de VM's.** Op elke VM:

```bash
bash scripts/healthcheck.sh
```

Het script toont uptime, geheugen, schijf, de status van Docker en Tailscale en alle containers, en eindigt met exitcode 1 als er iets niet klopt. Het toont geen geheimen en geen publieke IP-adressen. Er is geen automatische bewaking of waarschuwing (zie [`resource-budget.md`](../architecture/resource-budget.md)).

**Herstarten van een dienst.** Per dienst vanuit zijn map: `sudo docker compose down` en `sudo docker compose up -d`. Dit testte ik als `PVE-02`. Het stoppen van `adminapp`, `join-page`, `world-map` en de Authentik-worker duurt ongeveer elf seconden. Daarna zijn alle containers weer `healthy` en staan de gebruikers en groepen er nog.

**Na een herstart van `media01` of `game01`.** Controleer dat de firewallregel terug is (`sudo iptables -S DOCKER-USER`). De service start na Docker, dus er is een kort venster waarin de poorten open zijn (risico `R-07`).

**Als `media01` plots niet meer bereikbaar is.** Controleer eerst in Proxmox of de VM nog draait (taakgeschiedenis, `VM 102`). Bij het incident van 2026-12-10 had de host het proces van de VM beëindigd omdat het geheugen van de host op was ([`incident-report.md`](incident-report.md)). Start de VM, controleer met `healthcheck.sh` en kijk in de syslog van de host naar `Out of memory`.

## 18. Gebruikers beheren

Volledige stappen staan in [`enrollment-lifecycle.md`](../access/enrollment-lifecycle.md). Samengevat:

**Nieuwe speler goedkeuren:**

1. In Authentik: de gebruiker toevoegen aan `pp-playtesters` en verwijderen uit `pp-pending-players`.
2. In de Tailscale-policy: zijn account toevoegen aan `group:minecraft`.
3. In de Minecraft-whitelist: zijn spelersnaam toevoegen.

**Gebruiker offboarden (twee stappen voor Jellyfin):**

1. In Authentik: de gebruiker deactiveren (**Is actief** uit).
2. In Jellyfin (Dashboard, **Apparaten**): de apparaten van die gebruiker verwijderen. Zonder deze stap blijft een bestaande sessie werken.
3. In de Tailscale-policy: het account uit `group:minecraft` halen.
4. In de Minecraft-whitelist: de spelersnaam verwijderen.

**Geen geheimen in het dossier.** Voeg geen wachtwoorden, uitnodigingslinks, Tailscale-sleutels, client secrets, tokens, TOTP-gegevens, persoonlijke e-mailadressen of ongeredigeerde publieke IP-adressen toe aan Git, screenshots of documentatie. Staat er toch een geheim in Git, dan stop ik, trek ik het in, maak ik een nieuw geheim aan en documenteer ik het incident zonder het geheim te herhalen.

## Algemene opmerkingen

- Voer elke stap uit in de console van de juiste VM en controleer de prompt (`sander@<hostname>`) vóór je iets wijzigt.
- Noteer fouten en bijsturingen in [`process-log.md`](process-log.md).
- Neem geen secrets op in dit document.
