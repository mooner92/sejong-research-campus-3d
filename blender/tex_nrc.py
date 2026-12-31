"""경제·인문사회연구회(NRC) 내부에 쓰는 그림: 석재(ambientCG, CC0), 보고서 낱장, 펼친 책, 표지. python tex_nrc.py
석재 원본: /srv/render/a_int/nrc/tex (Travertine009, Marble014, Marble023, Onyx004, Onyx010)"""
import os,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
OUT='/srv/campus/data/tex/'; SRC='/srv/render/a_int/nrc/tex/'
FN='/usr/share/fonts/truetype/nanum/'
INK,NAVY,RED,GOLD,PAPER=(38,42,52),(24,44,86),(172,38,34),(178,146,98),(246,240,227)
def stones():
    for k,s in(('trav','Travertine009'),('ivo','Marble014'),('navy','Marble023'),('onyx','Onyx004'),('red','Onyx010')):
        for a,b in(('Color','c'),('Roughness','r'),('Displacement','h')):
            im=Image.open(f'{SRC}{s}/{s}_2K-JPG_{a}.jpg'); im=im.convert('RGB' if b=='c' else 'L'); im.save(f'{OUT}nrc_{k}_{b}.jpg',quality=91 if b=='c' else 86)
def lines(d,x0,x1,y,h,r,k=1.,col=INK):
    """글줄 흉내: 낱말 길이가 다른 짧은 막대"""
    x=x0
    while x<x1-6*k:
        w=r.uniform(9,38)*k; w=min(w,x1-x); d.rounded_rectangle((x,y,x+w,y+h),h*.4,fill=col); x+=w+7*k
def chart(d,x0,y0,x1,y1,r,kind):
    w,h=x1-x0,y1-y0; d.line((x0,y1,x1,y1),fill=INK,width=3)
    if kind==0:
        n=9
        for i in range(n): v=h*(.25+.65*abs(math.sin(i*.9+r.random()))); d.rectangle((x0+w*(i+.2)/n,y1-v,x0+w*(i+.8)/n,y1),fill=RED if i==n-2 else NAVY)
    elif kind==1:
        for c,s in((NAVY,1.),(GOLD,.7),(RED,.5)):
            y=.5; P=[]
            for i in range(28): y=min(.95,max(.05,y+r.uniform(-.07,.09)*s)); P.append((x0+w*i/27,y1-h*y))
            d.line(P,fill=c,width=6,joint='curve')
    elif kind==2:
        c=(x0+w/2,y0+h/2); R=min(w,h)*.46; a=-90
        for v,q in((.38,NAVY),(.27,GOLD),(.2,RED),(.15,(150,160,176))): d.pieslice((c[0]-R,c[1]-R,c[0]+R,c[1]+R),a,a+360*v,fill=q); a+=360*v
        d.ellipse((c[0]-R*.56,c[1]-R*.56,c[0]+R*.56,c[1]+R*.56),fill=PAPER)
    else:
        N=[(x0+w*r.random(),y0+h*r.random()) for _ in range(15)]
        for i,a in enumerate(N):
            for b in sorted(N,key=lambda b:math.dist(a,b))[1:4]: d.line((*a,*b),fill=(120,130,150),width=2)
        for i,a in enumerate(N): q=r.uniform(6,17); d.ellipse((a[0]-q,a[1]-q,a[0]+q,a[1]+q),fill=(NAVY,GOLD,RED)[i%3])
