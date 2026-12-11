# Netwerkplan Proxmox

Hier beschrijf ik hoe de drie VM's op het netwerk van de buitenste Proxmox-machine zitten. De adressen en de Tailscale-gegevens staan in [`docs/network/ip-plan.md`](../docs/network/ip-plan.md) en [`docs/network/zones-access-matrix.md`](../docs/network/zones-access-matrix.md). Ik herhaal ze hier niet.

## Opzet

- Alle drie de VM's (`edge01`, `media01`, `game01`) hangen met een VirtIO-netwerkkaart aan dezelfde bridge, `vmbr0`. De opdracht vereist geen extra bridge of VLAN en ik heb er ook geen gemaakt.
- De VM's staan op het labnetwerk `10.20.0.0/16` en hebben elk een vast adres in `10.20.27.0/24` (`.201`, `.202` en `.203`). De interfacenaam in Debian is `ens18`.
- De Proxmox-firewall op de netwerkkaarten staat uit. De filtering gebeurt in de VM's zelf (`DOCKER-USER`-regels voor de poorten van de backends) en in de Tailscale-policy.
- Er draait geen applicatieworkload op de Proxmox-host zelf.

## Toegang tot de Proxmox-host

Ik bereik de Proxmox-webinterface vanaf mijn laptop alleen via NetBird, dat mijn laptop op het labnetwerk zet. Met NetBird aan kan ik de VM's ook rechtstreeks via SSH op hun labadres bereiken. Dat gebruikte ik onder meer toen `media01` onbedoeld uitviel en Tailscale hem als offline toonde.

## Wat dit betekent voor de tests

- NetBird gebruikt het adresbereik `100.78.0.0/16`, en dat overlapt met het Tailscale-adres van `game01`. Metingen via Tailscale zijn daarom alleen geldig met NetBird uit. Bij een meting via de NetBird-interface (`wt0`) telt het resultaat niet mee (zie de ongeldige poging bij `VPN-03` in [`acceptance-tests.md`](../docs/testing/acceptance-tests.md)).
- Traefik op `edge01` bereikt de backends via de labadressen. Alleen `edge01` mag de backendpoorten van `media01` en `game01` bereiken (`PRX-03`, `MAP-03`).

## Beperkingen

- Ik controleerde de adressen `.201`, `.202` en `.203` op 2026-12-11 met `arping` op dubbel gebruik: er antwoordde telkens één apparaat, de verwachte VM (zie `ip-plan.md`).
- De buitenste Proxmox-machine is niet van mij. Ik heb er alleen gebruik van gemaakt en ik documenteer er geen instellingen van die ik niet zelf maakte.
