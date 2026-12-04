# 001 – VM's vers installeren in plaats van klonen

- **Status:** aanvaard
- **Datum:** `<datum>`

## Context
We hebben drie Debian-VM's nodig met verschillende schijfgroottes: 10 GB (`edge01`), 28 GB (`media01`) en 12 GB (`game01`). De opdracht staat het klonen van een minimale template uitdrukkelijk toe. Na `edge01` hebben we `media01` eerst als kloon aangemaakt.

## Beslissing
Elke VM wordt vers geïnstalleerd vanaf de Debian-ISO. De kloon van `media01` is verwijderd en opnieuw aangemaakt.

## Alternatieven
- **Klonen van `edge01`.** Sneller, maar een kloon erft de schijfgrootte (10 GB), het statische IP, de hostname, de machine-ID en de SSH-hostsleutels. Die moeten allemaal per kloon uniek gemaakt worden. De schijf van `media01` vergroten vraagt bovendien een aanpassing van partitie en bestandssysteem, wat met de standaardindeling lastig is.
- **Een template maken na de basisconfiguratie.** Een goede aanpak, maar voor drie VM's is de winst beperkt.

## Gevolgen
- Elke VM krijgt meteen de juiste schijfgrootte en een unieke identiteit.
- De installatie kost per VM meer tijd en is minder uniform. Daarom staan alle stappen en keuzes in [`installation-runbook.md`](../../operations/installation-runbook.md), zodat ze reproduceerbaar zijn.
- Tailscale en Docker worden per VM apart geïnstalleerd, zodat elke VM een eigen tailnet-identiteit heeft.

> Controleer of dit ook voor `game01` geldt en pas de tekst aan indien nodig.