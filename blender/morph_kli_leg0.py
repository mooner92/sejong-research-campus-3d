"""노동연 고용정책 → 사회정책: 위(일자리)와 아래(사람)의 막대가 맞닿고, 그 자리에서 빛의 사람이 걸어 나와 일을 시작한다
  0.0~0.6 막대가 가운데부터 맞닿아 불이 켜지고, 불빛이 오른쪽 끝으로 모인다
  0.5~1.9 오른쪽부터 막대가 위아래로 물러나며 길이 열리고, 사람이 상자를 들고 걸어간다. 눈금판이 사람을 따라 미끄러져 오고, 지난 자리마다 자세가 새겨진다. 작업대 자리의 나무 막대는 키를 맞춰 올라오는 상판을 맞이하고 바닥으로 들어간다
  1.6~2.7 로봇이 펴지고, 첫 로봇이 사람 쪽으로 고개를 숙였다가 자리를 잡는다
  거꾸로(python morph2.py morph_kli_leg0 <명령> back): 사람이 뒷걸음치지 않고 돌아서서 오른쪽으로 걸으며 새겨진 자세를 거두고, 막대가 그 뒤를 닫는다"""
from morph_kli_kit import *
K='KLI'; I0=0; SEC=2.7; OFF=(16.1,0.); SOFT_EDGE=.05; OX=16.1
WALK=Keys((.76,0),(2.14,1,bez(.40,.42))); LEAD=Keys((.40,-3.6),(.92,1.1,bez(.3,.45)))              # 사람의 진행 0..1, 눈금판 앞끝이 사람보다 앞선 거리
WAVE=Keys((.46,-1.1),(.84,3.2,bez(.35,.7)),(1.42,6.7,LIN),(1.92,17.5,bez(.35,.8)))                # 막대가 열리는 물결(보는 눈에서 단 뒤 판에 비춘 자리, m)
FLOOR=Keys((.40,-7.6),(.86,-1.3,LIN),(1.7,3.6,LIN),(2.06,7.,bez(.35,.7)),(2.56,19.5,bez(.3,.8))); CEIL=Keys((.56,.6),(1.0,4.6,LIN),(1.62,10.,LIN),(2.16,17.6,LIN))
SINK0=1.84; LIFT=[(1.58,-.98),(2.06,0,bez(.35,.42))];          # 작업대가 바닥에서 올라와 막대의 키에 닿으면 막대가 물러난다
DONE=2.34; BACK=Keys((0,.05),(2.2,1,bez(.12,.95)))
def seen(C,p):
    """보는 눈에서 p 를 지나는 선이 단 뒤 판(l=-1.5)에 닿는 자리의 f"""
    f,l=C.lane.fl(p); return C.ef+(f-C.ef)*(C.el+1.5)/np.maximum(C.el-l,.3)
def dist(p,u):
    t=u*SEC; p=mend(C_,p); q=behind(C_,p,(p[...,0]>10.)&(p[...,2]>.17)&(p[...,2]<2.6)); f,l=C_.lane.fl(q); return np.where((q[...,2]>2.87)&(q[...,1]<11.1),CEIL(t-.36)-q[...,0],FLOOR(t)-f)
