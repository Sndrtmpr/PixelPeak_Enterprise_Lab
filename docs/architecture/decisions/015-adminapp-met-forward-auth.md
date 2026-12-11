# 015 - Adminapp met Authentik forward auth

- **Datum:** 2026-12-09
- **Status:** uitgerold en getest (`IAM-01`, `IAM-02`, deel van `FAIL-01`); rechtstreekse toegang tot de backend is daarna afgesloten (`PRX-03`, [`016`](016-firewall-op-backendpoorten-media01.md))
- **Gerelateerd:** [`009-traefik-als-reverse-proxy.md`](009-traefik-als-reverse-proxy.md), [`011-authentik-op-media01.md`](011-authentik-op-media01.md), [`012-enrollment-met-uitnodiging.md`](012-enrollment-met-uitnodiging.md), [`014-jellyfin-sso-met-authentik.md`](014-jellyfin-sso-met-authentik.md)

## Context

De opdracht vraagt een kleine adminapp die geen eigen OIDC heeft, alleen via Traefik bereikbaar is, alleen aan de groep `pp-it-admins` is toegestaan en TOTP als step-up vereist. De app mag alleen niet-gevoelige identiteitsinformatie tonen, mag headers alleen vertrouwen van Traefik en moet dichtgaan als Authentik uitvalt. Ik gebruik een kleine Python-app die alleen de identiteitsheaders en de forwarded host tonen. Cookies en tokens toont ze niet.

## Beslissing

| Onderdeel | Keuze |
|---|---|
| Authenticatie | Traefik forward auth naar de ingebouwde outpost van Authentik, in de modus *single application* voor `https://admin.pixelpeak.test` |
| Middleware-volgorde | `secure-headers`, dan `strip-identity-headers`, dan `authentik`. De tweede verwijdert alle `X-authentik-*`-headers die een client zelf meestuurt, zodat alleen Authentik ze nog kan zetten. |
| Fail-closed | Als Authentik of de outpost niet antwoordt, geeft Traefik een fout en bereikt het verzoek de app niet |
| Outpost-pad | Een aparte router voor `admin.pixelpeak.test` met het pad `/outpost.goauthentik.io/` (prioriteit 15) naar Authentik, zoals de documentatie voor één applicatie vraagt |
| Toegang | De applicatie `PixelPeak admin` is alleen gebonden aan de groep `pp-it-admins` |
| TOTP als step-up | Een eigen autorisatieflow (`PixelPeak admin authorization`) met één stage: een *Authenticator Validation Stage* met alleen het apparaattype TOTP en *Not configured action* op `Deny`. De provider gebruikt deze flow, dus Jellyfin en andere applicaties merken er niets van. |
| App-container | Python-image met vaste tag, niet als root, `read_only`, alle capabilities weg, `no-new-privileges`, 128 MB en 0,25 CPU, in een eigen `apps`-netwerk gescheiden van Authentik en PostgreSQL |
| Netwerk | De app luistert alleen op het LAN-adres van `media01` (poort 8080), niet op het Tailscale-adres |

## Alternatieven

- **OIDC in de app.** De opdracht verbiedt een eigen OIDC-koppeling voor deze app, en forward auth houdt de app klein.
- **Forward auth op domeinniveau.** Dit past bij meerdere apps onder één hoofddomein. Ik heb hier één app per hostnaam en wil dat de bindings per applicatie staan.
- **TOTP in de algemene loginflow.** Dan moet elke gebruiker overal TOTP gebruiken. Ik wil het alleen voor de beheerapp, dus gebruik ik de autorisatieflow van die ene provider.

## Verificatie

| Test | Resultaat |
|---|---|
| `IAM-01` | `pp-test-it` kwam na wachtwoord en TOTP bij de adminapp. `pp-test-media` werd door Authentik geweigerd. |
| `IAM-02` | Een verzoek met zelf meegestuurde `X-authentik-username` en `X-authentik-groups` kreeg `302` naar Authentik, geen app-inhoud |
| `FAIL-01` (adminapp) | Met de Authentik-server gestopt gaf het ingelogde venster `Bad Gateway` en een nieuw venster `HTTP 500`, beide zonder app-inhoud. Na het starten werkte het inloggen weer. |

## Incidenten tijdens de uitrol

1. **`Not Found` op `admin.pixelpeak.test`.** De provider bestond, maar de applicatie `PixelPeak admin` niet, dus kende de outpost de hostnaam niet. Ik maakte de applicatie aan met de bestaande provider, de groepsbinding en de koppeling aan de ingebouwde outpost. Een testverzoek naar het forward-auth-pad gaf daarna `302` in plaats van `404`.
2. **Bestaande provider kiezen.** De wizard van Authentik maakt standaard een nieuwe provider. Voor een bestaande provider gebruik ik de andere optie van de knop *New Application*.
3. **Stagenaam.** Stagenamen moeten uniek zijn over alle soorten stages heen. Ik zocht de stage op naam (de lijst heeft meerdere pagina's) in plaats van een tweede aan te maken.
4. **Bereikbaarheid vanaf de laptop.** `scp` naar het LAN-adres van `media01` liep op een timeout. Via het Tailscale-adres werkte het. Traefik gebruikt voor de backends wel het LAN-adres, dat verandert niet.

## Gevolgen

- **Rechtstreekse toegang.** Wie poort 8080 op `media01` rechtstreeks bereikt, omzeilt Traefik en kan identiteitsheaders zelf meesturen. Ik beperk dat met een regel in `DOCKER-USER` bij `PRX-03` en noteer het als `R-06`.
- **Waarschuwing van Traefik.** De middleware `authentik` heeft geen `maxResponseBodySize`. Ik noteer dit als `R-05`.
- **Sessies.** Traefik vraagt Authentik bij elk verzoek opnieuw, dus een ingelogde sessie werkt niet zonder Authentik. Voor de beheerapp is dat gewenst.
- **Afgerond na deze notitie.** `FAIL-01` voor Jellyfin en de kaart (2026-12-10), `PRX-03` ([`016`](016-firewall-op-backendpoorten-media01.md)) en de koppeling van de kaart aan een eigen applicatie en groep ([`017`](017-wereldkaart-op-game01.md)).
