# 005 – Solo-uitvoering en compensatie voor ontbrekende review

- **Datum:** `28/11/2026`

## Context
De opdracht gaat uit van een team van drie, waarbij elke technische wijziging door minstens één ander teamlid wordt nagekeken. Dit project wordt door omstandighede door één student uitgevoerd.

## Beslissing
Omdat een onafhankelijke review niet mogelijk is, wordt dat risico op een andere manier beperkt:

- Elke technische wijziging gaat via een branch en een pull request, ook als enige reviewer.
- Per pull request wordt een vaste checklist doorlopen: geen secrets, test uitgevoerd, documentatie bijgewerkt.
- Tests worden vooraf vastgelegd in de testmatrix, met verwacht resultaat, en pas na de wijziging uitgevoerd.
- Controles gebeuren met metingen (bijvoorbeeld `sshd -T`, `ss -tulpn`, negatieve tests) in plaats van op aannames.


## Gevolgen
- Een test vangt alleen fouten op waaraan de auteur dacht. Dit blijft daarom een **resterend risico** en komt in [`risk-register.md`](../../testing/risk-register.md) te staan.
- De bijdragenota beschrijft alle drie de rollen (netwerk, platform, identity) als eigen werk.