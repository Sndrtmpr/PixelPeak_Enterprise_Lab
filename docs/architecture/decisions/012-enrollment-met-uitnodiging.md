# 012 - Enrollment met eenmalige uitnodiging

- **Datum:** 2026-12-09
- **Status:** uitgerold en getest (`IAM-03`, `IAM-04`); `IAM-05` en `IAM-06` slaagden daarna
- **Gerelateerd:** [`011-authentik-op-media01.md`](011-authentik-op-media01.md), [`../../testing/acceptance-tests.md`](../../testing/acceptance-tests.md)

## Context

Nieuwe spelers mogen zich alleen registreren met een uitnodiging van mij. Na registratie hebben ze nog geen rechten: ze komen alleen in `pp-pending-players`. Rechten komen pas als ik ze handmatig in een goedgekeurde groep zet.

## Beslissing

Ik gebruik de wizard van Authentik (nieuwe enrollmentflow met uitnodigingsstage). De flow heet `PixelPeak enrollment` (slug `enrollment-with-invitation`).

| Stap | Instelling |
|---|---|
| `invitation-stage` (5) | `Continue flow without invitation` uit |
| prompt inloggegevens (10) | `username`, `password`, `password_repeat` |
| prompt gegevens (15) | naam en e-mail |
| User Write (20) | `Create users group` = `pp-pending-players`, gebruikers actief, type Intern |
| User Login (100) | standaard |

Uitnodigingen zijn eenmalig (`Single use`) en krijgen een korte vervaldatum (ongeveer een uur).

## Alternatieven

- **Open registratie.** Verworpen: iedereen met de URL kan een account maken.
- **Type Extern.** De wizard stelt dit voor, maar spelers zijn gewone gebruikers van mijn omgeving. Ik koos Intern. Dit is mijn keuze en geen eis uit de opdracht.
- **Extra beleid voor de vervaldatum.** Authentik had in oudere versies een kwetsbaarheid waarbij een verlopen uitnodiging bruikbaar bleef tot de opruimtaak draaide (CVE-2025-64708). In mijn eigen test werd een verlopen uitnodiging geweigerd, dus ik voegde geen beleid toe.

## Verificatie

| Test | Resultaat |
|---|---|
| `IAM-03` | Registratie lukt, gebruiker alleen in `pp-pending-players`, type Intern, uitnodiging verdwenen |
| `IAM-04` (a) | Hergebruikte link geweigerd |
| `IAM-04` (b) | Flow zonder `itoken` geweigerd |
| `IAM-04` (c) | Verlopen uitnodiging geweigerd |

Details en afwijkende eerdere metingen staan in sectie 3e van de testmatrix.

## Gevolgen

- Een ingelogde gebruiker kan de flow niet nogmaals gebruiken (`Flow is niet van toepassing op de huidige gebruiker`).
- Bij het testen deel ik privévensters: één vers venster per test, anders zijn resultaten onbetrouwbaar.
- Eerdere metingen met een korte vervaldatum waren verstoord door een verkeerd ingevulde datum (11-12) en gedeelde sessies. Ik herhaalde de test zuiver.
- Uitnodigingslinks zijn geheim. Ze staan niet in Git, screenshots of het dossier.
- Afgerond na deze notitie: `IAM-05` (een pending-gebruiker bereikt niets), `IAM-06`, de rechten voor `pp-it-admins` ([`015`](015-adminapp-met-forward-auth.md)) en de documentatie in [`enrollment-lifecycle.md`](../../access/enrollment-lifecycle.md).
