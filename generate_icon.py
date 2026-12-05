#!/usr/bin/env python3
"""Generate Lever Torch's mod menu icon: two redstone lamps at night, each
with a lever torch on top. On the left the torch stands upright and its lamp
is dark; on the right it has been pulled, swung over at the 45 degrees the
mod's model throws it, and its lamp is lit.

The torch is the vanilla torch and burns the same in both states, so what
says "lever" is the pair: the swing, and the lamp the pull powers. A dark
night ground lets the flames read, each with a two-step glow round it, and
the lamps fill the bottom of the frame. Every texel is four icon pixels.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow,
the same script generated art approach as the rest of the suite.
Deterministic: re-running produces identical bytes. Source pixels are read
straight out of the vanilla Minecraft jar; the leaning torch is sampled
backwards out of the rotation so every pixel takes exactly one texel.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""


import glob
import math
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/lever-torch-justfatlard/icon.png")

_JAR = None


def minecraft_version():
    """The version this mod targets, so the icon is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


N = 32                                  # the icon in texels
K = 4                                   # icon pixels to a texel
NIGHT = (0x1B, 0x1E, 0x33, 0xFF)
GLOW = ((2.6, (0x5A, 0x4A, 0x3A, 0xFF)), (4.2, (0x34, 0x30, 0x3A, 0xFF)))
LAMP_TOP = 18                           # the row the lamps' tops sit on
ANGLE = math.radians(-45)               # the pulled torch, leaning left

# Where the torch lives inside block/torch.png, and the point it pivots
# around: the middle of its cut end, which rests on the lamp.
TORCH_LEFT, TORCH_RIGHT = 7, 9
TORCH_TOP, TORCH_BOTTOM = 6, 16
PIVOT_U, PIVOT_V = 8.0, 16.0
FLAME = 9.0                             # pivot to the flame's middle, in texels


def build_icon():
    torch = vanilla("block/torch.png")
    icon = [[NIGHT] * N for _ in range(N)]
    solid = [[False] * N for _ in range(N)]

    def put(x, y, px):
        if 0 <= x < N and 0 <= y < N and px[3]:
            icon[y][x] = px
            solid[y][x] = True

    def glow(cx, cy):
        for y in range(N):
            for x in range(N):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                for radius, colour in GLOW:
                    if d < radius:
                        icon[y][x] = colour
                        break

    def upright(left, top):
        for r in range(TORCH_BOTTOM - TORCH_TOP):
            for c in range(TORCH_RIGHT - TORCH_LEFT):
                put(left + c, top + r, torch[TORCH_TOP + r][TORCH_LEFT + c])

    def leaning(pivot_x, pivot_y):
        cos, sin = math.cos(ANGLE), math.sin(ANGLE)
        for y in range(N):
            for x in range(N):
                ox, oy = x + 0.5 - pivot_x, y + 0.5 - pivot_y
                u = int(PIVOT_U + ox * cos + oy * sin)
                v = int(PIVOT_V - ox * sin + oy * cos)
                if TORCH_LEFT <= u < TORCH_RIGHT and TORCH_TOP <= v < TORCH_BOTTOM:
                    put(x, y, torch[v][u])

    def block(tex, x0, y0):
        for y in range(16):
            for x in range(16):
                put(x0 + x, y0 + y, tex[y][x])

    glow(8.0, LAMP_TOP - FLAME)
    glow(24.0 + math.sin(ANGLE) * FLAME, LAMP_TOP - math.cos(ANGLE) * FLAME)
    block(vanilla("block/redstone_lamp.png"), 0, LAMP_TOP)
    block(vanilla("block/redstone_lamp_on.png"), 16, LAMP_TOP)
    upright(7, LAMP_TOP - (TORCH_BOTTOM - TORCH_TOP))
    leaning(24.0, float(LAMP_TOP))
    return [[px for px in row for _ in range(K)] for row in icon for _ in range(K)]


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)
