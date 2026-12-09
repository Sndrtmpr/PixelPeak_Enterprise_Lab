# Risicoregister

Dit register bevat de resterende risico's en verbetervoorstellen van mijn PixelPeak-lab. Ik werk alleen. Elk risico krijgt een ID, een beschrijving, de huidige situatie, een beoordeling en een voorstel. Ik vul dit register aan naarmate het project vordert.

> Laatst bijgewerkt: 2026-12-09

| ID | Risico | Huidige situatie | Kans | Impact | Maatregel of voorstel | Status |
|---|---|---|---|---|---|---|
| `R-01` | **Opstartvolgorde Docker versus `tailscaled` op `game01` en `edge01`.** De Minecraft-poort op `game01` (`100.78.172.19`) en de DNS-poort 53 op `edge01` (`100.121.49.89`) zijn gebonden aan het Tailscale-adres. Start Docker voordat `tailscaled` dat adres heeft, dan kan de binding mislukken en is Minecraft na een herstart niet extern bereikbaar. | Geen probleem waargenomen bij één herstart van `game01` en twee herstarts van `edge01` (DNS op 2026-12-08, Traefik op 2026-12-09, poort 80 en 443 op het Tailscale-adres): de containers kwamen zelf terug en de bindingen op het LAN- en Tailscale-adres waren aanwezig. Ik stelde geen vaste opstartvolgorde in. | Laag tot middel (één proefrun, geen garantie) | Middel (Minecraft onbereikbaar tot handmatige herstart) | Voorstel: een systemd-drop-in zodat Docker na `tailscaled` start (`After=tailscaled.service`), of de herstarttest enkele keren herhalen. Bij een productieomgeving zou ik dit vastleggen en testen. | Open, geaccepteerd voor het lab |
| `R-02` | **Backends starten niet vanzelf na een herstart.** Traefik geeft `502` zolang een backend niet draait. | Na de herstart van `edge01` op 2026-12-09 draaide de testcontainer `whoami` niet meer (restart-policy `no`, bewust, want hij is tijdelijk). Traefik, `dns-lan` en `dns-ts` kwamen wel terug. Jellyfin op `media01` (`restart: unless-stopped`) kwam na een herstart op 2026-12-09 zelf terug en was `healthy`. | Middel voor de echte backends als ik de policy vergeet | Middel (dienst onbereikbaar tot handmatige start) | Voor elke echte backend `restart: unless-stopped` zetten en per VM een herstarttest doen. | Open, voor Jellyfin bevestigd (één proefrun), nog te controleren bij de overige backends |

## Opmerkingen

- Bewijs voor `R-01`: zie sectie 3 van [`acceptance-tests.md`](acceptance-tests.md) en notitie [`007`](../architecture/decisions/007-minecraft-server-configuratie.md).
- Andere resterende risico's staan voorlopig in [`../access/tailscale-policy.md`](../access/tailscale-policy.md) (sectie 9). Ik breng ze hier samen zodra het dossier af is.
