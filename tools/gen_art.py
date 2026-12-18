#!/usr/bin/env python3
"""Generates the site's original imaging-style artwork into static/img/:
synthetic ultrasound frames (simulated in beam space, then scan-converted),
an auditorium of stage lights and a network constellation.
No real patient images are used. Run: python3 tools/gen_art.py"""
import os
import numpy as np
import cv2

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "img")
os.makedirs(OUT, exist_ok=True)


def save(name, g, tint=(1.0, 0.985, 0.95)):
    """g: float 0..1 greyscale. tint: BGR multipliers (cool clinical grey)."""
    img = np.clip(g, 0, 1)[..., None] * np.array(tint, np.float32)[None, None, :]
    cv2.imwrite(os.path.join(OUT, name + ".webp"), np.clip(img * 255, 0, 255).astype(np.uint8),
                [cv2.IMWRITE_WEBP_QUALITY, 74])


def smooth_noise(rng, shape, scale):
    n = rng.standard_normal((max(2, shape[0] // scale), max(2, shape[1] // scale))).astype(np.float32)
    n = cv2.resize(n, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
    return n / (n.std() + 1e-6)


def ultrasound(W, H, seed, apex_x=0.5, span=34.0, motif="shoulder"):
    """Curvilinear-style sector. Simulated on an (depth, angle) grid so speckle
    is beam-aligned, then scan-converted to a W x H frame."""
    rng = np.random.default_rng(seed)
    NR, NT = 900, 520                      # depth samples, beam lines
    r = np.linspace(0, 1, NR, dtype=np.float32)[:, None]
    t = np.linspace(-span, span, NT, dtype=np.float32)[None, :]
    tr = np.radians(t)
    # Cartesian position (in "cm", depth 0..1) of every beam sample
    X = (0.18 + r) * np.sin(tr)
    Y = (0.18 + r) * np.cos(tr) - 0.18
    lf = smooth_noise(rng, (NR, NT), 60)   # low-frequency tissue variation
    tissue = 0.42 + 0.10 * lf

    def line(yc, amp=0.7, width=0.006, wav=0.02, freq=3.0, ph=0.0):
        yy = yc + wav * np.sin(X * freq * 6.3 + ph) + 0.004 * smooth_noise(rng, (NR, NT), 25)
        brk = np.clip(0.55 + 0.6 * smooth_noise(rng, (NR, NT), 40), 0.15, 1.2)  # uneven brightness
        return amp * brk * np.exp(-((Y - yy) ** 2) / (2 * width ** 2))

    # skin / subcutaneous / fascia
    tissue += line(0.015, 0.9, 0.004, 0.0)
    for k in range(rng.integers(2, 4)):
        tissue += line(rng.uniform(0.06, 0.2), rng.uniform(0.35, 0.7), rng.uniform(0.004, 0.008),
                       rng.uniform(0.005, 0.02), rng.uniform(1.5, 4), rng.uniform(0, 6))

    bone_y = None
    if motif in ("shoulder", "knee", "elbow"):
        # humeral head / femoral condyle style dome
        cx = rng.uniform(-0.08, 0.08)
        R = rng.uniform(0.45, 0.7)
        cy = rng.uniform(0.58, 0.72) + R
        bone_y = cy - np.sqrt(np.clip(R ** 2 - (X - cx) ** 2, 0, None))
    elif motif in ("wrist",):
        bone_y = 0.55 + 0.03 * np.sin(X * 9) + 0.02 * smooth_noise(rng, (NR, NT), 120)
    elif motif == "groin":
        bone_y = 0.68 - 0.35 * (X + 0.2) * (X > -0.2) + 0.0 * X

    if motif in ("shoulder", "tendon", "knee", "elbow"):
        # fibrillar tendon draped over bone
        top = (bone_y - rng.uniform(0.17, 0.24)) if bone_y is not None else rng.uniform(0.25, 0.32) + 0.04 * np.sin(X * 4)
        bot = (bone_y - 0.02) if bone_y is not None else top + 0.16
        band = np.clip((Y - top) * 60, 0, 1) * np.clip((bot - Y) * 60, 0, 1)
        fib_phase = (Y - top) * 380 + 2.0 * smooth_noise(rng, (NR, NT), 30)
        fib = np.clip(np.sin(fib_phase), 0, 1) ** 3 * np.clip(0.6 + 0.5 * smooth_noise(rng, (NR, NT), 18), 0, 1.3)
        tissue = tissue * (1 - 0.35 * band) + band * (0.32 + 0.65 * fib)
        tissue += 0.45 * np.exp(-((Y - top) ** 2) / (2 * 0.004 ** 2))    # bursal / paratenon line
    if motif in ("shoulder", "elbow", "wrist", "knee"):
        # irregular anechoic fluid (effusion / bursa)
        fx, fy = rng.uniform(-0.15, 0.15), rng.uniform(0.22, 0.38)
        blob = ((X - fx) / 0.11) ** 2 + ((Y - fy) / 0.028) ** 2 + 0.35 * smooth_noise(rng, (NR, NT), 50)
        fl = cv2.GaussianBlur(np.clip((1.0 - blob) * 3, 0, 1).astype(np.float32), (0, 0), 3)
        tissue *= 1 - 0.85 * fl
    if motif == "groin":
        pen = np.clip(np.sin((Y - 0.5 * X) * 90 + 0.5 * smooth_noise(rng, (NR, NT), 80)), 0, 1) ** 6
        tissue += 0.4 * pen * (Y > 0.12) * (Y < (bone_y - 0.03))
    if motif == "wrist":
        for _ in range(4):  # tendon cross-sections (ovals with stippled interior)
            cx, cy = rng.uniform(-0.25, 0.25), rng.uniform(0.2, 0.42)
            d = np.sqrt(((X - cx) / 0.045) ** 2 + ((Y - cy) / 0.03) ** 2)
            tissue += 0.5 * (d < 1) * np.clip(0.4 + smooth_noise(rng, (NR, NT), 6), 0, 1) + 0.6 * np.exp(-((d - 1) ** 2) / 0.01)

    if bone_y is not None:
        tissue += 1.6 * np.exp(-((Y - bone_y) ** 2) / (2 * 0.0045 ** 2))   # cortex
        shadow = np.clip((Y - bone_y - 0.01) * 25, 0, 1)
        tissue *= 1 - 0.93 * shadow

    # beam-aligned speckle: fine axially, coarser laterally and with depth
    c = (rng.standard_normal((NR, NT)) + 1j * rng.standard_normal((NR, NT))).astype(np.complex64)
    re = cv2.GaussianBlur(c.real.astype(np.float32), (0, 0), sigmaX=1.3, sigmaY=0.8)
    im = cv2.GaussianBlur(c.imag.astype(np.float32), (0, 0), sigmaX=1.3, sigmaY=0.8)
    speckle = np.sqrt(re ** 2 + im ** 2)
    speckle /= speckle.mean()
    env = np.clip(tissue, 0, None) * speckle
    env *= np.exp(-0.9 * r) * (1 + 0.6 * r)                  # attenuation with TGC
    env *= 1 + 0.12 * np.exp(-r * 30)                         # near-field
    img = np.log1p(env * 5.0) / np.log1p(5.0 * 2.2)           # log compression
    img = np.clip((img - 0.06) * 1.25, 0, 1)

    # scan conversion to Cartesian frame
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    scale = H * 0.96
    ax, ay = W * apex_x, -0.18 * scale + H * 0.015
    dx, dy = (xx - ax) / scale, (yy - ay) / scale
    rad = np.sqrt(dx ** 2 + dy ** 2) - 0.18
    ang = np.degrees(np.arctan2(dx, dy))
    mx = ((ang + span) / (2 * span) * (NT - 1)).astype(np.float32)
    my = (rad * (NR - 1)).astype(np.float32)
    out = cv2.remap(img.astype(np.float32), mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    mask = np.clip((span - np.abs(ang)) * 1.5, 0, 1) * np.clip(rad * 300, 0, 1) * np.clip((1 - rad) * 300, 0, 1)
    return out * mask


def vignette(img, strength=0.5):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    return img * (1 - strength * np.clip(d - 0.35, 0, 1))


def grain(img, amt=0.025, seed=0):
    rng = np.random.default_rng(seed)
    return np.clip(img + rng.normal(0, amt, img.shape).astype(np.float32), 0, 1)


if __name__ == "__main__":
    save("hero", grain(vignette(ultrasound(1800, 1150, 7, apex_x=0.66, span=36, motif="shoulder"), 0.3), seed=1))
    for i, m in enumerate(["shoulder", "tendon", "elbow", "wrist", "knee", "groin"], start=1):
        save(f"session-{i}", grain(vignette(ultrasound(900, 1200, 100 + i, span=30, motif=m), 0.35), seed=i))
    save("branch-lectures", grain(vignette(ultrasound(1200, 900, 31, span=38, motif="knee"), 0.35), seed=31))

    # conference: stage glow and scattered out-of-focus lights
    rng = np.random.default_rng(42)
    w, h = 1200, 900
    lights = np.zeros((h, w), np.float32)
    for _ in range(70):
        x, y = rng.uniform(0, w), rng.uniform(0, h * 0.55)
        rad = rng.uniform(6, 34)
        cv2.circle(lights, (int(x), int(y)), int(rad), float(rng.uniform(0.15, 0.55)), -1, cv2.LINE_AA)
    lights = cv2.GaussianBlur(lights, (0, 0), 5)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cone = np.clip(1 - np.abs(xx - w * 0.5) / (60 + (yy / h) * w * 0.32), 0, 1) ** 1.6 * np.clip(1 - yy / h, 0, 1) * 0.55
    floor = np.exp(-((yy - h * 0.82) ** 2) / (2 * (h * 0.05) ** 2)) * np.exp(-((xx - w / 2) ** 2) / (2 * (w * 0.18) ** 2)) * 0.6
    save("branch-conference", grain(vignette(np.clip(lights * 0.8 + cone + floor, 0, 1), 0.55), seed=42), tint=(1.0, 0.97, 0.93))

    # network: evenly spread nodes, each linked to its two nearest neighbours
    rng = np.random.default_rng(9)
    net = np.zeros((h, w), np.float32)
    pts = []
    while len(pts) < 34:
        p = rng.uniform([0.1, 0.12], [0.9, 0.88]) * [w, h]
        if all(np.linalg.norm(p - q) > 95 for q in pts):
            pts.append(p)
    pts = np.array(pts)
    for a in pts:
        for j in np.argsort(np.linalg.norm(pts - a, axis=1))[1:3]:
            cv2.line(net, tuple(map(int, a)), tuple(map(int, pts[j])), 0.22, 1, cv2.LINE_AA)
    for a in pts:
        cv2.circle(net, tuple(map(int, a)), int(rng.uniform(2, 4)), 1.0, -1, cv2.LINE_AA)
    save("branch-network", grain(vignette(np.clip(net + cv2.GaussianBlur(net, (0, 0), 7) * 1.4, 0, 1), 0.5), seed=9))
    print("art written to", os.path.abspath(OUT))
