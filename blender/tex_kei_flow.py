"""k3_flow.jpg: 플라스틱의 한살이를 따라가는 둥근 흐름도(창작 도식). 띠의 굵기가 양이고, 바깥으로 갈라지는 회색은 새어 나가는 몫, 안쪽 초록은 되돌아오는 몫"""
import sys,math,numpy as np; from PIL import Image,ImageDraw,ImageFilter
n=2000; k=2; N=n*k; c=N/2; im=Image.new('RGB',(N,N),(13,32,29)); d=ImageDraw.Draw(im)
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
def rib(P,W,C):
    """P: 점(각도 시계방향 0=위, 반지름 0..1), W: 굵기, C: 색 표"""
    P=np.array(P,float); X=np.stack([c+P[:,1]*c*np.sin(P[:,0]),c-P[:,1]*c*np.cos(P[:,0])],-1); T=np.gradient(X,axis=0); T/=np.hypot(*T.T)[:,None]; M=np.stack([-T[:,1],T[:,0]],-1); W=np.array(W)*c/2; A,B=X+M*W[:,None],X-M*W[:,None]; m=len(P)
    for i in range(m-1):
        t=i/(m-1); q=t*(len(C)-1); j=min(int(q),len(C)-2); col=hx(C[j])*(1-(q-j))+hx(C[j+1])*(q-j); d.polygon([tuple(A[i]),tuple(A[i+1]),tuple(B[i+1]),tuple(B[i])],fill=tuple(int(v) for v in col))
sm=lambda u:u*u*(3-2*u); L=lambda a,b,m:np.linspace(a,b,m)
R0=.66; J=[0,1.36,2.72,4.08]; q=2*math.pi
# 바깥 띠: 제품 → 사용 → 배출 (갈수록 가늘어진다)
wd=[.250,.232,.176,.118]; cols=[('#e9c27a','#dfa75a'),('#dfa75a','#cf7f57'),('#cf7f57','#8f8f6a'),('#7fae6a','#3fa07a')]
ends=J[1:]+[q-.62]
for i,(a,b) in enumerate(zip(J,ends)):
    t=L(a+.045,b-.045,220); w=[wd[i]]*len(t); rib([(x,R0+(.250-wd[i])/2) for x in t],w,cols[i])
# 새어 나가는 몫
for a,w,r1,ex in((J[1]-.02,.018,.95,.55),(J[2]-.02,.056,.97,.62),(J[3]-.02,.058,.97,.60)):
    u=L(0,1,120); rib([(a+ex*x,(R0+.125-w/2)+(r1-(R0+.125-w/2))*sm(x)) for x in u],[w*(1-.35*x) for x in u],['#6d7673','#3a4744'])
# 새 원료: 바깥에서 맨 처음으로
u=L(0,1,140); rib([(-.62+.60*x,.97+(R0+.052-.97)*sm(x)) for x in u],[.142]*140,['#5b625c','#b9a77c'])
# 되돌아오는 몫: 안쪽으로 한 바퀴 감아 처음으로
u=L(0,1,200); rib([(q-.60+.575*x,(R0+(.250-.118)/2)+((R0-.071)-(R0+(.250-.118)/2))*sm(x)) for x in u],[.108]*200,['#3fa07a','#63c48f'])
for r0,w,cc,a0,a1 in((.485,.050,('#2f8f7e','#6fcaa2'),.5,5.6),(.415,.030,('#2b7f86','#58b3b0'),1.1,5.2),(.365,.016,('#7fae6a','#b6cf86'),1.9,4.9)): t=L(a0,a1,260); rib([(x,r0) for x in t],[w*min(1,8*min(z,1-z)+.15) for z in L(0,1,260)],cc)
# 마디: 네 단계의 문
for a in J: 
    for r in(R0-.150,R0+.150): x,y=c+r*c*math.sin(a),c-r*c*math.cos(a); d.ellipse((x-9*k,y-9*k,x+9*k,y+9*k),fill=(244,240,226))
    d.line([(c+(R0-.150)*c*math.sin(a),c-(R0-.150)*c*math.cos(a)),(c+(R0+.150)*c*math.sin(a),c-(R0+.150)*c*math.cos(a))],fill=(244,240,226),width=5*k)
for r in(.300,.285): d.ellipse((c-r*c,c-r*c,c+r*c,c+r*c),outline=(150,190,170),width=2*k)
for i in range(120): a=i*q/120; r0,r1=.905,(.930 if i%10 else .945); d.line([(c+r0*c*math.sin(a),c-r0*c*math.cos(a)),(c+r1*c*math.sin(a),c-r1*c*math.cos(a))],fill=(66,96,88),width=2*k)
im.resize((n,n),Image.LANCZOS).save(''+(sys.argv[1] if len(sys.argv)>1 else '/srv/render/fx/k3_flow.jpg')+'',quality=93,subsampling=0)
