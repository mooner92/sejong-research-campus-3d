"""KOTI 되돌아가는 장: 쐐기 면이 한 장 만에 지나가 물건이 툭 사라지던 곳을, 열차 꼬리가 나가는 방향(왼쪽 → 오른쪽)으로 두세 장에 걸쳐 쓸려 나가게 고친다
  62~64 항공기(왼쪽 날개 끝만 떠 있던 것), 66~67 상자 로봇, 69~73 윤축 전시대
  rev_sweep.py <장 폴더> <나올 폴더> [앞 방만 뽑은 62~64 번 폴더]"""
import sys,os,glob,numpy as np
from PIL import Image,ImageDraw,ImageFilter
D,O=sys.argv[1:3]; P=sys.argv[3] if len(sys.argv)>3 else None; W,H=1600,900; os.makedirs(O,exist_ok=True); s=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1)); yy,xx=np.mgrid[0:H,0:W].astype('f4')
rd=lambda f:np.asarray(Image.open(f).convert('RGB'),'f4')
def poly(shapes,f=4,grow=5):
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m); [d.ellipse(v,fill=255) if k=='o' else d.polygon(v,fill=255) for k,v in shapes]; return np.asarray(m.filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(f)),'f4')/255
def shift(a,dx,dy):
    """부화소 이동(두 겹 섞기). dx, dy 는 숫자이거나 화면 크기의 배열"""
    x,y=np.clip(xx-dx,0,W-1.001),np.clip(yy-dy,0,H-1.001); i,j=x.astype(int),y.astype(int); u,v=(x-i)[...,None],(y-j)[...,None]; a=a if a.ndim==3 else a[...,None]; r=(a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v; return r if r.shape[2]==3 else r[...,0]
lin=lambda a:(a/255)**2.2; out=lambda a:np.uint8(np.clip(a,0,1)**(1/2.2)*255+.5)
EX=poly([('p',[(1186,626),(1290,622),(1600,622),(1600,900),(1285,900),(1285,800),(1235,742),(1186,684)]),('o',(1288,479,1417,656)),('p',[(1272,547),(1305,547),(1305,585),(1272,585)]),('p',[(1398,512),(1420,506),(1600,506),(1600,632),(1398,632)]),('o',(1532,477,1668,658))])
RB=poly([('p',[(819,533),(898,530),(926,568),(927,618),(949,620),(949,680),(926,700),(926,752),(848,752),(835,712),(788,690),(788,630),(814,622),(814,575)])],3,3)
cam=lambda n:(np.interp(yy,[320,730],[2.05,1.75])*n,np.interp(yy,[320,730],[-.43,.45])*n)                 # 카메라가 아주 천천히 밀리는 만큼
for l in os.environ.get('LOOK','dawn,day,dusk,night').split(','):
    F=lambda k:lin(rd(f'{D}/{k:04d}_{l}.jpg')); N={}; mix=lambda a,b,w:a+(b-a)*w[...,None]
    f68,f72=F(68),F(72)
    for k,e in((69,1215),(70,1330),(71,1450),(72,1575)):                                                 # 윤축 전시대
        n=k-68; wi=shift(f68,1.85*n,.1*n); mk=shift(EX,1.85*n,.1*n); no=f72 if k==72 else shift(f72,*cam(k-72)); a=s((xx+.25*(yy-650)-e)/130); N[k]=mix(F(k),mix(no,wi,a),mk)
    f66,f67=F(66),F(67); N[66]=mix(f66,shift(f67,-1,0),RB*(1-s((xx-800)/70))); N[67]=mix(f67,shift(f66,23.5,-4.3),shift(RB,23.5,-4.3)*s((xx-868)/75))   # 상자 로봇
    if P:                                                                                                  # 항공기
        box=lambda x0,x1:s((xx-x0)/14)*s((yy-318)/14)*s((506-yy)/8); A=lambda k:lin(rd(f'{P}/{k:04d}_{l}.jpg'))
        N[62]=mix(F(62),A(62),box(130,0)*(1-s((xx-330)/200))); N[63]=mix(F(63),A(63),box(130,0)*(1-s((xx-600)/90))); N[64]=mix(F(64),A(64),box(130,0)*(1-s((xx-560)/30)))
    for f in glob.glob(f'{D}/[0-9]*_{l}.jpg'):
        k=int(os.path.basename(f)[:4]); p=f'{O}/{k:04d}_{l}.jpg'; os.path.lexists(p) and os.remove(p)
        if k in N: Image.fromarray(out(N[k])).save(p,quality=95,subsampling=0)
        elif '.part' not in f: os.link(f,p)
    print(l,sorted(N),flush=True)
