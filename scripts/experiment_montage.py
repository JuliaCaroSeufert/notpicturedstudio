"""Experiment (9.12.2026), not part of the pipeline.

The real product stays the anchor; the model only adds child, light and shadow:
1. empty room by text-to-image (FLUX.2 klein, distilled),
2. montage: the real product cut-out pasted at a fixed place and size,
3. Qwen-Image-Edit-2511 (bf16) gets the montage and adds child, light and
   shadow, told to leave the product as it is,
4. restore: the original product pixels go back, aligned to Qwen's output and
   multiplied by Qwen's large-scale light; where a child covers the product,
   Qwen's pixels stay (as in experiment_restore.py).

Prompt file: one block per motif, separated by "---"; each block is
"ROOM PROMPT\n|CENTER_X FOOT_Y HEIGHT\n|EDIT PROMPT".

Images where Qwen moved or redrew the product are rejected (no final file).

Usage: experiment_montage.py OUT PRODUCT_IMAGE N_SEEDS PROMPT_FILE [STEPS] [CFG]
       experiment_montage.py --restore-only OUT PRODUCT_IMAGE N_SEEDS PROMPT_FILE
       (redoes step 4 from the saved montage and Qwen images)
PRODUCT_IMAGE: PNG with alpha, or a cut-out on a white background.
"""
import sys
import time

import cv2
import numpy as np
import torch
from diffusers import QwenImageEditPlusPipeline
from PIL import Image

sys.path.insert(0, "src")
from nps.engine.flux2_klein import DiffusersBackend, Flux2KleinConfig  # noqa: E402
from nps.intake.upload import RtDetrPersonDetector  # noqa: E402

REPO = "Qwen/Qwen-Image-Edit-2511"
REVISION = "6f3ccc0b56e431dc6a0c2b2039706d7d26f22cb9"
SIZE = 1024
TINT = 0.06  # largest colour tint taken over from the drawn image
MAX_SHIFT = 30  # px; a product moved further was not kept in place
MAX_DIFF = 7  # mean edge difference after alignment (good: 3-5, moved product: 9); above it the product was moved or redrawn

RESTORE_ONLY = "--restore-only" in sys.argv
args = [x for x in sys.argv[1:] if x != "--restore-only"]
out, product_path, n, prompt_file = args[:4]
steps = int(args[4]) if len(args) > 4 else 40
cfg = float(args[5]) if len(args) > 5 else 4.0


def cutout(path):
    """RGBA cut-out; a white background is removed by flood fill from the border."""
    im = Image.open(path)
    if "A" in im.getbands():
        return im.convert("RGBA")
    rgb = np.asarray(im.convert("RGB"))
    white = (rgb.min(axis=2) > 232).astype(np.uint8)
    h, w = white.shape
    bg = np.zeros((h + 2, w + 2), np.uint8)
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if white[y, x]:
            cv2.floodFill(white, bg, (x, y), 2)
    alpha = np.where(white == 2, 0, 255).astype(np.uint8)
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8))  # no white fringe
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.7)
    return Image.fromarray(np.dstack([rgb, alpha]), "RGBA")


def place(prod, cx, foot, height):
    """Product scaled to HEIGHT px, centred on CX, standing on FOOT; full-size RGB and alpha layers."""
    w = round(prod.width * height / prod.height)
    p = prod.resize((w, height), Image.LANCZOS)
    x0, y0 = cx - w // 2, foot - height
    rgb = np.zeros((SIZE, SIZE, 3), np.float32)
    a = np.zeros((SIZE, SIZE), np.float32)
    rgb[y0 : y0 + height, x0 : x0 + w] = np.asarray(p)[..., :3]
    a[y0 : y0 + height, x0 : x0 + w] = np.asarray(p)[..., 3] / 255
    return rgb, a


