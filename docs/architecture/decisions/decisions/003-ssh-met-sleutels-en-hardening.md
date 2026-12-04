# 003 – SSH met sleutels en wachtwoordlogin uitschakelen

- **Status:** aanvaard
- **Datum:** `<datum>`

## Context
De opdracht vraagt beheer via SSH-sleutels en beperkt beheer tot de IT-beheerdersrol. SSH wordt niet door Authentik afgehandeld en moet apart beveiligd worden met Linux-accounts en sleutels.

## Beslissing
- Een Ed25519-sleutelpaar op de beheer-pc, met passphrase. De private sleutel verlaat de pc niet.
- De publieke sleutel staat op alle drie de VM's in `~/.ssh/authorized_keys` (rechten `700` en `600`).
- In `sshd_config` staan `PasswordAuthentication no` en `PermitRootLogin no`.
- Wijzigingen worden altijd eerst met `sshd -t` gecontroleerd en pas daarna herladen (`reload`, geen `restart`). Het resultaat wordt gecontroleerd met `sshd -T`.

## Alternatieven
- **Wachtwoordlogin laten staan.** Kwetsbaar voor brute-force en niet in lijn met de opdracht.
- **Een apart bestand in `sshd_config.d/`.** Houdt eigen wijzigingen netjes gescheiden. We pasten het hoofdbestand aan; beide zijn gelijkwaardig zolang er maar één plek is en `sshd -T` het effectieve resultaat bevestigt.
- **Tailscale SSH.** Valt buiten de scope: de opdracht wil dat SSH afzonderlijk met Linux-accounts en sleutels beveiligd blijft.

## Gevolgen
- Alleen wie de private sleutel (en passphrase) heeft kan inloggen. Verlies van de sleutel betekent dat toegang alleen nog via de Proxmox-console kan.
- Een syntaxfout in `sshd_config` (regel 57, ontbrekende waarde bij `PasswordAuthentication`) werd opgevangen door `sshd -t` voordat de service herladen werd. Zie [`process-log.md`](../../operations/process-log.md).
- Tests: `MGT-01` (positief) en een negatieve test met `ssh -o PubkeyAuthentication=no`.