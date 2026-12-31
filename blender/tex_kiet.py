"""KIET 텍스처 생성: python tex_kiet.py [wafer ui twin]  → data/tex/kiet_*"""
import sys,math; sys.path.insert(0,'/srv/campus/blender')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
O='/srv/campus/data/tex/'; rs=np.random.RandomState(7)
def wafer():
    """R: 칩별 난수, G: 회로 결, B: 칩 영역(1)/절단선(0)"""
    S=1536; nx,ny=13,11; a=np.zeros((S,S,3),'f4'); dw,dh=S/nx,S/ny; base=np.full((S,S),.0,'f4')
    die=np.zeros((int(dh),int(dw)),'f4'); H,W=die.shape; die[:]=.35
    for _ in range(26): x,y=rs.randint(0,W-20),rs.randint(0,H-16); w,h=rs.randint(12,46),rs.randint(8,40); q=rs.uniform(.15,1); die[y:y+h,x:x+w]=q; k=rs.randint(3,7); die[y:y+h:k,x:x+w]*=.45
    die[6:26,8:W-8]=np.tile(np.where(np.arange(W-16)%6<3,1,.25),(20,1)); die[H-26:H-6,8:W-8]=np.tile(np.where(np.arange(W-16)%9<4,.9,.2),(20,1))
    for j in range(ny):
        for i in range(nx):
            x,y=int(i*dw),int(j*dh); h=min(H,S-y); w=min(W,S-x); a[y:y+h,x:x+w,0]=rs.rand(); a[y:y+h,x:x+w,1]=die[:h,:w]; a[y:y+h,x:x+w,2]=1; a[y:y+5,x:x+w,2]=.08; a[y:y+h,x:x+5,2]=.08
    yy,xx=np.mgrid[0:S,0:S]; r=np.hypot(xx-S/2,yy-S/2)/(S/2); a[r>.955]=(.5,.6,.25); Image.fromarray((a*255).astype('uint8')).save(O+'kiet_wafer.png')
def glowc(im,k=(6,24),g=(.45,.4)):
    a=np.asarray(im,'f4'); o=a.copy()
    for r,q in zip(k,g): o+=np.asarray(im.filter(ImageFilter.GaussianBlur(r)),'f4')*q
    return Image.fromarray(np.clip(o,0,255).astype('uint8'))
def ui():
    B,A,W_=(40,140,255),(255,160,40),(210,230,250)
    for n in range(3):
        W,H=1280,720; im=Image.new('RGB',(W,H),(3,6,12)); d=ImageDraw.Draw(im)
        for x in range(0,W,40): d.line([(x,0),(x,H)],fill=(10,20,34))
        for y in range(0,H,40): d.line([(0,y),(W,y)],fill=(10,20,34))
        if n==0:                                    # 로봇 관절 토크 곡선 + 원형 게이지
            for k in range(6): p=[(60+i*2,360+k*46-140*math.exp(-((i-60-k*36)/38)**2)-16*math.sin(i*.09+k)) for i in range(360)]; d.line(p,fill=[B,A,(120,200,255),(255,200,110),(70,110,255),W_][k],width=4)
            for k in range(3): cx,cy=980,130+k*225; q=[.82,.64,.91][k]; d.arc([cx-86,cy-86,cx+86,cy+86],135,405,fill=(24,44,70),width=16); d.arc([cx-86,cy-86,cx+86,cy+86],135,135+270*q,fill=[B,A,B][k],width=16); [d.rectangle([1100,cy-60+i*26,1100+int(110*rs.rand()+20),cy-46+i*26],fill=(40,90,150)) for i in range(5)]
        elif n==1:                                  # 웨이퍼 맵
            cx,cy,r=380,360,310
            for i in range(-12,13):
                for j in range(-12,13):
                    x,y=cx+i*25,cy+j*25
                    if math.hypot(x-cx,y-cy)<r-14: v=math.hypot(i-3,j+2)/14+rs.rand()*.25; c=tuple(int(a*(1-v)+b*v) for a,b in zip((60,170,255),(255,130,20))); d.rectangle([x-11,y-11,x+11,y+11],fill=tuple(max(0,min(255,q)) for q in c))
            d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=W_,width=4)
            for k in range(14): h=60+200*math.exp(-((k-6)/3.2)**2)+rs.rand()*30; d.rectangle([800+k*30,330-h,820+k*30,330],fill=A if 4<k<9 else B)
            d.line([(800+i*4,560-90*math.log(1+i)/4.6+rs.rand()*12) for i in range(105)],fill=W_,width=4); d.line([(800+i*4,650-30*math.log(1+i)/4.6+rs.rand()*8) for i in range(105)],fill=A,width=4)
        else:                                       # 공급망 연결도(산키)
            L=[(80,90+k*140) for k in range(4)]; Mi=[(620,130+k*180) for k in range(3)]; Rr=[(1180,100+k*125) for k in range(5)]
            for S,T in((L,Mi),(Mi,Rr)):
                for i,(x0,y0) in enumerate(S):
                    for j,(x1,y1) in enumerate(T):
                        w=int(rs.rand()**2*26)+3; t=np.linspace(0,1,40); e=t*t*(3-2*t); c=tuple(int(a*(1-i/4)+b*i/4) for a,b in zip((34,110,220),(230,130,30))); d.line([(x0+(x1-x0)*a,y0+(y1-y0)*b) for a,b in zip(t,e)],fill=c,width=w)
            for S in(L,Mi,Rr): [d.rectangle([x-9,y-34,x+9,y+34],fill=W_) for x,y in S]
        glowc(im).save(O+f'kiet_ui{n}.png')
