"""양 끝 몇 장을 정지 화면에 맞춘다: 멈춰 있는 동안 (정지 화면 - 첫/끝 장) 의 차이를 조금씩 더해, 첫 장과 끝 장이 정지 화면과 같아지게 한다
  k12_fix.py <장 폴더> <나올 폴더>"""
import sys,os,glob,numpy as np
from PIL import Image,ImageFilter
d,o=sys.argv[1:3]; os.makedirs(o,exist_ok=True); N=118; NA,NB,NL=7,16,26
for l in('dawn','day','dusk','night'):
    J=sorted(int(os.path.basename(f)[:4]) for f in glob.glob(f'{d}/[0-9]*_{l}.jpg') if '.part' not in f); rd=lambda j:np.asarray(Image.open(f'{d}/{j:04d}_{l}.jpg').convert('RGB'),'f4')
    still=lambda k:np.asarray(Image.open(f'/srv/campus/site/media/{l}/KOTI_{k}.jpg').convert('RGB').resize((1600,900),Image.LANCZOS),'f4'); s=lambda x:x*x*(3-2*x)
    if J[0]!=0 or J[-1]!=N: print('양 끝이 아직 없음',l); continue
    ra,rb=still(1)-rd(0),still(2)-rd(N); lo=lambda j:np.asarray(Image.fromarray(np.uint8(rd(j))).convert('L').filter(ImageFilter.BoxBlur(12)),'f4'); q=np.abs(lo(NL)-lo(0)); mo=Image.fromarray(np.uint8(q>13)*255).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(45)).filter(ImageFilter.GaussianBlur(14)); mo=np.asarray(mo,'f4')[...,None]/255      # 차가 지나는 곳은 7장, 가만히 있는 곳은 26장에 걸쳐 푼다
    if l=='day': Image.fromarray(np.uint8(mo[...,0]*255)).save('/tmp/campus/mo/fixmask.png')
    for j in J:
        p=f'{o}/{j:04d}_{l}.jpg'; a=s(max(0,1-j/NA))*mo+s(max(0,1-j/NL))*(1-mo) if j<NL else 0; b=s(max(0,1-(N-j)/NB))
        if j<NL or b: Image.fromarray(np.uint8(np.clip(rd(j)+ra*a+rb*b+.5,0,255))).save(p,quality=95,subsampling=0)
        else:
            if os.path.lexists(p): os.remove(p)
            os.link(f'{d}/{j:04d}_{l}.jpg',p)
    print(l,len(J),flush=True)
