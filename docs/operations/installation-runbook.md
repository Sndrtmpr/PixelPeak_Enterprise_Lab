# Installatierunbook

Reproduceerbare stappen om de drie VM's (`edge01`, `media01`, `game01`) van nul op te bouwen. Dit document wordt aangevuld naarmate de opdracht vordert. Voor elke stap staat een **controle** waarmee je weet dat je naar de volgende stap kan.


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

Uitvoer bewaard (zonder publieke IP-adressen) in `docs/network/` of `docs/testing/`. Na de installatie van de diensten maak je dezelfde inventaris opnieuw en vergelijk je.

## 10. Nog uit te werken

- [*] Docker Engine en Docker Compose v2 installeren (repository-methode en versiecontrole)
- [ ] Tailscale-policy aanscherpen (tags, Minecraft-groep, DNS en Traefik voor gewone gebruikers)
- [ ] Split DNS en interne DNS op `edge01`
- [ ] Minecraft op `game01`
- [ ] Traefik, Jellyfin, uitnodigingspagina en wereldkaart
- [ ] Authentik, OIDC, forward auth en MFA

## Algemene opmerkingen

- Voer elke stap uit in de console van de juiste VM en controleer de prompt (`sander@<hostname>`) vóór je iets wijzigt.
- Noteer fouten en bijsturingen in [`process-log.md`](process-log.md).
- Neem geen secrets op in dit document.