def twin():
    """로봇 셀의 디지털 트윈: 실제 장면 메시를 점구름·선으로 투영"""
    import bpy; from mathutils import Vector,Matrix
    import real,interior as I,inst as Q,inst_kiet as K
    bpy.ops.wm.read_factory_settings(use_empty=True); I.mats(); real.mats(); R=Q.room('KIET'); K.mats(); K.metal('kiet_steelb','#9aa1a8',.32); K.metal('kiet_plate','#5b636b',.26); K.metal('kiet_blue','#0f4fd0',.3); K.cell_parts(R); I.animate(8.6); bpy.context.view_layer.update()
    W,H=3840,1020; inv=R.F.inverted(); eye=np.array((K.CX-6.2,K.CY+3.6,2.35)); tgt=np.array((K.CX+.1,K.CY,1.38)); f=tgt-eye; f/=np.linalg.norm(f); rt=np.cross(f,(0,0,1)); rt/=np.linalg.norm(rt); up=np.cross(rt,f); foc=H*1.5
    def pr(P): q=P-eye; z=q@f; return W*.5+q@rt/z*foc,H*.54-q@up/z*foc,z
    acc=np.zeros((H,W,3),'f4'); pts=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render or not len(o.data.polygons) or 'spark' in o.name: continue
        me=o.data; me.calc_loop_triangles(); n=len(me.vertices); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); Mx=np.array(inv@o.matrix_world); v=v@Mx[:3,:3].T+Mx[:3,3]
        t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); A,B,C=v[t[:,0]],v[t[:,1]],v[t[:,2]]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; car='carbody' in o.name; k=int(min(900000,ar.sum()*(24000 if car else (9000 if 'chassis' not in o.name else 2500))))+1; i=rs.choice(len(t),k,p=ar/ar.sum()); a,b=rs.rand(k),rs.rand(k); m=a+b>1; a[m],b[m]=1-a[m],1-b[m]; P=A[i]+(B[i]-A[i])*a[:,None]+(C[i]-A[i])*b[:,None]; pts.append((P,'kiet_rb' in o.name))
        e=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
        # 날카로운 모서리만 선으로
        nr=np.empty(len(me.polygons)*3,'f4'); me.polygons.foreach_get('normal',nr); nr=nr.reshape(-1,3); ed={}; 
        for p in me.polygons:
            for q in p.edge_keys: ed.setdefault(q,[]).append(p.index)
        S=[q for q,l in ed.items() if len(l)<2 or nr[l[0]]@nr[l[1]]<.80]
        if S: S=np.array(S); P0,P1=v[S[:,0]],v[S[:,1]]; k=np.maximum((np.linalg.norm(P1-P0,axis=1)*(300 if 'chassis' not in o.name and 'wheel' not in o.name else 60)).astype(int),1); j=np.repeat(np.arange(len(S)),k); u=rs.rand(len(j)); pts.append((P0[j]+(P1[j]-P0[j])*u[:,None],'kiet_rb' in o.name))
    for P,rb in pts:
        x,y,z=pr(P); ok=(z>.5)&(x>=0)&(x<W-1)&(y>=0)&(y<H-1); x,y,z=x[ok].astype(int),y[ok].astype(int),z[ok]; w=np.clip(1.5-z*.09,.25,1.2); c=np.array((1.,.42,.08) if rb else (.16,.52,1.),'f4')
        for q in range(3): np.add.at(acc[...,q],(y,x),w*c[q])
    a=1-np.exp(-acc*.16); im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
    bg=Image.new('RGB',(W,H),(3,8,18)); d=ImageDraw.Draw(bg)
    for q in np.arange(-14,14.1,.5):                # 바닥 격자
        for A_,B_ in(((K.CX+q,K.CY-14,.3),(K.CX+q,K.CY+14,.3)),((K.CX-14,K.CY+q,.3),(K.CX+14,K.CY+q,.3))):
            P=np.linspace(A_,B_,200); x,y,z=pr(P); g=z>.6; p=[(a,b) for a,b,k in zip(x,y,g) if k]; len(p)>1 and d.line(p,fill=(9,34,74),width=2)
    for r_ in(4.2,4.35,5.2): P=np.array([(K.CX+r_*math.cos(t),K.CY+r_*math.sin(t),.3) for t in np.linspace(0,6.2832,300)]); x,y,z=pr(P); d.line([(a,b) for a,b,k in zip(x,y,z) if k>.6],fill=(20,90,190),width=4)
    # 좌우 데이터: 파형과 막대(글자 없음)
    for s,x0 in((0,150),(1,W-830)):
        for k in range(4):
            y=170+k*200; p=[(x0+i*4,y-44*math.sin(i*.07+k*1.7+s)*math.exp(-((i-70-k*12)/60)**2)-9*math.sin(i*.31+k)) for i in range(170)]; d.line(p,fill=((30,110,220),(210,110,24))[(k+s)%2],width=4); d.line([(x0,y+52),(x0+680,y+52)],fill=(16,50,96),width=2)
            for i in range(34): h=rs.rand()*34+4; d.rectangle([x0+i*20,y+92-h,x0+i*20+9,y+92],fill=(18,64,130) if (i+k)%7 else (190,96,20))
    a=np.asarray(glowc(bg,(5,20),(.8,.6)),'f4')+np.asarray(glowc(im,(4,18,60),(.4,.35,.4)),'f4'); Image.fromarray(np.clip(a,0,255).astype('uint8')).save(O+'kiet_twin.jpg',quality=93)
if __name__=='__main__':
    for k in sys.argv[1:] or ['wafer','ui','twin']: globals()[k](); print('ok',k,flush=True)
