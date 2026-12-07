"""Experiment (7.12.2026), not part of the pipeline.

The model draws the product from a reference photo; shape, colour and light are
right, but small lettering (brand labels) comes out garbled. Aligning the whole
product failed for low-texture products (dark fabric: too few SIFT matches).
Here only a small, sharp-edged label is put back: the label crop from the
original is found in the generated image by multi-scale template matching,
matched in brightness and colour to the drawn label, and blended in with a soft
edge. The match score is printed; below MIN_SCORE nothing is changed.

Usage: experiment_label.py PRODUCT_PNG X0 Y0 X1 Y1 GENERATED_PNG OUT_PNG
(X0..Y1: box around the label in the product photo, in pixels)
"""
import sys

import cv2
import numpy as np

MIN_SCORE = 0.55
prod_path, x0, y0, x1, y1, gen_path, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6], sys.argv[7]
prod = cv2.imread(prod_path, cv2.IMREAD_UNCHANGED)[..., :3]
gen = cv2.imread(gen_path)
tpl = prod[y0:y1, x0:x1]
gray = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)  # noqa: E731
G = gray(gen)

# Stage 1: find the harness (larger, distinctive, symmetric) around the label.
HX0, HY0, HX1, HY1 = x0 - 170, y0 - 90, x1 + 170, y1 + 200
ph, pw = prod.shape[:2]
harness = gray(prod[max(HY0, 0) : min(HY1, ph), max(HX0, 0) : min(HX1, pw)])
hb = (-1.0, None, None)
for hs in np.arange(0.3, 1.1, 0.03):
    t = cv2.resize(harness, None, fx=hs, fy=hs, interpolation=cv2.INTER_AREA)
    r = cv2.matchTemplate(G, t, cv2.TM_CCOEFF_NORMED)
    _, v, _, loc = cv2.minMaxLoc(r)
    if v > hb[0]:
        hb = (v, hs, loc)
s0 = hb[1]
cx = hb[2][0] + ((x0 + x1) / 2 - max(HX0, 0)) * s0
cy = hb[2][1] + ((y0 + y1) / 2 - max(HY0, 0)) * s0
rx, ry = int(60 * s0 + 20), int(40 * s0 + 15)
X0, Y0 = max(int(cx - rx), 0), max(int(cy - ry), 0)
win = G[Y0 : int(cy + ry), X0 : int(cx + rx)]
print(f"harness score {hb[0]:.2f} scale {s0:.2f}")

best = (-1.0, None, None, 0)
for s in np.arange(0.8 * s0, 1.25 * s0, 0.02):
    t = cv2.resize(tpl, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    if t.shape[0] < 8 or t.shape[1] < 16:
        continue
    for ang in (-8, -4, 0, 4, 8):
        if ang:
            M = cv2.getRotationMatrix2D((t.shape[1] / 2, t.shape[0] / 2), ang, 1.0)
            tr = cv2.warpAffine(t, M, (t.shape[1], t.shape[0]), borderMode=cv2.BORDER_REPLICATE)
        else:
            tr = t
        if t.shape[0] >= win.shape[0] or t.shape[1] >= win.shape[1]:
            continue
        r = cv2.matchTemplate(win, gray(tr), cv2.TM_CCOEFF_NORMED)
        _, v, _, loc = cv2.minMaxLoc(r)
        loc = (loc[0] + X0, loc[1] + Y0)
        if v > best[0]:
            best = (v, s, loc, ang)
score, s, (lx, ly), ang = best
print(f"score {score:.2f} scale {s:.2f} angle {ang} at {lx},{ly}")
if score < MIN_SCORE:
    cv2.imwrite(out, gen)
    sys.exit("label not found reliably: image unchanged")

t = cv2.resize(tpl, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
if ang:
    M = cv2.getRotationMatrix2D((t.shape[1] / 2, t.shape[0] / 2), ang, 1.0)
    t = cv2.warpAffine(t, M, (t.shape[1], t.shape[0]), borderMode=cv2.BORDER_REPLICATE)
t = t.astype(np.float32)
h, w = t.shape[:2]
patch = gen[ly : ly + h, lx : lx + w].astype(np.float32)
# Brightness/colour: match mean and spread per LAB channel to the drawn patch.
lab_t = cv2.cvtColor(t.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
lab_p = cv2.cvtColor(patch.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
for c in range(3):
    mt, st = lab_t[..., c].mean(), lab_t[..., c].std() + 1e-3
    mp, sp = lab_p[..., c].mean(), lab_p[..., c].std() + 1e-3
    k = sp / st if c == 0 else 1.0
    lab_t[..., c] = (lab_t[..., c] - mt) * k + mp
fixed = cv2.cvtColor(np.clip(lab_t, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
m = np.zeros((h, w), np.float32)
pad = max(2, int(0.12 * h))
m[pad : h - pad, pad : w - pad] = 1
m = cv2.GaussianBlur(m, (0, 0), max(1.0, pad / 2))[..., None]
res = gen.astype(np.float32)
res[ly : ly + h, lx : lx + w] = fixed * m + patch * (1 - m)
cv2.imwrite(out, res.astype(np.uint8))
