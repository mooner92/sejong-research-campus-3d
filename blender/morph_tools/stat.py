import subprocess,sys,os,numpy as np
from PIL import Image,ImageDraw
O='/srv/render/morph/out/KEI_leg2/'; B='/srv/render/morph/kei23_final'; M='/srv/campus/site/media/'; N=134
miss=[(k,l) for k in range(N+1) for l in('dawn','day','dusk','night') if not os.path.exists(O+f'{k:04d}_{l}.jpg')]; print('빠진 장',miss,[f for f in os.listdir(O) if f.endswith('.tmp')])
rd=lambda f,s=(400,225):np.asarray(Image.open(f).convert('RGB').resize(s,Image.LANCZOS),'f4')
for l in('dawn','day','dusk','night'):
    p=None; d=[]
    for k in range(N+1): a=rd(O+f'{k:04d}_{l}.jpg'); d.append(0 if p is None else float(np.abs(a-p).mean())); p=a
    s=(1600,900); a,b,c_,e,n=rd(O+f'0000_{l}.jpg',s),rd(M+f'{l}/KEI_2.jpg',s),rd(O+f'{N:04d}_{l}.jpg',s),rd(M+f'{l}/KEI_3.jpg',s),rd(f'/srv/render/morph/out/KEI_3_still/0067_{l}.jpg',s); F=lambda x,y:(round(float(abs(x.mean()-y.mean())),2),round(float(np.abs(x-y).mean()),2))
    print(l,'첫 장',F(a,b),'끝 장',F(c_,e),'끝 장/새 정지',F(c_,n),'가장 큰 앞뒤 차이',round(max(d),1),int(np.argmax(d)),'0~5장',[round(v,1) for v in d[1:6]])
