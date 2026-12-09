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
from facepaint import paint_face

DARK = (0.08, 0.05, 0.06); WHITE = (1, 1, 1)


def bow_tie(p, c, col, knot=None):
    """Puffy bow: two rounded lobes that widen outward, a fold crease each and a round knot."""
    knot = knot or col
    dk = tuple(x * 0.72 for x in col)
    for s in (1, -1):
        ctrl = [c + V(s * 0.04, 0, 0), c + V(s * 0.2, 0, 0.01), c + V(s * 0.34, 0, 0.02)]
        p.tube(f"Bow{s}", ctrl, lambda t: 0.06 + 0.12 * math.sin(math.pi * (0.15 + 0.7 * t)) ** 0.6 * min(1, (1 - t) * 6 + 0.35),
               col, n=14, K=18, flat=0.55)
        p.tube(f"BowCrease{s}", [c + V(s * 0.12, -0.08, 0.06), c + V(s * 0.2, -0.085, 0.0), c + V(s * 0.12, -0.08, -0.06)],
               lambda t: 0.012, dk, n=8, K=6)
    p.ell("Knot", c + V(0, -0.03, 0), (0.08, 0.07, 0.085), knot, seg=16, ring=10)


def soft_ear(p, nm, base, tip, r0, col, inner=None, tipcol=None, glow_tip=False, flat=0.42):
    """Soft rounded-triangle ear: a flattened tube that tapers to a rounded point."""
    rf = lambda t: r0 * (1 - t) ** 0.85 + 0.035
    ctrl = [base, base + (tip - base) * 0.5 + V(0, 0.02, 0), tip]
    p.tube(nm, ctrl, rf, col, 0.0, 0.62 if tipcol else 1.0, n=16, K=20, flat=flat)
    if tipcol: p.tube(nm + "Tip", ctrl, lambda t: rf(t) * 1.02, tipcol, 0.6, 1.0, n=10, K=20, flat=flat, glow=glow_tip)
    if inner:
        ic = [b + V(0, -r0 * flat * 0.55, 0) for b in ctrl]
        p.tube(nm + "In", ic, lambda t: (r0 * 0.62) * (1 - t) ** 0.85 + 0.02, inner, 0.05, 0.8, n=12, K=16, flat=flat * 0.6)


def fox_body(p, col, ear_in, ear_tip, foot, face_img, W=1.6, D=1.4, H=1.45, glow_tips=False):
    zc = 0.2 + H / 2; E = 0.36
    p.rbox("Body", V(0, 0, zc), (W, D, H), col, e=E, seg=48, ring=24)
    p.face_patch("Face", V(0, 0, zc), (W, D, H), E, face_img)
    for s in (1, -1):
        b = V(s * 0.45, 0.05, zc + H / 2 - 0.16)
        soft_ear(p, f"Ear{s}", b, b + V(s * 0.2, 0.0, 0.62), 0.34, col, inner=ear_in, tipcol=ear_tip, glow_tip=glow_tips)
        for fy in (-1, 1):    # stub feet
            p.rbox(f"Foot{s}{fy}", V(s * 0.45, fy * 0.38, 0.14), (0.38, 0.4, 0.28), foot, e=0.45, seg=24, ring=12)
    return zc


def CubeFox():
    p = Pet("CubeFox", "Common")
    OR, CREAM, DKB, BLUE = (0.95, 0.45, 0.12), (1.0, 0.95, 0.88), (0.32, 0.15, 0.08), (0.15, 0.55, 1.0)
    W, D, H = 1.65, 1.4, 1.4
    face = paint_face(OR, BLUE, mask=CREAM, nose=(0.15, 0.08, 0.08))
    zc = fox_body(p, OR, (1.0, 0.8, 0.75), DKB, DKB, face, W, D, H)
    bow_tie(p, V(0, -D / 2 - 0.05, zc - 0.6), (0.2, 0.72, 0.32))
    # big fluffy tail curling up behind, with a white tip
    ctrl = [V(0.1, D / 2 - 0.15, 0.5), V(0.45, D / 2 + 0.35, 0.75), V(0.6, D / 2 + 0.45, 1.45), V(0.35, D / 2 + 0.3, 1.95)]
    prof = lambda t: 0.16 + 0.24 * math.sin(math.pi * min(t, 0.999) ** 0.75)
    tip = lambda t: prof(t) * (1 - ((t - 0.75) / 0.25) ** 2) ** 0.5 if t > 0.75 else prof(t)
    p.tube("Tail", ctrl, tip, OR, 0.0, 0.7, n=24, K=16)
    p.tube("TailTip", ctrl, tip, CREAM, 0.69, 1.0, n=12, K=16)
    return p.finish(views=["hero", "front", "side", "back"])


def SeraphFox():
    p = Pet("SeraphFox", "Mythic", glow_rgb=(0.3, 0.9, 1.0))
    IND, LAV, GOLD, GOLD2, GL = (0.3, 0.2, 0.64), (0.82, 0.78, 1.0), (1.0, 0.72, 0.18), (1.0, 0.86, 0.45), (0.35, 0.9, 1.0)
    ICE, MAG = (0.78, 0.92, 1.0), (0.95, 0.3, 0.85)
    W, D, H = 1.5, 1.3, 1.35
    face = paint_face(IND, (0.25, 0.85, 1.0), mask=LAV, nose=MAG, mouth=(0.08, 0.04, 0.15), glow_iris=True)
    zc = fox_body(p, IND, MAG, GL, GOLD, face, W, D, H, glow_tips=True)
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
