"""Original pets in the Tap Simulator Reborn style (refs: /mnt/project-files/pets/refs/).
Run: /tmp/bpyenv/bin/python pets.py [CubeFox] [SeraphFox]

Style rules taken from the game's pet images:
- Basic pets: ONE rounded cube that is head and body at once, tiny stub feet, ears/tuft on top,
  huge glossy eyes (dark rim, white, coloured iris, pupil, big glint) with a flat lid on top that
  gives a determined look, tiny nose, ":3" mouth, an accessory (bow tie). Saturated colours.
- Top tiers: a small cube creature at the centre of a big symmetric front-facing emblem made of
  crystal wing-blade fans, gold filigree arcs, halo, crown and gems, with glowing eyes and accents.
"""
import sys, math
from petkit import Pet, V

DARK = (0.08, 0.05, 0.06); WHITE = (1, 1, 1)


def cube_face(p, W, D, zc, body, iris, glow_iris=False, sclera=WHITE, lid=None, ex=0.4, ez=0.06, es=1.22, mouth=DARK):
    """Face on the front (-Y) side of a rounded cube of width W, depth D, centred at height zc."""
    yf = -D / 2
    lid = lid or body
    for s in (1, -1):
        c = V(s * ex, yf, zc + ez)
        p.ell(f"EyeRim{s}", c + V(0, 0.005, 0), (0.29 * es, 0.06, 0.3 * es), DARK)
        p.ell(f"Eye{s}", c + V(0, -0.012, 0), (0.26 * es, 0.06, 0.27 * es), sclera)
        p.ell(f"Iris{s}", c + V(-s * 0.035 * es, -0.03, -0.02), (0.2 * es, 0.05, 0.21 * es), iris, glow=glow_iris)
        p.ell(f"Pupil{s}", c + V(-s * 0.04 * es, -0.05, -0.03), (0.1 * es, 0.04, 0.11 * es), DARK)
        p.ell(f"Glint{s}", c + V(-s * 0.08 * es, -0.075, 0.08 * es), (0.07 * es, 0.03, 0.07 * es), WHITE, seg=16, ring=8)
        p.ell(f"Glint2{s}", c + V(s * 0.03 * es, -0.075, -0.1 * es), (0.035 * es, 0.02, 0.035 * es), WHITE, seg=12, ring=6)
        # flat lid across the top of the eye, tilted down toward the nose: the "determined" look
        p.rbox(f"Lid{s}", c + V(0, -0.02, 0.25 * es), (0.62 * es, 0.08, 0.2 * es), lid, e=0.5, rot=(0, -s * 0.22, 0), seg=24, ring=12)
        p.rbox(f"LidLine{s}", c + V(0, -0.055, 0.16 * es), (0.52 * es, 0.04, 0.035), DARK, e=0.6, rot=(0, -s * 0.22, 0), seg=16, ring=8)
    nz = zc - 0.22
    p.ell("Nose", V(0, yf - 0.04, nz), (0.065, 0.045, 0.045), DARK, seg=16, ring=8)
    for s in (1, -1):   # ":3" mouth, two little arcs under the nose
        p.tube(f"Mouth{s}", [V(0, yf - 0.03, nz - 0.03), V(s * 0.04, yf - 0.035, nz - 0.1), V(s * 0.1, yf - 0.03, nz - 0.07)],
               lambda t: 0.014, mouth, n=10, K=6)


def bow_tie(p, c, col, knot=None):
    knot = knot or col
    for s in (1, -1):
        p.rbox(f"Bow{s}", c + V(s * 0.2, 0.02, 0), (0.34, 0.12, 0.3), col, e=0.55, rot=(0, s * 0.18, 0), seg=24, ring=12)
        p.rbox(f"BowFold{s}", c + V(s * 0.21, -0.04, 0), (0.05, 0.04, 0.2), tuple(x * 0.75 for x in col), e=0.6, rot=(0, s * 0.18, 0), seg=12, ring=6)
    p.rbox("Knot", c + V(0, -0.04, 0), (0.15, 0.12, 0.17), knot, e=0.5, seg=16, ring=8)


