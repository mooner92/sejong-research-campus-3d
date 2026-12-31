"""전략기획부(NRC_2)에 쓰는 그림: 다섯 갈래 의제 무늬(흰 곳이 금속)와 발간물 표지 넷. python tex_nrc_agenda.py [놓을 폴더]
  nrc_agenda.png  : 정치행정(기둥 있는 집), 혁신경제(회로 칩), 균형성장(두 잎이 고른 새싹), 기본사회(지붕 아래 사람들), 외교안보(방패 속 지구). 글자 없음
  nrc_agbook.jpg  : 표지 넷. 제목은 site/pubs.js 의 NRC 2번 목록 그대로, 그림은 창작"""
import sys,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
OUT=sys.argv[1] if len(sys.argv)>1 else '/srv/campus/data/tex'; FN='/usr/share/fonts/truetype/nanum/'
NAVY,DEEP,RED,GOLD,PAPER,INK=(24,42,84),(14,25,52),(150,34,30),(206,172,112),(236,227,208),(26,30,44)
S=1024; K=2                                                       # 두 배로 그려 줄인다
def icon(i):
    """가운데가 (0,0), 반지름 1 인 원 안에 그린다"""
    n=S*K; im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); c=n/2; q=lambda *p:[(c+x*c,c-y*c) for x,y in p]
    box=lambda x0,y0,x1,y1,f=255,r=0:d.rounded_rectangle([c+x0*c,c-y1*c,c+x1*c,c-y0*c],r*c,fill=f); circ=lambda x,y,r,f=255:d.ellipse([c+(x-r)*c,c-(y+r)*c,c+(x+r)*c,c-(y-r)*c],fill=f)
    if i==0:                                                      # 기둥과 박공
        d.polygon(q((-.70,.22),(0,.66),(.70,.22)),fill=255); circ(0,.36,.085,0); box(-.62,.08,.62,.17)
        for x in(-.46,-.155,.155,.46): box(x-.075,-.36,x+.075,.03)
        box(-.62,-.48,.62,-.40); box(-.72,-.62,.72,-.52)
    elif i==1:                                                    # 칩: 네 변의 다리와 가운데 올라가는 막대
        box(-.44,-.44,.44,.44,255,.07); box(-.34,-.34,.34,.34,0,.03)
        for t in(-.27,0,.27):
            for s in(-1,1): a,b=sorted((s*.44,s*.70)); box(t-.045,a,t+.045,b,255,.03); box(a,t-.045,b,t+.045,255,.03)
        for j,h in enumerate((.16,.32,.50)): box(-.25+.18*j,-.25,-.25+.18*j+.13,-.25+h)
    elif i==2:                                                    # 좌우가 고른 새싹
        def leaf(s):
            t=np.linspace(0,1,60); a=np.stack([.06+.62*t,-.02+.50*t+.20*np.sin(math.pi*t)],1); b=np.stack([.06+.62*t,-.02+.50*t-.24*np.sin(math.pi*t)],1); P=np.vstack([a,b[::-1]]); d.polygon(q(*[(s*x,y) for x,y in P]),fill=255); m=np.stack([.12+.44*t,.03+.355*t],1); d.line(q(*[(s*x,y) for x,y in m]),fill=0,width=int(.035*c),joint='curve')
        leaf(1); leaf(-1); box(-.045,-.46,.045,.06); box(-.60,-.60,.60,-.49,255,.05)
    elif i==3:                                                    # 지붕 아래 세 사람
        d.line(q((-.72,.10),(0,.64),(.72,.10)),fill=255,width=int(.115*c),joint='curve'); [circ(x,.10,.0575) for x in(-.72,.72)]
        for x,y,r in((0,.17,.125),(-.37,-.02,.10),(.37,-.02,.10)): circ(x,y,r); w=r*1.75; d.pieslice([c+(x-w)*c,c-(y-r*1.35)*c,c+(x+w)*c,c-(y-r*1.35-2*w)*c],180,360,fill=255); box(x-w,-.56,x+w,y-r*1.35-w+.005)
        for x in(-.196,.196): box(x-.018,-.6,x+.018,.0,0)
    else:                                                         # 방패 속 지구
        t=np.linspace(0,1,50); r=[(.60*(1-u**2.6),.36-1.06*u) for u in t]; P=[(0,.70),(.30,.60),(.60,.56)]+r; P=P+[(-x,y) for x,y in P[::-1]]; d.polygon(q(*P),fill=255); circ(0,.06,.40,0); circ(0,.06,.345,255)
        w=int(.045*c); y0=.06; d.line(q((-.36,y0),(.36,y0)),fill=0,width=w); d.line(q((0,y0-.36),(0,y0+.36)),fill=0,width=w)
        for e in(.19,): d.ellipse([c-e*c,c-(y0+.345)*c,c+e*c,c-(y0-.345)*c],outline=0,width=w)
    return im.resize((S,S),Image.LANCZOS)
