#!/usr/bin/env python3
"""Genereert een statische bovenaanzicht-kaart (PNG) van de Minecraft-labowereld.

Eenmalige, handmatige generatie (geen live rendering). Het script leest alleen de
regiobestanden van de overwereld (alleen-lezen) en schrijft map.png en index.html.
Het gebruikt geen extra pakketten: de NBT- en regio-indeling en de PNG-uitvoer zijn zelf
geschreven. Het leest geen spelergegevens en schrijft geen coordinaten van spelers.
Gebruik (zie README in docs): docker compose --profile generate run --rm map-generator
"""
import datetime
import glob
import gzip
import html
import os
import struct
import sys
import zlib

DATA = os.environ.get("MC_DATA", "/data")
LEVEL = os.environ.get("MC_LEVEL", "world")
OUT = os.environ.get("MAP_OUT", "/out")
MAX_PX = int(os.environ.get("MAP_MAX_PX", "960"))   # maximale beeldbreedte
MAX_SCALE = 16

AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}
ACHTERGROND = (30, 41, 59)

# Kleuren per blok. Onbekende blokken krijgen een kleur uit hun naam (zie kleur_van).
KLEUREN = {
    "minecraft:grass_block": (95, 159, 53), "minecraft:short_grass": (95, 159, 53),
    "minecraft:tall_grass": (95, 159, 53), "minecraft:fern": (80, 140, 50),
    "minecraft:dirt": (134, 96, 67), "minecraft:coarse_dirt": (120, 85, 60),
    "minecraft:podzol": (91, 63, 24), "minecraft:mycelium": (111, 99, 105),
    "minecraft:stone": (125, 125, 125), "minecraft:cobblestone": (110, 110, 110),
    "minecraft:deepslate": (80, 80, 84), "minecraft:andesite": (136, 136, 136),
    "minecraft:diorite": (190, 190, 190), "minecraft:granite": (149, 103, 85),
    "minecraft:gravel": (131, 127, 126), "minecraft:sand": (219, 207, 163),
    "minecraft:sandstone": (216, 203, 155), "minecraft:red_sand": (190, 102, 33),
    "minecraft:clay": (160, 166, 179), "minecraft:snow": (249, 254, 254),
    "minecraft:snow_block": (249, 254, 254), "minecraft:powder_snow": (249, 254, 254),
    "minecraft:ice": (145, 183, 253), "minecraft:packed_ice": (141, 180, 250),
    "minecraft:water": (52, 94, 200), "minecraft:lava": (230, 100, 20),
    "minecraft:bedrock": (60, 60, 60), "minecraft:netherrack": (110, 40, 40),
    "minecraft:terracotta": (152, 94, 67),
}
KLEUR_OP_DEEL = [
    ("leaves", (60, 120, 40)), ("_log", (102, 81, 51)), ("_planks", (162, 130, 78)),
    ("sand", (219, 207, 163)), ("snow", (249, 254, 254)), ("ice", (145, 183, 253)),
    ("flower", (200, 80, 120)), ("dirt", (134, 96, 67)), ("stone", (125, 125, 125)),
    ("terracotta", (152, 94, 67)), ("water", (52, 94, 200)), ("grass", (95, 159, 53)),
    ("ore", (125, 125, 125)), ("moss", (89, 109, 45)), ("mud", (60, 57, 60)),
]


def kleur_van(naam):
    if naam in KLEUREN:
        return KLEUREN[naam]
    for deel, kleur in KLEUR_OP_DEEL:
        if deel in naam:
            return kleur
    h = zlib.crc32(naam.encode()) & 0xFFFFFF   # vaste, herkenbare kleur voor onbekende blokken
    return (80 + (h >> 16) % 120, 80 + (h >> 8) % 120, 80 + h % 120)


# --- NBT ---------------------------------------------------------------

