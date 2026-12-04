# 004 – Tailscale op elke VM met een eigen tag

- **Status:** aanvaard
- **Datum:** `<datum>`

## Context
Tailscale levert externe bereikbaarheid. De opdracht eist drie afzonderlijke tailnet-nodes met herkenbare hostnames en een eigen tag per node. Subnetroutes en exit nodes zijn niet toegestaan, en lidmaatschap van het tailnet mag niet automatisch toegang tot alle nodes of poorten geven.

## Beslissing
- Tailscale wordt afzonderlijk geïnstalleerd op `edge01`, `media01` en `game01`, met de officiële installatiescript van tailscale.com (eerst nagelezen).
- Elke node krijgt een hostname en een tag: `tag:edge`, `tag:media`, `tag:game`.
- De tags zijn gedefinieerd in `tagOwners` van de tailnetpolicy, met `autogroup:admin` als eigenaar.
- Koppelen gebeurt interactief via een login-URL (`tailscale up --hostname=… --advertise-tags=…`).
- Er worden geen routes of exit nodes geadverteerd.

## Alternatieven
- **Auth keys met tag.** Netter voor automatisering, maar een sleutel is een secret dat niet in Git of het dossier mag. Voor drie VM's is interactief inloggen eenvoudiger.
- **Eén subnetrouter op `edge01`.** Expliciet verboden in de opdracht.
- **Tailscale alleen op `edge01`.** Dan is `game01` niet rechtstreeks bereikbaar voor de Minecraft-policy en voldoet de opdracht niet.

## Gevolgen
- Tags zonder `tagOwners` worden geweigerd. Eerst was het blok uitgecommentarieerd, en daarna gaf een typefout in de tag (`tag:egde`) dezelfde foutmelding. Beide staan in [`process-log.md`](../../operations/process-log.md).
- De standaardpolicy (*All users → All users*) is te breed en wordt later aangescherpt volgens de opdracht.
- De `100.x`-adressen staan in het IP-plan.