# Identity- en toegangsmatrix

Deze matrix toont welke groep in Authentik welke toegang geeft, en welke testgebruikers ik gebruik. Een lege cel (`-`) betekent dat ik geen toegang verwacht en, waar een test-ID staat, dat ik dat ook gemeten heb. Waar ik alleen de instelling gecontroleerd heb en geen aparte login testte, vermeld ik dat.

## Groepen

| Groep | Doel | Jellyfin | Adminapp | Wereldkaart | Minecraft |
|---|---|---|---|---|---|
| `pp-pending-players` | Net geregistreerd via uitnodiging, nog niet goedgekeurd. | - (`JEL-02`, `IAM-05`) | - (`IAM-05`) | - (`MAP-02`) | - |
| `pp-playtesters` | Goedgekeurde spelers. De groep zelf geeft geen webtoegang (`IAM-06`). | - | - | - | Via het VPN-recht (`group:minecraft` in Tailscale) en de whitelist, niet via deze groep. |
| `pp-map-viewers` | Mag de wereldkaart zien. | - | - | Ja (`MAP-01`) | - |
| `pp-media-users` | Mag Jellyfin gebruiken. | Ja (`JEL-01`, SSO) | - | - (`MAP-02`) | - |
| `pp-it-admins` | Beheer van de adminapp, met TOTP als tweede factor. | Ja, als beheerdersrol (binding gecontroleerd, zie Beperkingen) | Ja, met TOTP (`IAM-01`) - (`pp-test-it` geweigerd, 2026-12-11) | Beheer via SSH (zie Tailscale-policy) |

## Testgebruikers

| Gebruiker | Groep(en) | Doel van de gebruiker | Bewijs |
|---|---|---|---|
| `pp-test-invited` | `pp-pending-players` (tijdelijk `pp-playtesters` bij `IAM-06`) | Het pad uitgenodigd, pending, goedgekeurd. | `IAM-03`, `IAM-04`, `IAM-05`, `IAM-06`, `JEL-02`, `MAP-02` |
| `pp-test-media` | `pp-media-users` | Jellyfin via SSO; afgewezen op adminapp en kaart; deactivering. | `JEL-01`, `MAP-02`, `IAM-06` |
| `pp-test-it` | `pp-it-admins` (met TOTP) | Adminapp met step-up. | `IAM-01`, `IAM-02` |
| `pp-test-map` | `pp-map-viewers` | De wereldkaart. | `MAP-01` |
| `pp-test-playtester` | `pp-playtesters` | Een bestaande goedgekeurde speler. | Staat in de groep; ik gebruikte dit account niet voor een aparte test. |
| `akadmin` | Beheer van Authentik | Beheerdersaccount van Authentik zelf. | Auditevents van `IAM-06` |

## Het VPN-recht

In Tailscale bepaalt `group:minecraft` wie poort `25565` van `game01` bereikt, en `group:it-admins` wie via SSH (poort `22`) bij de VM's kan. Zie [`tailscale-policy.md`](tailscale-policy.md). Dit recht staat los van de groepen in Authentik. Bij `IAM-06` zette ik daarom beide kanten apart: eerst de groep in Authentik, daarna het account in `group:minecraft`.

## Principes

- **Least privilege.** Elke groep geeft één soort toegang. Een gebruiker die nergens in zit (of alleen in `pp-pending-players`) bereikt niets (`IAM-05`).
- **Toegang via Authentik, niet via de backend.** De adminapp en de kaart hangen achter forward auth in Traefik. De backends zijn met de firewall afgesloten voor alles behalve `edge01` (`PRX-03`, `MAP-03`).
- **Geen secrets in deze matrix.** Er staan geen wachtwoorden, e-mailadressen of tokens in.

## Beperkingen

- De cellen van `pp-it-admins` voor Jellyfin en de kaart controleerde ik op 2026-12-11 in Authentik, bij **Applicaties** onder de bindingen van elke applicatie. `Jellyfin` is gebonden aan `pp-media-users` en `pp-it-admins` (en aan niets anders), `PixelPeak wereldkaart` alleen aan `pp-map-viewers` en `PixelPeak admin` alleen aan `pp-it-admins`. Voor de kaart testte ik het resultaat ook: `pp-test-it` kreeg op `https://map.pixelpeak.test` `Toestemming geweigerd`. Voor Jellyfin testte ik geen inlog van `pp-test-it`; die cel volgt uit de binding.
- De toegang tot Minecraft zelf is niet getest, omdat ik geen gelicentieerd account heb (`MC-01`).
