"""Experiment (3.12.2026), not part of the pipeline yet.

Against the model painting a second house behind the product: first an empty
room is generated, then a band of that wall (HALO px) around the upper part of
the product is kept fixed while the rest is inpainted as usual.

Usage: experiment_halo.py OUT BRIEF HALO TAG MOTIF_INDEX CUT_FRACTION
"""
import sys, json, time
import numpy as np, cv2
from PIL import Image
sys.path.insert(0,'src')
from nps.engine.flux2_klein import DiffusersBackend, Flux2KleinConfig
from nps.core.models import ShootingBrief
from nps.pipeline import build_prompt, variant_seed
from nps.product.composite import product_canvas, composite_product
import torch
S=sys.argv[1]; brief=ShootingBrief.model_validate(json.load(open(sys.argv[2]))); HALO=int(sys.argv[3]); tag=sys.argv[4]
mi=int(sys.argv[5]) if len(sys.argv)>5 else 0
prod=Image.open('examples/test-sadie/sadie.png')
b=DiffusersBackend(); b.load(Flux2KleinConfig())
from diffusers import Flux2KleinInpaintPipeline
pipe=Flux2KleinInpaintPipeline.from_pipe(b._pipe, dtype=torch.bfloat16)
motif=brief.motifs[mi]; prompt=build_prompt(brief,motif)
plate_prompt=brief.scene+". Nobody is in the room, the floor on the left is free"
canvas,mask=product_canvas((1024,1024),prod,motif.placement)
px,py=motif.placement.x,motif.placement.y
a=np.zeros((1024,1024),np.uint8); a[py:py+prod.height,px:px+prod.width]=np.asarray(prod.getchannel('A'))
inside=(a>0).astype(np.uint8)
ring=cv2.dilate(inside,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*HALO+1,2*HALO+1)))-inside
cut=py+int(prod.height*float(sys.argv[6])); ring[cut:]=0          # lower part stays free for floor, shadow, child
ring[:, :]=ring; 
keep_paint=np.asarray(mask)>0                       # True = paint
for i in range(6):
    seed=variant_seed(brief.base_seed,motif.motif_id,i)
    g=lambda: torch.Generator('cuda').manual_seed(seed)
    plate=b._pipe(prompt=plate_prompt,width=1024,height=1024,num_inference_steps=4,guidance_scale=1.0,generator=g()).images[0]
    cv=plate.copy(); cv.paste(prod,(px,py),prod.getchannel('A'))
    m=np.where(keep_paint & (ring==0),255,0).astype(np.uint8)
    im=pipe(prompt=prompt,image=cv,mask_image=Image.fromarray(m),width=1024,height=1024,strength=1.0,num_inference_steps=4,guidance_scale=1.0,generator=g()).images[0]
    composite_product(im,prod,motif.placement).save(f'{S}/exp_{tag}_{i}.png'); print(tag,i,flush=True)
