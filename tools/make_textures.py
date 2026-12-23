#!/usr/bin/env python3
"""Generates the PNG texture files used by COSC_4370_Final_Maze.py.

Palette and shapes follow a stylised hand-painted dungeon look: cool grey
block stone, warm brown brick paths, near-black shadows and small gold
firelight accents.  Everything is authored as small pixel tiles and
upscaled with NEAREST so it stays crisp under GL_NEAREST magnification.

Albedo is authored BRIGHT on purpose - the renderer multiplies it down with
hemisphere global illumination and baked vertex ambient occlusion.

Run once:  python3 make_textures.py
"""
import math
import os
import random

from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ palette
STONE_HI = (208, 212, 216)
STONE_LT = (150, 154, 159)
STONE_MD = (112, 116, 121)
STONE_DK = (62, 66, 72)
STONE_JOINT = (34, 37, 42)

STAIN_LT = (92, 95, 99)            # damp weathering streaks, not moss
STAIN_DK = (58, 60, 65)

SKYBLUE_LT = (196, 222, 238)       # launch pad accent (no green anywhere)
SKYBLUE_MD = (120, 170, 200)

BRICK_HI = (186, 150, 120)
BRICK_LT = (134, 104, 85)
BRICK_MD = (106, 82, 68)
BRICK_DK = (68, 50, 42)
BRICK_JOINT = (38, 30, 26)

CEIL_LT = (78, 80, 84)
CEIL_MD = (58, 60, 65)
CEIL_DK = (42, 44, 48)
CEIL_JOINT = (28, 30, 34)

GOLD_HI = (248, 214, 128)
GOLD_LT = (214, 168, 72)
GOLD_MD = (166, 124, 48)
GOLD_DK = (104, 76, 32)

FLAME_HI = (255, 238, 170)
FLAME_MD = (248, 182, 70)
FLAME_DK = (218, 110, 34)


