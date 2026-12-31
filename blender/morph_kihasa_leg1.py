"""사회서비스(KIHASA_1) → 인구정책(KIHASA_2): 한 집의 벽이 펴져 온 세대의 극장이 되고, 포개진 나이가 종이등처럼 펴져 오른다
집 벽의 창들이 닫히며 벽이 두 끝을 벌리고 뒤로 물러나 완만한 호로 펴진다. 벽에 걸려 있던 둥근 등이 벽을 따라 옆으로 벌어져 연도별 인구 화면이 된다(놋쇠 테가 그대로 화면의 테)
→ 마루가 로봇과 살림을 태운 채 무대처럼 내려가고, 늑골 지붕은 창가로 걷히며 부챗살 천장이 드러난다. 테라조 바닥 두 장이 양쪽에서 미끄러져 와 가운데에서 맞닿는다(소파와 방석은 그 위에 타고 오고, 창벽도 오른쪽 바닥과 한 몸으로 온다)
→ 맞닿은 자리에서 분홍과 초록의 둥근 면이 바닥과 나란히 열리고 그대로 받침돌이 되어 올라온다. 제 너비대로 납작하게 포개진 원판이 아래 나이부터 위로 벌어져 인구 조각이 된다. 천장의 리본이 따라 들어와 조각 위를 감는다
거꾸로: 같은 장을 1.2배로 되돌린다(원판이 접혀 받침돌로 들어가고 바닥이 열려 집이 올라오며 화면이 둥근 등으로 오므라든다)
엔진은 morph2.py: python morph2.py morph_kihasa_leg1 strip"""
from morph2 import *
import inst_kihasa as KH
from morph_kiep_edge import mend,clean
from morph_kihasa_leg0 import vault,uvs,one,stay
K='KIHASA'; I0=1; SEC=2.5; OFF=(17.3,.2); SOFT_EDGE=.05; pi=math.pi; rad=math.radians
CX,CY=27.3,5.9; EX,EY,EA,EB=27.2,5.75,7.35,4.95; RP=5.62
# ================= 벽: 자리 w 0(왼쪽 끝)..1(오른쪽 끝)
HOLE=[(-140,14,.1,1.45),(-92,10,.85,1.35),(-62,10,.85,1.35),(24,13,.1,1.45)]
def _wall():
    A=set(np.linspace(-172,58,170).tolist())
    for c,h,_,_ in HOLE: A={a for a in A if not c-h-.02<a<c+h+.02}|set((c+(h-1e-3)*np.cos(np.linspace(0,pi,25))).tolist())|{c-h-1e-3,c+h+1e-3}
    A=np.array(sorted(A))[::-1]; lo=np.full(len(A),1.2); hi=lo.copy(); mid=lo.copy()
    for c,h,zb,zs in HOLE:
        m=np.abs(A-c)<h; lo[m]=zb; hi[m]=zs+rad(1)*3.5*np.sqrt(np.maximum(h*h-(A[m]-c)**2,0)); n=np.abs(A-c)<h+.01; mid[n]=(zb+zs+rad(h)*3.5)/2; lo[n&~m]=hi[n&~m]=mid[n&~m]
    return A,lo,hi,mid
TH0,LO,HI,ZM=_wall(); NW=len(TH0); WW=(58-TH0)/230.
EW=Keys((.10,0),(.94,1,bez(.44,.34))); LAGW=.31; HO=Keys((.03,1),(.35,0,bez(.42,.74))); HG_=Keys((.36,0),(.92,1,SOFT))
def ew(w,t): return EW(t-LAGW*np.asarray(w,'f8'))
def wall(t):
    """→ 방위(도), 안쪽 반지름, 바깥 반지름, 높이. 왼쪽 끝부터 펴진다"""
    e=ew(WW,t); return TH0+(31.5-129*WW-TH0)*e,3.5+1.87*e,3.67+1.88*e,2.5+.6*HG_(t-LAGW*WW)
