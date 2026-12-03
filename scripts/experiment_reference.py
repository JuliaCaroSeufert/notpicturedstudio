"""Experiment (3.12.2026), not part of the pipeline.

The model draws the product itself, from the product photo given as reference
image (FLUX.2 klein multi-reference editing), instead of painting around pasted
pixels. Light, perspective and contact with the floor come from one pass; the
product is then NOT pixel-identical to the photo.

Usage: experiment_reference.py OUT PRODUCT_PNG VARIANT N_SEEDS PROMPT_FILE [STEPS]
"""
import sys
import time

import torch
from PIL import Image

sys.path.insert(0, "src")
from nps.engine.flux2_klein import DiffusersBackend, Flux2KleinConfig, Flux2Variant  # noqa: E402

out, product_path, variant, n, prompt_file = sys.argv[1:6]
steps_override = int(sys.argv[6]) if len(sys.argv) > 6 else None
prompts = [p.strip() for p in open(prompt_file).read().split("\n---\n") if p.strip()]
prod = Image.open(product_path)
ref = Image.new("RGB", prod.size, (255, 255, 255))
ref.paste(prod, (0, 0), prod.getchannel("A"))

cfg = Flux2KleinConfig(variant=Flux2Variant(variant), steps=steps_override)
backend = DiffusersBackend()
backend.load(cfg)
for p, prompt in enumerate(prompts):
    for i in range(int(n)):
        seed = 1000 + i
        t = time.time()
        image = backend._pipe(
            prompt=prompt, image=[ref], width=1024, height=1024,
            num_inference_steps=cfg.effective_steps, guidance_scale=cfg.effective_guidance,
            generator=torch.Generator("cuda").manual_seed(seed),
        ).images[0]
        image.save(f"{out}/r_{variant}_p{p}_{i}.png")
        print(variant, p, i, round(time.time() - t, 1), flush=True)
