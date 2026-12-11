#!/usr/bin/env python3
"""Minecraft login-probe (test MC-01, deel online-mode).

Doet alsof een speler wil inloggen, zonder account. Het script vraagt eerst
het protocolnummer van de server op (status-ping), stuurt dan een Login Start
met een verzonnen naam en leest het eerste antwoord.

Wat het antwoord betekent:
  - Encryption Request  -> online-mode staat aan: de server eist authenticatie
                           bij Mojang. Een speler zonder geldige sessie komt er
                           niet in, ook niet met een naam die op de whitelist staat.
  - Login Success       -> online-mode staat uit: de server laat iedereen binnen.
  - Disconnect          -> de server weigert direct (de reden wordt getoond).

Het script stuurt geen echte spelersnaam, geen sessie en geen wachtwoord, en
toont geen spelersnamen van de server. De whitelist zelf (wie na de login mag
spelen) kan alleen met een geldig account worden getest.

Gebruik: python scripts/mc-login-probe.py <host> [poort]
"""
import json
import socket
import sys
import uuid

PROBE_NAAM = "pp_probe"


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


def packet(payload):
    return varint(len(payload)) + payload


def handshake(host, port, protocol, next_state):
    hs = varint(0) + varint(protocol) + varint(len(host)) + host.encode()
    hs += port.to_bytes(2, "big") + varint(next_state)
    return packet(hs)


def protocol_van_server(host, port, timeout):
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.sendall(handshake(host, port, 767, 1))
        s.sendall(packet(varint(0)))
        read_varint(s)
        if read_varint(s) != 0:
            raise ValueError("onverwacht pakket bij de status-ping")
        size = read_varint(s)
        data = json.loads(read_exact(s, size).decode("utf-8"))
    return data["version"]["protocol"], data["version"]["name"]


def probe(host, port, timeout=5):
    protocol, versie = protocol_van_server(host, port, timeout)
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.sendall(handshake(host, port, protocol, 2))
        naam = PROBE_NAAM.encode()
        login = varint(0) + varint(len(naam)) + naam + uuid.uuid4().bytes
        s.sendall(packet(login))
        lengte = read_varint(s)
        body = read_exact(s, lengte)
    pid = body[0]
    return versie, protocol, pid, body[1:]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Gebruik: python scripts/mc-login-probe.py <host> [poort]")
    host = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 25565
    try:
        versie, protocol, pid, rest = probe(host, port)
    except (OSError, ValueError, KeyError) as e:
        print(f"GEEN BRUIKBAAR ANTWOORD van {host}:{port} ({e})")
        sys.exit(1)
    print(f"Server {host}:{port}, versie {versie}, protocol {protocol}")
    if pid == 0x01:
        print("ANTWOORD: Encryption Request (pakket 0x01)")
        print("  online-mode staat AAN: de server eist authenticatie bij Mojang.")
    elif pid == 0x02:
        print("ANTWOORD: Login Success (pakket 0x02)")
        print("  online-mode staat UIT: de server liet de probe binnen. Dit is NIET de bedoeling.")
        sys.exit(2)
    elif pid == 0x00:
        lengte = rest[0] if rest and rest[0] < 0x80 else 0
        reden = rest[1:1 + lengte].decode("utf-8", "replace") if lengte else ""
        print("ANTWOORD: Disconnect (pakket 0x00)")
        print(f"  Reden: {reden[:200]}")
        sys.exit(3)
    else:
        print(f"ANTWOORD: onverwacht pakket 0x{pid:02x}")
        sys.exit(4)
