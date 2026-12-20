"""Textures written with the standard library: brush tips, washes and paper."""
from __future__ import annotations

import math
import random
import struct
import zlib
from pathlib import Path


def write_png(path: Path, w: int, h: int, rgba: bytearray) -> None:
    raw = b"".join(b"\0" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def lattice(rnd: random.Random, gw: int, gh: int) -> list[list[float]]:
    return [[rnd.random() for _ in range(gw + 2)] for _ in range(gh + 2)]


def sample(grid, x: float, y: float) -> float:
    """Smooth value noise on a lattice; x, y in lattice units."""
    xi, yi = int(x), int(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    r0, r1 = grid[yi], grid[yi + 1]
    a = r0[xi] + (r0[xi + 1] - r0[xi]) * fx
    b = r1[xi] + (r1[xi + 1] - r1[xi]) * fx
    return a + (b - a) * fy


def field(w: int, h: int, cells_x: float, cells_y: float, seed: int, octaves: int = 3) -> list[float]:
    """Fractal value noise in 0..1, anisotropic when cells_x != cells_y."""
    rnd = random.Random(seed)
    out = [0.0] * (w * h)
    amp, total = 1.0, 0.0
    cx, cy = cells_x, cells_y
    for _ in range(octaves):
        g = lattice(rnd, int(cx) + 1, int(cy) + 1)
        sx, sy = cx / w, cy / h
        i = 0
        for y in range(h):
            yy = y * sy
            for x in range(w):
                out[i] += amp * sample(g, x * sx, yy)
                i += 1
        total += amp
        amp *= .5
        cx *= 2
        cy *= 2
    return [v / total for v in out]


def clamp(v: float) -> float:
    return 0.0 if v < 0 else 1.0 if v > 1 else v


def smooth(a: float, b: float, v: float) -> float:
    t = clamp((v - a) / (b - a))
    return t * t * (3 - 2 * t)


def alpha_png(path: Path, w: int, h: int, a: list[float]) -> None:
    px = bytearray(w * h * 4)
    for i, v in enumerate(a):
        px[i * 4 + 3] = int(clamp(v) * 255 + .5)
    write_png(path, w, h, px)


def bristle(path: Path, w=768, h=96, seed=1, dry=.5, load=1.0) -> None:
    """A brush tip, left to right. Rows are bristles: each has its own load and runs dry at its own length."""
    rnd = random.Random(seed)
    streak = field(w, h, 5, h / 2.2, seed, 2)          # long along x, fine across: bristle streaks
    blot = field(w, h, 24, 6, seed + 9, 2)
    rows = []
    for y in range(h):
        v = abs(y - (h - 1) / 2) / (h / 2)              # 0 centre, 1 edge
        rows.append((rnd.uniform(.72, 1.0) - .25 * v * v, rnd.uniform(.0, .06) + .02 * v))
    # wander the edge and the ends
    edge = field(w, 2, 14, 1, seed + 3, 2)
    a = [0.0] * (w * h)
    for y in range(h):
        reach, start = rows[y]
        v = abs(y - (h - 1) / 2) / (h / 2)
        for x in range(w):
            u = x / (w - 1)
            s = streak[y * w + x]
            body = load * (1.1 - dry * 1.5 * u * (.55 + s)) - (1 - s) * (.35 + dry * .8 * u)
            body += .25 * (blot[y * w + x] - .5)
            val = smooth(.18, .5, body + .35)
            # ragged sides
            side = 1 - smooth(.78 + .16 * edge[x] - .1 * u * dry, 1.0, v + .12 * (1 - s))
            # set-down and lift
            head = smooth(start, start + .035, u + .03 * (s - .5))
            tail = 1 - smooth(reach - .22 * dry - .1, reach, u + .25 * (1 - s) * dry)
            a[y * w + x] = val * side * head * tail
    alpha_png(path, w, h, a)


def full_tip(path: Path, w=1024, h=128, seed=12, tail=.02) -> None:
    """A loaded brush for masks: solid all the way, only the leading end is ragged."""
    rnd = random.Random(seed)
    streak = field(w, h, 6, h / 2.4, seed, 2)
    reach = [1 - tail * rnd.random() ** 1.5 for _ in range(h)]
    a = [0.0] * (w * h)
    for y in range(h):
        for x in range(w):
            u = x / (w - 1)
            a[y * w + x] = 1 - smooth(reach[y] - .002, reach[y], u)
        # the very last columns stay inked so the finished stroke is whole
    alpha_png(path, w, h, a)


def rough_band(path: Path, w=512, h=64, seed=2, bite=.35) -> None:
    """Ink line tip: solid, with a bitten edge and a few pinholes."""
    edge_t = field(w, 2, 40, 1, seed, 3)
    edge_b = field(w, 2, 40, 1, seed + 1, 3)
    holes = field(w, h, 60, 9, seed + 2, 2)
    a = [0.0] * (w * h)
    for y in range(h):
        v = y / (h - 1)
        for x in range(w):
            top = .02 + bite * .5 * edge_t[x]
            bot = .98 - bite * .5 * edge_b[x]
            inside = smooth(top - .04, top + .04, v) * (1 - smooth(bot - .04, bot + .04, v))
            pin = smooth(.2, .28, holes[y * w + x])
            a[y * w + x] = inside * (.25 + .75 * pin)
    alpha_png(path, w, h, a)


def wash(path: Path, w=640, h=640, seed=3, streaks=.5, depth=.38) -> None:
    """Gouache wash to multiply over a flat: mottled, with soft directional streaks. Mid grey = no change."""
    mott = field(w, h, 5, 5, seed, 4)
    st = field(w, h, 3, 70, seed + 1, 2)
    fine = random.Random(seed + 2)
    px = bytearray(w * h * 4)
    for i in range(w * h):
        v = .5 + .9 * (mott[i] - .5) + streaks * (st[i] - .5) + fine.uniform(-.05, .05)
        g = int(clamp(1 - depth + depth * v) * 255)
        px[i * 4:i * 4 + 4] = bytes((g, g, g, 255))
    write_png(path, w, h, px)


def drybrush_matte(path: Path, w=768, h=768, seed=4, cover=.6) -> None:
    """Alpha matte of dragged paint: horizontal bristle streaks with dry gaps, for luminance/alpha masks."""
    st = field(w, h, 4, 110, seed, 3)
    big = field(w, h, 4, 4, seed + 1, 2)
    a = [smooth(.5 - cover * .25, .62 - cover * .2, st[i] * .75 + big[i] * .45) for i in range(w * h)]
    alpha_png(path, w, h, a)


def paper(path: Path, w: int, h: int, seed=5, strength=9) -> None:
    """Paper tooth: soft specks drawn out a little along the fibre, over a slow mottle. Mostly transparent."""
    rnd = random.Random(seed)
    mott = field(w // 4, h // 4, 40, 24, seed, 2)
    mw = w // 4
    px = bytearray(w * h * 4)
    i = 0
    above = [0.0] * w
    for y in range(h):
        row = (y // 4) * mw
        left = 0.0
        for x in range(w):
            m = mott[row + x // 4] - .5
            n_ = rnd.gauss(0, 1)
            g = (n_ + .7 * left + .35 * above[x]) * .72 + m * 3.4
            left = n_
            above[x] = n_
            v = 255 if g > 0 else 0
            a_ = min(30, int(abs(g) * strength * .5))
            px[i:i + 4] = bytes((v, v, v, a_ if v == 0 else a_ // 3))        # light specks read as salt on dark paint: keep them faint
            i += 4
    write_png(path, w, h, px)


def splat(path: Path, size=256, seed=6) -> None:
    """One blot with a few satellites, for scatter."""
    rnd = random.Random(seed)
    n = field(size, size, 6, 6, seed, 3)
    a = [0.0] * (size * size)
    dots = [(rnd.uniform(.2, .8), rnd.uniform(.2, .8), rnd.uniform(.015, .05)) for _ in range(7)]
    for y in range(size):
        for x in range(size):
            u, v = x / size - .5, y / size - .5
            d = math.hypot(u, v) + .12 * (n[y * size + x] - .5)
            val = 1 - smooth(.26, .29, d)
            for cx, cy, r in dots:
                val = max(val, 1 - smooth(r - .008, r + .008, math.hypot(x / size - cx, y / size - cy)))
            a[y * size + x] = val
    alpha_png(path, size, size, a)


def yarn(path: Path, w=96, h=48, seed=8) -> None:
    """One twist of two-ply yarn with a little fuzz, to scatter along a thread."""
    rnd = random.Random(seed)
    fuzz = field(w, h, 30, 16, seed, 2)
    a = [0.0] * (w * h)
    for y in range(h):
        v = (y - (h - 1) / 2) / (h / 2)
        for x in range(w):
            u = x / w
            core = 1 - smooth(.5, .62, abs(v))
            ply = .78 + .22 * math.sin((u * 2 + v * .9) * math.tau)
            hair = smooth(.62, .7, fuzz[y * w + x]) * (1 - smooth(.6, 1.0, abs(v))) * .5
            a[y * w + x] = max(core * ply, hair)
    alpha_png(path, w, h, a)


def build(art: Path) -> None:
    """Write every texture the film uses. Skips files that are already there."""
    art.mkdir(exist_ok=True)
    jobs = {
        "paper.png": lambda p: paper(p, 2000, 1160, seed=5, strength=17),
        "wash.png": lambda p: wash(p, 768, 768, seed=3, streaks=.12, depth=.26),
        "wash-b.png": lambda p: wash(p, 768, 768, seed=31, streaks=.3, depth=.24),
        "wash-lt.png": lambda p: wash(p, 768, 768, seed=17, streaks=.2, depth=.1),
        "bristle.png": lambda p: bristle(p, seed=1, dry=.5),
        "bristle-dry.png": lambda p: bristle(p, seed=2, dry=1.0, load=.8),
        "bristle-wet.png": lambda p: bristle(p, seed=7, dry=.15, load=1.15),
        "bristle-full.png": lambda p: full_tip(p),
        "ink.png": lambda p: rough_band(p, seed=2, bite=.35),
        "splat.png": lambda p: splat(p, seed=6),
        "yarn.png": lambda p: yarn(p),
    }
    for name, job in jobs.items():
        if not (art / name).exists():
            job(art / name)
