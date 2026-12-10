# Enrollment en lifecycle

Hier beschrijf ik hoe een speler of medewerker bij PixelPeak binnenkomt, toegang krijgt en weer vertrekt. Alle bevestigde stappen test ik als `IAM-03`, `IAM-04`, `IAM-05` en `IAM-06` in [`../testing/acceptance-tests.md`](../testing/acceptance-tests.md).

## Overzicht

Een gebruiker doorloopt vier toestanden: **uitgenodigd**, **pending**, **goedgekeurd** en **gedeactiveerd**. Elke overgang doe ik met de beheerdersaccount in Authentik (en voor het VPN-recht in de Tailscale-policy). Er is geen zelfbediening.

| Overgang | Wie voert hem uit | Auditevent (Authentik) | Wat verandert er aan toegang |
|---|---|---|---|
| Uitgenodigd (geen account) | Ik, als beheerder, maak een uitnodiging in Authentik. | Aanmaken van de uitnodiging. Dit event legde ik niet vast. | Geen. Een uitnodiging geeft geen toegang tot iets. |
| Uitgenodigd naar pending | De uitgenodigde zelf, via de enrollment-flow `PixelPeak enrollment` met de uitnodigingslink. | Aanmaken van de gebruiker door de stage `User Write`. Dit event legde ik niet vast. | De gebruiker staat alleen in `pp-pending-players`. Die groep geeft geen toegang tot Jellyfin, de adminapp of de kaart (`IAM-05`, `JEL-02`, `MAP-02`). |
| Pending naar goedgekeurd | Ik, als beheerder. | Twee keer `Model bijgewerkt` op het model `group`: `add_user` op `pp-playtesters` en `remove_user` op `pp-pending-players`. Beide met `akadmin` als gebruiker. | De gebruiker verlaat `pp-pending-players` en komt in `pp-playtesters`. Voor het VPN-recht voeg ik zijn Tailscale-account toe aan `group:minecraft`. Dat geeft toegang tot poort `25565` van `game01`. De whitelist verandert door deze stap niet. |
| Goedgekeurd naar gedeactiveerd | Ik, als beheerder. | `Model bijgewerkt` op het model `user` (`PATCH` op de gebruiker), door `akadmin`. | Een nieuwe login in Authentik lukt niet meer. Een bestaande Jellyfin-sessie blijft werken tot ik het apparaat in Jellyfin verwijder. Voor het VPN-recht haal ik het account uit `group:minecraft`. |

## Stap voor stap

### Goedkeuren

1. In Authentik: **Directory**, **Groepen**, `pp-playtesters`, **Gebruikers**, **Add Existing User**, de gebruiker kiezen.
2. In dezelfde omgeving de gebruiker uit `pp-pending-players` verwijderen.
3. In de Tailscale-policy het account van de speler toevoegen aan `group:minecraft`.
4. Voor een echte speler: de Minecraft-naam in de whitelist op `game01` zetten. Dat kon ik niet testen (zie beperkingen).

### Offboarden

1. In Authentik de gebruiker deactiveren (**Directory**, **Gebruikers**, de gebruiker, **Bewerken**, **Is actief** uit).
2. In Jellyfin (Dashboard, **Apparaten**) de apparaten van die gebruiker verwijderen. Zonder deze stap blijft een bestaande sessie werken.
3. In de Tailscale-policy het account uit `group:minecraft` halen.
4. Voor een echte speler: de Minecraft-naam uit de whitelist halen.

## Wat ik gemeten heb (`IAM-06`)

- **Goedkeuring.** Na de overgang naar `pp-playtesters` kreeg `pp-test-invited` nog steeds geen toegang tot de kaart, de adminapp of Jellyfin. De groep geeft dus geen webtoegang. Een testaccount in `group:minecraft` bereikte `game01` op poort `25565` en niet op poort `22`. Na het verwijderen uit de groep zag het account `game01` niet meer.
- **Deactiveren.** Een nieuwe login gaf `Ongeldig wachtwoord`. Dat is dezelfde melding als bij een fout wachtwoord. Een bestaande Jellyfin-sessie bleef werken. Na het verwijderen van het apparaat in Jellyfin zag ik het loginscherm.
- **Whitelist.** De checksum van `whitelist.json` was voor en na de test gelijk (`fc5e970f1f57`).

## Beperkingen

- **Whitelist.** Zonder gelicentieerd Minecraft-account kan ik geen echte naam toevoegen of verwijderen. Ik controleerde alleen met een checksum dat de whitelist niet onbedoeld wijzigt. Het echte gedrag blijft samen met `MC-01` geblokkeerd.
- **Bestaande sessies.** Authentik kan een Jellyfin-token niet intrekken. Dat is een bewuste afweging die ik in de offboarding-procedure heb opgenomen (stap 2).
- **Auditevents.** Het event noemt de gewijzigde groep of gebruiker, maar bij `add_user` en `remove_user` niet welke gebruiker er in of uit ging. Dat zie ik alleen in de groepsweergave. Voor de volledige trace combineer ik het event met de groepslijst.
- **Enrollment-events.** De events van het aanmaken van de uitnodiging en van de stage `User Write` legde ik niet vast.
