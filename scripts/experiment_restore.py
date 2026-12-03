"""Experiment (3.12.2026), not part of the pipeline.

"Relit original": the model drew the product from a reference photo (light,
shadow and contact with the floor are right, small details drift). Here the
original cut-out is aligned onto the drawn product and put back in its place,
multiplied by the scene's large-scale light taken from the drawn image. Where
the child covers the product (big difference inside the person box), the drawn
pixels stay.

Usage: experiment_restore.py PRODUCT_PNG GENERATED_PNG OUT_PNG
"""
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, "src")
from nps.intake.upload import RtDetrPersonDetector  # noqa: E402

prod_path, gen_path, out = sys.argv[1:4]
prod = cv2.imread(prod_path, cv2.IMREAD_UNCHANGED)
gen = cv2.imread(gen_path)
p_rgb, p_alpha = prod[..., :3], prod[..., 3]

sift = cv2.SIFT_create(nfeatures=8000)
kp1, d1 = sift.detectAndCompute(cv2.cvtColor(p_rgb, cv2.COLOR_BGR2GRAY), (p_alpha > 128).astype(np.uint8))
kp2, d2 = sift.detectAndCompute(cv2.cvtColor(gen, cv2.COLOR_BGR2GRAY), None)
good = [m for m, n in cv2.BFMatcher().knnMatch(d1, d2, k=2) if m.distance < 0.75 * n.distance]
H, inl = cv2.findHomography(
    np.float32([kp1[m.queryIdx].pt for m in good]), np.float32([kp2[m.trainIdx].pt for m in good]),
    cv2.RANSAC, 6.0,
)
if H is None or int(inl.sum()) < 30:
    sys.exit("product not found reliably")

h, w = gen.shape[:2]
warped = cv2.warpPerspective(p_rgb, H, (w, h)).astype(np.float32)
alpha = cv2.warpPerspective(p_alpha, H, (w, h)).astype(np.float32) / 255
g = gen.astype(np.float32)

# Scene light: ratio of the drawn image to the original, both heavily blurred
# (only inside the product, so the background does not bleed in).
S = 18
inside = (alpha > 0.5).astype(np.float32)[..., None]
blur = lambda x: cv2.GaussianBlur(x, (0, 0), S)  # noqa: E731
den = blur(inside[..., 0])[..., None] + 1e-3
light = (blur(g * inside) / den + 1) / (blur(warped * inside) / den + 1)
light = np.clip(light, 0.35, 2.5)
relit = np.clip(warped * light, 0, 255)

# Occlusion: big differences inside a person box stay drawn.
lab = lambda x: cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)  # noqa: E731
diff = cv2.GaussianBlur(np.linalg.norm(lab(relit) - lab(g), axis=-1), (0, 0), 3)
person = np.zeros((h, w), bool)
for box in RtDetrPersonDetector().persons(Image.open(gen_path).convert("RGB")):
    x0, y0, x1, y1 = (int(v) for v in (box.x0, box.y0, box.x1, box.y1)) if hasattr(box, "x0") else map(int, box)
    person[max(y0, 0) : y1, max(x0, 0) : x1] = True
occl = (diff > 30) & person
occl = cv2.morphologyEx(occl.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
occl = cv2.dilate(occl, np.ones((5, 5), np.uint8)).astype(np.float32)

a = cv2.GaussianBlur(alpha * (1 - occl), (0, 0), 1.0)[..., None]
result = relit * a + g * (1 - a)
cv2.imwrite(out, result.astype(np.uint8))
print("restored; occluded share of product", round(float((occl * (alpha > 0.5)).sum() / (alpha > 0.5).sum()), 3))
