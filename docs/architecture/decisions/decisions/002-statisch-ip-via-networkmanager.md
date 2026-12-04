# 002 – Statisch IP via NetworkManager met masker /16

- **Status:** aanvaard
- **Datum:** `<datum>`

## Context
De VM's moeten een vast adres hebben binnen het groepsblok van `10.20.27.0/24`, met het labmasker `/16` en de door de docent opgegeven gateway (`10.20.0.1`). Na de Debian-installatie bleek NetworkManager het netwerk te beheren. `/etc/network/interfaces` bevat alleen `lo`.

## Beslissing
Het statische adres wordt ingesteld met `nmcli` op de bestaande verbinding:

- `edge01`: `10.20.27.201/16`
- `media01`: `10.20.27.202/16`
- `game01`: `10.20.27.203/16`
- gateway `10.20.0.1`, tijdelijke DNS `8.8.8.8`.

Voor elk adres is eerst met `arping` gecontroleerd dat het niet in gebruik is.

## Alternatieven
- **`/etc/network/interfaces` aanpassen.** Werkt niet als NetworkManager de interface beheert, en twee systemen naast elkaar zouden elkaar in de weg zitten.
- **DHCP met reservering.** Geen invloed op de labrouter, dus niet beschikbaar.
- **Masker `/24` of `/28`.** Niet toegestaan: de opdracht eist `/16`.

## Gevolgen
- De configuratie blijft behouden na een herstart.
- Een eerste poging met gateway `10.20.27.1` gaf geen internet. De gateway moet de labgateway zijn, niet een willekeurig adres in het groepsblok.
- DNS `8.8.8.8` is **tijdelijk**. Later draait interne DNS op `edge01` voor `*.pixelpeak.test`, en dan wordt de resolverconfiguratie herzien.