class Lezer:
    def __init__(self, b):
        self.b, self.i = b, 0

    def neem(self, n):
        v = self.b[self.i:self.i + n]
        self.i += n
        return v


def lees(r, t):
    if t == 1: return struct.unpack(">b", r.neem(1))[0]
    if t == 2: return struct.unpack(">h", r.neem(2))[0]
    if t == 3: return struct.unpack(">i", r.neem(4))[0]
    if t == 4: return struct.unpack(">q", r.neem(8))[0]
    if t == 5: return struct.unpack(">f", r.neem(4))[0]
    if t == 6: return struct.unpack(">d", r.neem(8))[0]
    if t == 7:
        n = struct.unpack(">i", r.neem(4))[0]
        return r.neem(n)
    if t == 8:
        n = struct.unpack(">H", r.neem(2))[0]
        return r.neem(n).decode("utf-8", "replace")
    if t == 9:
        it = r.neem(1)[0]
        n = struct.unpack(">i", r.neem(4))[0]
        return [lees(r, it) for _ in range(n)]
    if t == 10:
        d = {}
        while True:
            tt = r.neem(1)[0]
            if tt == 0:
                return d
            nl = struct.unpack(">H", r.neem(2))[0]
            naam = r.neem(nl).decode("utf-8", "replace")
            d[naam] = lees(r, tt)
    if t == 11:
        n = struct.unpack(">i", r.neem(4))[0]
        return struct.unpack(">%di" % n, r.neem(4 * n))
    if t == 12:
        n = struct.unpack(">i", r.neem(4))[0]
        return struct.unpack(">%dq" % n, r.neem(8 * n))
    raise ValueError("onbekend NBT-type %d" % t)


def parse_nbt(b):
    r = Lezer(b)
    t = r.neem(1)[0]
    nl = struct.unpack(">H", r.neem(2))[0]
    r.neem(nl)
    return lees(r, t)


# --- Regiobestanden ----------------------------------------------------

def chunks_uit_regio(pad):
    with open(pad, "rb") as f:
        data = f.read()
    for i in range(1024):
        entry = int.from_bytes(data[4 * i:4 * i + 4], "big")
        off = entry >> 8
        if off == 0:
            continue
        pos = off * 4096
        lengte = int.from_bytes(data[pos:pos + 4], "big")
        comp = data[pos + 4]
        payload = data[pos + 5:pos + 4 + lengte]
        if comp == 2:
            raw = zlib.decompress(payload)
        elif comp == 1:
            raw = gzip.decompress(payload)
        elif comp == 3:
            raw = payload
        else:
            print("overgeslagen: chunk met compressietype %d" % comp, file=sys.stderr)
            continue
        yield parse_nbt(raw)


def decodeer(sectie):
    bs = sectie.get("block_states")
    if not bs:
        return None
    pal = [p["Name"] for p in bs["palette"]]
    data = bs.get("data")
    if not data or len(pal) == 1:
        return [0] * 4096, pal
    bits = max(4, (len(pal) - 1).bit_length())
    per = 64 // bits
    masker = (1 << bits) - 1
    uit = []
    for lang in data:
        v = lang & 0xFFFFFFFFFFFFFFFF
        for k in range(per):
            uit.append((v >> (k * bits)) & masker)
        if len(uit) >= 4096:
            break
    return uit[:4096], pal


def kolommen(chunk):
    """Geeft {(x, z): (blocknaam, hoogte)} voor de bovenste niet-lucht-blokken van een chunk."""
    secties = []
    for s in chunk.get("sections", []):
        d = decodeer(s)
        if d is not None:
            secties.append((s["Y"], d))
    secties.sort(key=lambda t: -t[0])
    uit = {}
    for y_sec, (idx, pal) in secties:
        for yy in range(15, -1, -1):
            if len(uit) == 256:
                return uit
            basis = yy * 256
            for z in range(16):
                for x in range(16):
                    if (x, z) in uit:
                        continue
                    naam = pal[idx[basis + z * 16 + x]]
                    if naam not in AIR:
                        uit[(x, z)] = (naam, y_sec * 16 + yy)
    return uit