def at_w(w,t): e=ew(w,t); a=58-230*np.asarray(w,'f8'); return a+(31.5-129*w-a)*e,3.5+1.87*e
SINK_=Keys((.10,0),(.90,1,bez(.46,.40))); sink=lambda t:-2.15*float(SINK_(t))                      # 마루
# ================= 바닥 두 장: 가운데 선은 보는 쪽에서 방 가운데로
AXD=np.array((.714,-.700)); AXD/=np.linalg.norm(AXD); NR=np.array((AXD[1],-AXD[0]))               # NR=보는 사람의 오른쪽
GMIN=.012; GAP=Keys((.36,10.6),(1.26,0,bez(.40,.36))); gap=lambda t:float(GAP(t))
side=lambda x,y:(x-CX)*NR[0]+(y-CY)*NR[1]
# ================= 천장: 늑골이 창가로 물러난다. 끝벽: 큰 미닫이 벽이 왼쪽에서
TIP=Keys((.03,16.5),(.20,12.7,LIN),(.66,4.0,bez(.38,.86)),(.83,-.2,bez(.14,.80)))
YE=Keys((.26,13.6),(1.08,6.9,bez(.40,.38))); XE=35.16
def dist(p,u,l):
    t=u*SEC; e=C_.eye; p,_,_=mend(p,e); q=C_.hull(p,(18.05,35.9,.3,19.5,-3,3.62)); x,y,z=q[...,0],q[...,1],q[...,2]; k=np.where(z<.02,(e[2]-.02)/np.maximum(e[2]-z,1e-3),1.); fx,fy=e[0]+(x-e[0])*k,e[1]+(y-e[1])*k
    g=gap(t); fl=np.abs(side(fx,fy))-g if g>GMIN else np.full(x.shape,9.); va=vault(y-.1,z)-float(TIP(t)) if t<.83 else np.full(x.shape,9.)
    ae=math.atan2(float(YE(t))-e[1],XE-e[0]); wa=(np.arctan2(p[...,1]-e[1],p[...,0]-e[0])-ae)*np.hypot(p[...,0]-e[0],p[...,1]-e[1]) if t<1.08 else np.full(x.shape,9.)
    r=np.hypot(p[...,0]-CX,p[...,1]-CY); th,ri,ro,H_=wall(t); a=(np.degrees(np.arctan2(p[...,1]-CY,p[...,0]-CX))+176.)%360.-176.; rw=np.interp(a,th[::-1],ri[::-1]); hw=np.interp(a,th[::-1],H_[::-1]); on=(r>rw-.14)&(r<rw+.24)&(p[...,2]<hw+.05)&(p[...,2]>.03)&(a<th[0]+1.5)&(a>th[-1]-1.5); wk=(t-.70)/.30; wl=np.full(x.shape,np.clip(wk*2-1,-1,1)*SOFT_EDGE if 0<wk<1 else (9. if wk>0 else -9.))
    win=(y<.95)&(z>.13)&(z<=2.62)&(x<34.4); wd=np.abs(side(x,y))-g if g>GMIN else np.full(x.shape,9.); top=(z>3.02)|(z>2.62)&(x<34.4); va=np.where((y<2.4)&(x<34.4),np.maximum(va,wd),va); end=(p[...,0]>34.5)&(p[...,2]>.05)&(y>6.2)
    return np.where(on,wl,np.where(end,np.where(z>3.04,va,wa),np.where(top,va,np.where(win,wd,fl))))
# ================= 준비
def pit(C,o,mt):
    """o 의 재질에 마루 모양의 구멍을 낸다: 값 pit=크기(0 이면 없음). 뒤쪽은 물러난 벽이 바닥에 걸치지 않게 벽 바깥까지 넓힌다"""
    A_=C.inv@o.matrix_world
    for m in C.own([o],mt).values():
        T=m.node_tree; N=NT(T); X=N.math; i,src=surf_in(T); q=N.n('ShaderNodeTexCoord').outputs['Object']; had=any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze') for n in T.nodes); k=C.knob(N,'pit',1e-3)
        x,y=(X('ADD',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q,i1=tuple(A_[j][:3])).outputs['Value'],A_[j][3]) for j in(0,1)); w=lambda v,c,r:X('POWER',X('DIVIDE',X('SUBTRACT',v,c),X('MULTIPLY',k,r)),2.); inn=X('LESS_THAN',X('ADD',w(x,EX,EA),w(y,EY,EB)),1.); bk=X('MULTIPLY',X('MULTIPLY',X('LESS_THAN',X('ADD',w(x,CX,RP),w(y,CY,RP)),1.),X('LESS_THAN',y,CY)),X('GREATER_THAN',x,CX-.74)); a=X('SUBTRACT',1.,X('MAXIMUM',inn,bk)); T.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); had and aov(T,a)
