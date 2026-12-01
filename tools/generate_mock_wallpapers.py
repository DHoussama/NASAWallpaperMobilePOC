"""Reproduce the original offline demo artwork using only Python's standard library.

Generated PNGs are committed assets; this script is not required at build/runtime.
"""
import math
from pathlib import Path
import random
import struct
import zlib

OUTPUT = Path(__file__).resolve().parents[1] / "shared/mock-wallpapers/mock-wallpapers"


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def generate(index, color):
    width, height = 640, 800
    rng = random.Random(4200 + index)
    stars = {(rng.randrange(width), rng.randrange(height)): rng.randrange(120, 255)
             for _ in range(1100)}
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for x in range(width):
            glow = math.exp(-((x - 240) ** 2 + (y - 320) ** 2) / 160000)
            rgb = [int(5 + 12 * glow), int(8 + 18 * glow), int(20 + 30 * glow)]
            dx, dy = (x - 330) / 205, (y - 440) / 205
            radius = dx * dx + dy * dy
            if radius < 1:
                z = math.sqrt(1 - radius)
                light = max(0.06, -0.5 * dx - 0.4 * dy + 0.7 * z)
                bands = 0.85 + 0.15 * math.sin(dy * 33 + 3 * math.sin(dx * 5))
                rgb = [min(255, int(c * light * bands + 8)) for c in color]
            elif (x, y) in stars:
                rgb = [stars[x, y]] * 3
            rows.extend(rgb)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b"")
    path = OUTPUT / f"space-{index}.png"
    path.write_bytes(png)
    print(f"Generated {path.name}: {len(png)} bytes")


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for i, palette in enumerate(((245, 163, 72), (64, 170, 245), (180, 95, 235), (65, 210, 150))):
        generate(i, palette)