# --- PNG ---------------------------------------------------------------

def schrijf_png(pad, breedte, hoogte, rijen):
    def blok(soort, data):
        c = struct.pack(">I", len(data)) + soort + data
        return c + struct.pack(">I", zlib.crc32(soort + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + bytes(r) for r in rijen)
    png = b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", breedte, hoogte, 8, 2, 0, 0, 0))
    png += blok(b"IDAT", zlib.compress(raw, 6)) + blok(b"IEND", b"")
    with open(pad, "wb") as f:
        f.write(png)


def tint(kleur, hoogte):
    f = min(1.3, max(0.7, 1 + (hoogte - 62) / 150.0))
    return tuple(min(255, int(c * f)) for c in kleur)


def main():
    regiopad = os.path.join(DATA, LEVEL, "region")
    bestanden = sorted(glob.glob(os.path.join(regiopad, "r.*.*.mca")))
    if not bestanden:
        sys.exit("Geen regiobestanden gevonden in %s" % regiopad)

    pixels = {}
    aantal = 0
    for pad in bestanden:
        for chunk in chunks_uit_regio(pad):
            if chunk.get("Status") not in (None, "minecraft:full", "full"):
                continue
            if "xPos" not in chunk or "zPos" not in chunk:
                continue
            cx, cz = chunk["xPos"], chunk["zPos"]
            kol = kolommen(chunk)
            if not kol:
                continue
            aantal += 1
            for (x, z), (naam, hoogte) in kol.items():
                pixels[(cx * 16 + x, cz * 16 + z)] = tint(kleur_van(naam), hoogte)
    if not pixels:
        sys.exit("Geen volledig gegenereerde chunks gevonden")

    xs = [p[0] for p in pixels]
    zs = [p[1] for p in pixels]
    minx, maxx, minz, maxz = min(xs), max(xs), min(zs), max(zs)
    b, h = maxx - minx + 1, maxz - minz + 1
    schaal = max(1, min(MAX_SCALE, MAX_PX // max(b, h)))

    rijen = []
    for wz in range(minz, maxz + 1):
        rij = bytearray()
        for wx in range(minx, maxx + 1):
            rij += bytes(pixels.get((wx, wz), ACHTERGROND)) * schaal
        for _ in range(schaal):
            rijen.append(rij)
    os.makedirs(OUT, exist_ok=True)
    schrijf_png(os.path.join(OUT, "map.png"), b * schaal, h * schaal, rijen)

    nu = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    pagina = """<!doctype html>
<html lang="nl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PixelPeak wereldkaart</title>
  <style>
    body {{ max-width: 60rem; margin: 3rem auto; padding: 0 1rem;
           font: 1.05rem/1.6 system-ui; background: #111827; color: #f9fafb; }}
    img {{ max-width: 100%; image-rendering: pixelated; border: 1px solid #374151; }}
    .klein {{ color: #9ca3af; font-size: .9rem; }}
  </style>
</head>
<body>
  <h1>PixelPeak wereldkaart</h1>
  <p>Momentopname van de verkende zone van de PixelPeak-labowereld, bovenaanzicht.</p>
  <img src="map.png" alt="Bovenaanzicht van de verkende zone van de labowereld">
  <p class="klein">Gegenereerd op {nu} uit {n} chunks (blokken x {minx} tot {maxx}, z {minz} tot {maxz}).
     Dit is een statische weergave en geen live kaart.</p>
</body>
</html>
""".format(nu=html.escape(nu), n=aantal, minx=minx, maxx=maxx, minz=minz, maxz=maxz)
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    print("Klaar: %d chunks, %dx%d blokken, schaal %d" % (aantal, b, h, schaal))


if __name__ == "__main__":
    main()