def fox_body(p, col, belly, ear_in, ear_tip, foot, W=1.6, D=1.4, H=1.45, glow_tips=False):
    zc = 0.2 + H / 2
    p.rbox("Body", V(0, 0, zc), (W, D, H), col, e=0.36, seg=48, ring=24)
    # white cheeks/chest on the lower front, like a fox's face mask
    p.rbox("Belly", V(0, -D / 2 + 0.02, zc - 0.4), (W * 0.62, 0.12, H * 0.3), belly, e=0.5, seg=32, ring=16)
    for s in (1, -1):
        p.rbox(f"Cheek{s}", V(s * W * 0.33, -D / 2 + 0.04, zc - 0.33), (0.4, 0.1, 0.28), belly, e=0.55, rot=(0, -s * 0.35, 0), seg=24, ring=12)
        # pointy ears on the top corners
        b = V(s * 0.48, 0.0, zc + H / 2 - 0.12)
        tip = b + V(s * 0.24, 0.02, 0.66)
        p.cone(f"Ear{s}", b, tip, 0.4, 0.0, col, seg=20, squash=0.42)
        p.cone(f"EarIn{s}", b + V(0, -0.1, 0.05), b + (tip - b) * 0.75 + V(0, -0.09, 0), 0.24, 0.0, ear_in, seg=20, squash=0.3)
        p.cone(f"EarTip{s}", b + (tip - b) * 0.68, tip + (tip - b).normalized() * 0.02, 0.13, 0.0, ear_tip, seg=20, squash=0.44, glow=glow_tips)
        for fy in (-1, 1):    # stub feet
            p.rbox(f"Foot{s}{fy}", V(s * 0.45, fy * 0.38, 0.14), (0.38, 0.4, 0.28), foot, e=0.45, seg=24, ring=12)
    return zc


def CubeFox():
    p = Pet("CubeFox", "Common")
    OR, CREAM, DKB, BLUE = (0.95, 0.45, 0.12), (1.0, 0.95, 0.88), (0.32, 0.15, 0.08), (0.15, 0.55, 1.0)
    W, D, H = 1.65, 1.4, 1.4
    zc = fox_body(p, OR, CREAM, (1.0, 0.75, 0.7), DKB, DKB, W, D, H)
    cube_face(p, W, D, zc, OR, BLUE, ez=0.08)
    bow_tie(p, V(0, -D / 2 - 0.06, zc - 0.58), (0.2, 0.72, 0.32))
    # big fluffy tail curling up behind, with a white tip
    ctrl = [V(0.1, D / 2 - 0.15, 0.5), V(0.45, D / 2 + 0.35, 0.75), V(0.6, D / 2 + 0.45, 1.45), V(0.35, D / 2 + 0.3, 1.95)]
    prof = lambda t: 0.16 + 0.24 * math.sin(math.pi * min(t, 0.999) ** 0.75)
    tip = lambda t: prof(t) * (1 - ((t - 0.75) / 0.25) ** 2) ** 0.5 if t > 0.75 else prof(t)
    p.tube("Tail", ctrl, tip, OR, 0.0, 0.7, n=24, K=16)
    p.tube("TailTip", ctrl, tip, CREAM, 0.69, 1.0, n=12, K=16)
    return p.finish(views=["hero", "front", "side", "back"])


