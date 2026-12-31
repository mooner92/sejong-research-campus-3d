"""렌더 프레임으로 짧은 소개 영상 만들기: python reel.py <출력.mp4>   장면 목록(CUT)의 (종류, 이름, 시간대, 시작 초, 길이 초)를 이어 붙인다. 없는 것은 건너뛴다"""
import sys,os,glob,subprocess
import numpy as np
from PIL import Image
F2='/srv/render/final2/'; AC='/srv/render/acts/'; W,H,FPS=1600,900,24; X=12       # X: 녹아드는 장면 전환(장)
# 새벽에 시작해 낮, 노을, 밤으로 하루가 흐른다
CUT=[('fly','home_A','dawn',0,0),('act','NRC_0','dawn',1,2.6),('act','NST_0','dawn',1,2.4),('fly','A_B','day',0,0),('act','KEI_2','day',1,3.0),('act','KEI_1','day',3.5,2.8),('act','KOTI_2','day',1,2.8),('act','STEPI_1','day',4.5,3.0),('fly','B_C','day',0,0),('act','KIET_0','day',2.2,3.0),('act','KIEP_1','day',1,2.8),('act','KLI_1','day',.6,3.4),
 ('fly','C_D','dusk',0,0),('act','KIHASA_0','dusk',2.,3.0),('act','KRIVET_1','dusk',1.2,3.0),('act','NYPI_1','dusk',1.6,3.2),('fly','D_city','dusk',0,0),('still','KDI','dusk',0,2.0),('act','KDI_0','dusk',3,3.0),('act','KRIHS_1','night',1.5,3.4),('act','KIPF_0','night',2,2.8),('act','KLRI_2','night',1.5,3.4),('still','K','night',0,2.2),('act','KACCC_0','night',1,2.8),('still','home','night',0,3.4)]
def load(f): return Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS)
def push(f,n,k=.045):
    im=Image.open(f).convert('RGB'); w,h=im.size
    for i in range(n): u=i/max(n-1,1); u=u*u*(3-2*u); s=1+k*u; cw,ch=w/s,h/s; yield im.resize((W,H),Image.LANCZOS,box=((w-cw)/2,(h-ch)/2,(w+cw)/2,(h+ch)/2))
def frames(c):
    t,n,l,a,d=c
    if t=='fly':
        L=sorted(glob.glob(f'{F2}{n}/[0-9]*_{l}.jpg')); L=[L[0]]*8+L+[L[-1]]*10; return (load(f) for f in L),len(L)
    if t=='act':
        L=sorted(glob.glob(f"{AC}{n.replace('_','_loop')}/[0-9]*_{l}.jpg")); k=int(d*FPS)
        W=[f"{AC}{n.replace('_','_loop')}/{j:04d}_{l}.jpg" for j in range(int(a*FPS),int(a*FPS)+k)]      # 이어진 장이 다 있을 때만
        if all(map(os.path.exists,W)): return (load(f) for f in W),k
        f=f'{AC}{n}/still_{l}.jpg'
    else: f=f'{F2}{n}/still_{l}.jpg'
    if not os.path.exists(f): return None,0
    k=int(d*FPS); return push(f,k),k
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','20','-preset','medium','-threads','8','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
tail=[]; N=0
for i,c in enumerate(CUT):
    G,k=frames(c)
    if not k: print('없음',c); continue
    print(c[0],c[1],k,flush=True); buf=[]
    for j,im in enumerate(G):
        a=np.asarray(im)
        if j<len(tail): u=(j+1)/(len(tail)+1); u=u*u*(3-2*u); a=(tail[j]*(1-u)+a*u).astype('uint8')
        if j>=k-X: buf.append(a.astype('f4'))
        else: p.stdin.write(a.tobytes()); N+=1
    tail=buf
for a in tail: p.stdin.write(a.astype('uint8').tobytes()); N+=1
p.stdin.close(); p.wait(); print('길이',round(N/FPS,1),'초')
