"""Experiment (3.12.2026), not part of the pipeline.

Compares, for the same seeds:
  1. scene painted around the pasted product with a fixed wall band (as in
     experiment_halo.py), product pixels exact;
  2. the same followed by a light pass over the whole image (inpainting with a
     full mask at low strength), so the product takes on the scene's light;
  3. as 2, but the product's fine detail (high frequencies) is copied back from
     the original photo; only the large-scale light comes from the model.

Usage: experiment_harmonize.py OUT BRIEF VARIANT(distilled|base) N_SEEDS STRENGTH [STEPS]
"""
import json
import sys
import time

import cv2
import numpy as np
import torch
from PIL import Image

sys.path.insert(0, "src")
from nps.core.models import ShootingBrief  # noqa: E402
from nps.engine.flux2_klein import DiffusersBackend, Flux2KleinConfig, Flux2Variant  # noqa: E402
from nps.pipeline import build_prompt, variant_seed  # noqa: E402
from nps.product.composite import composite_product, product_canvas  # noqa: E402

out, brief_path, variant, n, strength = sys.argv[1:6]
steps_override = int(sys.argv[6]) if len(sys.argv) > 6 else None
n, strength = int(n), float(strength)
brief = ShootingBrief.model_validate(json.load(open(brief_path)))
prod = Image.open("examples/test-sadie/sadie.png")
cfg = Flux2KleinConfig(variant=Flux2Variant(variant), steps=steps_override)
steps, guidance = cfg.effective_steps, cfg.effective_guidance

backend = DiffusersBackend()
t0 = time.time()
backend.load(cfg)
print("load", round(time.time() - t0, 1), flush=True)
from diffusers import Flux2KleinInpaintPipeline  # noqa: E402

pipe = Flux2KleinInpaintPipeline.from_pipe(backend._pipe, dtype=torch.bfloat16)

motif = brief.motifs[0]
prompt = build_prompt(brief, motif)
plate_prompt = brief.scene + ". Nobody is in the room, the floor on the left is free"
_, mask = product_canvas((1024, 1024), prod, motif.placement)
px, py = motif.placement.x, motif.placement.y
alpha = np.zeros((1024, 1024), np.uint8)
alpha[py : py + prod.height, px : px + prod.width] = np.asarray(prod.getchannel("A"))
inside = (alpha > 0).astype(np.uint8)
halo = 48
ring = cv2.dilate(inside, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * halo + 1,) * 2)) - inside
ring[py + int(prod.height * 0.65) :] = 0
paint = np.where((np.asarray(mask) > 0) & (ring == 0), 255, 0).astype(np.uint8)
full = Image.new("L", (1024, 1024), 255)
a = alpha.astype(np.float32)[..., None] / 255


def gen(seed):
    return torch.Generator("cuda").manual_seed(seed)


def detail_transfer(harmonized, original, sigma=2.5):
    h = np.asarray(harmonized).astype(np.float32)
    o = np.asarray(original).astype(np.float32)
    lo = lambda x: cv2.GaussianBlur(x, (0, 0), sigma)  # noqa: E731
    merged = np.clip(lo(h) + (o - lo(o)), 0, 255)
    return Image.fromarray((merged * a + h * (1 - a)).astype(np.uint8))


for i in range(n):
    seed = variant_seed(brief.base_seed, motif.motif_id, i)
    t = time.time()
    plate = backend._pipe(prompt=plate_prompt, width=1024, height=1024, num_inference_steps=steps,
                          guidance_scale=guidance, generator=gen(seed)).images[0]
    canvas = plate.copy()
    canvas.paste(prod, (px, py), prod.getchannel("A"))
    scene = pipe(prompt=prompt, image=canvas, mask_image=Image.fromarray(paint), width=1024, height=1024,
                 strength=1.0, num_inference_steps=steps, guidance_scale=guidance, generator=gen(seed)).images[0]
    composed = composite_product(scene, prod, motif.placement)
    t1 = time.time() - t
    harm = pipe(prompt=prompt, image=composed, mask_image=full, width=1024, height=1024,
                strength=strength, num_inference_steps=steps, guidance_scale=guidance,
                generator=gen(seed + 1)).images[0]
    detail = detail_transfer(harm, composed)
    tag = f"{variant}_{i}"
    composed.save(f"{out}/h_{tag}_1paste.png")
    harm.save(f"{out}/h_{tag}_2harm.png")
    detail.save(f"{out}/h_{tag}_3detail.png")
    print(tag, "scene", round(t1, 1), "total", round(time.time() - t, 1), flush=True)
