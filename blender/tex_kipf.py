"""KIPF 나무결 그림: 결이 가로로 흐르는 호두나무(서랍 앞판)와 세로 결(칸막이·받침). CC0 원본(assets/ph/tex)을 돌리고 색을 맞춘다"""
import numpy as np
from PIL import Image
PH='/srv/campus/assets/ph/tex/'; TX='/srv/campus/data/tex/'
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)/255
def grade(a,lo,mid,hi,g=1.):
    """밝기를 세 색 사이에 펼친다. 원본의 색 차이는 조금만 남긴다"""
    l=a.mean(-1); p,q=np.percentile(l,(1,99)); t=np.clip((l-p)/(q-p),0,1)**g; t=t[...,None]; c=np.where(t<.5,lo+(mid-lo)*t*2,mid+(hi-mid)*(t*2-1)); w=a/np.maximum(l[...,None],1e-3); return np.clip(c*(1+(w/w.mean((0,1))-1)*.6),0,1)
def save(a,n): Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(TX+n+'.jpg',quality=93)
if __name__=='__main__':
    f=lambda n:np.asarray(Image.open(PH+n).convert('RGB'),float)/255
    fig=grade(f('smoked_walnut_veneer_diff.jpg'),hx('#2c1f17'),hx('#5c422f'),hx('#94704f'),1.05); fr=f('smoked_walnut_veneer_rough.jpg')
    pl=grade(f('walnut_veneer_diff.jpg'),hx('#36261b'),hx('#5b4130'),hx('#84624a'),1.0); pr=f('walnut_veneer_rough.jpg')
    save(fig,'kipf_figh_c'); save(fr,'kipf_figh_r'); save(np.rot90(fig),'kipf_figv_c'); save(np.rot90(fr),'kipf_figv_r')
    save(np.rot90(pl),'kipf_wah_c'); save(np.rot90(pr),'kipf_wah_r'); save(pl,'kipf_wav_c'); save(pr,'kipf_wav_r'); print('ok')
