"""Experiment (7.12.2026), not part of the pipeline.

Qwen-Image-Edit-2511 (Apache 2.0, revision pinned below) draws the product from
the product photo given as reference image, like experiment_reference.py does
with FLUX.2 klein. The model needs about 58 GB in bf16. By default it runs
unquantised in bf16 (needs a card with more than 60 GB, e.g. RTX PRO 6000).
With NPS_QWEN_NF4=1 the transformer and the text encoder are quantised to 4 bit
(NF4, bitsandbytes, MIT) while loading; on the A10G that gave only noise
(7.12.2026). No third-party quantised weights are used.

Usage: experiment_qwen.py OUT PRODUCT_IMAGE N_SEEDS PROMPT_FILE [STEPS] [CFG]
PRODUCT_IMAGE: PNG with alpha, or an image already on a white background.
"""
import os
import sys
import time

import torch
from diffusers import PipelineQuantizationConfig, QwenImageEditPlusPipeline
from PIL import Image

REPO = "Qwen/Qwen-Image-Edit-2511"
REVISION = "6f3ccc0b56e431dc6a0c2b2039706d7d26f22cb9"

out, product_path, n, prompt_file = sys.argv[1:5]
steps = int(sys.argv[5]) if len(sys.argv) > 5 else 40
cfg = float(sys.argv[6]) if len(sys.argv) > 6 else 4.0
prompts = [p.strip() for p in open(prompt_file).read().split("\n---\n") if p.strip()]
prod = Image.open(product_path)
if "A" in prod.getbands():
    ref = Image.new("RGB", prod.size, (255, 255, 255))
    ref.paste(prod, (0, 0), prod.getchannel("A"))
else:
    ref = prod.convert("RGB")

torch.backends.cuda.matmul.allow_tf32 = False
t = time.time()
kwargs = {}
if os.environ.get("NPS_QWEN_NF4") == "1":
    kwargs["quantization_config"] = PipelineQuantizationConfig(
        quant_backend="bitsandbytes_4bit",
        quant_kwargs={"load_in_4bit": True, "bnb_4bit_quant_type": "nf4", "bnb_4bit_compute_dtype": torch.bfloat16},
        components_to_quantize=["transformer", "text_encoder"],
    )
pipe = QwenImageEditPlusPipeline.from_pretrained(REPO, revision=REVISION, torch_dtype=torch.bfloat16, **kwargs)
pipe.to("cuda")
print(f"loaded in {time.time() - t:.0f} s, {torch.cuda.memory_allocated() / 2**30:.1f} GiB", flush=True)

for p, prompt in enumerate(prompts):
    for i in range(int(n)):
        seed = 1000 + i
        t = time.time()
        torch.cuda.reset_peak_memory_stats()
        image = pipe(
            image=[ref], prompt=prompt, negative_prompt=" ", true_cfg_scale=cfg, guidance_scale=1.0,
            num_inference_steps=steps, height=1024, width=1024,
            generator=torch.Generator("cuda").manual_seed(seed),
        ).images[0]
        image.save(f"{out}/q_p{p}_{i}.png")
        print(p, i, round(time.time() - t, 1), f"peak {torch.cuda.max_memory_allocated() / 2**30:.1f} GiB", flush=True)
