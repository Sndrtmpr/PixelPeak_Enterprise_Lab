# Minimale dnsmasq-image voor de interne DNS op edge01.
# Ik bouw hem zelf op een Debian-basis, zodat ik geen onbekend image van derden vertrouw.
FROM debian:trixie-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends dnsmasq \
 && rm -rf /var/lib/apt/lists/*

EXPOSE 53/udp 53/tcp

# De configuratie komt via een volume binnen (zie compose.yaml)
CMD ["dnsmasq", "--keep-in-foreground", "--conf-file=/etc/dnsmasq.conf"]