def medal(m):
    """메달 면: 가운데 무늬, 가는 테, 해시계처럼 둘러 새긴 눈금 마흔여덟"""
    n=S*K; w=int(n*.72); im=Image.new('L',(n,n),0); im.paste(m.resize((w,w),Image.LANCZOS),((n-w)//2,(n-w)//2)); d=ImageDraw.Draw(im); c=n/2; e=.745*c; d.ellipse([c-e,c-e,c+e,c+e],outline=255,width=int(.016*c))
    for j in range(48):
        a=math.radians(j*7.5); r0,r1,q=(.775,.865,.018) if j%6==0 else (.80,.85,.009); b=(math.cos(a),math.sin(a)); d.line([c+b[0]*r0*c,c+b[1]*r0*c,c+b[0]*r1*c,c+b[1]*r1*c],fill=255,width=int(q*c))
    return im.resize((S,S),Image.LANCZOS)
def cover(i,ic):
    W,H=1000,1400; f=lambda n,s:ImageFont.truetype(f'{FN}{n}.ttf',s); r=random.Random(i+3); bg=(DEEP,PAPER,RED,(52,78,122))[i]; im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); fg=INK if i==1 else PAPER
    g=np.asarray(im,float); y,x=np.mgrid[0:H,0:W]; g=g*(1.06-.16*(y/H)[...,None])+np.random.RandomState(i).normal(0,1.6,(H,W,1)); im=Image.fromarray(np.clip(g,0,255).astype('uint8')); d=ImageDraw.Draw(im)
    T=(('2026',('국가의제','종합연구','(II)')),('2026',('정책연구','의제화','연구')),('2025',('국가의제','종합연구')),('2024',('정책연구','국민','수요조사')))[i]; yy=108; d.text((96,yy),T[0],font=f('NanumSquareB',118),fill=GOLD if i!=1 else RED); yy+=176
    for s in T[1]: d.text((90,yy),s,font=f('NanumSquareB',208),fill=fg); yy+=232
    if i==0:                                                      # 다섯 무늬를 한 줄로
        for j,q in enumerate(ic): m=q.resize((168,168),Image.LANCZOS); x0=66+j*175; d.ellipse([x0,1130,x0+168,1298],outline=GOLD,width=5); m=m.resize((128,128),Image.LANCZOS); im.paste(Image.new('RGB',(128,128),GOLD),(x0+20,1150),m)
    elif i==1:                                                    # 글줄 사이에서 골라낸 이슈 열다섯
        pick=set(r.sample(range(3*13),15)); n=0
        for row in range(9):
            x0=96
            while x0<880:
                w=min(r.randint(46,150),904-x0); d.rounded_rectangle([x0,1004+row*36,x0+w,1004+row*36+17],8,fill=RED if n in pick else (196,186,166)); x0+=w+16; n+=1
    elif i==2:                                                    # 여섯 갈래
        for j in range(6): a=math.radians(-90+j*60); d.line([500,1060,500+230*math.cos(a),1060+230*math.sin(a)],fill=GOLD,width=7); q=(500+230*math.cos(a),1060+230*math.sin(a)); d.ellipse([q[0]-38,q[1]-38,q[0]+38,q[1]+38],fill=GOLD)
        d.ellipse([446,1006,554,1114],fill=PAPER)
    else:                                                         # 말풍선
        for x0,y0,w,h,c,s in((96,1010,470,180,PAPER,1),(430,1150,470,170,GOLD,-1)): d.rounded_rectangle([x0,y0,x0+w,y0+h],46,fill=c); t=x0+(90 if s>0 else w-90); d.polygon([(t-26,y0+h-3),(t+26,y0+h-3),(t-40*s,y0+h+46)],fill=c); [d.rounded_rectangle([x0+56,y0+50+k*42,x0+w-56-k*110,y0+68+k*42],9,fill=(120,124,134)) for k in range(2)]
    d.rectangle([0,0,26,H],fill=tuple(int(v*.72) for v in bg)); return im
if __name__=='__main__':
    ic=[icon(i) for i in range(5)]; Z=Image.new('L',(S*5,S)); [Z.paste(medal(q),(S*i,0)) for i,q in enumerate(ic)]; Z.save(OUT+'/nrc_agenda.png')
    B=Image.new('RGB',(4000,1400)); [B.paste(cover(i,ic),(1000*i,0)) for i in range(4)]; B.save(OUT+'/nrc_agbook.jpg',quality=93)