def align(montage, gen, a):
    """Small affine shift of Qwen's output against the montage, found inside the product (ECC)."""
    m = cv2.dilate((a > 0.5).astype(np.uint8), np.ones((15, 15), np.uint8))
    g1 = cv2.cvtColor(montage.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    g2 = cv2.cvtColor(gen.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(g1, g2, warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-5), m, 5)
    except cv2.error:
        return np.eye(2, 3, dtype=np.float32), False
    return warp, True


def edge_diff(montage, gen, a, warp):
    """Mean difference of edge maps inside the product after alignment."""
    e = lambda x: cv2.Sobel(cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_RGB2GRAY), cv2.CV_32F, 1, 1, ksize=3)  # noqa: E731
    em = cv2.warpAffine(np.abs(e(montage)), warp, (SIZE, SIZE), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    aw = cv2.warpAffine(a, warp, (SIZE, SIZE), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) > 0.5
    return float(np.abs(em - np.abs(e(gen)))[aw].mean())


def finish(montage, gen_img, prod_rgb, a, detector, base):
    """Align, check, restore; returns a status line. Rejected images get no final file."""
    gen = np.asarray(gen_img.convert("RGB")).astype(np.float32)
    warp, ok = align(montage, gen, a)
    shift = float(np.hypot(warp[0, 2], warp[1, 2]))
    if not ok or shift > MAX_SHIFT or abs(warp[0, 0] - 1) > 0.05:
        warp = np.eye(2, 3, dtype=np.float32)
    ed = edge_diff(montage, gen, a, warp)
    if ed > MAX_DIFF:
        return f"REJECTED product moved or redrawn (edge diff {ed:.1f}, shift {shift:.1f})"
    pr = cv2.warpAffine(prod_rgb, warp, (SIZE, SIZE), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    aw = cv2.warpAffine(a, warp, (SIZE, SIZE), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    res, share, mdiff = restore(pr, aw, gen, detector, gen_img)
    Image.fromarray(res.astype(np.uint8)).save(f"{base}_3final.png")
    return f"ok shift {shift:.1f} edge diff {ed:.1f} covered {share:.3f} colour diff {mdiff:.1f}"


def restore(prod_rgb, a, gen, detector, gen_img):
    """Original pixels × Qwen's large-scale light; covered parts stay drawn."""
    g = gen.astype(np.float32)
    S = 18
    inside = (a > 0.5).astype(np.float32)
    blur = lambda x: cv2.GaussianBlur(x, (0, 0), S)  # noqa: E731
    den = blur(inside)[..., None] + 1e-3
    light = (blur(g * inside[..., None]) / den + 1) / (blur(prod_rgb * inside[..., None]) / den + 1)
    # Brightness from the drawn image, colour only as a slight tint: a model
    # that repaints the product in another colour must not pass that colour on.
    lum = np.clip(light.mean(axis=2, keepdims=True), 0.35, 2.5)
    light = lum * np.clip(light / light.mean(axis=2, keepdims=True), 1 - TINT, 1 + TINT)
    relit = np.clip(prod_rgb * light, 0, 255)
    lab = lambda x: cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)  # noqa: E731
    diff = cv2.GaussianBlur(np.linalg.norm(lab(relit) - lab(g), axis=-1), (0, 0), 3)
    person = np.zeros(a.shape, bool)
    for box in detector.persons(gen_img):
        x0, y0, x1, y1 = (int(v) for v in (box.x0, box.y0, box.x1, box.y1)) if hasattr(box, "x0") else map(int, box)
        person[max(y0, 0) : y1, max(x0, 0) : x1] = True
    occl = ((diff > 30) & person).astype(np.uint8)
    occl = cv2.morphologyEx(occl, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    occl = cv2.dilate(occl, np.ones((5, 5), np.uint8)).astype(np.float32)
    aa = cv2.GaussianBlur(a * (1 - occl), (0, 0), 0.8)[..., None]
    share = float((occl * inside).sum() / max(inside.sum(), 1))
    return relit * aa + g * (1 - aa), share, float(diff[inside > 0].mean())


blocks = [b.strip() for b in open(prompt_file).read().split("\n---\n") if b.strip()]
motifs = []
for b in blocks:
    room, geo, edit = (s.strip() for s in b.split("\n|"))
    motifs.append((room, tuple(int(v) for v in geo.split()), edit))
prod = cutout(product_path)
prod.save(f"{out}/cutout.png")

if RESTORE_ONLY:
    detector = RtDetrPersonDetector()
    for p, (_, (cx, foot, height), _) in enumerate(motifs):
        prod_rgb, a = place(prod, cx, foot, height)
        for i in range(int(n)):
            base = f"{out}/m_p{p}_{i}"
            montage = np.asarray(Image.open(f"{base}_1montage.png").convert("RGB")).astype(np.float32)
            print(p, i, finish(montage, Image.open(f"{base}_2qwen.png"), prod_rgb, a, detector, base), flush=True)
    sys.exit(0)

torch.backends.cuda.matmul.allow_tf32 = False
t = time.time()
flux = DiffusersBackend()
flux.load(Flux2KleinConfig())
qwen = QwenImageEditPlusPipeline.from_pretrained(REPO, revision=REVISION, dtype=torch.bfloat16).to("cuda")
detector = RtDetrPersonDetector()
print(f"loaded in {time.time() - t:.0f} s", flush=True)

for p, (room_prompt, (cx, foot, height), edit) in enumerate(motifs):
    prod_rgb, a = place(prod, cx, foot, height)
    for i in range(int(n)):
        seed = 1000 + i
        t = time.time()
        room = flux._pipe(prompt=room_prompt, width=SIZE, height=SIZE, num_inference_steps=4, guidance_scale=1.0,
                          generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        montage = np.asarray(room).astype(np.float32) * (1 - a[..., None]) + prod_rgb * a[..., None]
        Image.fromarray(montage.astype(np.uint8)).save(f"{out}/m_p{p}_{i}_1montage.png")
        gen_img = qwen(image=[Image.fromarray(montage.astype(np.uint8))], prompt=edit, negative_prompt=" ",
                       true_cfg_scale=cfg, num_inference_steps=steps, height=SIZE, width=SIZE,
                       generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        gen_img.save(f"{out}/m_p{p}_{i}_2qwen.png")
        status = finish(montage, gen_img, prod_rgb, a, detector, f"{out}/m_p{p}_{i}")
        print(p, i, round(time.time() - t, 1), status, flush=True)
