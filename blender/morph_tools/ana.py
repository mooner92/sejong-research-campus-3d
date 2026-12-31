import sys,numpy as np
from PIL import Image,ImageDraw
D,l,N,o=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]; W=int(sys.argv[5]) if len(sys.argv)>5 else 384; cols=int(sys.argv[6]) if len(sys.argv)>6 else 6; idx=eval(sys.argv[7]) if len(sys.argv)>7 else range(N)
H=W*9//16; F=[Image.open(f'{D}/{j:04d}_{l}.jpg').convert('RGB').resize((W,H),Image.LANCZOS) for j in idx]
R=(len(F)+cols-1)//cols; S=Image.new('RGB',(cols*W,R*H)); p=None; ds=[]
for i,(j,f) in enumerate(zip(idx,F)):
    a=np.asarray(f,'f4'); d=np.abs(a-p).mean() if p is not None else 0; p=a; ds.append(round(float(d),1)); g=f.copy(); ImageDraw.Draw(g).text((4,3),f'{j}  d{d:.1f}',fill='yellow'); S.paste(g,(i%cols*W,i//cols*H))
S.save(o,quality=90); print(l,ds)