def setup(C):
    global C_; C_=C; C.lane=ln=Lane(OX); C.l2=l2=Lane(); C.ef,C.el=[float(v) for v in ln.fl(np.array([2.15,13.,0]))]; m=KL()
    C.far['A']-={o for o in C.far['A'] if o.type=='EMPTY'}          # 정지 화면은 먼 방의 메시만 빼고 찍어서, 문 너머 끝 방의 나무 두 그루가 보인다. 그대로 두어야 첫 장에서 툭 사라지지 않는다
    # 앞 방
    C.pins=Pins(C); C.disc=[C.split('kli_d_mir',where=(None,None,None,None,None,1.))]+C.find('kli_d_led',room=0); C.only(C.pins.src+C.disc,'A'); p=C.pins; xyz=np.concatenate([p.xy,np.ones((len(p.xy),1))],-1); p.fb=seen(C,xyz); f,_=ln.fl(xyz); p.f=f
    x0,x1,y0,y1=26.55-OX,31.75-OX,8.45,10.05; p.tab=(p.xy[:,0]>x0)&(p.xy[:,0]<x1)&(p.xy[:,1]>y0)&(p.xy[:,1]<y1); p.end=np.where(p.tab,.912,-.04); p.sink=np.clip((f-6.6)/5.4,0,1)*.17;          # 작업대 자리의 막대는 상판보다 조금 높이 멈춰 상판을 품었다가, 상판을 올려놓고 바닥으로 들어간다
    p.hole=np.min([np.hypot(p.xy[:,0]-a+OX,p.xy[:,1]-b) for a,b in m.ROBOT],0)<.17*m.RS
    kiosk=C.find('cons',room=0)+[o for o in C.find('scr',room=0) if C.center(o)[1]<12]; C.act(kiosk,pos=[(1.55,0),(2.02,-1.3,SINK)]); C.act(C.find('i_modern_arm_chair_01','i_side_table_tall_01',room=0),pos=[(.16,(0,0,0)),(.72,(-1.5,-.9,0),HEAVE)])
    # 다음 방에서 떼는 것
    fins=C.pieces('k2','mo_fin',where=(None,None,None,11.2,2.8,None),mat=[f'kli_felt{i}' for i in range(6)]); board=[C.split('k2','mo_board',where=l2.region(-1.3,l2.L+.9,-1.75,-1.3,0,2.93)),C.split('k2g','mo_boardg',where=l2.region(-1.3,l2.L+.9,-1.75,-1.3,0,2.93))]
    tiles=C.split('k2','mo_tiles',where=l2.region(-1.,l2.L+1.,-.6,.6,.1585,.18),whole=True); plat=[C.split('k2','mo_plat',where=l2.region(-1.4,l2.L+1.4,-1.1,1.1,.0,.17)),C.split('k2g','mo_platg',where=l2.region(-1.4,l2.L+1.4,-1.15,1.15,.0,.08))]
    strip=[C.split('k2','mo_strip',where=(19.7,25.1,9.4,10.6,0,.05)),C.split('k2g','mo_stripg',where=(19.7,25.1,9.4,10.6,0,.05))]+C.find('kli_feet')
    hang=[C.split('k2s','mo_hs',where=(None,None,None,11.,2.3,None)),C.split('k2g','mo_hg',where=(None,None,None,11.,2.3,None)),C.split('k2','mo_hk',where=(26.,32.4,8.6,9.95,2.7,2.93))]
    figs=C.pieces('kli_figs','mo_fig',by=lambda c:np.arange(len(c))//(len(c)//6)); C.rb=Robots(C,1); print('천장 판',len(fins),'자세',len(figs),[o and len(o.data.polygons) for o in board+plat+strip+hang+[tiles]],flush=True)
    W_=(26.3,32.1,8.3,10.2,.037,1.6); bench=[C.split(q,'mo_bench_'+q,where=W_) for q in('k2','k2s','k2g')]; things=[o for o in C.objs(26.3,32.1,['i_'],('EMPTY',)) if 8.3<C.center(o)[1]<10.2 and .5<C.center(o)[2]<1.5]; bench=[o for o in bench if o]+things; C.bench=bench; print('작업대',len(bench),flush=True)
    C.act(bench,pos=LIFT)
    C.cut(strip,'foot','x'); C.strip=strip; C.act(strip,pos=[(0,.002),(1,.002)]); C.dup(fins+board+strip+hang+figs+C.rb.all+bench); C.board,C.figs,C.plat=board,figs,plat+[tiles]; C.paths=C.find('kli_paths'); C.only(C.paths+C.plat,'B')          # 끝 장에서 엔진이 되돌려 보이게 하려면 어느 겹의 것인지 적어 두어야 한다
    ct=np.array([C.center(o)[0]-OX for o in fins]); tt=np.linspace(0,SEC,2000); C.act(fins,pos=[(0,.42),(.36,0,bez(.3,.5))],each=True,lag=list(np.interp(ct,CEIL(tt),tt)))
    C.act(hang,pos=[(1.05,.8),(1.75,0,HEAVE)]); C.act([tiles],pos=[(DONE,-.012),(DONE+.12,0,SOFT)]); C.tw=np.interp(U5,WALK(tt),tt)
    # 새로 만드는 것
    w,C.wk,C.wa=shifted('kli_skel','mo_walk',OX); tr,C.pk,C.pa=shifted('kli_trace','mo_trace',OX); C.man=C.tubes('mo_man',27,33,w,seg=12,light='glow'); C.dot=C.tubes('mo_dot',len(MK),9,M['kli_mk'],seg=16,light='glow'); C.line=C.tubes('mo_line',6,91,tr,seg=8,light='glow')
    C.PL=np.array([[joints(ln,i/90)[k] for i in range(91)] for k in('wrL','wrR','head','hpL','knL','elL')]); C.PL=ln.xyz(C.PL)
    n=256; cx,cy=m.C1; ax,ay=m.A1; d=M['kli_blkg'].copy(); d.name='mo_disc'; T=d.node_tree; N=NT(T); p_=T.nodes['Principled BSDF']; k=C.knob(N,'dk'); T.links.new(N.mix(k,hexc('#0c0809'),hexc('#1b1a1b')),p_.inputs['Base Color']); T.links.new(N.math('ADD',.045,N.math('MULTIPLY',k,.705)),p_.inputs['Roughness']); T.links.new(N.math('SUBTRACT',1.,k),p_.inputs['Coat Weight'])
    e=M['kli_leda'].copy(); e.name='mo_rim'; N=NT(e.node_tree); e.node_tree.links.new(N.mix(C.knob(N,'dk'),hexc('#ffb170'),hexc('#ff6a42')),e.node_tree.nodes['Principled BSDF'].inputs['Emission Color'])
    sup=lambda q:ring_pts(m.superell(cx,cy,ax+q,ay+q,512),-143.,n); cap=lambda r:capsule_pts(ln,r,n,-143.); C.E=[(sup(a),cap(b)) for a,b in((.18,1.02),(.02,.92),(.075,.965))]; C.ew=seen(C,np.concatenate([C.E[0][0],np.ones((n,1))],-1)); C.pl=C.grid('mo_disc',PLATE,n,d,wrap=True); C.rim=C.grid('mo_rim',2,n,e,wrap=True,light='glow')
def pose(C,u):
    t=C.t; p=C.pins; ln=C.lane; C.show(p.src+C.disc+C.paths,False)
    # 막대: 맞닿고, 불이 켜지고, 물결을 따라 열린다
    g=p.zu-p.zl; q=np.clip((g-.7)/1.9,0,1); e=HEAVE((t-.01-.15*q)/.33); mid=(p.zu+p.zl)/2; a=p.zu+(mid+.006-p.zu)*e; b=p.zl+(mid-.006-p.zl)*e; W=WAVE(t); s=np.minimum((W-p.fb)/1.7,9); s=np.maximum(s,(FLOOR(t+.22)-p.f)/1.2); o=bez(.42,.55)(np.clip(s,0,1))
    c=S(.86,1.,e); D=Keys((.36,14.),(.72,.6,bez(.3,.6)))(t); lit=c*(1-S(-1.5,1.,p.fb-D))*(1-o)*1.1+c*np.exp(-((p.fb-W-.35)/.55)**2)*s1(.5,.7,t)*.9
    end=np.where(p.hole,.45,p.end); dn=bez(.50,.60)(np.clip((t-SINK0-p.sink)/.24,0,1))*p.tab; low=b+(end-b)*o; p.set(a+(3.33-a)*o,low+(-.04-low)*dn,lit,wd=np.where(p.tab,o,0.))
    C.show(C.bench,t>1.58)
    # 단: 막대가 물러난 데부터 둘레가 오므라들어 사람이 걷는 단이 된다
    if t<DONE:
        k=bez(.35,.45)(np.clip((WAVE(t-.10)-1.2-C.ew)/5.5,0,1))[:,None]; E=[x+(y-x)*k for x,y in C.E]; k=k[:,0]; z=[.2-.04*k,.13-.07*k,np.full(len(k),.021)]; C.pl.set(plate(E[0],E[1],z,E[0].mean(0))); C.rim.set(np.stack([np.concatenate([E[2],(.045-.015*k)[:,None]],-1),np.concatenate([E[2],(.085-.027*k)[:,None]],-1)])); C.turn(dk=float(k.mean()))
    else: C.pl.set(None); C.rim.set(None)
    C.show(C.plat,t>=DONE)
    # 사람
    v=float(WALK(t)); f=float(ln.at(v)); amp=2.0*(1-s1(2.1,2.5,t)); on=.48<t<2.52
    for k_,q_ in zip((*KL().S0,C.wk,C.pk),(*KL().A0,C.wa,C.pa)): k_.outputs[0].default_value=f/ln.L; q_.outputs[0].default_value=amp*.6
    C.wa.outputs[0].default_value=amp; [C.show(o,t>=(C.tw[i]+.02 if i<5 else 2.52)) for i,o in enumerate(C.figs)]
    if on:
        yaw=180.*float(SOFT(np.clip((2.46-t)/.34,0,1))) if C.back else 0.; J=joints(ln,v,True,yaw); P=frame_curves(ln,J,yaw=yaw); zt=P[...,2].min(1); gr=np.clip((t-.48-.16*np.clip((zt-.2)/1.2,0,1))/.16,0,1); C.man.set(P,RR,cut=(0,gr)); x,r=balls(ln.xyz(np.array([J[k_] for k_ in MK])),MR); C.dot.set(x,r*np.clip((t-.48-.16*np.clip((x[:,:1,2]-.2)/1.2,0,1))/.14,0,1))
    else: C.man.set(None); C.dot.set(None)
    C.line.set(C.PL if v>.002 else None,.0062,cut=(0,v)) if t<2.52 else C.line.set(None); t>=2.52 and C.show(C.paths,True)
    fe=f+LEAD(t)-C.lane.L-.6; C.move(C.board,TR((*(ln.d*fe),0))); C.show(C.board,t>.40)
    C.show(C.strip,t>.6); C.turn(foot=19.8+max(0.,ln.xyz([f,0,0])[0]-4.3)*1.25*s1(.6,1.0,t))
    # 로봇
    C.show(C.rb.all,t>1.58); dz=float(Keys(*LIFT)(t)+Keys((1.58,-.80),(2.0,0,bez(.3,.45)))(t))
    for i in range(3):
        a=1.52+.09*i; w=float(HEAVE(np.clip((t-a-.12)/.72,0,1))); q0,qf=C.rb.q0[i],C.rb.fold[i]; q=mixq(qf,q0,w)
        if i==0: q=mixq(mixq(qf,C.rb.take,w),q0,float(SOFT(np.clip((t-2.24)/.44,0,1))))
        C.rb.pose(i,q,dz)
