# Overzicht van beslissingen

Elke belangrijke keuze in dit project staat in een eigen notitie met context, beslissing, alternatieven en gevolgen. Deze index toont ze in volgorde, met de dienst of het onderwerp en de tests die de keuze bevestigen. De notities zijn in de ik-vorm geschreven, want ik voer de opdracht alleen uit (zie [`005`](005-solo-uitvoering-en-compensatie-voor-review.md)).

| Nr. | Beslissing | Onderwerp | Datum | Bewijs (tests) |
|---|---|---|---|---|
| [001](001-vers-installeren-in-plaats-van-klonen.md) | VM's vers installeren in plaats van klonen | Proxmox, VM's | 2026-11-27 | VM-inventaris |
| [002](002-statisch-ip-via-networkmanager.md) | Statisch IP via NetworkManager met masker /16 | Netwerk | 2026-11-27 | [`ip-plan.md`](../../network/ip-plan.md) |
| [003](003-ssh-met-sleutels-en-hardening.md) | SSH met sleutels en wachtwoordlogin uitschakelen | Beheer | 2026-11-28 | `MGT-01` |
| [004](004-tailscale-per-vm-met-tags.md) | Tailscale op elke VM met een eigen tag | Tailscale | 2026-11-28 | `VPN-01` t.e.m. `VPN-04` |
| [005](005-solo-uitvoering-en-compensatie-voor-review.md) | Solo-uitvoering en compensatie voor ontbrekende review | Werkwijze | 2026-11-28 | pull requests, checklist |
| [006](006-docker-installeren-via-officiele-repository.md) | Docker Engine via de officiële repository | Docker | 2026-12-07 | verificatiestappen in de notitie |
| [007](007-minecraft-server-configuratie.md) | Minecraft-server op `game01` | Minecraft | 2026-12-08 | `MC-01` deel 1, `MC-02` |
| [008](008-interne-dns-met-split-dns.md) | Interne DNS met Split DNS op `edge01` | DNS | 2026-12-08 | `DNS-01` |
| [009](009-traefik-als-reverse-proxy.md) | Traefik als reverse proxy op `edge01` | Reverse proxy | 2026-12-08 | `PRX-01`, `PRX-02`, `PRX-03` |
| [010](010-jellyfin-op-media01.md) | Jellyfin op `media01` | Media | 2026-12-09 | `PRX-01` (WebSocket, direct play) |
| [011](011-authentik-op-media01.md) | Authentik op `media01` | Identiteit | 2026-12-09 | `IAM-01` t.e.m. `IAM-06` |
| [012](012-enrollment-met-uitnodiging.md) | Enrollment met eenmalige uitnodiging | Identiteit | 2026-12-09 | `IAM-03`, `IAM-04`, `IAM-05` |
| [013](013-lab-ca-en-certificaten.md) | Eigen lab-CA en certificaten voor `*.pixelpeak.test` | TLS | 2026-12-09 | `JEL-01`, `JEL-02` |
| [014](014-jellyfin-sso-met-authentik.md) | Jellyfin SSO met Authentik | Identiteit, media | 2026-12-09 | `JEL-01`, `JEL-02`, `IAM-05` |
| [015](015-adminapp-met-forward-auth.md) | Adminapp met Authentik forward auth | Identiteit | 2026-12-09 | `IAM-01`, `IAM-02`, `FAIL-01` |
| [016](016-firewall-op-backendpoorten-media01.md) | Firewallregel op de backendpoorten van `media01` | Segmentatie | 2026-12-10 | `WEB-02`, `PRX-02`, `PRX-03` |
| [017](017-wereldkaart-op-game01.md) | Statische wereldkaart op `game01` achter Authentik | Kaart | 2026-12-10 | `MAP-01`, `MAP-02`, `MAP-03`, `FAIL-01` |

De testen staan in [`acceptance-tests.md`](../../testing/acceptance-tests.md). Waar een beslissing later werd aangepast (bijvoorbeeld het standaardcertificaat van Traefik in [`009`](009-traefik-als-reverse-proxy.md), later vervangen door de lab-CA in [`013`](013-lab-ca-en-certificaten.md)), staat dat in de notitie zelf.

## Hoe ik beslissingen vastleg

- Eén notitie per beslissing, genummerd in de volgorde waarin ik ze nam.
- Vaste opbouw: context, beslissing, alternatieven, verificatie en gevolgen.
- Een beslissing die ik later wijzig, krijgt een aanvulling in dezelfde notitie of een nieuwe notitie die ernaar verwijst. Ik pas een oude beslissing niet stilzwijgend aan.
- Bij een grote beslissing noem ik de tests die ze bevestigen. De mijlpalen en de commits waarin ze zijn uitgevoerd, staan in [`process-log.md`](../../operations/process-log.md).

## Keuzes zonder eigen notitie

Enkele keuzes staan in het document waar ze het best thuishoren:

| Keuze | Waar |
|---|---|
| Tailscale-policy met groepen en grants | [`tailscale-policy.md`](../../access/tailscale-policy.md) |
| Zones en toegangsregelmatrix | [`zones-access-matrix.md`](../../network/zones-access-matrix.md) |
| Geheugenbudget en VM-groottes | [`resource-budget.md`](../resource-budget.md) |
| Groepen en testgebruikers in Authentik | [`identity-access-matrix.md`](../../access/identity-access-matrix.md) |
| Offboarding in twee stappen | [`enrollment-lifecycle.md`](../../access/enrollment-lifecycle.md) |
