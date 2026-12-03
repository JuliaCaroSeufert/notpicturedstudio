"""Experiment (3.12.2026), not part of the pipeline.

Product fidelity check for images in which the model drew the product from a
reference photo. The original cut-out is aligned onto the generated image with
SIFT features and a homography; then both are compared inside the product
outline. Light is factored out by comparing local structure (edges) and colour
after removing large-scale brightness differences.

Writes a heat map (red = differs) and prints the share of differing area.

Usage: experiment_fidelity.py PRODUCT_PNG GENERATED_PNG OUT_PREFIX
"""
import sys

import cv2
import numpy as np

prod_path, gen_path, out = sys.argv[1:4]
prod = cv2.imread(prod_path, cv2.IMREAD_UNCHANGED)
gen = cv2.imread(gen_path)
p_rgb, p_alpha = prod[..., :3], prod[..., 3]

sift = cv2.SIFT_create(nfeatures=8000)
kp1, d1 = sift.detectAndCompute(cv2.cvtColor(p_rgb, cv2.COLOR_BGR2GRAY), (p_alpha > 128).astype(np.uint8))
kp2, d2 = sift.detectAndCompute(cv2.cvtColor(gen, cv2.COLOR_BGR2GRAY), None)
matches = cv2.BFMatcher().knnMatch(d1, d2, k=2)
good = [m for m, n in matches if m.distance < 0.75 * n.distance]
src = np.float32([kp1[m.queryIdx].pt for m in good])
dst = np.float32([kp2[m.trainIdx].pt for m in good])
H, inl = cv2.findHomography(src, dst, cv2.RANSAC, 6.0)
inliers = int(inl.sum()) if inl is not None else 0
print(f"matches {len(good)}, inliers {inliers}")
if H is None or inliers < 30:
    print("RESULT: product not found reliably -> reject")
    sys.exit(0)

h, w = gen.shape[:2]
warped = cv2.warpPerspective(p_rgb, H, (w, h))
mask = cv2.warpPerspective(p_alpha, H, (w, h)) > 200
mask = cv2.erode(mask.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0


def norm_light(img):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    big = cv2.GaussianBlur(lab, (0, 0), 25)
    lab[..., 0] = lab[..., 0] - big[..., 0] + 128  # remove large-scale brightness
    return lab


a, b = norm_light(warped), norm_light(gen)
# Colour difference after light normalisation, smoothed over small patches.
dc = np.sqrt(((a[..., 1:] - b[..., 1:]) ** 2).sum(-1) + (0.5 * (a[..., 0] - b[..., 0])) ** 2)
dc = cv2.GaussianBlur(dc, (0, 0), 4)
# Structure difference: edges that exist in one image but not near the other.
e1 = cv2.Canny(cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY), 60, 140) > 0
e2 = cv2.Canny(cv2.cvtColor(gen, cv2.COLOR_BGR2GRAY), 60, 140) > 0
near1 = cv2.dilate(e1.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
near2 = cv2.dilate(e2.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
missing = (e1 & ~near2) | (e2 & ~near1)
ds = cv2.GaussianBlur(missing.astype(np.float32), (0, 0), 6)

bad = ((dc > 22) | (ds > 0.18)) & mask
share = bad.sum() / max(mask.sum(), 1)
print(f"product area {int(mask.sum())} px, differing {share:.1%}")

vis = gen.copy()
overlay = vis.copy()
overlay[bad] = (0, 0, 255)
vis = cv2.addWeighted(overlay, 0.45, vis, 0.55, 0)
cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
cv2.drawContours(vis, cnts, -1, (0, 255, 0), 2)
cv2.imwrite(f"{out}_heat.png", vis)
blend = cv2.addWeighted(warped, 0.5, gen, 0.5, 0)
cv2.imwrite(f"{out}_overlay.png", blend)