def blendmat(C,a,b,new,k):
    """재질 a 가 b 로 바뀐다(값 k). 둘 다 plaster 나 pbr"""
    m=M[a].copy(); m.name=new; N,p=nt(m); q=C.knob(N,k,0.); bc=p.inputs['Base Color']; N.t.links.new(N.mix(q,bc.links[0].from_socket if bc.links else tuple(bc.default_value),b),bc); return m
G={}
def setup(C):
    global C_; C_=C; G.clear(); D=bpy.data.objects; rA=lambda c:np.hypot(c[:,0]-CX,c[:,1]-CY); EL=lambda x,y,k=1.:((x-EX)/EA)**2+((y-EY)/EB)**2<k
    # ---- 벽
    G['home']=C.find('kh_home','kh_hled',room=1-1); C.only(G['home'],'A'); print('집 벽',[o.name for o in G['home']])
    pk=blendmat(C,'kh_pink',tuple(hexc('#c9847a')),'mo_wi','wk'); pl=blendmat(C,'kh_sage',tuple(hexc('#efe7da')),'mo_wo','wk'); ok_=blendmat(C,'kh_oak',tuple(hexc('#dcb88a')),'mo_we','wk')
    G['w']={k:C.grid(f'mo_w{k}',2,NW,m) for k,m in(('i0',pk),('i1',pk),('o0',pl),('o1',pl),('s0',ok_),('s1',ok_),('t',ok_))}; G['cap']=[C.grid(f'mo_wc{k}',2,2,ok_) for k in(0,1)]; G['hl']=one(C.tubes('mo_hled',1,NW,M['kh_ledp'],seg=8,light='glow'))
    # ---- 둥근 등 → 인구 화면
    G['moon']=C.find('kh_moon',room=0); C.only(G['moon'],'A'); m=newmat('mo_scr','#ffffff',.5); N,p=nt(m); at=lambda n:N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':n}).outputs['Fac']; q=at('q'); im=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeCombineXYZ',i0=at('tu'),i1=at('tv')).outputs[0]); im.image=bpy.data.images.load(I.TX+'kihasa_lexis.jpg',check_existing=True)
    c=N.ramp(at('ro'),[(0,'#ffe9bf'),(.45,'#ffc07e'),(.8,'#ff8265'),(1,'#ea5f6c')]); N.t.links.new(N.mix(q,c,im.outputs[0]),p.inputs['Emission Color']); N.t.links.new(N.math('ADD',.5,N.math('MULTIPLY',q,.75)),p.inputs['Emission Strength']); N.t.links.new(N.mix(q,(1,1,1,1),hexc('#050505')),p.inputs['Base Color']); N.t.links.new(N.math('SUBTRACT',.5,N.math('MULTIPLY',q,.28)),p.inputs['Roughness'])
    G['scr']=C.grid('mo_scr',30,240,m,wrap=True,light='glow',attrs=('q','ro','tu','tv')); G['sr']=one(C.tubes('mo_scrr',1,241,M['kh_brass'],seg=12))
    G['glow']=[o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='AREA' and np.hypot(*(C.center(o)[:2]-np.array((CX+3.2*math.cos(rad(-20)),CY+3.2*math.sin(rad(-20))))))<.15 and abs(C.center(o)[2]-1.75)<.1]; C.only(G['glow'],'A'); print('등 뒤 빛',len(G['glow']))
    G['late']=C.find('kh_apse','kh_lexw','kh_lexr',room=1); stay(C,G['late']); C.only(G['late']+[D['kh_mark']],'B'); print('극장 벽',[o.name for o in G['late']])
    # ---- 벽에 걸린 그림은 벽 속으로
    pic=C.split('kh2s','mo_pic',where=lambda c:(np.abs(rA(c)-3.44)<.06)&(c[:,2]>1.)&(c[:,2]<2.2)&(c[:,1]>5.4)&(c[:,0]>30.),whole=True); C.only([pic],'A'); a=rad(5); C.act([pic],pos=[(.02,(0,0,0)),(.24,(.16*math.cos(a),.16*math.sin(a),0),SOFT)],show=(None,.26))
    # ---- 매달린 것은 천장으로: 등, 레일, 리프트
    up=[C.split('kh2s','mo_up',where=lambda c:c[:,2]>1.90),C.split('kh2g','mo_upg',where=lambda c:(c[:,2]>1.9)&(c[:,2]<2.3)&(c[:,1]<9.))]; sl=[D['kh_sprd'],D['kh_sling']]+[o for o in C.find('kh_rail_g','kh_rail_m',room=0)]; up+=[o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='SPOT' and 1.9<C.center(o)[2]<2.1 and 18<C.center(o)[0]<27 and C.center(o)[1]<9.]; print('등',len(up)); C.only(up+sl,'A'); C.act(up+sl,pos=[(0,0),(.62,2.35,bez(.42,.7))])
    # ---- 마루와 그 위의 살림
    dk=[D['kh_deck']]+[C.split('kh2s','mo_dks',where=lambda c:(c[:,2]<1.5)&(c[:,1]<10.8)),C.split('kh2g','mo_dkg',where=lambda c:(c[:,2]<1.0)&(c[:,1]<10.8)),C.split('kh2','mo_counter',where=(18.9,24.3,.70,1.36,.05,1.0))]; no=('RB_','D_','cm','kh2','mo_','i_kh_ribw','kh_ribw','kh_home','kh_hled','kh_dled','kh_inl','kh_inb','kh_moon','kh_rail_','kh_sprd','kh_sling','kh_ceil','kh_life','kh_ll','led_','kh_rug3','kh_drv')
    for o in bpy.data.objects:
        if o.type in('EMPTY','MESH') and o not in dk and o not in C.clones and not o.name.startswith(no):
            b=C.bounds(o); x,y=(b[:,0].min()+b[:,0].max())/2,(b[:,1].min()+b[:,1].max())/2
            if 18.2<x<35.8 and .3<y<10.8 and b[:,2].max()<2.4 and(EL(x,y,1.02) or x<24.5 and y<5): dk.append(o)
    rb=[o for o in D if o.name.startswith('kh_robot_')]; h=KH.HOME[2]; C.act([o for o in rb if o.name.startswith('kh_robot_head')],rot=[(0,0),(.26,-20,SOFT)],axis=(math.cos(h),math.sin(h),0),pivot=(KH.HOME[0],KH.HOME[1],1.15)); dk=list(dict.fromkeys(o for o in dk+rb if o)); C.only(dk,'A'); C.act(dk,pos=sink); G['deck']=dk; print('마루',len(dk),sorted({o.name.split('.')[0] for o in dk}))
    pit(C,D['RB_floor'],'kh_floor'); pit(C,D['D_OPEN2'],None); G['pit']=C.grid('mo_pit',2,200,M['kh_oak'],wrap=True,layer='A'); G['pitb']=C.grid('mo_pitb',2,200,M['r_dark'],wrap=True,layer='A')
    # ---- 왼쪽 거실: 벽 뒤로
    lo=[o for o in bpy.data.objects if o.type in('EMPTY','MESH') and o not in dk and o not in C.clones and not o.name.startswith(no[:-2]) and (lambda c:math.hypot(c[0]-33.6,c[1]-8.0)<1.75 and c[2]<1.4)(C.center(o))]+[o for o in(C.split('kh2s','mo_ltab',where=(33.9,34.7,7.8,8.6,None,1.)),) if o]
    pt=[o for o in bpy.data.objects if o.type in('EMPTY','MESH') and o not in C.clones and not o.name.startswith(no) and math.hypot(C.center(o)[0]-35.2,C.center(o)[1]-10.9)<.6]; C.only(lo+pt,'A'); C.act(lo,pos=[(.04,(0,0,0)),(.74,(1.0,-4.7,0),bez(.42,.45))]); C.act(pt,pos=[(.02,(0,0,0)),(.30,(-.9,-.5,0),bez(.5,.9)),(.92,(-1.0,-5.8,0),bez(.2,.45))]); print('거실',[o.name for o in lo],[o.name for o in pt])
    # ---- 끝벽의 서가: 큰 미닫이 벽과 함께 왼쪽에서
    sh=[o for o in bpy.data.objects if o.type in('EMPTY','MESH') and o not in C.clones and not o.name.startswith(('RB_','D_','cm','kh3','mo_','kh_pot')) and C.center(o)[0]>52.0 and C.center(o)[0]<52.6 and C.center(o)[1]<12.5]+[C.split(n,'mo_shf'+n,where=(51.9,52.7,8.5,12.,None,None)) for n in('kh3s','kh3g')]; C.act(sh,pos=lambda t:(0,float(YE(t))-6.9,0)); stay(C,sh); C.only(sh,'B'); print('서가',len(sh)); b=MB(); b.b(XE-.04,XE+.05,-.02,.05,.02,3.08,M['kh_brass']); G['jamb']=C.put(b,'mo_jamb'); b=MB(); b.b(-.045,.045,.30,.60,0,2.98,M['kh_oak']); G['post']=C.put(b,'mo_post')
    # ---- 천장
    G['edge']=C.split('kh2','mo_edge',where=lambda c:(c[:,1]>10.69)&(c[:,1]<10.79)&(c[:,2]>3.0)); C.only([G['edge']],'A')
    src=next(o for o in D if o.name.startswith('p_kh_ribw')); me=src.data.copy(); n=len(me.vertices); v=get(me.vertices,'co',n,3,'f4'); uv=me.uv_layers.new(name='UVMap'); s=vault(v[:,1],v[:,2]+.02); li=get(me.loops,'vertex_index',len(me.loops),1,'i4'); uv.data.foreach_set('uv',np.stack([s[li],0*s[li]],-1).astype('f4').ravel()); G['ribe']=C.find('i_kh_ribw'); ribs=[]
    for e in G['ribe']: o=src.copy(); o.data=me; o.name='mo_rib'; bpy.context.scene.collection.objects.link(o); o.matrix_world=e.matrix_world.copy(); o.hide_render=False; ribs.append(o)
    bpy.context.view_layer.update(); C.own(ribs[:1]); [setattr(o,'data',ribs[0].data) for o in ribs]; C.cut(ribs[:1],'rib','u'); [setattr(o,'data',ribs[0].data) for o in ribs]; [C.clones.add(o) for o in ribs]; C.only(ribs,'A'); C.only(G['ribe'],'A')
    T_=np.linspace(.03,.83,300); S_=np.array([float(TIP(q)) for q in T_])[::-1]; when=lambda y:float(np.interp(1.75+1.45*pi/2+y-2.17,S_,T_[::-1])); fin=C.find('kh_fin',room=1); stay(C,fin); C.only(fin,'B'); C.act(fin,pos=[(0,.13),(.34,0,SOFT)],each=True,lag=lambda c:when(max(c[1]-.2,2.2))+.02)
    # ---- 다음 방의 바닥: 상감과 고리는 두 장에 나뉘어 타고 온다
    Z3=lambda c:np.hypot(c[:,0]-44.6,c[:,1]-6.1); sr=lambda c:side(c[:,0]-OFF[0],c[:,1]-OFF[1])>0; il=C.find('kh_inl','kh_inb',room=1)+[C.split('kh3s','mo_ring',where=lambda c:(Z3(c)>1.8)&(Z3(c)<3.7)&(c[:,2]<.03)),C.split('kh3g','mo_ringg',where=lambda c:(Z3(c)>3.5)&(Z3(c)<3.8)&(c[:,2]<.03))]; R_=[]; L_=[]
    for o in il:
        q=C.split(o,'mo_r_'+o.name,where=sr); q and R_.append(q); len(o.data.polygons) and L_.append(o)
    sf=[o for o in C.find('kh_sof',room=1)]+[C.split('kh3s','mo_tab',where=(39.0,39.7,8.6,9.3,None,1.))]+[o for o in bpy.data.objects if o.type=='EMPTY' and o.name.startswith('i_part') and math.hypot(C.center(o)[0]-39.35,C.center(o)[1]-8.95)<.5]; pf=C.find('kh_pouf',room=1); stay(C,R_+L_+sf+pf); C.only(R_+L_+sf+pf,'B')
    C.act(R_,pos=lambda t:(*(NR*gap(t)),0)); C.act(L_,pos=lambda t:(*(-NR*gap(t)),0)); C.act(sf,pos=lambda t:(*(NR*gap(t-.05)),0)); [C.act([o],pos=lambda t,k=k:(-1.45*gap(t-.20-.07*k),0,0)) for k,o in enumerate(sorted(pf,key=lambda o:C.center(o)[0]))]; print('바닥',len(L_),len(R_),'소파',len(sf),len(pf))
    G['lip']=[C.grid(f'mo_lip{k}',4,2,M['kh_marb'],layer='A') for k in(0,1)]; G['lipb']=C.tubes('mo_lipb',2,2,M['kh_brass'],layer='AB')
    # ---- 계단석과 받침돌은 바닥에서 올라온다
    t1=C.find('kh_t1',room=1)+[C.split('kh3s','mo_minis',where=lambda c:(np.abs(Z3(c)-4.94)<.25)&(c[:,2]>.5)&(c[:,2]<1.3)),C.split('kh3g','mo_minig',where=lambda c:(np.abs(Z3(c)-4.94)<.25)&(c[:,2]>.5)&(c[:,2]<1.3))]; tl=C.find('kh_tl',room=1); hi_=[o for o in tl if C.bounds(o)[:,2].max()>.2]; t2=C.find('kh_t2','kh_cush',room=1)+hi_+[o for o in tl if o not in hi_]; stay(C,t1+t2); C.only(t1+t2,'B'); pv=(44.6,6.1,0)
    C.act(t1,pos=[(1.20,-1.12),(1.74,0,bez(.32,.32))],show=(1.20,None)); C.act(t2,pos=[(1.28,-.36),(1.84,0,bez(.32,.32))],show=(1.28,None)); print('계단',len(t1),len(t2))
    ped=[C.split('kh3s','mo_ped',where=lambda c:(Z3(c)<1.03)&(c[:,2]<.46),mat=('kh_marb','kh_brass')),C.split('kh3g','mo_pedg',where=lambda c:(Z3(c)<1.08)&(c[:,2]<.06),mat='kh_ledp')]; C.only(ped,'B'); G['pedz']=Keys((1.33,-.415),(1.72,0,bez(.36,.30))); C.act(ped,pos=lambda t:float(G['pedz'](t)),size=lambda t:(float(IRIS(t)),float(IRIS(t)),1.),pivot=pv,show=(T_IR,None))
    G['pole']=[C.split('kh3s','mo_rods',where=lambda c:(Z3(c)<.3)&(c[:,2]>.39),mat='kh_brass'),C.split('kh3g','mo_core',where=lambda c:(Z3(c)<.05)&(c[:,2]>.44),mat='kh_led')]; C.only(G['pole'],'B'); C.cut([o for o in G['pole'] if o],'pole','z')
    P=[o for o in bpy.data.objects if o.name.startswith('kh_pop')]; C.only(P,'B'); G['pop']=[]
    for o in P: b=C.bounds(o); z=b[:,2].min(); k=round((z-.56)/((3.2-.56)/51)); r=float(np.ptp(b[:,:2],0).max())/2; G['pop'].append((o,k,z,r))
    print('원판',len(P),max(k for _,k,_,_ in G['pop']))
    # ---- 리본: 통로 쪽에서 따라 들어와 감긴다
    lg,lm=(next(o for o in D if o.name.startswith(n)) for n in('kh_life3_g','kh_life3_m')); n=len(lm.data.vertices); i=np.arange(n)//8; u=.45-.45*i/(n//8); q=lm.data.uv_layers.new(name='UVMap'); li=get(lm.data.loops,'vertex_index',len(lm.data.loops),1,'i4'); q.data.foreach_set('uv',np.stack([u[li],0*u[li]],-1).astype('f4').ravel()); stay(C,[lg,lm]); C.only([lg,lm],'B'); C.cut([lg,lm],'rbn','u',over=True)
    hg=C.pieces('kh3s','mo_hang',where=lambda c:(c[:,2]>2.8)&(c[:,1]<14.),mat='kh_chr',whole=True); C.only(hg,'B'); C.act(hg,pos=[(1.70,.95),(2.10,0,SOFT)],show=(1.70,None)); print('줄',len(hg))
