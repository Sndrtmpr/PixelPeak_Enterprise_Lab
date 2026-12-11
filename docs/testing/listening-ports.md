# Inventaris van luisterende poorten

Ik legde op elke VM vast welke poorten luisteren, vóór en na de installatie van Docker (zie [`006`](../architecture/decisions/006-docker-installeren-via-officiele-repository.md)). Zo zie ik wat Docker zelf aan het netwerk toevoegt, en kan ik later elk nieuw luisterend adres aan een dienst koppelen. De latere controles per dienst (bijvoorbeeld poort 53 op `edge01`, poort 8096 op `media01`) staan in de beslissingsnotities `008` t.e.m. `017` en in [`acceptance-tests.md`](acceptance-tests.md).

> Laatst bijgewerkt: 2026-12-11

## Methode

Op elke VM voerde ik `ss -tulpn` uit (alle luisterende TCP- en UDP-poorten, numeriek, met het proces). De schermafbeeldingen staan in twee mappen:

| Moment | Map | Opname |
|---|---|---|
| Voor Docker | [`Luisterpoort-inventaris-voor/`](Luisterpoort-inventaris-voor/) | 2026-11-27, met `sudo`, dus met procesnamen |
| Na Docker | [`Luisterpoort-inventaris-na/`](Luisterpoort-inventaris-na/) | 2026-12-07, zonder `sudo`, dus zonder procesnamen |

Per VM staat één afbeelding in elke map (`edge01`, `media01`, `game01`). Bij de opnames na Docker staat de kolom met het proces leeg, omdat ik de opdracht zonder `sudo` uitvoerde. De poortnummers en adressen zijn wel zichtbaar, en ik herken de processen aan de nummers.

> Op de opname van `edge01` van vóór Docker staat de hostnaam `egde01` in de terminal. Dat was een typefout in de hostnaam, die ik daarna herstelde. Op de latere opnames staat `edge01`.

## Wat er luistert (op alle drie de VM's gelijk)

| Poort | Protocol | Adres | Proces | Toelichting |
|---|---|---|---|---|
| 22 | TCP | alle adressen (`0.0.0.0` en `::`) | `sshd` | Beheer met sleutels ([`003`](../architecture/decisions/003-ssh-met-sleutels-en-hardening.md)). Dit is het enige TCP-adres dat op alle interfaces luistert. Zie flow F23. |
| 41641 | UDP | alle adressen | `tailscaled` | Tailscale (directe verbindingen tussen nodes) |
| willekeurige poort | TCP | Tailscale-adres van de VM (`100.x.x.x` en het `fd7a:`-adres) | `tailscaled` | Alleen op de `tailscale0`-interface |
| 631 | TCP | alleen `127.0.0.1` en `::1` | `cupsd` | Printerdienst, alleen lokaal bereikbaar |
| 5353 | UDP | alle adressen | `avahi-daemon` | mDNS (naamontdekking op het lokale netwerk), plus een tweede willekeurige UDP-poort |

De willekeurige poortnummers verschillen tussen de opname van vóór en na Docker. Dat is normaal, want ze worden bij elke start opnieuw gekozen.

## Vergelijking voor en na Docker

Na de installatie van Docker Engine en Compose is de lijst op alle drie de VM's **gelijk gebleven**. Er is geen nieuwe luisterende poort bijgekomen. Dat klopt met wat ik verwachtte: Docker zelf luistert niet op het netwerk. Poorten verschijnen pas wanneer ik een containerpoort publiceer, en dan komen ze in `ss` te staan als `docker-proxy`. Die gepubliceerde poorten staan per dienst in de notities:

| VM | Gepubliceerde poorten na de diensten | Notitie |
|---|---|---|
| `edge01` | 53 (DNS), 80 en 443 (Traefik), alleen op `10.20.27.201` en `100.121.49.89` | [`008`](../architecture/decisions/008-interne-dns-met-split-dns.md), [`009`](../architecture/decisions/009-traefik-als-reverse-proxy.md) |
| `media01` | 8080, 8081, 8096, 9000, alleen op `10.20.27.202` | [`010`](../architecture/decisions/010-jellyfin-op-media01.md), [`011`](../architecture/decisions/011-authentik-op-media01.md), [`015`](../architecture/decisions/015-adminapp-met-forward-auth.md), [`016`](../architecture/decisions/016-firewall-op-backendpoorten-media01.md) |
| `game01` | 25565 (Minecraft, op het LAN- en het Tailscale-adres), 8090 (kaart, alleen LAN) | [`007`](../architecture/decisions/007-minecraft-server-configuratie.md), [`017`](../architecture/decisions/017-wereldkaart-op-game01.md) |

Geen enkele gepubliceerde poort staat op `0.0.0.0`.

## Bevindingen

1. **SSH staat op alle interfaces open.** Dat is zo gewild, want ik beheer de VM's via SSH met sleutels. Het is een resterend risico omdat de `DOCKER-USER`-regels poort 22 niet raken (flow F23 in [`zones-access-matrix.md`](../network/zones-access-matrix.md)).
2. **`avahi-daemon` luistert op alle interfaces.** Deze dienst (mDNS) kwam met de standaardinstallatie van Debian mee, ik gebruik hem niet en heb hem niet bewust ingeschakeld. Hij is niet nodig voor het lab (de interne DNS draait via `dnsmasq` op `edge01`). Ik noteerde dit als risico [`R-09`](risk-register.md).
3. **`cupsd` luistert alleen op loopback** en is dus niet bereikbaar vanaf het netwerk.
4. **`tailscaled` luistert alleen op de Tailscale-interface**, op een willekeurige TCP-poort, en op UDP 41641.

## Beperkingen

- De opnames vóór en na Docker zijn niet op hetzelfde moment gemaakt (tien dagen verschil) en de opname na Docker heeft geen procesnamen. De vergelijking steunt op poortnummers en adressen.
- Ik maakte geen nieuwe inventaris na de laatste wijzigingen. Voor de actuele toestand van gepubliceerde poorten zie `PRX-03` en de notities per dienst.
