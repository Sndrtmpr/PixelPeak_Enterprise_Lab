# 006 – Docker Engine installeren via de officiële Docker-repository

- **Status:** aanvaard
- **Datum:** 2026-12-07

## Context

Alle applicaties in dit project draaien als containers via Docker Compose. Ik heb Docker Engine en Docker Compose v2 nodig op `edge01`, `media01` en `game01`. De opdracht vraagt een reproduceerbare installatiemethode en een controle dat beide componenten correct werken.

## Beslissing

Ik installeer Docker Engine met de officiële Docker-repository voor Debian, volgens de procedure op <https://docs.docker.com/engine/install/debian/>. Ik installeer op elke VM `docker-ce`, `docker-ce-cli`, `containerd.io`, `docker-buildx-plugin` en `docker-compose-plugin`.

Ik voeg mijn gebruiker **niet** toe aan de groep `docker`. Wie in die groep zit, heeft in de praktijk rootrechten op de VM. Ik gebruik `sudo docker …`.

## Voorbereiding

De Docker-documentatie raadt aan om vooraf conflicterende software en actieve firewalls te controleren. Hoewel ik zelf nog geen firewall instelde, voer ik die controles uit om zeker te zijn:

```bash
dpkg -l | grep -E "docker|podman|containerd|runc"
systemctl is-active ufw firewalld
sudo nft list ruleset
sudo ss -tulpn
```

- De eerste opdracht mag niets tonen. Staan er conflicterende pakketten, dan verwijder ik ze eerst zoals de Docker-documentatie beschrijft.
- Docker past zelf firewallregels aan. Gepubliceerde poorten van containers omzeilen firewalls zoals `ufw` en `firewalld`. Ik controleer daarom of die actief zijn.
- Met `ss -tulpn` bewaar ik de situatie vóór de installatie. Na de installatie vergelijk ik die met de nieuwe luisterende poorten.

## Uitgevoerde stappen

Op elke VM:

```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: $(. /etc/os-release && echo "$VERSION_CODENAME")
Components: stable
Signed-By: /etc/apt/keyrings/docker.asc
EOF

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

## Verificatie

Op elke VM voer ik uit:

```bash
sudo systemctl is-active docker
sudo docker --version
sudo docker compose version
sudo docker run --rm hello-world
```

| VM | `docker` actief | Docker-versie | Compose-versie | `hello-world` | Datum |
|---|---|---|---|---|---|
| `edge01` | `active` | `29.10.1` | `v5.8.1` | geslaagd | 2026-12-08 |
| `media01` | `active` | `29.10.1` | `v5.8.1` | geslaagd | 2026-12-08 |
| `game01` | `active` | `29.10.1` | `v5.8.1` | geslaagd | 2026-12-08 |

## Alternatieven

- **Het Debian-pakket `docker.io`.** Eenvoudig te installeren, maar het volgt een ander versieverloop dan de officiële Docker-pakketten, en de Compose-plugin heeft een andere pakketnaam. Ik wil dezelfde, gedocumenteerde versies als in de Docker-documentatie.
- **Het installatiescript `get.docker.com`.** Snel, maar minder transparant. Met de repositorymethode zie ik elke stap en kan ik ze reproduceren.
- **Rootless Docker of Podman.** Veiliger in theorie, maar valt buiten de scope van deze opdracht en maakt het publiceren van poorten en de Compose-aanpak complexer.

## Gevolgen

- Gepubliceerde containerpoorten worden door Docker rechtstreeks in de firewall geopend. Ik publiceer backendpoorten daarom altijd op het LAN-adres van de VM, bijvoorbeeld `10.20.27.202:8096:8096`, en niet op alle interfaces. Dat is nodig voor test `PRX-02`.
- Beperken tot verkeer vanaf `edge01` vraagt een extra firewallregel in de `DOCKER-USER`-keten op `media01` en `game01`. Dat werk ik uit bij de backendisolatie.
- Omdat mijn gebruiker niet in de groep `docker` zit, gebruik ik `sudo` voor elk Docker-commando. Dat is minder handig, maar beperkt de rechten.
- Ik vergelijk de luisterende poorten voor en na de installatie en noteer afwijkingen in het runbook.
- Het runbook ([`installation-runbook.md`](../../operations/installation-runbook.md)) krijgt een sectie voor deze installatie, zodat ze reproduceerbaar is.