AP=Keys((.16,0),(1.20,1,bez(.42,.36))); QK=Keys((.14,-.32),(.70,1.32,SOFT)); RIB=Keys((1.12,.46),(2.16,-.01,bez(.35,.40)))
T_IR=1.15; IRIS=Keys((T_IR,.01),(1.44,1,bez(.34,.34)))                                                # 두 장이 맞닿은 자리에서 받침돌의 둥근 윗면이 바닥과 나란히 열린다
FLAT=.008; POP=1.48; POPD=.46; POPL=.0082                                                                   # FLAT=접혔을 때의 간격(다 편 것의 몫). 원판이 벌어지기 시작하는 때, 한 층이 벌어지는 초, 층마다 늦는 초
def pose(C,u):
    t=C.t; done=t>1.27
    # 벽
    C.show(G['home']+G['moon'],False); C.show(G['late'],done); th,ri,ro,H_=wall(t); ho=float(HO(t)); dz=sink(t); zb=0. if done else min(dz,0.)-.0; q=np.radians(th); c=lambda r,z:np.stack([CX+r*np.cos(q),CY+r*np.sin(q),np.broadcast_to(z,q.shape)],-1); lo,hi=ZM+(LO-ZM)*ho,ZM+(HI-ZM)*ho; W=G['w']
    if done: [g.set(None) for g in(*W.values(),*G['cap'],G['hl'],G['scr'],G['sr'])]
    else:
        W['i0'].set(np.stack([c(ri,zb),c(ri,lo)])); W['i1'].set(np.stack([c(ri,hi),c(ri,H_)])); W['o0'].set(np.stack([c(ro,lo),c(ro,zb)])); W['o1'].set(np.stack([c(ro,H_),c(ro,hi)])); [W[k].set(np.stack([c(ri,z),c(ro,z)]) if ho>.004 else None) for k,z in(('s0',lo),('s1',hi))]; W['t'].set(np.stack([c(ri,H_),c(ro,H_)])); C.turn(wk=float(S(.35,.98,t)))
        for g,j in zip(G['cap'],(0,-1)): f=lambda r,z:(CX+r[j]*math.cos(q[j]),CY+r[j]*math.sin(q[j]),z); g.set(np.array([[f(ri,zb),f(ro,zb)],[f(ri,H_[j]),f(ro,H_[j])]]))
        G['hl'].set(c((ri+ro)/2,H_+.008)[None],.011)
        # 등 → 화면
        k=float(AP(t)); f=np.linspace(0,2*pi,241); n=2+30*k**5; sp=lambda v:np.sign(v)*np.abs(v)**(2/n); w0=78/230.; wc=w0+(.5-w0)*k; hw=.063+(.4884-.063)*k; hz=.86+.12*k; zc=1.72+.28*k; rho=np.linspace(0,1,30)[:,None]; bx,bz=(hw*sp(np.cos(f)))[None,:240],(hz*sp(np.sin(f)))[None,:240]
        wx=np.clip(wc-rho*bx,.0078,.9922); Z=zc+rho*bz; A,rs=at_w(wx,t); A,rs=np.radians(A),rs-.10+.05*k; ac,rc=at_w(wc,t); am,rc=rad(float(ac)),float(rc)-.10+.05*k; T_=(A-am)*rc; flat=1-float(S(.0,.04,k)); cur=np.stack([CX+rs*np.cos(A),CY+rs*np.sin(A),Z],-1); pla=np.stack([CX+rc*math.cos(am)-T_*math.sin(am),CY+rc*math.sin(am)+T_*math.cos(am),Z],-1); P=cur+(pla-cur)*flat
        tf=31.5-129*wx; G['scr'].set(P,q=S(-.30,.30,float(QK(t))-rho*np.ones((1,240))),ro=np.broadcast_to(rho,(30,240)),tu=(30-tf)/126,tv=(Z-1.02)/1.96)
        E=np.concatenate([P[-1],P[-1:,0]]); G['sr'].set(E[None],.028-.012*k); L_=G['glow']; dr=float(at_w(w0,t)[1])-3.5; da=rad(float(at_w(w0,t)[0])+20); [C.move([o],TR((CX,CY,0))@Matrix.Rotation(da,4,'Z')@TR((dr*math.cos(rad(-20)),dr*math.sin(rad(-20)),0))@TR((-CX,-CY,0))) for o in L_]
    C.show([bpy.data.objects['kh_mark']],t>2.05)
    # 구덩이
    if 0<t<1.6: C.turn(pit=1.); v=np.linspace(0,2*pi,200,endpoint=False); r=np.stack([EX+(EA-.002)*np.cos(v),EY+(EB-.002)*np.sin(v)],-1); c_=np.array((CX,CY)); q_=r-c_; n_=np.linalg.norm(q_,axis=1); r=np.where(((q_[:,1]<0)&(q_[:,0]>-.72)&(n_<RP))[:,None],c_+q_/n_[:,None]*(RP-.002),r); G['pit'].set(np.stack([np.c_[r,np.full(200,.020)],np.c_[r,np.full(200,-2.3)]])); G['pitb'].set(np.stack([np.c_[r,np.full(200,-2.29)],np.broadcast_to((EX,EY,-2.29),(200,3))]))
    else: C.turn(pit=1e-3); G['pit'].set(None); G['pitb'].set(None)
    # 바닥 두 장의 앞날
    g=gap(t)
    C.move([G['post']],TR((CX+(g-(.46-CY)*NR[1])/NR[0],0 if .36<t and g>4.2 else -60,0)))
    if .36<t and g>GMIN:
        for k,sd in((0,-1),(1,1)): a,b=(np.array((CX,CY))+sd*g*NR+AXD*v for v in(-14.,9.)); G['lip'][k].set(np.array([[(*(a+NR*sd*d),z),(*(b+NR*sd*d),z)] for d,z in((.0,.021),(.0,-.08),(.0,-.08),(.6,-.08))]))
        G['lipb'].set(np.array([[(*(np.array((CX,CY))+sd*(g+.012)*NR+AXD*v),.016) for v in(-14.,9.)] for sd in(-1,1)]),.012)
    else: [x.set(None) for x in(*G['lip'],G['lipb'])]
    # 천장, 끝벽
    C.show(G['ribe'],False); v=float(TIP(t)); C.turn(rib=v if v<12.9 else 1e4); a=(v-1.75)/1.45; y=2.17-1.33/math.tan(min(max(a,.3),pi/2)) if v<4.03 else v-(1.75+1.45*pi/2)+2.17; C.show([G['edge']],y>.25); C.move([G['edge']],TR((0,min(y+.1,10.70)-10.70,0))); C.move([G['jamb']],TR((0,float(YE(t)),0)))
    # 원판
    pz=(3.2-.56)/51; zp=float(G['pedz'](t)); H=np.r_[0,np.cumsum(pz*(FLAT+(1-FLAT)*bez(.30,.36)(np.clip((t-POP-POPL*np.arange(51))/POPD,0,1))))]; dn=.019*(1-float(S(POP-.02,POP+.26,t))); C.show([o for o,_,_,_ in G['pop']],t>T_IR); ir=float(IRIS(t))                 # 접힌 원판은 제 너비 그대로 납작하게 포개져 받침돌 위에 나이테처럼 보인다
    for o,k,z,r in G['pop']:
        w=float(SOFT(np.clip((t-POP-.02-POPL*k)/(POPD*1.1),0,1))); r0=min(r,.80); s=(r0+(r-r0)*w)/r*ir; h=H[k]; fl=(H[k+1]-H[k])/pz; bz=.462+(.56-.462)*float(S(0,1,(t-POP)/.4))+zp-dn; C.move([o],TR((44.6,6.1,bz+h))@Matrix.Diagonal((s,s,fl,1))@TR((-44.6,-6.1,-z)))
    C.turn(pole=(.455+H[-1]+.10*float(S(0,1,(t-POP)/.4))+zp-dn if t<POP+POPD+POPL*51 else 1e4) if t>1.24 else -9.,rbn=float(RIB(t)) if t<2.16 else -9.)
