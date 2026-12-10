#!/bin/sh
# Beperkt de backendpoorten op media01 tot edge01 (Traefik).
# 8080 = adminapp, 8081 = uitnodigingspagina, 8096 = Jellyfin, 9000 = Authentik. Docker publiceert die poorten op het LAN-adres;
# zonder deze regel bereikt elke machine op het labnetwerk ze rechtstreeks en omzeilt dus
# Traefik en Authentik (risico R-06, tests PRX-02, PRX-03 en WEB-02).
# De regel staat in de keten DOCKER-USER, want Docker laat die keten ongemoeid.
# Het script is idempotent: het voegt de regel alleen toe als ze er nog niet staat.
set -eu

EDGE=10.20.27.201
IFACE=ens18
RULE="-i $IFACE -p tcp -m multiport --dports 8080,8081,8096,9000 ! -s $EDGE -j DROP"

# shellcheck disable=SC2086
iptables -C DOCKER-USER $RULE 2>/dev/null || iptables -I DOCKER-USER 1 $RULE
