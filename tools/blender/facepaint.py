"""Paints Tap Simulator style pet faces as a texture (PIL, 4x supersampled).

Face square coordinates: u 0..1 left to right as seen from the front, v 0..1 top to bottom.
Look (from the game's Party Doggy / Party Kitty): two huge wide oval eyes close together, the top of
each cut by a straight lid line that slopes down toward the nose (body colour above it, no outline),
a big iris with a dark-top to bright-bottom gradient, a large soft pupil, one big round glint up top
and a small one low on the other side, a tiny rounded nose and a thin ":3" mouth.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 768; K = 4; N = S * K


def _c(rgb): return tuple(int(round(max(0, min(1, x)) * 255)) for x in rgb)
def _mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def _P(u, v): return (u * N, v * N)


def _mask(draw_fn):
    m = Image.new("L", (N, N), 0); draw_fn(ImageDraw.Draw(m)); return m


def _ell(d, cx, cy, rx, ry): d.ellipse([(cx - rx) * N, (cy - ry) * N, (cx + rx) * N, (cy + ry) * N], fill=255)


def _vgrad(top, bot, v0, v1):
    """Full-size image with a vertical gradient from top (at v0) to bot (at v1)."""
    v = np.clip((np.arange(N) / N - v0) / max(v1 - v0, 1e-6), 0, 1)[:, None, None]
    t = np.array(_c(top), float); b = np.array(_c(bot), float)
    arr = (t + (b - t) * v) * np.ones((1, N, 1))
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def paint_face(body, iris, pupil=None, white=(1, 1, 1), nose=(1.0, 0.45, 0.7), mouth=(0.1, 0.06, 0.08),
               mask=None, eye_y=0.42, eye_dx=0.245, eye_rx=0.235, eye_ry=0.205, glow_iris=False, blush=None):
    img = Image.new("RGB", (N, N), _c(body))
    if mask:   # lighter fur on the lower face: three soft lobes (fox mask / muzzle)
        m = _mask(lambda d: (_ell(d, 0.2, 0.8, 0.28, 0.17), _ell(d, 0.8, 0.8, 0.28, 0.17), _ell(d, 0.5, 0.86, 0.22, 0.2), _ell(d, 0.5, 1.0, 0.5, 0.15)))
        img.paste(Image.new("RGB", (N, N), _c(mask)), (0, 0), m.filter(ImageFilter.GaussianBlur(K * 2)))
    if blush:
        m = _mask(lambda d: (_ell(d, 0.13, eye_y + 0.2, 0.08, 0.04), _ell(d, 0.87, eye_y + 0.2, 0.08, 0.04)))
        img.paste(Image.new("RGB", (N, N), _c(blush)), (0, 0), m.filter(ImageFilter.GaussianBlur(K * 6)))
    pupil = pupil or _mix(iris, (0, 0, 0), 0.75)
    for s in (-1, 1):                                   # s=-1 left eye, s=+1 right eye (as seen)
        cx, cy = 0.5 + s * eye_dx, eye_y
        white_m = _mask(lambda d: _ell(d, cx, cy, eye_rx, eye_ry))
        # lid: everything above a line that slopes down toward the nose is body colour
        outer = (cx + s * (eye_rx + 0.03), cy - eye_ry * 0.62)
        inner = (cx - s * (eye_rx + 0.03), cy - eye_ry * 0.12)
        lid_m = _mask(lambda d: d.polygon([_P(*outer), _P(*inner), _P(inner[0], 0), _P(outer[0], 0)], fill=255))
        eye_m = Image.fromarray(np.minimum(np.array(white_m), 255 - np.array(lid_m)))
        # white with soft grey shade under the lid
        img.paste(_vgrad(_mix(white, (0.55, 0.6, 0.72), 0.35), white, cy - eye_ry * 0.6, cy - eye_ry * 0.1), (0, 0), eye_m)
        # iris (toward the nose and slightly low), dark top to bright bottom
        ix, iy, ir = cx - s * 0.035, cy + 0.015, eye_ry * 0.86
        iris_m = Image.fromarray(np.minimum(np.array(_mask(lambda d: _ell(d, ix, iy, ir * 0.97, ir))), np.array(eye_m)))
        top = _mix(iris, (0, 0, 0), 0.45) if not glow_iris else _mix(iris, (0, 0, 0), 0.2)
        bot = _mix(iris, (1, 1, 1), 0.35 if not glow_iris else 0.6)
        img.paste(_vgrad(top, bot, iy - ir * 0.7, iy + ir), (0, 0), iris_m)
        # pupil: large and soft
        pm = Image.fromarray(np.minimum(np.array(_mask(lambda d: _ell(d, ix, iy - ir * 0.12, ir * 0.55, ir * 0.58))), np.array(eye_m)))
        img.paste(_vgrad(_mix(pupil, (0, 0, 0), 0.3), pupil, iy - ir * 0.7, iy + ir * 0.4), (0, 0), pm.filter(ImageFilter.GaussianBlur(K * 3)))
        # iris rim: thin darker ring for definition
        ring = Image.fromarray(np.minimum(np.array(_mask(lambda d: d.ellipse([(ix - ir * 0.97) * N, (iy - ir) * N, (ix + ir * 0.97) * N, (iy + ir) * N], outline=255, width=int(0.012 * N)))), np.array(eye_m)))
        img.paste(Image.new("RGB", (N, N), _c(_mix(iris, (0, 0, 0), 0.55))), (0, 0), ring.filter(ImageFilter.GaussianBlur(K)))
        # glints: big round one high on the left of the iris, a small one low on the right
        lid_v = lambda u: outer[1] + (inner[1] - outer[1]) * (u - outer[0]) / (inner[0] - outer[0])
        gx = ix - ir * 0.35; gy = max(lid_v(gx) + 0.05, iy - ir * 0.45)
        g = _mask(lambda d: (_ell(d, gx, gy, 0.042, 0.042), _ell(d, ix + ir * 0.55, iy + ir * 0.45, 0.019, 0.019)))
        g = Image.fromarray(np.minimum(np.array(g), np.array(eye_m)))
        img.paste(Image.new("RGB", (N, N), (255, 255, 255)), (0, 0), g)
        # soft shadow of the lid edge on the eye
        edge = _mask(lambda d: d.line([_P(*outer), _P(*inner)], fill=255, width=int(0.01 * N)))
        edge = Image.fromarray(np.minimum(np.array(edge.filter(ImageFilter.GaussianBlur(K * 2))), np.array(white_m)))
        img.paste(Image.new("RGB", (N, N), _c(_mix(body, (0, 0, 0), 0.25))), (0, 0), edge)
    # nose: small rounded triangle, then the thin ":3" mouth
    ny = eye_y + eye_ry * 0.95
    nm = _mask(lambda d: d.polygon([_P(0.46, ny - 0.02), _P(0.54, ny - 0.02), _P(0.5, ny + 0.035)], fill=255))
    nm = nm.filter(ImageFilter.GaussianBlur(K * 4)).point(lambda x: 255 if x > 110 else 0)
    img.paste(Image.new("RGB", (N, N), _c(nose)), (0, 0), nm)
    hl = _mask(lambda d: _ell(d, 0.49, ny - 0.008, 0.014, 0.007))
    img.paste(Image.new("RGB", (N, N), _c(_mix(nose, (1, 1, 1), 0.6))), (0, 0), hl.filter(ImageFilter.GaussianBlur(K)))
    mm = _mask(lambda d: (d.arc([0.44 * N, (ny + 0.01) * N, 0.5 * N, (ny + 0.07) * N], 20, 160, fill=255, width=int(0.008 * N)),
                          d.arc([0.5 * N, (ny + 0.01) * N, 0.56 * N, (ny + 0.07) * N], 20, 160, fill=255, width=int(0.008 * N)),
                          d.line([_P(0.5, ny + 0.03), _P(0.5, ny + 0.042)], fill=255, width=int(0.008 * N))))
    img.paste(Image.new("RGB", (N, N), _c(mouth)), (0, 0), mm)
    img = img.resize((S, S), Image.LANCZOS)
    return np.asarray(img).astype(np.float32) / 255.0


if __name__ == "__main__":
    import sys
    a = paint_face((0.95, 0.45, 0.12), (0.12, 0.5, 1.0), mask=(1.0, 0.95, 0.88), nose=(0.15, 0.08, 0.08))
    Image.fromarray((a * 255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/face.png")
