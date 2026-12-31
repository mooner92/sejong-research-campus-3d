"""주기가 없는 움직임(물, 해초)을 되풀이로 잇는다: python cross.py KACCC_0 1.5
길이 T+X 로 렌더한 뒤 끝의 X 초를 처음 X 초에 녹인다. 남는 끝 장은 <이름>_tail 로 옮기고 data/acts 의 길이를 T 로 줄인다"""
import sys,os,json,shutil
import numpy as np
from PIL import Image
O='/srv/render/acts/'; n,X=sys.argv[1],float(sys.argv[2]); J=f'/srv/campus/data/acts/{n}.json'; d=json.load(open(J)); N=round(d['T']*24); x=round(X*24); T=N-x
D=O+n.replace('_','_loop'); B=D+'_tail'; assert not os.path.exists(B),'이미 이었다'; L=('dawn','day','dusk','night'); assert all(os.path.exists(f'{D}/{j:04d}_{l}.jpg') for j in range(N) for l in L),'장이 모자란다'; os.makedirs(B)
for l in L:
    for k in range(x):
        u=k/x; u=u*u*(3-2*u); a,b=(np.asarray(Image.open(f'{D}/{j:04d}_{l}.jpg').convert('RGB'),'f4') for j in(T+k,k)); shutil.copyfile(f'{D}/{k:04d}_{l}.jpg',f'{B}/head{k:04d}_{l}.jpg'); Image.fromarray((a*(1-u)+b*u+.5).clip(0,255).astype('uint8')).save(f'{D}/{k:04d}_{l}.jpg',quality=95,subsampling=0)
    for j in range(T,N): shutil.move(f'{D}/{j:04d}_{l}.jpg',f'{B}/{j:04d}_{l}.jpg')
d['T']=T/24; json.dump(d,open(J,'w')); print(n,N,'→',T,'장')
