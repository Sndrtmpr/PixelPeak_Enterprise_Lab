# 013 - Eigen lab-CA en certificaten voor `*.pixelpeak.test`

- **Datum:** 2026-12-09
- **Status:** uitgerold op `edge01` (Traefik) en `media01` (Jellyfin)
- **Gerelateerd:** [`009-traefik-als-reverse-proxy.md`](009-traefik-als-reverse-proxy.md), [`014-jellyfin-sso-met-authentik.md`](014-jellyfin-sso-met-authentik.md), [`../../testing/risk-register.md`](../../testing/risk-register.md)

## Context

Traefik gebruikte tot nu toe zijn automatische standaardcertificaat (`TRAEFIK DEFAULT CERT`). Dat is genoeg om met `curl -k` te testen, maar niet voor de SSO-koppeling: Jellyfin haalt de OpenID-discovery van Authentik op via `https://auth.pixelpeak.test` en weigert het standaardcertificaat. De logs toonden `RemoteCertificateNameMismatch` en `RemoteCertificateChainErrors`. Het certificaat had geen naam voor `auth.pixelpeak.test`, en de keten was niet vertrouwd. Voor `.test` bestaat geen publieke CA.

## Beslissing

Ik maak zelf een kleine CA en een servercertificaat met de namen van mijn diensten.

| Onderdeel | Keuze |
|---|---|
| CA | `PixelPeak Lab CA`, geldig 365 dagen, aangemaakt met `openssl` op `edge01` |
| Servercertificaat | `CN=pixelpeak.test` met SAN `jellyfin`, `auth`, `admin`, `join` en `map` onder `.pixelpeak.test`, 365 dagen |
| Traefik | `dynamic/tls.yml` stelt het certificaat in als standaardcertificaat. De map `certs` is read-only gemount. |
| Jellyfin | Het publieke `ca.crt` gaat in een bundel met de systeemcertificaten (`ca-bundle.crt`). `SSL_CERT_FILE` wijst ernaar. |
| Naamresolutie in Jellyfin | `extra_hosts` wijst `auth.pixelpeak.test` naar Traefik op `edge01` (`10.20.27.201`), want mijn split-DNS werkt niet in de container. |
| Git | `certs/` staat in `.gitignore`. Alleen `ca.crt` (publiek) verlaat `edge01`. |

## Alternatieven

- **Certificaatcontrole uitzetten in de plugin.** Er is een instelling die HTTPS-validatie versoepelt, maar dat zou een veilige keten onnodig verzwakken. Ik wil juist laten zien dat Jellyfin het certificaat controleert.
- **Alleen het standaardcertificaat vertrouwen.** Dat helpt niet, want het heeft geen geldige naam voor `auth.pixelpeak.test`.
- **Let's Encrypt.** Kan niet voor `.test` en vraagt publieke bereikbaarheid, wat buiten mijn opdracht valt.

## Verificatie

| Controle | Resultaat |
|---|---|
| Certificaat | `subject=CN=pixelpeak.test`, `issuer=CN=PixelPeak Lab CA`, vijf SAN-namen |
| Traefik levert het nieuwe certificaat | `openssl s_client ... -servername auth.pixelpeak.test` toonde dezelfde subject en issuer |
| Jellyfin vertrouwt het | `curl` in de container zonder `-k` gaf `200` op het discovery-document |
| Gevolg voor SSO | `JEL-01` en `JEL-02` slaagden (zie sectie 3f van de testmatrix) |

## Gevolgen

- De sleutel van het servercertificaat is leesbaar (`644`), want Traefik draait met `cap_drop: ALL` en kan anders de sleutel niet lezen. De CA-sleutel blijft `600`. Beide staan alleen op `edge01`.
- Certificaten verlopen na 365 dagen en moeten tijdig worden vernieuwd (risico `R-04`).
- Mijn laptop vertrouwt de CA niet vanzelf. Voor een schone browserervaring laad ik `ca.crt` in Windows. Voor de tests is dat niet nodig.
- Voor de volgende diensten (`admin`, `join`, `map`) hoef ik geen nieuw certificaat te maken, want de namen staan al in het certificaat.