def new(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def save(img, name, scale):
    w, h = img.size
    img.resize((w * scale, h * scale), Image.NEAREST).save(os.path.join(OUT, name))
    print("  %-20s %dx%d" % (name, w * scale, h * scale))


def c8(v):
    return max(0, min(255, int(v)))


def shade(col, amt, a=255):
    return (c8(col[0] + amt), c8(col[1] + amt), c8(col[2] + amt), a)


def mix(c1, c2, t):
    return tuple(c8(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)


# ------------------------------------------------------- chunky block walls
def block_wall(seed, worn):
    """Big chunky stones with a lit top bevel and a dark bottom bevel.
    `worn` adds damp staining and extra chips for the second variant."""
    rng = random.Random(seed)
    W = H = 16
    img = new(W, H)
    p = img.load()
    bw, bh = 8, 5                      # two stones across, ~3 courses down

    for y in range(H):
        for x in range(W):
            p[x, y] = shade(STONE_JOINT, rng.randint(-6, 6))

    for y in range(H):
        row = y // bh
        off = (row % 2) * (bw // 2)
        ly = y % bh                    # position inside the course
        for x in range(W):
            lx = (x + off) % bw
            if ly == 0 or lx == 0:     # mortar channel
                continue
            base = STONE_MD
            # per-stone tonal variation so the wall isn't uniform
            stone_id = (row * 7 + ((x + off) // bw) * 13) % 5
            base = mix(base, STONE_LT, (stone_id % 4) * 0.26)[:3]
            if stone_id == 3:                            # the odd dark stone
                base = mix(base, STONE_DK, 0.45)[:3]
            col = shade(base, rng.randint(-12, 12))
            if ly == 1:                                  # lit top bevel
                col = mix(col[:3], STONE_HI, 0.72)
            elif ly == bh - 1:                           # shaded bottom bevel
                col = mix(col[:3], STONE_DK, 0.78)
            elif lx == 1:                                # soft left edge
                col = mix(col[:3], STONE_LT, 0.34)
            elif lx == bw - 1:
                col = mix(col[:3], STONE_DK, 0.48)
            p[x, y] = col

    if worn:                           # damp streaks running down the stones
        for _ in range(5):
            cx = rng.randrange(W)
            top = rng.randrange(H)
            for dy in range(rng.randint(3, 7)):
                y = (top + dy) % H
                tone = STAIN_LT if (y % bh) <= 1 else STAIN_DK
                for dx in (0, 1):
                    x = (cx + dx) % W
                    p[x, y] = mix(p[x, y][:3],
                                  shade(tone, rng.randint(-8, 8))[:3], 0.62)
        for _ in range(10):            # extra chips
            x, y = rng.randrange(W), rng.randrange(H)
            p[x, y] = mix(p[x, y][:3], STONE_DK, 0.60)
    else:
        for _ in range(7):             # chips and cracks
            x, y = rng.randrange(W), rng.randrange(H)
            p[x, y] = mix(p[x, y][:3], STONE_DK, 0.55)
    return img


# ------------------------------------------------------------- brick path
def brick_floor(seed=41):
    rng = random.Random(seed)
    W = H = 16
    img = new(W, H)
    p = img.load()
    bw, bh = 8, 4
    for y in range(H):
        for x in range(W):
            p[x, y] = shade(BRICK_JOINT, rng.randint(-5, 5))
    for y in range(H):
        row = y // bh
        off = (row % 2) * (bw // 2)
        ly = y % bh
        for x in range(W):
            lx = (x + off) % bw
            if ly == 0 or lx == 0:
                continue
            tone = (row * 5 + ((x + off) // bw) * 11) % 4
            base = mix(BRICK_MD, BRICK_LT, tone * 0.22)[:3]
            col = shade(base, rng.randint(-10, 10))
            if ly == 1:
                col = mix(col[:3], BRICK_HI, 0.52)
            elif ly == bh - 1:
                col = mix(col[:3], BRICK_DK, 0.62)
            p[x, y] = col
    for _ in range(10):                # worn speckle
        x, y = rng.randrange(W), rng.randrange(H)
        p[x, y] = mix(p[x, y][:3], BRICK_DK, 0.4)
    return img


# --------------------------------------------------------- green flagstone
def stone_floor(seed=59):
    rng = random.Random(seed)
    W = H = 16
    img = new(W, H)
    p = img.load()
    for y in range(H):
        for x in range(W):
            p[x, y] = shade(STONE_JOINT, rng.randint(-5, 5))
    for ty in range(2):                # four big slabs
        for tx in range(2):
            tint = ((tx + ty * 2) % 3) * 0.16
            base = mix(STONE_MD, STONE_LT, tint)[:3]
            for y in range(1, 8):
                for x in range(1, 8):
                    gx, gy = tx * 8 + x, ty * 8 + y
                    col = shade(base, rng.randint(-8, 8))
                    if y == 1:
                        col = mix(col[:3], STONE_HI, 0.58)
                    elif y == 7:
                        col = mix(col[:3], STONE_DK, 0.62)
                    elif x == 1:
                        col = mix(col[:3], STONE_LT, 0.22)
                    elif x == 7:
                        col = mix(col[:3], STONE_DK, 0.28)
                    p[gx, gy] = col
    for _ in range(9):                 # grime collecting in the joints
        x, y = rng.randrange(W), rng.randrange(H)
        p[x, y] = mix(p[x, y][:3], STAIN_DK, 0.5)
    return img


# ------------------------------------------------------------ dark ceiling
def stone_ceiling(seed=67):
    rng = random.Random(seed)
    W = H = 16
    img = new(W, H)
    p = img.load()
    for y in range(H):
        for x in range(W):
            p[x, y] = shade(CEIL_JOINT, rng.randint(-4, 4))
    for ty in range(2):
        for tx in range(2):
            base = mix(CEIL_MD, CEIL_LT, ((tx * 3 + ty) % 3) * 0.2)[:3]
            for y in range(1, 8):
                for x in range(1, 8):
                    col = shade(base, rng.randint(-7, 7))
                    if y == 1:
                        col = mix(col[:3], CEIL_LT, 0.35)
                    elif y == 7:
                        col = mix(col[:3], CEIL_DK, 0.40)
                    p[tx * 8 + x, ty * 8 + y] = col
    return img


# ------------------------------------------------------------ radial helper
def radial(size, fn):
    img = new(size, size)
    p = img.load()
    c = (size - 1) / 2.0
    for y in range(size):
        for x in range(size):
            dx, dy = (x - c) / c, (y - c) / c
            col = fn(math.hypot(dx, dy), math.atan2(dy, dx), dx, dy)
            if col:
                p[x, y] = col
    return img


# --------------------------------------------------------- exit: gold rift
def goal_portal():
    def fn(r, ang, dx, dy):
        if r > 1.0:
            return None
        swirl = math.sin(ang * 3.0 + r * 9.0)
        band = 0.5 + 0.5 * swirl
        core = max(0.0, 1.0 - r * 1.3)
        col = mix(FLAME_DK, FLAME_HI, band * 0.65 + core)
        a = c8(255 * min(1.0, (1.0 - r) * 1.8) + 60 * core)
        return (col[0], col[1], col[2], a)
    return radial(32, fn)


# ----------------------------------------------------------- spike trap
def trap_spike():
    S = 32
    img = new(S, S)
    p = img.load()
    c = (S - 1) / 2.0
    for y in range(S):
        for x in range(S):
            r = math.hypot((x - c) / c, (y - c) / c)
            if r > 1.0:
                continue
            a = c8(255 * min(1.0, (1.0 - r) * 3.0))
            plate = mix((52, 44, 40), (96, 54, 42), max(0.0, 1.0 - r * 1.4))
            p[x, y] = (plate[0], plate[1], plate[2], a)
    spikes = [(c, c - 8), (c, c + 8), (c - 8, c), (c + 8, c), (c, c),
              (c - 6, c - 6), (c + 6, c - 6), (c - 6, c + 6), (c + 6, c + 6)]
    for (sx, sy) in spikes:
        for dy in range(-4, 5):
            w = (4 - abs(dy)) // 2 + 1
            for dx in range(-w, w + 1):
                x, y = int(sx + dx), int(sy + dy)
                if 0 <= x < S and 0 <= y < S:
                    t = (dy + 4) / 8.0
                    col = mix((226, 232, 226), (104, 112, 106), t)
                    p[x, y] = (col[0], col[1], col[2], 255)
    return img


# -------------------------------------------------------------- cobweb
def trap_web():
    S = 32
    img = new(S, S)
    p = img.load()
    c = (S - 1) / 2.0

    def put(x, y, a):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < S and 0 <= y < S:
            p[x, y] = (228, 234, 226, max(p[x, y][3], a))

    for k in range(12):
        ang = k * math.pi * 2.0 / 12.0
        for t in range(1, int(c) + 1):
            put(c + math.cos(ang) * t, c + math.sin(ang) * t,
                c8(230 * (1.0 - (t / c) * 0.75)))
    for ring in (0.3, 0.52, 0.74, 0.95):
        steps = int(2 * math.pi * c * ring) + 8
        for s in range(steps):
            ang = s * 2.0 * math.pi / steps
            sag = ring * c * (0.94 + 0.06 * math.cos(ang * 6.0))
            put(c + math.cos(ang) * sag, c + math.sin(ang) * sag,
                c8(210 * (1.0 - ring * 0.6)))
    return img


# ----------------------------------------------------------- void rift
def trap_void():
    def fn(r, ang, dx, dy):
        if r > 1.0:
            return None
        spiral = math.sin(ang * 2.0 - r * 14.0)
        band = 0.5 + 0.5 * spiral
        col = mix((12, 10, 28), (96, 86, 190), band * (0.25 + 0.75 * r))
        a = c8(255 * min(1.0, (1.0 - r) * 2.2))
        if r < 0.22:
            col, a = (6, 5, 14), 255
        return (col[0], col[1], col[2], a)
    return radial(32, fn)


# ------------------------------------------------------------ spin pad
def pad_spin():
    S = 32
    img = new(S, S)
    p = img.load()
    c = (S - 1) / 2.0
    for y in range(S):
        for x in range(S):
            r = math.hypot((x - c) / c, (y - c) / c)
            if r > 1.0:
                continue
            col = mix((26, 50, 54), (56, 112, 116), 1.0 - r)
            p[x, y] = (col[0], col[1], col[2], c8(205 * min(1.0, (1.0 - r) * 2.4)))
    for side in (0, 1):
        a0 = side * math.pi
        for s in range(90):
            ang = a0 + s * (math.pi * 0.78) / 90
            for w in (-1, 0, 1):
                x = int(c + math.cos(ang) * (c * 0.62 + w))
                y = int(c + math.sin(ang) * (c * 0.62 + w))
                if 0 <= x < S and 0 <= y < S:
                    p[x, y] = (150, 228, 214, 255)
        ang = a0 + math.pi * 0.78
        hx, hy = c + math.cos(ang) * c * 0.62, c + math.sin(ang) * c * 0.62
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if abs(dx) + abs(dy) <= 3:
                    x, y = int(hx + dx), int(hy + dy)
                    if 0 <= x < S and 0 <= y < S:
                        p[x, y] = (206, 244, 232, 255)
    return img


# ----------------------------------------------------------- boost pad
def pad_boost():
    S = 32
    img = new(S, S)
    p = img.load()
    for y in range(S):
        for x in range(S):
            edge = min(x, y, S - 1 - x, S - 1 - y)
            if edge < 1:
                continue
            col = mix((48, 38, 20), (96, 74, 32), edge / 14.0)
            p[x, y] = (col[0], col[1], col[2], 195 if edge > 2 else 125)
    for ci, base_y in enumerate((23, 16, 9)):
        bright = FLAME_HI if ci == 2 else GOLD_LT
        for dx in range(-9, 10):
            for t in range(3):
                y = base_y - (9 - abs(dx)) // 2 + t
                x = S // 2 + dx
                if 0 <= x < S and 0 <= y < S:
                    p[x, y] = bright + (255,)
    return img


# ---------------------------------------------------------- launch pad
def pad_launch():
    S = 32
    img = new(S, S)
    p = img.load()
    c = (S - 1) / 2.0
    for y in range(S):
        for x in range(S):
            r = math.hypot((x - c) / c, (y - c) / c)
            if r > 1.0:
                continue
            if abs(r - 0.78) < 0.09:
                p[x, y] = SKYBLUE_LT + (255,)
            else:
                col = mix((24, 36, 48), (48, 76, 98), 1.0 - r)
                p[x, y] = (col[0], col[1], col[2],
                           c8(205 * min(1.0, (1.0 - r) * 2.6)))
    for dy in range(-10, 1):
        w = 10 + dy
        for dx in range(-w, w + 1):
            x, y = int(c + dx), int(c + dy)
            if 0 <= x < S and 0 <= y < S:
                p[x, y] = (226, 240, 250, 255)
    for dy in range(0, 11):
        for dx in range(-3, 4):
            x, y = int(c + dx), int(c + dy)
            if 0 <= x < S and 0 <= y < S:
                p[x, y] = SKYBLUE_MD + (255,)
    return img


# -------------------------------------------------------------- compass
def item_hint():
    S = 32
    img = new(S, S)
    p = img.load()
    c = (S - 1) / 2.0
    for y in range(S):
        for x in range(S):
            r = math.hypot((x - c) / c, (y - c) / c)
            if r > 0.98:
                continue
            if r > 0.78:
                p[x, y] = mix(GOLD_DK, GOLD_HI, (0.98 - r) / 0.2)
            elif r > 0.70:
                p[x, y] = (44, 40, 34, 255)
            else:
                p[x, y] = mix((224, 228, 218), (150, 162, 150), r)
    for t in range(-9, 10):
        w = max(0, 3 - abs(t) // 4)
        for o in range(-w, w + 1):
            x, y = int(c + o), int(c + t)
            if 0 <= x < S and 0 <= y < S:
                p[x, y] = (206, 64, 48, 255) if t < 0 else (238, 238, 232, 255)
    p[int(c), int(c)] = (34, 30, 28, 255)
    return img


# --------------------------------------------------------------- hearts
HEART9 = [".###.###.", "#########", "#########", "#########",
          ".#######.", "..#####..", "...###...", "....#....", "........."]


def heart_sprite(mode, red=(216, 36, 42), dark_red=(158, 20, 28), shine=(252, 168, 174)):
    W = H = 11
    img = new(W, H)
    p = img.load()
    ox = oy = 1
    gray, dark_gray = (62, 62, 66), (40, 40, 44)
    outline = (22, 18, 22, 255)

    def filled(cx, cy):
        return 0 <= cy < 9 and 0 <= cx < 9 and HEART9[cy][cx] == "#"

    for cy in range(9):
        for cx in range(9):
            if not filled(cx, cy):
                continue
            left = cx < 4
            if mode == "empty":
                body, shadow = gray, dark_gray
            elif mode == "half":
                body, shadow = (red, dark_red) if left else (gray, dark_gray)
            else:
                body, shadow = red, dark_red
            p[cx + ox, cy + oy] = (shadow if (cy >= 5 or cx >= 7) else body) + (255,)
    if mode in ("full", "half", "item"):
        for (hx, hy) in ((2, 1), (3, 1), (2, 2)):
            p[hx + ox, hy + oy] = shine + (255,)
    for cy in range(9):
        for cx in range(9):
            if filled(cx, cy):
                continue
            if any(filled(cx + dx, cy + dy)
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                p[cx + ox, cy + oy] = outline
    for cx in range(9):
        if filled(cx, 0):
            p[cx + ox, oy - 1] = outline
        if filled(cx, 8):
            p[cx + ox, oy + 9] = outline
    for cy in range(9):
        if filled(0, cy):
            p[ox - 1, cy + oy] = outline
        if filled(8, cy):
            p[ox + 9, cy + oy] = outline
    return img


# ------------------------------------------- soft radial glow (additive)
def glow_soft():
    """A plain radial falloff used as the additive halo around flames and
    the wisp, so a glow never looks like a blown-up copy of the sprite."""
    S = 32
    img = new(S, S)
    p = img.load()
    c = (S - 1) / 2.0
    for y in range(S):
        for x in range(S):
            r = math.hypot((x - c) / c, (y - c) / c)
            if r > 1.0:
                continue
            f = (1.0 - r) ** 2.2
            p[x, y] = (255, 236, 206, c8(246 * f))
    return img


# ----------------------------------------------------------- wall torch
def prop_torch():
    """A wooden torch in an iron bracket - this one is a real light source."""
    W, H = 16, 32
    img = new(W, H)
    p = img.load()
    rng = random.Random(29)

    # iron bracket ring
    for x in range(4, 12):
        p[x, 24] = mix((92, 94, 100), (46, 48, 54), abs(x - 7.5) / 4.0)
        p[x, 25] = mix((58, 60, 66), (32, 34, 38), abs(x - 7.5) / 4.0)
    for y in range(25, 31):            # bracket stem into the wall
        for x in range(6, 10):
            p[x, y] = mix((70, 72, 78), (38, 40, 45), (x - 6) / 3.0)

    # wooden shaft
    for y in range(14, 26):
        for x in range(6, 10):
            t = (x - 6) / 3.0
            col = mix((122, 86, 50), (62, 42, 24), t)
            if (y % 4) == 0:
                col = mix(col[:3], (48, 32, 18), 0.4)
            p[x, y] = col

    # charred head
    for y in range(11, 15):
        for x in range(5, 11):
            p[x, y] = mix((54, 40, 32), (24, 18, 16), (y - 11) / 3.0)

    # flame
    flame = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 4), (5, 4), (6, 3), (7, 3),
             (8, 2), (9, 2), (10, 1)]
    for (dy, half) in flame:
        y = 11 - dy
        for dx in range(-half, half + 1):
            x = 7 + dx
            if not (0 <= x < W and 0 <= y < H):
                continue
            t = abs(dx) / float(max(1, half))
            inner = mix(FLAME_HI, FLAME_MD, min(1.0, t * 1.6))
            p[x, y] = mix(inner[:3], FLAME_DK, max(0.0, t - 0.45) * 1.8)
    for _ in range(12):                # embers drifting up
        x, y = rng.randrange(5, 11), rng.randrange(0, 6)
        if p[x, y][3] == 0:
            p[x, y] = FLAME_MD + (rng.randint(90, 190),)
    return img


# ------------------------------------------ ember wraith (hostile chaser)
def enemy_ember(dk=FLAME_DK, md=FLAME_MD, hi=FLAME_HI):
    """The hostile ember wraith: a hovering flame-spirit with slanted eyes
    and a jagged grin.  An original sprite, drawn here, not borrowed."""
    S = 32
    img = new(S, S)
    p = img.load()
    cx = 15.5
    top, base = 2, 22
    span = float(base - top)

    for y in range(top, base):
        t = (y - top) / span
        half = 1.2 + 9.6 * (t ** 0.70)             # pointed top, wide base
        half += math.sin(y * 0.9) * 0.9            # flickering edge
        if t > 0.86:                               # round the base off
            half *= 1.0 - (t - 0.86) * 2.6
        half = max(0.8, half)
        for dx in range(-int(half), int(half) + 1):
            x = int(cx + dx)
            if not (0 <= x < S and 0 <= y < S):
                continue
            edge = abs(dx) / max(1.0, half)
            core = (1.0 - edge * 1.15) * (0.45 + 0.75 * t)
            col = mix(dk, hi, max(0.0, min(1.0, core)))
            p[x, y] = (col[0], col[1], col[2],
                       c8(255 * min(1.0, (1.0 - edge) * 2.4)))

    # three trailing tendrils curling away below the body
    for (ox, sway) in ((-6, -1.0), (0, 1.0), (6, -1.0)):
        for t in range(10):
            y = base - 2 + t
            if y >= S:
                break
            x = int(cx + ox * (1.0 - t * 0.04) + math.sin(t * 0.8) * sway * 2.4)
            fade = 1.0 - t / 10.0
            col = mix(dk, md, fade)
            for dx in (-1, 0, 1):
                xx = x + dx
                if 0 <= xx < S and p[xx, y][3] == 0:
                    p[xx, y] = (col[0], col[1], col[2],
                                c8(225 * fade * (1.0 if dx == 0 else 0.6)))

    # angry slanted eyes: white-hot slits that dip toward the centre
    for side in (-1, 1):
        for i in range(5):
            x = int(cx + side * (2 + i))
            y = 12 + (4 - i) // 2          # inner end low, outer end high
            for yy in (y, y + 1):
                if 0 <= x < S and 0 <= yy < S:
                    p[x, yy] = (255, 252, 236, 255)
        # a dark brow notch over each eye
        for i in range(5):
            x = int(cx + side * (2 + i))
            y = 10 + (4 - i) // 2
            if 0 <= x < S and 0 <= y < S:
                p[x, y] = (70, 18, 6, 255)
    # jagged grin
    for i in range(-4, 5):
        x = int(cx + i)
        y = 17 + (1 if i % 2 else 0)
        if 0 <= x < S:
            p[x, y] = (60, 12, 4, 255)
            if i % 2 == 0:
                p[x, y - 1] = (255, 236, 190, 255)    # fangs
    return img


def lava_blue():
    S = 16
    img = Image.new("RGBA", (S, S))
    p = img.load()
    rng = random.Random(77)
    deep = (52, 104, 222)
    mid = (78, 164, 248)
    bright = (128, 214, 255)
    hot = (222, 250, 255)
    field = [[0.0] * S for _ in range(S)]
    for _ in range(9):
        cx, cy = rng.uniform(0, S), rng.uniform(0, S)
        r = rng.uniform(2.0, 4.5)
        for y in range(S):
            for x in range(S):
                dx = min(abs(x - cx), S - abs(x - cx))
                dy = min(abs(y - cy), S - abs(y - cy))
                d = math.hypot(dx, dy)
                if d < r:
                    field[y][x] += (1.0 - d / r) * rng.uniform(0.7, 1.0)
    for y in range(S):
        for x in range(S):
            v = field[y][x] + rng.uniform(-0.08, 0.08)
            if v > 0.95:
                col = hot
            elif v > 0.55:
                col = bright
            elif v > 0.22:
                col = mid
            else:
                col = deep
            p[x, y] = col + (255,)
    return img



# ------------------------------------------------------- gold wall sconce
def prop_sconce():
    W, H = 16, 32
    img = new(W, H)
    p = img.load()
    rng = random.Random(13)
    for y in range(20, 31):                    # bracket arm
        for x in range(6, 10):
            p[x, y] = mix(GOLD_MD, GOLD_DK, (x - 6) / 3.0)
    for x in range(4, 12):                     # bowl
        for y in range(17, 21):
            t = abs(x - 7.5) / 4.0
            p[x, y] = mix(GOLD_LT, GOLD_DK, t * 0.8 + (y - 17) * 0.12)
    for x in range(3, 13):                     # lip highlight
        p[x, 16] = GOLD_HI + (255,)
    flame = [(0, 2), (1, 3), (2, 4), (3, 4), (4, 4), (5, 3), (6, 3), (7, 2),
             (8, 2), (9, 1)]
    for (dy, half) in flame:
        y = 15 - dy
        for dx in range(-half, half + 1):
            x = 7 + dx
            if 0 <= x < W and 0 <= y < H:
                t = abs(dx) / float(max(1, half))
                p[x, y] = mix(FLAME_HI, FLAME_DK, t ** 0.7)
    for _ in range(8):
        x, y = rng.randrange(5, 11), rng.randrange(1, 7)
        if p[x, y][3] == 0:
            p[x, y] = FLAME_MD + (150,)
    return img


def item_totem():
    W, H = 16, 20
    img = new(W, H)
    p = img.load()
    gold_hi, gold, gold_dk = (255, 236, 150), (236, 184, 52), (170, 112, 24)
    out = (60, 34, 12)
    for y in range(1, 4):
        for x in range(6, 10):
            if (y in (1, 3)) or x in (6, 9):
                p[x, y] = gold_dk + (255,)
    cx, cy, rx, ry = 7.5, 11.0, 6.6, 7.6
    for y in range(H):
        for x in range(W):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                if d > 0.78:
                    col = out
                elif d > 0.55:
                    col = gold_hi if (x + y) % 5 == 0 else gold
                else:
                    col = gold_dk if y > cy + 2 else gold
                p[x, y] = col + (255,)
    flame = ["...#....",
             "..##....",
             "..###.#.",
             ".#####..",
             ".######.",
             "########",
             ".######.",
             "..####..",
             "...##..."]
    fcol = [(255, 246, 200), (255, 196, 70), (238, 92, 30), (176, 34, 22)]
    for j, row in enumerate(flame):
        for i, ch in enumerate(row):
            if ch == "#":
                t = j / float(len(flame) - 1)
                k = 0 if (t < 0.25 and 2 <= i <= 5) else (1 if t < 0.5 else (2 if t < 0.8 else 3))
                if 3 <= i <= 4 and 0.3 < t < 0.75:
                    k = 0
                p[4 + i, 7 + j] = fcol[k] + (255,)
    return img


def _noise_tile(S, base, spread, seed):
    rng = random.Random(seed)
    img = Image.new("RGBA", (S, S))
    p = img.load()
    for y in range(S):
        for x in range(S):
            d = rng.randint(-spread, spread)
            p[x, y] = shade(base, d)
    return img, p, rng


def mine_stone(seed=101):
    img, p, rng = _noise_tile(16, (150, 150, 152), 9, seed)
    for _ in range(14):
        x, y = rng.randrange(16), rng.randrange(16)
        p[x, y] = shade((120, 120, 124), rng.randint(-6, 6))
        if rng.random() < 0.5:
            p[(x + 1) % 16, y] = shade((130, 130, 134), 0)
    for _ in range(6):
        x, y = rng.randrange(16), rng.randrange(16)
        p[x, y] = shade((178, 178, 180), 0)
    return img


def _voronoi_stones(seed, n=11):
    rng = random.Random(seed)
    pts = [(rng.uniform(0, 16), rng.uniform(0, 16)) for _ in range(n)]
    tone = [rng.randint(-22, 18) for _ in range(n)]
    own = [[0] * 16 for _ in range(16)]
    edge = [[False] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            ds = []
            for i, (px, py) in enumerate(pts):
                dx = min(abs(x + 0.5 - px), 16 - abs(x + 0.5 - px))
                dy = min(abs(y + 0.5 - py), 16 - abs(y + 0.5 - py))
                ds.append((dx * dx + dy * dy, i))
            ds.sort()
            own[y][x] = ds[0][1]
            edge[y][x] = math.sqrt(ds[1][0]) - math.sqrt(ds[0][0]) < 0.9
    return rng, pts, tone, own, edge


def mine_cobble(seed=202, moss=False):
    rng, pts, tone, own, edge = _voronoi_stones(seed)
    img = Image.new("RGBA", (16, 16))
    p = img.load()
    for y in range(16):
        for x in range(16):
            if edge[y][x]:
                p[x, y] = shade((84, 84, 88), rng.randint(-5, 5))
                continue
            i = own[y][x]
            px, py = pts[i]
            lit = -6 if (y + 0.5 > py and x + 0.5 > px) else 8
            p[x, y] = shade((156, 156, 158), tone[i] + lit + rng.randint(-5, 5))
    if moss:
        mrng = random.Random(seed * 7 + 3)
        for y in range(16):
            for x in range(16):
                chance = 0.55 if edge[y][x] else 0.22
                chance += 0.25 * (1.0 - y / 15.0)
                if mrng.random() < chance:
                    g = mrng.choice(((74, 108, 40), (92, 128, 50), (62, 92, 34),
                                     (108, 142, 58)))
                    p[x, y] = g + (255,)
    return img


def mine_planks():
    rng = random.Random(303)
    img = Image.new("RGBA", (16, 16))
    p = img.load()
    base = (196, 158, 100)
    for board in range(4):
        joint = rng.randrange(3, 13)
        btone = rng.randint(-12, 10)
        for y in range(board * 4, board * 4 + 4):
            for x in range(16):
                v = btone + rng.randint(-6, 6)
                if (x * 3 + y * 5 + board) % 11 == 0:
                    v -= 16
                col = shade(base, v)
                if y == board * 4 + 3:
                    col = shade((112, 84, 48), rng.randint(-4, 4))
                if x == joint and y != board * 4 + 3:
                    col = shade((120, 90, 52), 0)
                p[x, y] = col
    return img


def mine_log():
    rng = random.Random(404)
    img = Image.new("RGBA", (16, 16))
    p = img.load()
    for x in range(16):
        streak = rng.randint(-14, 10)
        for y in range(16):
            v = streak + rng.randint(-6, 6)
            if x in (0, 15):
                v -= 22
            p[x, y] = shade((138, 106, 66), v)
    for _ in range(5):
        x, y = rng.randrange(1, 15), rng.randrange(16)
        p[x, y] = shade((78, 58, 34), 0)
        p[x, (y + 1) % 16] = shade((84, 62, 36), 0)
    return img


def mine_dirt():
    img, p, rng = _noise_tile(16, (172, 118, 96), 10, 505)
    for _ in range(22):
        x, y = rng.randrange(16), rng.randrange(16)
        p[x, y] = rng.choice(((118, 74, 60), (176, 124, 104), (132, 132, 134),
                              (104, 64, 52))) + (255,)
    return img


def mine_gravel():
    rng, pts, tone, own, edge = _voronoi_stones(606, n=18)
    img = Image.new("RGBA", (16, 16))
    p = img.load()
    for y in range(16):
        for x in range(16):
            if edge[y][x]:
                p[x, y] = shade((112, 106, 104), rng.randint(-6, 6))
            else:
                i = own[y][x]
                warm = (164, 156, 152) if i % 3 else (176, 140, 124)
                p[x, y] = shade(warm, tone[i] // 2 + rng.randint(-5, 5))
    return img


def mine_vines():
    rng = random.Random(707)
    img = new(16, 16)
    p = img.load()
    greens = ((58, 112, 34), (76, 138, 44), (44, 90, 28), (96, 160, 56))
    for x in range(16):
        if rng.random() < 0.55:
            length = rng.randint(5, 16)
            xx = x
            for y in range(length):
                p[xx, y] = rng.choice(greens) + (255,)
                if rng.random() < 0.35:
                    side = (xx + rng.choice((-1, 1))) % 16
                    p[side, y] = rng.choice(greens) + (255,)
    return img


def mine_rail():
    img = new(16, 16)
    p = img.load()
    rng = random.Random(808)
    for y in range(16):
        if y % 4 in (1, 2):
            for x in range(1, 15):
                p[x, y] = shade((112, 82, 48), rng.randint(-8, 8))
    for y in range(16):
        for x in (3, 12):
            p[x, y] = (150, 150, 156, 255)
            p[x + 1, y] = (104, 104, 110, 255)
    return img


def mine_ladder():
    img = new(16, 16)
    p = img.load()
    rng = random.Random(909)
    for y in range(16):
        for x in (2, 3, 12, 13):
            p[x, y] = shade((126, 94, 54), rng.randint(-8, 6))
        if y % 4 == 1:
            for x in range(4, 12):
                p[x, y] = shade((150, 114, 66), rng.randint(-8, 8))
            for x in range(4, 12):
                p[x, y + 1] = shade((104, 76, 42), 0)
    return img


def web_block():
    S = 16
    img = new(S, S)
    p = img.load()
    rng = random.Random(1001)
    c = 7.5
    whites = ((236, 238, 242), (206, 212, 218), (178, 186, 194))

    def put(x, y, k=0):
        if 0 <= x < S and 0 <= y < S:
            p[x, y] = whites[k] + (230,)

    for i in range(S):
        put(i, i, rng.randrange(3))
        put(S - 1 - i, i, rng.randrange(3))
        if rng.random() < 0.7:
            put(i, 7 + (1 if i % 3 == 0 else 0), rng.randrange(3))
        if rng.random() < 0.7:
            put(8 - (1 if i % 4 == 0 else 0), i, rng.randrange(3))
    for r in (2.5, 4.5, 6.5):
        for a in range(48):
            t = a / 48.0 * 2 * math.pi
            rr = r + 0.6 * math.sin(t * 4)
            if rng.random() < 0.8:
                put(int(round(c + rr * math.cos(t))), int(round(c + rr * math.sin(t))),
                    rng.randrange(3))
    return img


def lucky_block():
    img = Image.new("RGBA", (16, 16))
    p = img.load()
    rng = random.Random(1337)
    for y in range(16):
        for x in range(16):
            edge = x in (0, 15) or y in (0, 15)
            bevel = x in (1, 14) or y in (1, 14)
            v = 150 if edge else (235 if bevel else 196 + rng.randint(-10, 10))
            p[x, y] = (v, v, v, 255)
    star = ["......#......",
            "......#......",
            ".....###.....",
            ".....###.....",
            "....#####....",
            "#############",
            "....#####....",
            ".....###.....",
            ".....###.....",
            "......#......",
            "......#......"]
    for j, row in enumerate(star):
        for i, ch in enumerate(row):
            if ch == "#":
                p[2 + i - 1 + 1, 3 + j - 1 + 0] = (255, 255, 255, 255)
    for (x, y) in ((3, 3), (12, 12), (12, 3), (3, 12)):
        p[x, y] = (255, 255, 255, 255)
    return img


if __name__ == "__main__":
    print("writing textures to", OUT)
    save(mine_stone(), "wall_stone.png", 8)
    save(mine_cobble(), "wall_cobble.png", 8)
    save(mine_cobble(212, moss=True), "wall_mossy.png", 8)
    save(mine_dirt(), "floor_dirt.png", 8)
    save(mine_gravel(), "floor_gravel.png", 8)
    save(mine_planks(), "planks.png", 8)
    save(mine_log(), "log.png", 8)
    save(mine_vines(), "vines.png", 8)
    save(mine_rail(), "rail.png", 8)
    save(mine_ladder(), "ladder.png", 8)
    save(web_block(), "web_block.png", 8)
    save(goal_portal(), "goal_portal.png", 4)
    save(trap_spike(), "trap_spike.png", 4)
    save(trap_void(), "trap_void.png", 4)
    save(pad_spin(), "pad_spin.png", 4)
    save(pad_boost(), "pad_boost.png", 4)
    save(pad_launch(), "pad_launch.png", 4)
    save(item_hint(), "item_hint.png", 4)
    save(heart_sprite("item"), "item_heart.png", 8)
    save(heart_sprite("full"), "heart_full.png", 6)
    save(heart_sprite("half"), "heart_half.png", 6)
    save(heart_sprite("empty"), "heart_empty.png", 6)
    gold = ((250, 202, 44), (198, 136, 18), (255, 246, 176))
    save(heart_sprite("full", *gold), "heart_gold_full.png", 6)
    save(heart_sprite("half", *gold), "heart_gold_half.png", 6)
    save(item_totem(), "item_totem.png", 6)
    save(prop_torch(), "prop_torch.png", 6)
    save(glow_soft(), "glow_soft.png", 4)
    save(enemy_ember(), "enemy_ember.png", 4)
    save(enemy_ember((150, 14, 18), (214, 40, 36), (255, 160, 140)),
         "enemy_ember_red.png", 4)
    save(lava_blue(), "lava_blue.png", 8)
    save(lucky_block(), "lucky_block.png", 8)
    print("done")
