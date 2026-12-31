"""되돌아가는 장의 마지막 확인: 빠진 장, 정지 화면과의 차이, 앞뒤 장이 튀는 곳, 줄 그림과 mp4
  rev_out.py <장 폴더> <나올 파일 앞부분> <첫 정지 화면 {l}> <끝 정지 화면 {l}>"""
import sys,os,glob,subprocess,numpy as np
from PIL import Image,ImageDraw
D,B,A0,A1=sys.argv[1:5]; LK=('dawn','day','dusk','night'); N=max(int(os.path.basename(f)[:4]) for f in glob.glob(D+'/[0-9]*_day.jpg')); rd=lambda f,s=None:np.asarray((lambda q:q.resize(s,Image.LANCZOS) if s and q.size!=s else q)(Image.open(f).convert('RGB')),'f4')
print('장수',N+1,'길이',round(N/48,2),'빠진 장',[(k,l) for k in range(N+1) for l in LK if not os.path.exists(f'{D}/{k:04d}_{l}.jpg')],'남은 임시',[f for f in os.listdir(D) if not f.endswith('.jpg') or '.part' in f])
for l in LK:
    s=(1600,900); a,b,c,d=rd(f'{D}/0000_{l}.jpg',s),rd(A0.format(l=l),s),rd(f'{D}/{N:04d}_{l}.jpg',s),rd(A1.format(l=l),s); F=[rd(f'{D}/{k:04d}_{l}.jpg',(400,225)) for k in range(N+1)]; v=np.array([np.abs(q-p).mean() for p,q in zip(F,F[1:])]); m=np.array([q.mean() for q in F]); j=np.abs(m[1:-1]-(m[:-2]+m[2:])/2); w=v[1:-1]/(np.maximum((v[:-2]+v[2:])/2,.3))
    print(l,f'첫 장 화소 {np.abs(a-b).mean():.2f} 밝기 {abs(a.mean()-b.mean()):.2f} | 끝 장 화소 {np.abs(c-d).mean():.2f} 밝기 {abs(c.mean()-d.mean()):.2f} | 앞뒤 차이 최대 {v.max():.1f}({v.argmax()+1}번) 한 장만 튀는 밝기 최대 {j.max():.2f}({j.argmax()+1}번) 앞뒤 견주어 튀는 비 {w.max():.1f}({w.argmax()+2}번)',flush=True)
    subprocess.run(['nice','ffmpeg','-y','-v','error','-threads','4','-framerate','48','-i',D+f'/%04d_{l}.jpg','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',B+f'_{l}.mp4'],check=True)
    if l in('day','night'):
        I=sorted({round(N*i/29) for i in range(30)}); W,H=480,270; Z=Image.new('RGB',(5*W,6*H))
        for i,k in enumerate(I): q=Image.open(f'{D}/{k:04d}_{l}.jpg').resize((W,H),Image.LANCZOS); ImageDraw.Draw(q).text((5,3),f'{k/48:.2f}s #{k}',fill=(255,230,80)); Z.paste(q,(i%5*W,i//5*H))
        Z.save(B+f'_{l}.jpeg',quality=90)