def SeraphFox():
    p = Pet("SeraphFox", "Mythic", glow_rgb=(0.3, 0.9, 1.0))
    IND, LAV, GOLD, GOLD2, GL = (0.2, 0.12, 0.48), (0.82, 0.78, 1.0), (1.0, 0.72, 0.18), (1.0, 0.86, 0.45), (0.35, 0.9, 1.0)
    ICE, MAG = (0.78, 0.92, 1.0), (0.95, 0.3, 0.85)
    W, D, H = 1.5, 1.3, 1.35
    zc = fox_body(p, IND, LAV, MAG, GL, GOLD, W, D, H, glow_tips=True)
    cube_face(p, W, D, zc, IND, GL, glow_iris=True, ez=0.12, es=0.95)
    # gold chest gem plate instead of a bow tie
    c = V(0, -D / 2 - 0.08, zc - 0.55)
    p.torus("GemFrame", c, 0.15, 0.04, GOLD, rot=(math.pi / 2, 0, 0), U=24, Vn=8)
    p.crystal("ChestGem", c + V(0, -0.03, 0), 0.32, 0.13, MAG, rot=(math.pi / 2, 0, 0))
    for s in (1, -1): p.blade(f"GemWing{s}", c + V(s * 0.12, 0, 0), (s, -0.2, -0.25), 0.4, 0.09, GOLD, flat=0.4)
    # crown of crystals between the ears + forehead gem
    top = zc + H / 2
    for k, (x, h, col) in enumerate(((0, 0.75, ICE), (-0.2, 0.5, ICE), (0.2, 0.5, ICE), (-0.36, 0.32, MAG), (0.36, 0.32, MAG))):
        p.blade(f"Crown{k}", V(x, -0.05, top - 0.1), (x * 0.6, -0.1, 1), h, 0.11, col, flat=0.6)
    p.torus("CrownBand", V(0, -0.05, top - 0.02), 0.42, 0.05, GOLD, U=32, Vn=8, rot=(0, 0, 0))
    p.crystal("BrowGem", V(0, -D / 2 - 0.06, zc + 0.45), 0.22, 0.08, GL, rot=(math.pi / 2, 0, 0), glow=True)
    # halo: gold ring with glowing inner ring, standing behind the head
    hc = V(0, 0.55, top + 0.55)
    p.torus("Halo", hc, 0.72, 0.06, GOLD, rot=(math.pi / 2 - 0.15, 0, 0), U=56, Vn=10)
    p.torus("HaloGlow", hc + V(0, 0.02, 0), 0.6, 0.025, GL, rot=(math.pi / 2 - 0.15, 0, 0), U=56, Vn=8, glow=True)
    for k in range(8):
        a = k * math.pi / 4
        d = V(math.cos(a), 0, math.sin(a))
        p.blade(f"HaloSpike{k}", hc + d * 0.74, d, 0.32 if k % 2 else 0.5, 0.07, GOLD2, flat=0.5)
    # crystal wings: three layered fans per side (gold inner, ice middle, glowing outer)
    for s in (1, -1):
        root = V(s * (W / 2 - 0.1), 0.35, zc + 0.15)
        layers = [  # (count, angle range deg (0 = sideways, 90 = up), length range, width, colour, glow, y offset)
            (6, (-25, 75), (2.4, 1.7), 0.42, GL, True, 0.25),
            (5, (-15, 65), (1.8, 1.3), 0.38, ICE, False, 0.12),
            (4, (0, 50), (1.15, 0.9), 0.32, GOLD, False, 0.0)]
        for li, (n, (a0, a1), (l0, l1), w, col, gl, dy) in enumerate(layers):
            for k in range(n):
                t = k / (n - 1)
                a = math.radians(a0 + (a1 - a0) * t)
                L = l0 + (l1 - l0) * abs(t - 0.55) / 0.55
                d = V(s * math.cos(a), 0.12, math.sin(a))
                p.blade(f"Wing{s}{li}{k}", root + V(0, dy, 0), d, L, w, col, flat=0.3, glow=gl)
        # gold filigree arc behind each wing
        p.torus(f"Arc{s}", root + V(s * 0.2, 0.32, 0.25), 0.8, 0.05, GOLD, rot=(math.pi / 2, 0, 0),
                arc=(-0.5, 1.4) if s > 0 else (math.pi - 1.4, math.pi + 0.5), U=24, Vn=8)
        for j, a in enumerate((-0.5, 1.4)):          # curled gold finials at the arc ends
            aa = a if s > 0 else math.pi - a
            p.ell(f"ArcBall{s}{j}", root + V(s * 0.2, 0.32, 0.25) + V(math.cos(aa), 0, math.sin(aa)) * 0.8, (0.09, 0.09, 0.09), GOLD, seg=12, ring=8)
    # hanging crystal below (the "sword" of the emblem) and floating shards
    p.blade("Pendant", V(0, 0.1, 0.12), (0, 0, -1), 0.9, 0.16, GL, flat=0.5, glow=True)
    for s in (1, -1):
        p.blade(f"PendantSide{s}", V(s * 0.12, 0.1, 0.15), (s * 0.5, 0, -1), 0.5, 0.1, ICE, flat=0.5)
    for k, (x, z, h) in enumerate(((-1.75, 0.2, 0.3), (1.8, 0.35, 0.28), (-1.3, 2.95, 0.22), (1.35, 3.0, 0.24))):
        p.crystal(f"Shard{k}", V(x, -0.1, z), h, h * 0.35, GL, rot=(0.2, 0.3 * k, 0.4), glow=True)
    return p.finish(views=["hero", "front", "side", "back"], bg=(0.07, 0.08, 0.14), zoom=1.6)


if __name__ == "__main__":
    names = sys.argv[1:] or ["CubeFox", "SeraphFox"]
    for n in names: print(n, globals()[n]())
