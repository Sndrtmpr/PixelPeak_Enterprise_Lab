#!/bin/sh
# Beperkt de backendpoort van de wereldkaart op game01 tot edge01 (Traefik).
# 8090 = wereldkaart. De Minecraft-poort 25565 blijft ongemoeid. Docker publiceert die poorten op het LAN-adres;
# zonder deze regel bereikt elke machine op het labnetwerk ze rechtstreeks en omzeilt dus
# Traefik en Authentik (tests PRX-03 en MAP-03).
# De regel staat in de keten DOCKER-USER, want Docker laat die keten ongemoeid.
# Het script is idempotent: het voegt de regel alleen toe als ze er nog niet staat.
set -eu

EDGE=10.20.27.201
IFACE=ens18
RULE="-i $IFACE -p tcp -m multiport --dports 8090 ! -s $EDGE -j DROP"

# shellcheck disable=SC2086
iptables -C DOCKER-USER $RULE 2>/dev/null || iptables -I DOCKER-USER 1 $RULE