def pages():
    """낱장 8종: 가로 4 x 세로 2"""
    W,H=768,1086; Z=Image.new('RGB',(W*4,H*2),PAPER)
    for i in range(8):
        r=random.Random(i+3); p=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(p); m=86; y=92
        if i in(0,4): d.rectangle((m,y,m+92,y+10),fill=RED); y+=38; lines(d,m,W-m-140,y,24,r,2.2,NAVY); y+=48; lines(d,m,W-m-280,y,24,r,2.2,NAVY); y+=76
        else: d.line((m,y-20,W-m,y-20),fill=(150,150,150),width=2)
        while y<H-120:
            if i in(1,2,5,6,7) and y>H*(.2+.09*i%.5) and not getattr(p,'c',0): chart(d,m+30,y+16,W-m-30,y+330,r,i%4); p.c=1; y+=376; continue
            n=r.randrange(4,8)
            for q in range(n):
                lines(d,m,W-m-(0 if q<n-1 else r.uniform(120,380)),y,7,r); y+=23
            y+=22
        lines(d,W/2-14,W/2+16,H-64,7,r); Z.paste(p,(i%4*W,i//4*H))
    Z=Image.blend(Z,Image.new('RGB',Z.size,PAPER),.16); Z.save(OUT+'nrc_page.jpg',quality=90)
DUTY=['연구기획과 26개 소관 연구기관의 발전방향 기획','연구기관의 기능조정과 정비','연구기관의 연구실적과 경영내용 평가','연구기관 간 협동연구 지원','연구성과 제고와 성과 확산 지원','국내외 연구·교류협력, 네트워크 구축·운영','인재생태계 조성을 위한 교육훈련과 인재양성','경제·인문사회 분야 정보시스템 구축·운영과 지원']
def book():
    """대형 책: 왼쪽은 스물여섯 갈래가 모이는 그림, 오른쪽은 연구회가 하는 일"""
    W,H=1500,2048; Z=Image.new('RGB',(W*2,H),PAPER); d=ImageDraw.Draw(Z); c=(W*.5,H*.47); R=560
    for i in range(26):
        a=2*math.pi*i/26-math.pi/2; p=(c[0]+R*math.cos(a),c[1]+R*math.sin(a)); P=[]
        for t in np.linspace(0,1,40): q=a+1.1*t**1.5; rr=R*(1-t)**1.15+70*t; P.append((c[0]+rr*math.cos(q),c[1]+rr*math.sin(q)))
        d.line(P,fill=RED if i==4 else NAVY,width=7 if i==4 else 5,joint='curve'); s=30 if i%3 else 40; d.ellipse((p[0]-s,p[1]-s,p[0]+s,p[1]+s),fill=PAPER,outline=NAVY,width=7); d.ellipse((p[0]-s*.42,p[1]-s*.42,p[0]+s*.42,p[1]+s*.42),fill=RED if i==4 else GOLD)
    d.ellipse((c[0]-78,c[1]-78,c[0]+78,c[1]+78),fill=NAVY); d.ellipse((c[0]-46,c[1]-46,c[0]+46,c[1]+46),fill=GOLD)
    for k in(1.14,1.17): d.ellipse((c[0]-R*k,c[1]-R*k,c[0]+R*k,c[1]+R*k),outline=GOLD,width=3)
    x=W+190; y=250; d.rectangle((x,y,x+130,y+12),fill=RED); y+=70; d.text((x,y),'연구회가 하는 일',font=ImageFont.truetype(FN+'NanumMyeongjoBold.ttf',92),fill=NAVY); y+=210; f=ImageFont.truetype(FN+'NanumMyeongjo.ttf',50); g=ImageFont.truetype(FN+'NanumMyeongjoBold.ttf',50)
    for i,s in enumerate(DUTY):
        d.text((x,y),f'{i+1}',font=g,fill=RED); w=''; 
        for q in s.split(' '):
            if d.textlength(w+q,font=f)>W-190-190-80: d.text((x+80,y),w,font=f,fill=INK); y+=74; w=''
            w+=q+' '
        d.text((x+80,y),w,font=f,fill=INK); y+=128
    Z.save(OUT+'nrc_book.jpg',quality=92)
REPORTS=[('AI 확산에 따른|산업구조와|사회제도의 전환','포용적 정책 설계와 대응 전략','협동연구보고서'),('공급망 위기 대응을|위한 국가 전략 및|정책 방향','','협동연구보고서'),('국가시민참여위원회|설치방안 연구','','협동연구보고서'),('통합적 정부업무평가|체계 고도화를 위한|개별평가제도 개선방안','','협동연구보고서'),('규제영향분석|개선방안','비용편익분석을 중심으로','협동연구보고서'),('광복 100주년을 향한|대한민국의 지향 및|미래 전략','','협동연구보고서'),('미래정책|포커스','2026년 12월','Vol.49'),('Global Issue|Brief 2026','특집호','Vol.37')]      # 제목은 연구회 누리집에서 확인한 2026년 발간물. 표지 그림은 창작
def covers():
    """보고서 표지 8종: 실제 발간물 제목 + 창작 도형"""
    W,H=900,1275; Z=Image.new('RGB',(W*4,H*2)); C=[NAVY,(236,228,210),RED,(196,170,124),(20,28,48),(222,214,198),(52,78,126),(120,28,30)]; F=lambda n,s:ImageFont.truetype(FN+n+'.ttf',s)
    for i,(ti,su,kd) in enumerate(REPORTS):
        r=random.Random(i+40); b=C[i]; p=Image.new('RGB',(W*2,H*2),b); d=ImageDraw.Draw(p); w,h=W*2,H*2; dark=sum(b)<420; fg=PAPER if dark else NAVY; ac=GOLD if i!=3 else NAVY; k2=RED if b not in(RED,(120,28,30)) else PAPER
        if i==0:                                                  # 번져 가는 동심원
            for k in range(9): R=110+k*98; d.ellipse((w*.76-R,h*.77-R,w*.76+R,h*.77+R),outline=k2 if k==4 else ac,width=11)
        elif i==1:                                                # 이어진 고리
            for k in range(7): x,y=w*(.14+.12*k),h*(.80-.05*math.sin(k*1.1)); d.ellipse((x-190,y-190,x+190,y+190),outline=RED if k==3 else NAVY,width=30)
        elif i==2:                                                # 둥글게 둘러앉은 자리
            for k in range(26):
                a=2*math.pi*k/26; x,y=w*.5+620*math.cos(a),h*.70+620*math.sin(a); s=52; d.ellipse((x-s,y-s,x+s,y+s),fill=PAPER if k%5 else GOLD)
            d.ellipse((w*.5-250,h*.70-250,w*.5+250,h*.70+250),outline=PAPER,width=12)
        elif i==3:                                                # 높이가 다른 막대
            for k in range(11): v=h*(.10+.30*(k/10)**1.4+.04*r.random()); d.rectangle((w*.09+k*w*.076,h-v,w*.09+k*w*.076+w*.045,h),fill=RED if k==8 else NAVY)
        elif i==4:                                                # 저울처럼 마주 선 부채꼴
            for k in range(30): a=math.pi*k/29; d.line((w/2,h*.95,w/2+800*math.cos(a),h*.95-800*math.sin(a)),fill=RED if k==20 else GOLD,width=9)
        elif i==5:                                                # 겹친 봉우리
            for k,(c,y) in enumerate(((GOLD,.60),(NAVY,.70),(RED,.80),(NAVY,.88))): d.polygon([(0,h)]+[(w*q/60,h*(y-.07*math.sin(q*.13+k*1.9)-.03*math.sin(q*.31+k))) for q in range(61)]+[(w,h)],fill=c)
        elif i==6:
            for a in range(6):
                for c in range(7):
                    if r.random()<.74: x,y=170+a*250,h*.46+c*180; d.rounded_rectangle((x,y,x+205,y+140),18,fill=(NAVY,PAPER,GOLD,(150,40,38))[r.randrange(4)])
        else:
            c=(w*.5,h*.72); R=640
            for k in range(-3,4): q=R*math.cos(k*.42); d.ellipse((c[0]-abs(R*math.sin(k*.5)) if k else c[0]-3,c[1]-R,c[0]+abs(R*math.sin(k*.5)) if k else c[0]+3,c[1]+R),outline=GOLD,width=9); y=c[1]+R*math.sin(k*.42); d.line((c[0]-q,y,c[0]+q,y),fill=GOLD,width=9)
            d.ellipse((c[0]-R,c[1]-R,c[0]+R,c[1]+R),outline=PAPER,width=12)
        x,y=130,150; d.rectangle((x,y,x+150,y+20),fill=k2); y+=74; d.text((x,y),kd+('  2026' if kd.endswith('보고서') else ''),font=F('NanumGothicBold',52),fill=fg); y+=120; s=min(150,int((w-2*x)/max(d.textlength(q,font=F('NanumMyeongjoBold',100)) for q in ti.split('|'))*100))
        for q in ti.split('|'): d.text((x,y),q,font=F('NanumMyeongjoBold',s),fill=fg); y+=int(s*1.32)
        if su: d.text((x,y+26),su,font=F('NanumMyeongjo',72),fill=fg)
        Z.paste(p.resize((W,H),Image.LANCZOS),(i%4*W,i//4*H))
    Z.save(OUT+'nrc_cover.jpg',quality=91)
if __name__=='__main__': stones(); pages(); book(); covers()
