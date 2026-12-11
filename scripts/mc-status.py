#!/usr/bin/env python3
"""Minecraft server list ping (test MC-01, deel bereikbaarheid).

Stuurt een standaard handshake en status request naar een Minecraft Java
server en toont versie, spelersaantal en MOTD. Hiervoor is geen Minecraft-
account nodig. Het script toont bewust geen spelersnamen: de status-ping
bewijst dat de poort bereikbaar is en dat de server antwoordt, niet wie
op de whitelist staat.

Gebruik: python scripts/mc-status.py <host> [poort]
"""
import json
import socket
import sys


def varint(n):
    out = b""
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out += bytes([b | 0x80])
        else:
            return out + bytes([b])


def read_varint(sock):
    n = 0
    for i in range(5):
        b = sock.recv(1)
        if not b:
            raise ConnectionError("verbinding gesloten tijdens het lezen")
        n |= (b[0] & 0x7F) << (7 * i)
        if not b[0] & 0x80:
            return n
    raise ValueError("ongeldige varint")


def read_exact(sock, size):
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise ConnectionError("verbinding gesloten tijdens het lezen")
        data += chunk
    return data


def motd_text(desc):
    if isinstance(desc, str):
        return desc
    text = desc.get("text", "")
    for extra in desc.get("extra", []):
        text += motd_text(extra)
    return text


def status(host, port=25565, timeout=5):
    with socket.create_connection((host, port), timeout=timeout) as s:
        hs = varint(0) + varint(767) + varint(len(host)) + host.encode()
        hs += port.to_bytes(2, "big") + varint(1)
        s.sendall(varint(len(hs)) + hs)
        s.sendall(varint(1) + varint(0))
        read_varint(s)                       # lengte van het antwoord
        if read_varint(s) != 0:              # pakket-id
            raise ValueError("onverwacht pakket")
        size = read_varint(s)
        return json.loads(read_exact(s, size).decode("utf-8"))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Gebruik: python scripts/mc-status.py <host> [poort]")
    host = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 25565
    try:
        data = status(host, port)
    except OSError as e:
        print(f"GEEN ANTWOORD van {host}:{port} ({e})")
        sys.exit(1)
    players = data.get("players", {})
    print(f"ANTWOORD van {host}:{port}")
    print(f"  Versie : {data.get('version', {}).get('name')}")
    print(f"  Spelers: {players.get('online')}/{players.get('max')}")
    print(f"  MOTD   : {motd_text(data.get('description', ''))}")
