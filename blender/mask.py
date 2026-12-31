"""첫 화면에서 제목을 가릴 앞쪽(건물) 마스크: python mask.py <EXR>"""
import sys; sys.path.insert(0,'/srv/campus/blender')
import world4 as W4, numpy as np
from PIL import Image
P=W4.readexr(sys.argv[1]); h=P['haze']; h=h if h.ndim==2 else h[...,0]; print(h.shape,[round(float(np.percentile(h,q)),3) for q in(5,30,50,70,95)])
t=np.clip((h-.074)/(.1-.074),0,1); a=1-t*t*(3-2*t); im=np.zeros((*h.shape,4),'uint8'); im[...,:3]=255; im[...,3]=(a*255).astype('uint8'); Image.fromarray(im).save('/srv/campus/site/media/home_mask.png',optimize=True)
