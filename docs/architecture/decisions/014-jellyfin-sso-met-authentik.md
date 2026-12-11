# 014 - Jellyfin SSO met Authentik

- **Datum:** 2026-12-09
- **Status:** uitgerold en getest (`JEL-01`, `JEL-02`, deel van `IAM-05`); pluginversie door de docent vrijgelaten (zie Context)
- **Gerelateerd:** [`010-jellyfin-op-media01.md`](010-jellyfin-op-media01.md), [`011-authentik-op-media01.md`](011-authentik-op-media01.md), [`012-enrollment-met-uitnodiging.md`](012-enrollment-met-uitnodiging.md), [`013-lab-ca-en-certificaten.md`](013-lab-ca-en-certificaten.md)

## Context

Jellyfin heeft geen eigen OIDC-ondersteuning. De opdracht vraagt om Jellyfin via een SSO/OIDC-plugin met Authentik te koppelen, met de door de docent goedgekeurde pluginversie. Ik stuurde de docent een mail met de vraag welke versie dat is. De docent antwoordde op 2026-12-10 dat ik zelf de versie mag kiezen. Ik kies de nieuwste versie die Jellyfin me aanbiedt, 4.0.0.4.

## Beslissing

| Onderdeel | Keuze |
|---|---|
| Plugin | `SSO Authentication` 4.0.0.4 uit de 9p4-repository (catalogus van Jellyfin 10.11.11) |
| Authentik | Applicatie `Jellyfin` met een OAuth2/OpenID-provider. Client type confidential, impliciete toestemming, strikte redirect-URI voor `https://jellyfin.pixelpeak.test/sso/OID/redirect/authentik`. |
| Toegang | Alleen `pp-media-users` en `pp-it-admins` zijn aan de applicatie gebonden. `pp-pending-players` kan er niet in. |
| Plugin-instellingen | Provider `authentik`, endpoint = issuer-URL van de provider, role claim `groups`, rollen `pp-media-users` en `pp-it-admins`, `pp-it-admins` als beheerdersrol, schema `https`, geen extra scopes, alle bibliotheken ingeschakeld |
| Bekende proxy | `10.20.27.201` (Traefik) in Jellyfin onder Netwerk, zodat de plugin de juiste `https`-redirect bouwt |
| Geheimen | Client ID en secret staan niet in Git. Het secret staat in de pluginconfiguratie in `media01/jellyfin/data/config` en ik zette er geen waarden voor in `.env.example`. |

## Alternatieven

- **LDAP-plugin met een Authentik-outpost.** Authentik beschrijft deze route zelf. Ze vraagt een extra outpost en een serviceaccount. De opdracht vraagt expliciet om SSO/OIDC, dus dit was geen optie.
- **Een andere fork van de plugin.** Er bestaan forks voor 10.11. Ik kies de versie die Jellyfin zelf aanbiedt. De docent liet de keuze aan mij.

## Verificatie

| Test | Resultaat |
|---|---|
| `JEL-01` | `pp-test-media` logde in via Authentik en kwam terug in Jellyfin |
| `JEL-02` | `pp-test-invited` kreeg `Toestemming geweigerd` van Authentik |
| `IAM-05` (Jellyfin-deel) | De pending-gebruiker bereikte Jellyfin niet |

## Incidenten tijdens de uitrol

1. De plugin gaf `Provider does not exist`. In `SSO-Auth.xml` stonden `Enabled` en `EnableAuthorization` op `false` en `AdminRoles` leeg: het formulier had die waarden niet bewaard. Ik zette ze opnieuw aan en controleerde het bestand.
2. Daarna faalde de discovery op het certificaat van Traefik. Dat staat in [`013`](013-lab-ca-en-certificaten.md).

## Gevolgen

- **Externe plugin.** De oorspronkelijke repository is gearchiveerd en de plugin komt niet van het Jellyfin-team. Ik noteer dit als risico (`R-03`).
- **Secret in platte tekst.** De pluginconfiguratie bewaart het client secret als platte tekst. `./data` mag daarom nooit in Git.
- **Rechten bij 10.11.** Er is een bekend probleem waarbij de plugin op Jellyfin 10.11 sommige rechten (beheerder, bibliotheektoegang) niet blijvend opslaat. Bij `pp-test-it` bleven de beheerrechten wel staan, ook na een herstart. Mijn ontwerp hangt er niet van af: wie mag inloggen bepaalt Authentik via de bindings.
- **Rechten van een mediagebruiker.** `pp-test-media` zag na het inloggen alleen de bibliotheek `Films` en geen beheeropties in Jellyfin.
- **Rechten van een beheerder.** `pp-test-it` (in `pp-it-admins`) kreeg na de eerste login via SSO beheerrechten in Jellyfin (sectie `Beheer` zichtbaar). Bij een tweede login bleef `Beheer` zichtbaar. Na een herstart van Jellyfin stond het beheerrecht nog aan in het profiel (gecontroleerd met het lokale beheerdersaccount) en kwam `Beheer` terug na de volgende SSO-login.
- **Geen account voor een geweigerde gebruiker.** `pp-test-invited` staat niet in de gebruikerslijst van Jellyfin, want Authentik weigerde hem eerder.
- **Afgerond.** `VPN-01` slaagde op 2026-12-10. Het eerder genoemde werk voor `PRX-02` (backend-isolatie) en de koppeling van de adminapp en de kaart via forward auth is inmiddels gedaan, zie [`015`](015-adminapp-met-forward-auth.md), [`016`](016-firewall-op-backendpoorten-media01.md) en [`017`](017-wereldkaart-op-game01.md).
