"""k12_fix.py 와 같은 방법을 되돌아가는 장(처음 = KOTI_2, 끝 = KOTI_1)에 쓴다: 양 끝에서 (정지 화면 - 첫/끝 장)의 차이를 서서히 더한다
  rev_fix.py <장 폴더> <나올 폴더> [첫 정지 화면=KOTI_2] [끝 정지 화면=KOTI_1] [느린 쪽 장수=24]"""
import sys,os,glob,numpy as np
from PIL import Image,ImageFilter
d,o=sys.argv[1:3]; os.makedirs(o,exist_ok=True); S0,S1=(sys.argv[3:5]+['KOTI_2','KOTI_1'])[:2] if len(sys.argv)>4 else ('KOTI_2','KOTI_1'); FAST,SLOW=8,int(sys.argv[5]) if len(sys.argv)>5 else 24                    # 움직이는 곳은 8장, 멈춰 있는 곳은 24장에 걸쳐 푼다
s=lambda x:x*x*(3-2*x); st=lambda k,l:np.asarray(Image.open(f'/srv/campus/site/media/{l}/{k}.jpg').convert('RGB').resize((1600,900),Image.LANCZOS),'f4')
def moving(a,b):
    lo=lambda x:np.asarray(Image.fromarray(np.uint8(x)).convert('L').filter(ImageFilter.BoxBlur(10)),'f4'); m=Image.fromarray(np.uint8(np.abs(lo(a)-lo(b))>9)*255).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(45)).filter(ImageFilter.GaussianBlur(14)); return np.asarray(m,'f4')[...,None]/255
for l in os.environ.get('LOOK','dawn,day,dusk,night').split(','):
    J=sorted(int(os.path.basename(f)[:4]) for f in glob.glob(f'{d}/[0-9]*_{l}.jpg') if '.part' not in f); N=J[-1]; rd=lambda j:np.asarray(Image.open(f'{d}/{j:04d}_{l}.jpg').convert('RGB'),'f4'); a,b=rd(0),rd(N); ra,rb=st(S0,l)-a,st(S1,l)-b; ma,mb=moving(a,rd(min(J,key=lambda j:abs(j-SLOW)))),moving(b,rd(min(J,key=lambda j:abs(j-N+SLOW))))
    print(l,len(J),'맞추기 전: 첫 장',round(float(np.abs(ra).mean()),2),round(float(ra.mean()),2),'끝 장',round(float(np.abs(rb).mean()),2),round(float(rb.mean()),2),flush=True)
    for j in J:
        p=f'{o}/{j:04d}_{l}.jpg'; w=lambda k,m:s(max(0,1-k/FAST))*m+s(max(0,1-k/SLOW))*(1-m)
        if j<SLOW or N-j<SLOW: Image.fromarray(np.uint8(np.clip(rd(j)+ra*w(j,ma)+rb*w(N-j,mb)+.5,0,255))).save(p,quality=95,subsampling=0)
        else:
            if os.path.lexists(p): os.remove(p)
            os.link(f'{d}/{j:04d}_{l}.jpg',p)
