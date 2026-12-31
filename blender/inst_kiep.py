"""대외경제정책연구원(KIEP) 3층: 세계를 읽는 서재. 국제거시금융 · 무역통상안보 · 세계지역연구. 배치와 사물은 창작"""
from real import *
from tex_kiep import LAND,elev,fbm
W_,B_,E_='kiep_wal','kiep_brass','kiep_em'
# ================= 재질 =================
def wood(name,tex,scale,tint,val=1.,gam=1.5,sat=.82,rough=.62,coat=.12,vert=False):
    """무늬목: 결 대비를 살리고, 세로 부재는 결도 세로로 세운다"""
    m=mat(name,'#ffffff',.5,coat=coat); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=o); X_,Y_,Z_=q.outputs
    v=N.n('ShaderNodeCombineXYZ',i0=Z_,i1=Z_,i2=N.math('ADD',X_,Y_)).outputs[0] if vert else o; mp=N.n('ShaderNodeMapping',Vector=v,Scale=(1/scale,)*3).outputs[0]
    def im(suf,cs): x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.12},Vector=mp); x.image=bpy.data.images.load(f'{PH}tex/{tex}_{suf}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=N.n('ShaderNodeGamma',Color=im('diff','sRGB'),Gamma=gam).outputs[0]; big=N.math('ADD',.72,N.math('MULTIPLY',N.noise(o,.7,3),.56)); c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=N.math('MULTIPLY',big,val*1.25),Color=c).outputs[0]
    N.t.links.new(N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=hexc(tint)).outputs[2],p.inputs['Base Color']); r=N.math('MULTIPLY',im('rough','Non-Color'),rough); N.t.links.new(r,p.inputs['Roughness']); return m
def kmats():
    wood(W_,'smoked_walnut_veneer',2.1,'#8f7058',vert=True); wood('kiep_walh','smoked_walnut_veneer',2.3,'#8f7058'); wood('kiep_wald','walnut_veneer',1.2,'#7b6455',val=.62,gam=1.3); wood('kiep_fig','smoked_walnut_veneer',1.5,'#a07a58',gam=1.7)
    wood('kiep_l0','smoked_walnut_veneer',2.8,'#a37a57',val=1.25,gam=1.55); wood('kiep_l1','smoked_walnut_veneer',2.0,'#d6ab7e',val=1.35,gam=1.35); wood('kiep_l2','walnut_veneer',1.3,'#b38a66',val=1.25,gam=1.5); wood('kiep_l3','oak_veneer_01',1.3,'#efd2a4',val=1.15,gam=1.1)
    pbr('kiep_floor','herringbone_parquet',2.6,rough=.72,bump=.5,tint='#a08f7f',val=.88,sat=.66,coat=.1); pbr('kiep_vel','velour_velvet',.9,sat=0,val=1.25,tint='#123f34',bump=1.2,rough=1.); M['kiep_vel'].node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.22; M['kiep_vel'].node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value=(.3,.6,.5,1)
    pbr('kiep_lea','brown_leather',.6,rough=.8,bump=.6,val=2.2,sat=.95); pbr('kiep_leag','brown_leather',.6,rough=.8,bump=.6,sat=0,val=2.6,tint='#12493b'); pbr('kiep_wall','white_plaster_02',2.4,bump=.25,sat=.15,val=1.7,tint='#25423a'); mat('kiep_ivo','#f0e4cb',.88)
    m=mat(B_,'#c9b07c',.2,1); N,p=nt(m); N.t.links.new(N.math('ADD',.17,N.math('MULTIPLY',N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],3,2),.10)),p.inputs['Roughness'])
    mat('kiep_brz','#8f6a38',.38,1); mat(E_,'#0a2923',.2,coat=.6); mat('kiep_ivy','#efe4cc',.6); mat('kiep_page','#d9c7a0',.85); mat('kiep_blk','#15130f',.4); mat('kiep_led','#ffe3bd',.5,emit=7); mat('kiep_strip','#ffd9a8',.5,emit=6.5); mat('kiep_halo','#ffc46e',.5,emit=26); mat('kiep_bulb','#ffbe6a',.4,emit=5.5); mat('kiep_dot','#ffe2ad',.4,emit=9); mat('kiep_lay','#fff0d8',.6,emit=1.35); mat('kiep_layg','#17705a',.4,emit=.42); mat('kiep_ocu','#ffedd0',.6,emit=2.2)
    m=mat('kiep_shade','#0c6a4b',.12,coat=.6,emit=.38); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=hexc('#19a873'); mat('kiep_cer','#11604c',.12,coat=.6); glass('kiep_glass','#f3faf6',.03,.004,.015)
    # 짙은 녹색 대리석: 흔들린 노이즈 결
    m=mat('kiep_marb','#0c3a2f',.2,coat=.15); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; w=N.n('ShaderNodeTexNoise',Vector=o,Scale=.55,Detail=9,Roughness=.6,Distortion=1.1).outputs[0]; v=N.math('SUBTRACT',1,N.math('MULTIPLY',N.math('ABSOLUTE',N.math('SUBTRACT',w,.5)),26)); v=N.math('POWER',N.math('MAXIMUM',v,0),3); v2=N.n('ShaderNodeTexNoise',Vector=o,Scale=2.6,Detail=9,Roughness=.7,Distortion=2.4).outputs[0]
    c=N.ramp(v2,[(.3,'#0a1a17'),(.55,'#142b26'),(.75,'#253f38')]); N.t.links.new(N.mix(N.math('MULTIPLY',v,.34),c,hexc('#a9c2b2')),p.inputs['Base Color'])
    # 바다(수지): 잔물결
    m=mat('kiep_sea','#042a2c',.05,coat=1); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; h=N.math('ADD',N.noise(o,16,4,.6),N.math('MULTIPLY',N.noise(o,60,3,.6),.35)); N.t.links.new(N.n('ShaderNodeBump',Strength=.32,Distance=.012,Height=h).outputs[0],p.inputs['Normal']); N.t.links.new(N.ramp(N.noise(o,.9,3),[(.3,'#03201f'),(.7,'#0a4a45')]),p.inputs['Base Color'])
    pbr('kiep_yard','brushed_concrete',1.6,rough=.9,bump=.5,val=.62,sat=.2); mat('kiep_line','#e8dcb6',.6); mat('kiep_crn','#e9e6db',.35,coat=.3); mat('kiep_crg','#0f5b49',.35,coat=.3); mat('kiep_hul','#0b2b2a',.28,coat=.5); mat('kiep_boot','#7d241a',.4); mat('kiep_hul2','#5e1f1b',.3,coat=.4)
    for i,c in enumerate(['#8c2f22','#1f4468','#1d5a47','#c58a2b','#b9b5aa','#17695f','#b5562a','#44494d','#6d2a35','#d8d2c2']):      # 컨테이너: 골판 범프
        m=mat(f'kiep_ct{i}',c,.5); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); s=N.math('SINE',N.math('MULTIPLY',N.math('ADD',q.outputs[0],q.outputs[1]),900)); N.t.links.new(N.n('ShaderNodeBump',Strength=.35,Distance=.002,Height=s).outputs[0],p.inputs['Normal'])
        o=N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],7,2); N.t.links.new(N.n('ShaderNodeHueSaturation',Value=N.math('ADD',.62,N.math('MULTIPLY',o,.8)),Color=hexc(c)).outputs[0],p.inputs['Base Color'])
    for i,c in enumerate(['#5b1a18','#123f33','#16263f','#7a4a22','#1d1a17','#b99a63','#8c5a2a','#30463a','#6b2430','#d2c19a','#2a4a5a','#93702f']): mat(f'kiep_bk{i}',c,.48,spec=.4)
    mat('kiep_gold','#d2ad69',.3,1); mat('kiep_cov0','#185845',.42,coat=.25); mat('kiep_cov1','#742a23',.42,coat=.25)
    # 흐르는 빛 두 갈래: 금빛(교역) · 옥빛(자본)
    for k,st in(('kiep_fgold',[(0,'#ff9a34'),(.4,'#ffc870'),(.75,'#ffe9bd'),(1,'#ffb347')]),('kiep_fjade',[(0,'#18d9a0'),(.45,'#7dffd0'),(.8,'#e8fff2'),(1,'#2fe0b0')])):
        m=M['flow'].copy(); m.name=k; M[k]=m; m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].links[0].from_node.inputs[0].default_value=.8; r=[n for n in m.node_tree.nodes if n.type=='VALTORGB'][0].color_ramp.elements
        for e,(p_,c) in zip(r,st): e.position=p_; e.color=hexc(c)
    for k in('kiep_fgold','kiep_fjade'):
        for q,w in(('l',.27),('a',.55)): m=M[k].copy(); m.name=k+q; M[k+q]=m; N,p=nt(m); e=p.inputs['Emission Strength'].links[0].from_socket; N.t.links.new(N.math('MULTIPLY',e,w),p.inputs['Emission Strength'])      # l: 뱃길, a: 배 앞을 가로지르는 무역의 호(배보다 튀지 않게)
    for k,src,e in(('kiep_agold','kiep_fgold',.50),('kiep_ajade','kiep_fjade',.40)):      # 흐르지 않고 은은하게 깔린 갈래(움직이는 빛 한 줄기가 도드라지게)
        m=M[src].copy(); m.name=k; M[k]=m; N,p=nt(m); [N.t.links.remove(l) for l in list(p.inputs['Emission Strength'].links)]; p.inputs['Emission Strength'].default_value=e
    for k,src in(('kiep_dotm','kiep_dot'),('kiep_bulbm','kiep_bulb')): m=M[src].copy(); m.name=k; M[k]=m; m.cycles.emission_sampling='NONE'      # 움직이는 작은 등: 눈에는 빛나지만 방을 비추는 조명으로는 세지 않는다(방의 빛과 잡티가 장마다 그대로)
    m=mat('kiep_globe','#ffffff',.42,coat=.25); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); im=N.n('ShaderNodeTexEnvironment',Vector=N.n('ShaderNodeCombineXYZ',i0=q.outputs[0],i1=N.math('MULTIPLY',q.outputs[1],-1),i2=q.outputs[2]).outputs[0]); im.image=bpy.data.images.load(I.TX+'kiep_globe.jpg',check_existing=True); N.t.links.new(im.outputs[0],p.inputs['Base Color']); N.t.links.new(im.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.2
    m=mat('kiep_chart','#ffffff',.75); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+'kiep_chart.jpg',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Base Color'])
    m=mat('kiep_wafer','#8a8f98',.08,1); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Thin Film Thickness'].default_value=420; p.inputs['Thin Film IOR'].default_value=1.7
    for k,c in(('kiep_cu','#c8693c'),('kiep_steel','#b9bec2')): mat(k,c,.25,1)
    for k,c in(('kiep_x0','#1fa07a'),('kiep_x1','#3b6fd0'),('kiep_x2','#8a4fc0'),('kiep_x3','#e0a63a')): mat(k,c,.06,trans=.55,coat=.6,emit=.12)
# ================= 도구 =================
def cset(R,k,parts,x,y,z=0,rot=0,s=1.):
    """여러 파트(발광 포함)를 묶은 반복 배치. parts=[(함수,bevel,smooth,glow)]"""
    k='kiep_'+k
    if k not in COL:
        c=bpy.data.collections.new('A_'+k)
        for i,(fn,bv,sm,gl) in enumerate(parts):
            b=MB(); fn(b)
            if not b.f: continue
            o=b.obj(f'p_{k}{i}',bv,sm); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
            if gl: o['lg']='glow'
        COL[k]=c
    o=bpy.data.objects.new('i_'+k,None); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4); return o
def flow(R,paths,rad,m,name): o=I.tubes(R.F,paths,rad,M[m],name); o['lg']='glow'; return o
def sheet(R,x,y,z,w,h,rot,mt='kiep_chart'):
    """펼친 해도 한 장: 살짝 말린 가장자리"""
    n=14; v=[];f=[];uv=[]; L=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')
    for i in range(n+1):
        t=i/n; e=max(0,abs(t-.5)-.42)/.08
        for q in(0,1): v.append(tuple(L@Vector(((t-.5)*w,(q-.5)*h,.004+.022*e*e)))); uv.append((t,q))
    f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]; me=bpy.data.meshes.new('kiep_sheet'); me.from_pydata(v,[],f); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for q in f for i in q for c in uv[i]]); me.materials.append(M[mt]); me.shade_smooth(); o=bpy.data.objects.new('kiep_sheet',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F
def arc_box(b,cx,cy,r0,r1,a0,a1,z0,z1,m,n=48):
    """원호 띠(도 단위)"""
    for i in range(n):
        u,w=[math.radians(a0+(a1-a0)*k/n) for k in(i,i+1)]; q=[(cx+r*math.cos(a),cy+r*math.sin(a)) for r,a in((r0,u),(r1,u),(r1,w),(r0,w))]; e=[(0,1,2,3)[::-1],(4,5,6,7),(1,2,6,5),(3,0,4,7)]
        if a1-a0<359.9: e+=[(0,1,5,4)] if i==0 else []; e+=[(2,3,7,6)] if i==n-1 else []
        b.add([(*p,z) for z in(z0,z1) for p in q],e,m)
def tree(R,x,y,s=1.,rot=0):
    s_=R.mb(); s_.lathe((x,y,.02),[(.001,0),(.2,0),(.235,.03),(.29,.3),(.3,.5),(.285,.53),(.27,.5),(.25,.44),(.001,.44)],M['kiep_cer'],48); s_.lathe((x,y,.02),[(.205,.0),(.24,.0),(.246,.03),(.238,.05)],M[B_],48); s_.lathe((x,y,.02),[(.296,.495),(.306,.51),(.296,.528)],M[B_],48); s_.cyl((x,y,.44),.26,.03,M['trunk'],24); R.out(s_,'kiep_pot',0,True)
    for q in('leaves_d','bark_d'): place('pachira_aquatica_01',R.F,x,y,.46,rot,s,only=q,tilt=Matrix.Translation((-4.02,0,0)))
def stack(R,x,y,z,rot=0,seed=0,s=1.):
    def g(b):
        r=R_(seed+40); zz=0
        for i in range(r.randrange(3,6)):
            t=r.uniform(.026,.045); w,d=r.uniform(.2,.26),r.uniform(.15,.19); a=r.uniform(-.25,.25); m=M[f'kiep_bk{r.randrange(12)}']; b.box((0,0,zz+.0015),(w,d,.003),m,a); b.box((0,0,zz+t/2),(w-.008,d-.008,t-.006),M['kiep_page'],a); b.box((0,0,zz+t-.0015),(w,d,.003),m,a); c,q=math.cos(a),math.sin(a); b.box((d/2*q*1,-d/2*c*1,zz+t/2),(w,.004,t),m,a); [b.box((d/2*q+e*w*c,-d/2*c+e*w*q,zz+t/2),(.004,.0065,t*.98),M['kiep_gold'],a) for e in(-.3,.3)]; zz+=t
    return cset(R,f'stack{seed}',[(g,0,False,False)],x,y,z,rot,s)
def laptop(R,x,y,z,rot=0,img='trade'):
    L=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z'); b=MB(L); a=math.radians(-16); b.b(-.165,.165,-.115,.115,.002,.014,M['r_alu']); b.b(-.145,.145,-.02,.095,.014,.0145,M['kiep_blk']); b.b(-.05,.05,-.105,-.035,.014,.0143,M['kiep_steel']); b.box((0,.115+.035,.12),(.33,.007,.222),M['r_alu'],0,(a,'X')); b.box((0,.1455,.121),(.32,.002,.21),M['kiep_blk'],0,(a,'X')); b.obj('kiep_lap',.002)
    I.scr(L@Matrix.Translation((0,.1432,.1215))@Matrix.Rotation(a,4,'X')@Matrix.Rotation(math.pi,4,'Z'),(0,-.0355,0),.306,.196,img,0,0,e=.9,frame_=False)
def lampb(b):       # 녹색 유리갓 서재등
    b.lathe((0,0,0),[(.001,0),(.1,0),(.105,.012),(.09,.022),(.03,.032),(.016,.05),(.013,.3),(.001,.31)],M[B_],36); b.rod((-.11,0,.3),(.11,0,.3),.007,M[B_],12); b.sph((0,0,.36),.014,M[B_],10); b.rod((0,0,.3),(0,0,.36),.006,M[B_],10)
def lamps_(b):
    n=16; P=[]; W=.15
    for j,(x,s) in enumerate(((-W-.012,.78),(-W,1),(W,1),(W+.012,.78))):
        for i in range(n+1): a=math.pi*i/n; P.append((x,.085*s*math.cos(a),.29+.072*s*math.sin(a)))
    b.add(P,[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(3) for i in range(n)],M['kiep_shade'])
def lampe(b): b.rod((-.12,0,.315),(.12,0,.315),.012,M['kiep_bulb'],12)
def lamp(R,x,y,z,rot=0,s=1.): return cset(R,'lamp',[(lampb,0,True,False),(lamps_,0,True,True),(lampe,0,True,True)],x,y,z,rot,s)
# ----------------- 책장 -----------------
BW=1.305
def book(b,x,y,z,w,h,d,m,g,bands):
    b.prism([(x,y+d),(x,y+.009),(x+.14*w,y+.003),(x+.5*w,y),(x+.86*w,y+.003),(x+w,y+.009),(x+w,y+d)],z,z+h,m,M['kiep_page'])
    for q in bands: b.b(x+.1*w,x+.9*w,y-.0012,y+.006,z+h*q-.0025,z+h*q+.0025,g)
def shelfrow(b,r,x0,x1,z,H,yf,dens=.9):
    x=x0
    while x<x1-.03:
        u=r.random()
        if u<dens:
            m=M[f'kiep_bk{r.choice([0,0,1,1,1,2,3,3,4,5,6,7,8,9,10,11])}']; g=M['kiep_gold']
            if r.random()<.5:                                      # 같은 장정 전집
                n=r.randrange(5,12); w=r.uniform(.028,.046); h=H*r.uniform(.68,.86); d=r.uniform(.17,.22); B=r.choice([(.12,.3,.86),(.1,.16,.72,.9),(.2,.5,.8),(.08,.92)])
                for _ in range(n):
                    if x+w>x1: break
                    book(b,x,yf,z,w*.965,h,d,m,g,B); x+=w
            else:
                for _ in range(r.randrange(3,8)):
                    w=r.uniform(.018,.055); h=H*r.uniform(.56,.88)
                    if x+w>x1: break
                    book(b,x,yf+r.uniform(0,.025),z,w*.95,h,r.uniform(.15,.21),M[f'kiep_bk{r.randrange(12)}'],g,r.choice([(.15,.85),(.8,),(.3,.7),()])); x+=w
        elif u<dens+.05 and x+.26<x1:                              # 눕힌 책 더미
            zz=z
            for i in range(r.randrange(3,6)): t=r.uniform(.025,.045); b.box((x+.13,yf+.1,zz+t/2),(r.uniform(.2,.25),.17,t*.97),M[f'kiep_bk{r.randrange(12)}'],r.uniform(-.07,.07)); zz+=t
            x+=.28
        else: x+=r.uniform(.05,.12)
def bayw(b,v,cab=True,open_=False,tall=False):
    """서가 한 칸. 앞면 y=0(-y 를 바라봄), 안쪽 +y. 폭 BW. tall: 가운데 세 단을 터서 큰 지도책을 표지가 보이게 세운다"""
    w=BW/2; m,mh=M[W_],M['kiep_walh']; pw=.062; T=3.44
    for s in(-1,1):
        b.b(s*w,s*(w-pw),.0,.4,.02,T-.36,m)
        for k in range(3): x=s*(w-.012-.019*k); b.b(x-.0055,x+.0055,-.007,.0,.9,2.92,m)
        b.b(s*w,s*(w-pw-.004),-.014,.02,.02,.16,m); b.b(s*w,s*(w-pw-.004),-.014,.02,2.96,3.06,m); b.b(s*w,s*(w-pw-.004),-.016,.02,2.985,2.995,M[B_])
    b.b(-w,w,-.02,.4,3.06,3.12,mh); b.b(-w,w,-.0,.4,3.12,3.32,m); b.b(-w+.1,w-.1,-.012,.0,3.15,3.29,m); b.b(-w,w,-.045,.4,3.32,3.36,mh); b.b(-w,w,-.085,.4,3.36,3.4,mh); b.b(-w,w,-.12,.4,3.4,T,mh); b.b(-w,w,-.124,-.118,3.405,3.417,M[B_])
    if open_: return
    b.b(-w,w,.375,.4,.02,3.1,M['kiep_wald']); b.b(-w,w,-.012,.38,.02,.11,m)
    if cab:
        b.b(-w+pw,w-pw,.012,.38,.11,.76,m); b.b(-w+.0,w-.0,-.035,.38,.78,.825,mh)
        for s in(-1,1):
            x=s*(w-pw)/2; q=(w-pw)/2-.012; b.b(x-q,x+q,-.004,.012,.135,.745,m); b.b(x-q+.06,x+q-.06,-.011,-.004,.2,.68,m); b.sph((s*.035,-.03,.46),.012,M[B_],8); b.rod((s*.035,-.02,.46),(s*.035,0,.46),.005,M[B_],8)
    r=R_(100+v); Z=[.825,1.21,1.62,2.03,2.41,2.76] if cab else [.11,.47,.825,1.21,1.62,2.03,2.41,2.76]; Z+=[3.06]
    for i,(z0,z1) in enumerate(zip(Z,Z[1:])):
        if tall and z0 in(1.62,2.03): continue
        if i: b.b(-w+pw,w-pw,.01,.38,z0-.028,z0,mh); b.b(-w+pw,w-pw,.004,.01,z0-.026,z0-.02,M[B_])
        H=z1-z0-.03
        if tall and z0==1.21: b.b(-w+pw,w-pw,.366,.376,z0,2.382,M['kiep_l1']); continue
        if (v>=3 and i==v%4 or r.random()<.06) and not tall: continue            # 소품 칸
        shelfrow(b,r,-w+pw+.01,w-pw-.01,z0+.001,H,.05,.92)
def baye(b,cab=True,tall=False):
    w=BW/2-.07
    for z in((1.21,1.62,2.03,2.41,2.76,3.06) if cab else (.47,.825,1.21,1.62,2.03,2.41,2.76,3.06)):
        if tall and z in(1.62,2.03): continue
        if tall and z==2.41: b.b(-w,w,.33,.345,2.366,2.374,M['kiep_strip'])
        b.b(-w,w,.022,.032,z-.036,z-.029,M['kiep_strip'])
def bay(R,v,x,y,rot,cab=True,ornament=True,tall=False):
    o=cset(R,f"bay{v}{int(cab)}{'t' if tall else ''}",[(lambda b:bayw(b,v,cab,tall=tall),0,False,False),(lambda b:baye(b,cab,tall),0,False,True)],x,y,.0,rot)
    if v>=3 and ornament:
        Z=[.825,1.21,1.62,2.03,2.41,2.76] if cab else [.11,.47,.825,1.21,1.62,2.03,2.41,2.76]; z=Z[v%4]+.002; r=R_(int(x*31+y*17)); c,s=math.cos(rot),math.sin(rot)
        for k,q in enumerate(r.sample([('brass_vase_03',1.),('horse_statue_01',1.1),('vintage_binocular',1.),('brass_vase_04',1.2),('carved_wooden_elephant',1.7),('ceramic_vase_03',.6),('antique_ceramic_vase_01',.62),('brass_goblets',1.)],3)):
            a=-.38+.38*k; place(q[0],R.F,x+a*c-.17*s,y+a*s+.17*c,z+(.05*q[1] if 'binoc' in q[0] else 0),r.uniform(-.6,.6)+rot,q[1])
    return o
# ================= 세계지도 부조 =================
LON0_,LON1_=-30.,350.; SC=1.53; AY=.42; PHI1=math.radians(76.5)
fy=lambda la:AY*la+(1-AY)*np.sin(la)
def mproj(lo,la):
    """경위도 → 지도 면(m). u=왼쪽에서, v=아래에서"""
    lo=lo if lo>=LON0_ else lo+360; return math.radians(lo-LON0_)*SC,(float(fy(math.radians(la)))-float(fy(math.radians(-56.5))))*SC
MW,MH=math.radians(LON1_-LON0_)*SC,(float(fy(PHI1))-float(fy(math.radians(-56.5))))*SC
def gblur(a,s):
    r=int(s*3)+1; k=np.exp(-(np.arange(-r,r+1)/s)**2/2); k/=k.sum(); a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,mode='edge'),k,'valid'),0,a); return np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,mode='edge'),k,'valid'),1,a)
def march(A,cell,put,top=None,side=None,run=True):
    """등고선(A=0) 안쪽을 매끈한 판으로. put(u,v,k): k=0 윗면 1 아랫면. 옆면은 side 재질"""
    ny,nx=A.shape; S=A>0; b0,m1=put
    for j in range(ny-1):
        full=S[j,:-1]&S[j,1:]&S[j+1,:-1]&S[j+1,1:]; anyc=S[j,:-1]|S[j,1:]|S[j+1,:-1]|S[j+1,1:]
        if top is not None:                                          # 꽉 찬 칸은 가로로 이어 붙임
            q=np.diff(np.concatenate([[0],full.astype(int),[0]])); 
            for a,c in [(e,min(e+24,c_)) for a_,c_ in zip(np.where(q==1)[0],np.where(q==-1)[0]) for e in range(a_,c_,24)]: b0.add([m1(a*cell,j*cell,0),m1(c*cell,j*cell,0),m1(c*cell,(j+1)*cell,0),m1(a*cell,(j+1)*cell,0)],[(0,1,2,3)],top)
        for i in np.where(anyc&~full)[0]:
            C=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; V=[A[y,x] for x,y in C]; P=[];X=[]
            for k in range(4):
                (x0,y0),(x1,y1)=C[k],C[(k+1)%4]; a,c=V[k],V[(k+1)%4]
                if a>0: P.append((x0*cell,y0*cell))
                if (a>0)!=(c>0): t=a/(a-c); q_=((x0+(x1-x0)*t)*cell,(y0+(y1-y0)*t)*cell); P.append(q_); X.append((q_,a>0))
            if top is not None and len(P)>2: b0.add([m1(*p,0) for p in P],[tuple(range(len(P)))],top)
            if side is not None:
                for n_ in range(len(X)):
                    (p,out),(q2,o2)=X[n_],X[(n_+1)%len(X)]
                    if out and not o2: b0.add([m1(*p,0),m1(*q2,0),m1(*q2,1),m1(*p,1)],[(0,1,2,3)],side)
def worldmap(R,W,s0,z0):
    """W(s,d,z): 벽을 따라 s, 앞으로 d 만큼 나온 점. s0=지도 왼쪽 끝"""
    from PIL import Image,ImageDraw
    cell=.0112; nx,ny=int(MW/cell)+3,int(MH/cell)+3; k=4; im=Image.new('L',(nx*k,ny*k)); d=ImageDraw.Draw(im)
    for r in LAND:
        a=np.array(r,float)
        if a[:,1].max()<-60: continue
        lo=a[:,0]+(360 if a[:,0].mean()<LON0_ else 0); u=np.radians(lo-LON0_)*SC/cell; v=(fy(np.radians(a[:,1]))-float(fy(math.radians(-56.5))))*SC/cell; d.polygon(list(zip((u*k).tolist(),(v*k).tolist())),fill=255)
    L=np.asarray(im.resize((nx,ny),Image.BOX),float)/255; L[:,0]=L[:,-1]=0; L[0]=L[-1]=0
    vv=np.arange(ny)*cell/SC+float(fy(math.radians(-56.5))); t=np.radians(np.linspace(-60,80,2000)); la=np.degrees(np.interp(vv,fy(t),t)); lo=np.degrees(np.arange(nx)*cell/SC)+LON0_
    E=elev(*np.meshgrid(lo,la)); E=E*(.55+.9*fbm(nx,ny,46,201,4))+.42*(fbm(nx,ny,90,211,4)-.5)*(E>.03)+.30*np.clip(fbm(nx,ny,120,221,4)-.56,0,1)*2; near=gblur(L,1.1); wide=gblur(L,4.5); far=gblur(L,9)
    P=lambda d0,d1:lambda u,v,s:W(s0+u,d1 if s else d0,z0+v); b=R.mb(); T=.036; base=.07
    march(near-.47,cell,(b,P(base+T,base)),M['kiep_l0'],M[B_])                                         # 1층: 황동 테두리의 대륙
    for i,(th,m) in enumerate(((.13,'kiep_l1'),(.25,'kiep_l2'),(.38,'kiep_l0'),(.52,'kiep_l3'),(.68,'kiep_l1'),(.86,B_))):
        A=np.minimum((wide-.56-.05*i)*1.2,gblur(E,1.4)-th); march(A,cell,(b,P(base+T*(i+2),base+T*(i+1))),M[m],M['kiep_wald'] if i%2 else M['kiep_fig'])
    R.out(b,'kiep_map',0)
    h=R.mb(); march(far-.62,cell,(h,P(.05,.012)),None,M['kiep_halo']); R.out(h,'kiep_maphalo',0,glow=True)      # 대륙 뒤 후광
def bowwall(A,B,h):
    """A(보는 이 왼쪽)→B(오른쪽)로 오목하게 휜 벽. W(s,d,z), 길이"""
    A,B=Vector((*A,0)),Vector((*B,0)); t=(B-A); c=t.length; t/=c; n=Vector((t.y,-t.x,0)); Rr=(c*c/4+h*h)/(2*h); C=(A+B)/2+n*(Rr-h); be=math.asin(c/2/Rr); Lg=2*be*Rr
    def W(s,d,z): f=s/Rr-be; r=Rr-d; p=C+(-n*math.cos(f)+t*math.sin(f))*r; return (p.x,p.y,z)
    return W,Lg
bump=lambda u:.5-.5*math.cos(2*math.pi*min(max(u,0.),1.))
# ---- 동작(10초): 서울을 떠난 빛이 대륙의 금융 도시를 차례로 밝히며 세계를 한 바퀴 돌아오고, 그 파동이 천장의 황동 막대를 한 번 훑고 지나간다
VOY=(0,8,9,10,2,11,6,0)                                                     # 서울 → 뉴욕 → 상파울루 → 시드니 → 싱가포르 → 케이프타운 → 암스테르담 → 서울 (HUB 번호)
def voyage(R,W,s0,z0,HUB,arc,pt):
    F=R.F; T=ACT[0]; ta,tb=.35,6.7; P=[]; C=[0.]
    for a,c in zip(VOY,VOY[1:]):                                            # 도시 사이의 호를 같은 간격의 점으로
        q=[Vector(v) for v in arc(HUB[a],HUB[c],.9)]; d=[0.]; [d.append(d[-1]+(v-u).length) for u,v in zip(q,q[1:])]; n=int(d[-1]/.03)
        for x in np.linspace(0,d[-1],n+1)[(1 if P else 0):]: i=max(0,min(len(q)-2,int(np.searchsorted(d,x))-1)); P.append(q[i].lerp(q[i+1],(x-d[i])/(d[i+1]-d[i])))
        C.append(float(len(P)-1))
    L=C[-1]; C=[c/L for c in C]
    def soft(x,a=.07):                                                      # 천천히 떠나 고르게 가다가 천천히 멈춘다
        x=min(max(x,0.),1.); k=1/(1-a); return k*x*x/(2*a) if x<a else 1-k*(1-x)**2/(2*a) if x>1-a else k*(x-a/2)
    def head(t):                                                            # 빛의 자리 0..1. 도시마다 조금 느려진다
        x=soft((I.lt(t,T)-ta)/(tb-ta)); j=max(k for k in range(len(C)-1) if C[k]<=x+1e-9); y=(x-C[j])/(C[j+1]-C[j]); return C[j]+(C[j+1]-C[j])*(.6*y+.4*y*y*(3-2*y))
    ts=np.linspace(0,T,1201); hs=[head(I.T0+min(t,T-1e-6)) for t in ts]; TA=[.1]+[float(ts[next(i for i,h in enumerate(hs) if h>=c-.012)]) for c in C[1:-1]]
    fade=lambda t:1-I.smooth((I.lt(t,T)-8.55)/1.25)
    on=lambda t,k:I.smooth((I.lt(t,T)-TA[k])/.6)*fade(t)
    m=mat('kiep_voy','#1a1208',.4); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]; h,f=N.n('ShaderNodeValue'),N.n('ShaderNodeValue'); x=N.math('SUBTRACT',h.outputs[0],u)
    lit=N.math('MINIMUM',N.math('MAXIMUM',N.math('DIVIDE',x,.004),0.),1.); tail=N.math('MULTIPLY',lit,N.math('EXPONENT',N.math('DIVIDE',x,-.035))); N.t.links.new(N.math('MULTIPLY_ADD',N.math('MULTIPLY_ADD',tail,5.5,N.math('MULTIPLY',lit,2.1)),f.outputs[0],.55),p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=hexc('#ffc983')
    o=I.tubes(F,[[tuple(v) for v in P]],.0092,m,'kiep_voyage'); o['lg']='glow'; m.cycles.emission_sampling='NONE'; o.visible_glossy=o.visible_diffuse=False
    def run(t): h.outputs[0].default_value=head(t); f.outputs[0].default_value=fade(t); return Matrix()
    I.anim(o,'fn',run)
    def ball(name,rad,fn): g=MB(); g.sph((0,0,0),rad,M['kiep_dotm'],16); o=g.obj(name,0,True); o['lg']='glow'; o.visible_glossy=o.visible_diffuse=False; o.matrix_world=F; I.anim(o,'fn',fn)
    def bead(t): x=head(t)*L; i=min(int(x),len(P)-2); z=I.lt(t,T); return Matrix.Translation(P[i].lerp(P[i+1],x-i))@Matrix.Scale(max(1e-4,I.smooth((z-.05)/.4)*(1-I.smooth((z-tb-.05)/.5))),4)
    ball('kiep_bead',.036,bead)
    for k,c in enumerate(VOY[:-1]):                                         # 닿은 도시의 등이 켜져 커진다
        e=pt(HUB[c],.24); ball(f'kiep_city{k}',.040,lambda t,k=k,e=e:Matrix.Translation(e)@Matrix.Scale(max(1e-4,on(t,k)),4))
def room1(R):
    """국제거시금융실: 휜 벽 전체의 세계지도 부조 + 빛의 호 + 경기 파동 조형 + 에메랄드 탁자"""
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(3); W,LG=bowwall((16.74,11.16),(8.6,2.0),.95); s0=(LG-MW)/2-.12; z0=.375
    def band(q0,q1,d0,d1,z_0,z_1,m,B=b,n=None):                      # 벽을 따라가는 띠
        n=n or max(2,int((q1-q0)/.22)); S=np.linspace(q0,q1,n+1); v=[W(x,d,z) for x in S for d,z in((d0,z_0),(d1,z_0),(d1,z_1),(d0,z_1))]; f=[(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]
        for i in range(n): f+=[(4*i+k,4*i+(k+1)%4,4*i+4+(k+1)%4,4*i+4+k) for k in range(4)]
        B.add(v,f,M[m])
    band(0,LG,-.16,-.02,.02,3.56,W_); band(.06,LG-.06,-.02,0,.30,3.50,E_); band(0,LG,-.02,.34,.02,.2,'kiep_blk'); band(-.0,LG,-.02,.42,.2,.29,'kiep_walh'); band(0,LG,.418,.424,.235,.25,B_); band(0,LG,-.02,.09,3.5,3.56,'kiep_walh'); band(.05,LG-.05,.36,.37,.17,.182,'kiep_strip',g); band(.08,LG-.08,.05,.062,.292,.302,'kiep_led',g); band(.08,LG-.08,.05,.062,3.49,3.5,'kiep_led',g)
    for q in(-.05,LG+.05): p=W(q,.05,0); s.cyl((p[0],p[1],.02),.13,3.54,M[W_],40); [s.lathe((p[0],p[1],z_),[(.131,0),(.15,.012),(.15,.04),(.131,.052)],M[B_],40) for z_ in(.02,.28,3.40)]
    for lo in range(-60,391,15):                                     # 황동 경위선 상감
        q=s0+math.radians(lo-LON0_)*SC
        if .1<q<LG-.1: v=[W(q+e,.0035,z) for e in(-.0024,.0024) for z in(.32,3.48)]; b.add(v,[(0,2,3,1),(1,3,2,0)],M[B_])
    for la in range(-45,76,15): z=z0+mproj(0,la)[1]; w=.0045 if la==0 else .0022; band(.07,LG-.07,.001,.004,z-w,z+w,B_)
    for i in range(int(LG/.12)):                                     # 가장자리 눈금
        for z in(.325,3.465): band(.1+i*.12,.1+i*.12+.06,.001,.004,z-.012,z+.012,B_,n=1) if i%2 else None
    worldmap(R,W,s0,z0)
    # 남태평양의 황동 나침반
    u,v=mproj(228,-31); u+=s0; v+=z0
    for i in list(range(1,16,2))+list(range(2,16,4))+list(range(0,16,4)):
        t=i*math.pi/8; L=.44 if i%4==0 else .31 if i%2==0 else .19; w=.17; d=.02+.012*(i%4==0)+.008*(i%2==0); pt_=lambda q,a,e:W(u+q*math.sin(a),e,v+q*math.cos(a)); b.add([W(u,d+.03,v),pt_(L*w*1.9,t-.42,d),pt_(L,t,d-.012)],[(0,1,2),(2,1,0)],M[B_]); b.add([W(u,d+.03,v),pt_(L*w*1.9,t+.42,d),pt_(L,t,d-.012)],[(0,2,1),(1,2,0)],M['kiep_brz'])
    for q in(.24,.46): a=[W(u+q*math.sin(t),.012,v+q*math.cos(t)) for t in np.linspace(0,2*math.pi,49)]; [s.rod(m_,n_,.006 if q>.3 else .004,M[B_],6) for m_,n_ in zip(a,a[1:])]
    HUB=[(129,35.2),(121.7,31),(103.8,1.3),(139.8,35.5),(72.8,18.9),(55,25),(4.2,51.9),(-118.2,33.8),(-74,40.6),(-46.3,-24),(151.2,-33.8),(18.4,-33.9),(3.4,6.4),(29,41),(-123,49.2),(-71.6,-33),(106.8,-6.1),(39.7,-4),(-95,29.5),(-79.6,9),(114.2,22.3),(32.5,30),(174.8,-36.8)]
    pt=lambda q,d=.2:Vector(W(s0+mproj(*q)[0],d,z0+mproj(*q)[1]))
    for i,q in enumerate(HUB):
        k=1.7 if i==0 else 1; p,e=pt(q,.07),pt(q,.24); s.rod(p,e,.005*k,M[B_],10); g.sph(tuple(e),.013*k,M['kiep_dot'],10); u_,v_=mproj(*q); a=[W(s0+u_+.034*k*math.cos(t),.225,z0+v_+.034*k*math.sin(t)) for t in np.linspace(0,2*math.pi,25)]; [s.rod(m_,n_,.0028,M[B_],5) for m_,n_ in zip(a,a[1:])]
    def arc(a,c,k=1.):
        (ua,va),(uc,vc)=mproj(*a),mproj(*c); L=math.hypot(uc-ua,vc-va); o=[]
        for t in np.linspace(0,1,56): w=math.sin(math.pi*t); o.append(W(s0+ua+(uc-ua)*t,.24+w*(.08+.15*L*k),min(z0+va+(vc-va)*t+w*(.05+.10*L*k),3.44)))
        return o
    flow(R,[arc(HUB[0],HUB[i],r.uniform(.75,1.15)) for i in(2,4,5,6,7,9,10,11,14,18,19,22)],.0050,'kiep_agold','kiep_arcs')
    J=[(1,6),(1,7),(5,6),(6,8),(9,6),(12,6),(17,4),(7,10),(20,15),(2,11)]; flow(R,[arc(HUB[i],HUB[j],r.uniform(.6,1.1)) for i,j in J],.0036,'kiep_ajade','kiep_arcs2'); voyage(R,W,s0,z0,HUB,arc,pt)
    for q in np.linspace(.9,LG-.9,8): R.spot(W(q,1.75,3.44),W(q,0,1.75),82,70,(1,.88,.7)).visible_glossy=False; R.spot(W(q,.36,.34),W(q,.1,2.6),8,95,(1,.8,.55)).visible_glossy=False
    # 바닥: 지도 앞 대리석 띠와, 벽에서 흘러나오는 황동 자오선
    band(0,LG,.42,1.5,.019,.023,'kiep_marb'); band(0,LG,1.5,1.53,.019,.0245,B_)
    rug=lambda x,y:((x-6.3)/3.56)**2+((y-7.)/2.42)**2<1
    def inlay(p,q,w):
        if max(p[1],q[1])>11.5 or rug(*p[:2]) or rug(*q[:2]) or min(p[0],q[0])<.6 or min(p[1],q[1])<1.2: return
        a=Vector((q[0]-p[0],q[1]-p[1],0)); n_=Vector((-a.y,a.x,0)).normalized()*w/2; b.add([Vector((*p[:2],.0216))-n_,Vector((*q[:2],.0216))-n_,Vector((*q[:2],.0216))+n_,Vector((*p[:2],.0216))+n_],[(0,1,2,3)],M[B_])
    for q in np.linspace(.5,LG-.5,12):
        for d in np.arange(1.53,13,.25): inlay(W(q,d,0),W(q,d+.25,0),.014)
    for d in(3.0,4.7,6.6,8.7,11.):
        for q in np.arange(0,LG-.1,.2): inlay(W(q,d,0),W(q+.2,d,0),.014)
    # 경기 파동: 황동 물방울 군무
    cx,cy=5.9,7.2; nx,ny=30,30; dx,dy=.19,.165; hx,hy=nx*dx/2+.2,ny*dy/2+.2
    b.b(cx-hx,cx+hx,cy-hy,cy+hy,3.46,3.5,M['kiep_wald'])
    for e in(-1,1): g.b(cx-hx,cx+hx,cy+e*(hy+.02)-.01,cy+e*(hy+.02)+.01,3.47,3.485,M['kiep_led']); g.b(cx+e*(hx+.02)-.01,cx+e*(hx+.02)+.01,cy-hy,cy+hy,3.47,3.485,M['kiep_led'])
    for i in range(nx):
        a,q=MB(),MB(); x=(i-(nx-1)/2)*dx
        for j in range(ny):
            y=(j-(ny-1)/2)*dy; z=2.98+.11*math.sin(j*.26+i*.05)+.035*math.sin(j*.6); a.lathe((x,y,z),[(.0008,-.105),(.0065,-.105),(.0075,-.1),(.0075,.12),(.005,.128),(.0009,.13)],M[B_],12); a.cyl((x,y,z+.12),.0009,.7,M['kiep_brz'],4,cap=False)
            if (i*7+j*5)%4==0: q.sph((x,y,z-.112),.0095,M['kiep_bulbm'],8)
        fn=lambda t,i=i:Matrix.Translation((0,0,.13*math.sin(i*.30-4.)+.04*math.sin(i*.67-6.5)-.25*bump((I.lt(t,ACT[0])-6.55-(nx-1-i)*.05)/1.15)))      # 멈춘 물결 위로 한 번 지나가는 파동(지도 → 탁자 앞)
        for k,(w,gl) in enumerate(((a,False),(q,True))):
            o=w.obj(f'kiep_wave{k}_{i}',0,True); o.matrix_world=F@Matrix.Translation((cx,cy,0)); I.anim(o,'fn',fn); o.visible_glossy=o.visible_diffuse=o.visible_shadow=False      # 막대가 움직여도 탁자와 바닥의 빛은 그대로
            if gl: o['lg']='glow'
    R.glow(cx,cy,3.44,5.4,4.6,110,(1,.84,.62))
    for x,y in((cx-2.4,cy-2.6),(cx+2.6,cy-2.4),(cx-2.4,cy+2.4)): q_=R.spot((x,y,1.0),(cx,cy,3.0),40,95,(1,.8,.52)); q_.data.shadow_soft_size=.2; q_.visible_glossy=False
    # 타원 탁자
    tx,ty,A,C=6.3,7.0,2.5,1.2; el=lambda a,k=0:(tx+(A+k)*math.cos(a),ty+(C+k)*math.sin(a)); ring=lambda k:[el(i*math.pi/36,k) for i in range(72)]
    b.prism(ring(0),.7,.755,M['kiep_walh']); b.prism(ring(-.16),.755,.7575,M['kiep_leag']); b.prism(ring(-.15),.755,.7565,M[B_]); b.prism(ring(.006),.722,.734,M[B_])
    for e in(-1.15,1.15): s.lathe((tx+e,ty,.02),[(.001,0),(.46,0),(.46,.03),(.4,.05),(.16,.12),(.11,.3),(.13,.55),(.34,.68),(.001,.68)],M[W_],48); s.lathe((tx+e,ty,.02),[(.462,.004),(.468,.012),(.462,.02)],M[B_],48)
    P=[(tx+3.5*math.cos(i*math.pi/48),ty+2.35*math.sin(i*math.pi/48)) for i in range(96)]; b.prism(P,.02,.032,M['kiep_vel']); q=[(tx+3.36*math.cos(i*math.pi/48),ty+2.21*math.sin(i*math.pi/48),.034) for i in range(97)]; [s.rod(m_,n_,.012,M['kiep_gold'],6) for m_,n_ in zip(q,q[1:])]
    for i in range(10): a=i*math.pi/5+.31; x,y=el(a,.40); place('modern_arm_chair_01',F,x,y,.032,math.atan2(ty-y,tx-x)+math.pi/2+r.uniform(-.12,.12),.88)
    for e in(-1.4,0,1.4): lamp(R,tx+e,ty,.757,.0,1.25)
    for i,(x,y,a) in enumerate(((-1.8,-.4,.2),(-.7,.6,-.15),(.8,-.58,.1),(1.75,.36,-.3))): sheet(R,tx+x,ty+y,.7575,.62,.42,a)
    for x,y,a in((-1.05,-.62,.3),(.6,.62,2.9),(1.95,-.3,1.3)): stack(R,tx+x,ty+y,.758,a,int(abs(x)*9)%5)
    laptop(R,tx-1.35,ty+.7,.7575,.1); laptop(R,tx+1.3,ty-.7,.7575,3.2); place('seadogs_compass',F,tx-.4,ty-.5,.7585,.4,1.3)
    windowseat(R,1.0,8.2,1); tree(R,.8,16.0,1.15,1.); tree(R,9.6,1.1,1.2,3.); b.b(10.4,16.7,.5,.9,.02,.75,M[W_]); b.b(10.38,16.72,.48,.92,.75,.78,M['kiep_walh'])
    R.out(b,'kiep_r1',.003); R.out(s,'kiep_r1s',0,True); R.out(g,'kiep_r1g',0,glow=True)
def windowseat(R,x0,x1,seed=0):
    b=R.mb(); g=R.mb(); r=R_(seed); b.b(x0,x1,.2,1.02,.02,.1,M['kiep_blk']); b.b(x0,x1,.2,1.05,.1,.42,M['kiep_walh']); b.b(x0,x1,.42,1.07,.42,.455,M['kiep_walh']); b.b(x0,x1,1.05,1.054,.36,.366,M[B_]); g.b(x0+.05,x1-.05,1.0,1.012,.07,.082,M['kiep_strip'])
    x=x0+.1
    while x<x1-1.2: w=min(r.choice([1.5,1.9,2.2]),x1-x-.1); b.b(x+.015,x+w-.015,.5,1.05,.455,.53,M['kiep_vel']); b.b(x+.015,x+w-.015,.44,.5,.455,.47,M['kiep_vel']); x+=w+r.choice([0,0,.5])
    R.out(b,'kiep_ws',.012); R.out(g,'kiep_wsg',0,glow=True)
# ================= 항만 =================
ZT=.64; SS=.0096                                                            # 1:104 정밀 모형
def baked(o):
    """베벨을 적용한 메시만 남긴다(같은 배를 두 척으로 쓰려고)"""
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get()); bpy.data.objects.remove(o); return me
def container(b,x,y,z,m,ax=0,l=12.2):
    a,c=(l*SS*.985,2.44*SS*.93); a,c=(c,a) if ax else (a,c); b.b(x-a/2,x+a/2,y-c/2,y+c/2,z,z+2.59*SS*.97,M[m])
CT=[0,0,1,1,2,3,4,4,5,6,7,8,9]
def loft(b,secs,m,cap=True):
    """단면(점 목록) 여러 개를 이어 만든 곡면"""
    k=len(secs[0]); v=[p for s in secs for p in s]; b.add(v,[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(len(secs)-1) for j in range(k-1)],m)
def ship(L,B,D,T,bays,tiers,seed,hull='kiep_hul'):
    """컨테이너선. 원점=흘수선 중앙, +x 가 뱃머리. L,B,D,T: 실척 m → 모형 축척. 물 위 부분만"""
    b=MB(); s=MB(); g=MB(); r=R_(seed); L,B,D,T=[v*SS for v in(L,B,D,T)]; H=D-T; S=[]; n=40
    def half(t,z):                                                  # t 0(고물)..1(이물), z 0(수선)..1(갑판)
        w=1.
        if t>.80: q=(t-.80)/.20; w=max(0,1-(q/(1.0 if z>.5 else .86+.28*z))**(2.1+1.2*z))
        if t<.10: q=(.10-t)/.10; w*=1-.16*q*q-(.22*q*(1-z))
        return w*B/2*(1 if t<.72 else (.92+.08*z))
    Z=[-.35,-.05,.0,.12,.3,.55,.8,1.,1.08]
    for sd in(-1,1):
        sec=[]
        for i in range(n+1):
            t=i/n; t=1-(1-t)**1.25; sheer=.16*max(0,(t-.78)/.22)**1.6; x0=(t-.5)*L; sec.append([(x0+(.045*L*max(0,(t-.86)/.14)*(max(z,0)**1.4) if z>0 else 0),sd*half(t,min(max(z,0),1)),z*H*(1+sheer*max(z,0))) for z in Z])
        for a,c,m in((0,3,'kiep_boot'),(3,9,hull)): loft(s,[q[a:c] if c<9 else q[a:] for q in sec] if a==0 else [q[2 if a==3 else a:] for q in sec],M[m])
    i0=[(t,half(t,1)) for t in np.linspace(0,.985,30)]; top=[((t-.5)*L+.045*L*max(0,(t-.86)/.14),w*.985) for t,w in i0]; b.prism([(x,-w) for x,w in top]+[(x,w) for x,w in top[::-1]],H*.96,H*.985,M['kiep_boot'],M['kiep_blk'])
    b.add([(-L/2,-half(0,1),H*1.08),(-L/2,half(0,1),H*1.08),(-L/2,half(0,0)*.8,0),(-L/2,-half(0,0)*.8,0)],[(3,2,1,0)],M[hull])
    # 브리지(앞 1/3), 연돌(뒤 1/4)
    xb=-L/2+L*.70; xf=-L/2+L*.23
    b.b(xb-.045,xb+.045,-B*.46,B*.46,H,H+.245,M['kiep_crn']); b.b(xb-.05,xb+.052,-B*.5,B*.5,H+.245,H+.275,M['kiep_crn']); b.b(xb+.0525,xb+.0535,-B*.49,B*.49,H+.252,H+.268,M['kiep_blk']); b.b(xb-.03,xb+.03,-B*.2,B*.2,H+.275,H+.295,M['kiep_crn'])
    for k in range(8): z=H+.05+k*.025; [b.b(xb+.0452,xb+.0458,y-.006,y+.006,z,z+.009,M['kiep_dot' if r.random()<.25 else 'kiep_blk']) for y in np.linspace(-B*.42,B*.42,11)]
    s.rod((xb,0,H+.29),(xb,0,H+.40),.0035,M['kiep_crn'],8); s.rod((xb,-.04,H+.36),(xb,.04,H+.36),.002,M['kiep_crn'],6); s.sph((xb,0,H+.345),.012,M['kiep_crn'],8); g.sph((xb,0,H+.405),.006,M['kiep_dot'],8)
    b.b(xf-.05,xf+.05,-B*.17,B*.17,H,H+.235,M['kiep_crn']); b.b(xf-.052,xf+.052,-B*.172,B*.172,H+.17,H+.205,M[hull]); [s.cyl((xf-.02+.02*i,0,H+.23),.008,.03,M['kiep_blk'],10) for i in range(3)]
    # 갑판 컨테이너: 베이마다 높이가 다르다
    lx=12.2*SS*1.09; nb=int(B/(2.5*SS)); x=-L/2+L*.045+lx/2; TOP=ship.top={}          # TOP: (베이 x, 줄) → 다음 컨테이너가 놓일 자리
    while x<L/2-L*.085:
        if abs(x-xb)>lx*.5+.055 and abs(x-xf)>lx*.5+.06:
            t=(x+L/2)/L; w=half(min(t+.02,1),1); base=r.randint(tiers-3,tiers) if t<.86 else tiers-3
            [b.b(x+e*lx*.5-.0025,x+e*lx*.5+.0025,-w*.97,w*.97,H,H+2.59*SS*3.3,M['kiep_crg']) for e in(-1,)]
            for j in range(nb):
                y=(j-(nb-1)/2)*2.5*SS
                if abs(y)+1.3*SS>w: continue
                h=max(1,base-(r.random()<.3)-(r.random()<.12)*2)
                for k in range(h): container(b,x,y,H+.008+k*2.6*SS,f'kiep_ct{r.choice(CT)}')
                TOP[round(x,3),j]=Vector((x,y,H+.008+h*2.6*SS))
        x+=lx
    for t in np.linspace(.03,.97,34): [s.rod(((t-.5)*L,e*half(t,1)*.98,H),((t-.5)*L,e*half(t,1)*.98,H+.012),.0009,M['kiep_crn'],4) for e in(-1,1)]
    return b,s,g
def crane(R,x,y,boom=0.,tro=.5,sd=1,body=False):
    """안벽 크레인. y=바다쪽 레일, 붐은 +y(sd) 쪽 바다 위로. boom=들린 각. body=True 면 붐과 트롤리를 뺀 몸체만"""
    b=R.mb(); s=R.mb(); g=R.mb(); k=SS; P=lambda a,c,z:(x+a*k,y+sd*c*k,ZT+z*k); w,e=M['kiep_crn'],M['kiep_crg']
    bar=lambda p,q,t,m=e:(lambda A,B_:s.rod(A,B_,t*k,m,4))(P(*p),P(*q)); bx=lambda p,d,m:b.box(P(*p),(d[0]*k,d[1]*k,d[2]*k),m)
    for a in(-9,9):
        for c in(0,-30): bx((a,c,22),(1.9,1.9,44),e); bx((a,c,1.4),(6.5,1.7,1.8),M['kiep_blk'])
        bx((a,-15,15),(1.5,30,2.2),e); bx((a,-15,43.5),(1.6,32,2.4),e); bar((a,0,16),(a,-30,42),.55); bar((a,-30,16),(a,0,42),.55); bar((a,1,45),(a*.45,-3,74),.8,w); bar((a,-30,45),(a*.45,-3,74),.5,w)
    for c in(0,-30): bx((0,c,15),(18,1.4,2),e); bx((0,c,43.5),(20,1.6,2.4),e); bx((0,c,4.2),(18,1.2,1.5),e)
    bx((0,-3,74),(10,1.6,1.6),w); bx((0,-24,52),(9,14,7),w); bx((0,-24,55.8),(9.4,14.4,.6),e)
    for a in(-3.4,3.4): bx((a,-17,47.4),(1.2,40,2.6),w)
    ca,sa=math.cos(boom),math.sin(boom); Q=lambda a,l,z=0:(a,2+l*ca-z*sa,47.4+l*sa+z*ca)
    for a in(-3.4,3.4) if not body else ():
        A,B2=Vector(P(*Q(a,0))),Vector(P(*Q(a,62))); d=B2-A; b.box(tuple((A+B2)/2),(1.2*k,d.length,2.6*k),w,0,(math.atan2(d.z,d.y),'X') if d.y>0 else (math.atan2(d.z,d.y),'X'))
    for l in np.arange(0,63,6.2) if not body else (): bar(Q(-3.4,l),Q(3.4,l),.4,w); bar(Q(-3.4,l),Q(3.4,min(l+6.2,62)),.25,w)
    for a in(-3.4,3.4): (bar((a,-3,74),Q(a,30,1.4),.38,w),bar((a,-3,74),Q(a,56,1.4),.38,w)) if not body else None; bar((a,-3,74),(a,-36,48),.35,w)
    if boom<.2 and not body:
        l=8+tro*48; q=Q(0,l); bx((0,q[1],45.2),(7,5,1.6),M['kiep_blk']); bx((2.4,q[1]+3.4,42.8),(2.4,2.6,3),w); zc=24; [bar((a,q[1]+c,45),(a,q[1]+c,zc),.09,M['kiep_blk']) for a in(-4,4) for c in(-1,1)]; bx((0,q[1],zc),(12.4,2.3,.9),M[B_]); container(b,x,y+sd*q[1]*k,ZT+(zc-3.2)*k,f'kiep_ct{int(x*10)%10}')
        g.sph(P(0,q[1],44),.35*k*1.5,M['kiep_dot'],6)
    for a,c,z in((-9,1.6,43),(9,1.6,43),(0,-3,75.6)): g.sph(P(a,c,z),.0075,M['kiep_dot'],8)
    for l in(20,40,61) if not body else (): g.sph(P(*Q(0,l,-1.6)),.005,M['kiep_dot'],6)
    R.out(b,'kiep_sts',.0008); R.out(s,'kiep_stss',0,True); R.out(g,'kiep_stsg',0,glow=True)
def yardcrane(b,s,x,y,w=.2,h=.2):
    m=M['kiep_crg']
    for a in(-.055,.055):
        for c in(-w/2,w/2): b.b(x+a-.006,x+a+.006,y+c-.006,y+c+.006,ZT,ZT+h,m)
        b.b(x+a-.008,x+a+.008,y-w/2-.015,y+w/2+.015,ZT+h,ZT+h+.016,M['kiep_crn'])
    for c in(-w/2,w/2): b.b(x-.07,x+.07,y+c-.008,y+c+.008,ZT,.757,M['kiep_blk']); b.b(x-.06,x+.06,y+c-.005,y+c+.005,ZT+h*.55,ZT+h*.55+.01,m)
    b.b(x-.05,x+.05,y-.03,y+.02,ZT+h+.016,ZT+h+.03,M['kiep_blk'])
# ---- 동작(12초): 크레인 두 대가 운반차의 노란 짐을 배에 싣는다 → 붐을 들어 길을 튼다 → 배가 돌아 나가 먼바다로 떠나고, 다음 배가 들어와 같은 자리에 댄다 → 붐이 내려온다
TP=12.; SH=2.05; BERTH=(23.0,.24); DX=8.75; RIM=30.5                          # SH: 첫 장이 보여 주는 이야기 시각. RIM: 배가 드나드는 탁자 끝
story=lambda t:(I.lt(t,TP)+SH)%TP
def dkeys(s,K): return I.keys(I.T0+s,K,TP)
def leaving(s): return (BERTH[0]-.34*I.smooth((s-4.)/3.)+(DX+.34)*I.smooth((s-7.1)/4.85),BERTH[1]+1.17*I.smooth((s-4.)/3.),math.pi*(1-I.smooth((s-4.1)/4.7)))      # 옆으로 떨어져 나와 제자리 가까이에서 뱃머리를 돌리고 앞으로
def coming(s): return (BERTH[0]+DX*(1-I.smooth((s-5.)/5.7)),.93-(.93-BERTH[1])*I.smooth((s-8.9)/2.3),math.pi)
def hullm(p,q0,L):
    """배의 행렬. 탁자 끝을 넘는 부분은 뱃길 방향으로 접혀 사라진다(멀리서 거의 정면으로 보는 자리)"""
    x,y,h=p; a,c=x-L/2,min(x+L/2,RIM); k=(c-a)/L
    if k<=.004: return Matrix.Translation((RIM,q0+y,ZT-.2))@Matrix.Scale(1e-4,4)
    e=max(1e-4,I.smooth(k/.22)); return Matrix.Translation(((a+c)/2,q0+y,ZT-.03))@Matrix.Rotation(h,4,'Z')@Matrix.Diagonal((k,e,e,1)) if k<1 else Matrix.Translation((x,q0+y,ZT-.03))@Matrix.Rotation(h,4,'Z')
def dockcrane(R,i,x,y,pose):
    """일하는 안벽 크레인. pose(t)=(붐 각, 트롤리 자리 m, 집게 높이 m). 붐은 힌지에서만 돌고, 트롤리는 보를 따라, 집게는 줄에 매달려 오르내린다"""
    k=SS; w=M['kiep_crn']; crane(R,x,y,body=True); H=Vector((x,y+2*k,ZT+47.4*k)); top=Vector((x,y-3*k,ZT+74*k))
    def out(b,n,fn,bv=0,sm=True,gl=False):
        o=b.obj(f'kiep_dc{i}{n}',bv,sm); o.matrix_world=R.F; I.anim(o,'fn',fn)
        if gl: o['lg']='glow'
    boom=lambda t:Matrix.Translation(H)@Matrix.Rotation(pose(t)[0],4,'X'); b=MB(); g=MB()
    for a in(-3.4,3.4): b.b((a-.6)*k,(a+.6)*k,0,62*k,-1.3*k,1.3*k,w)
    for l in np.arange(0,63,6.2): b.rod((-3.4*k,l*k,0),(3.4*k,l*k,0),.4*k,w,4); b.rod((-3.4*k,l*k,0),(3.4*k,min(l+6.2,62)*k,0),.25*k,w,4)
    for l in(20,40,61): g.sph((0,l*k,-1.6*k),.005,M['kiep_dot'],6)
    out(b,'boom',boom,0,False); out(g,'lamp',boom,gl=True)
    def stay(l,t):
        v=boom(t)@Vector((0,l*k,1.4*k))-top; z=v.normalized(); X_=Vector((1,0,0)); Y_=z.cross(X_); q=Matrix((X_,Y_,z)).transposed().to_4x4(); return Matrix.Translation(top)@q@Matrix.Diagonal((1,1,v.length,1))
    for l in(30,56): b=MB(); [b.rod((a*k,0,0),(a*k,0,1),.38*k,w,4) for a in(-3.4,3.4)]; out(b,f'stay{l}',lambda t,l=l:stay(l,t))
    b=MB(); b.box((0,0,45.2*k),(7*k,5*k,1.6*k),M['kiep_blk']); b.box((2.4*k,3.4*k,42.8*k),(2.4*k,2.6*k,3*k),w); out(b,'tro',lambda t:Matrix.Translation((x,y+pose(t)[1]*k,ZT)),0,False)
    b=MB(); [b.rod((a*k,c*k,0),(a*k,c*k,-1),.17*k,M['kiep_blk'],5) for a in(-4,4) for c in(-1,1)]; out(b,'rope',lambda t:(lambda p:Matrix.Translation((x,y+p[1]*k,ZT+45*k))@Matrix.Diagonal((1,1,(44.6-p[2])*k,1)))(pose(t)))
    b=MB(); b.box((0,0,0),(12.6*k,5.2*k,.9*k),M[B_]); b.box((0,0,1.2*k),(8.6*k,3.4*k,1.5*k),M[B_]); out(b,'grab',lambda t:(lambda p:Matrix.Translation((x,y+p[1]*k,ZT+p[2]*k)))(pose(t)),0,False)
def slot(top,x):
    """x 에 가까운 베이에서, 나란한 두 줄의 높이가 같고 바다 쪽인 맨 위 자리"""
    bx=min({k[0] for k in top},key=lambda q:abs(q-x)); c=[(top[bx,j],top[bx,j+1]) for j in range(1,7) if (bx,j) in top and (bx,j+1) in top and abs(top[bx,j].z-top[bx,j+1].z)<1e-6]; a,d=max(c,key=lambda q:(q[0].z,-q[0].y)); return (a+d)/2
def port(R,q0,meshes,slots,L):
    """크레인 두 대, 트럭 줄, 떠나는 배와 들어오는 배"""
    F=R.F; yc=q0-.02; yt=q0-.095; HB=5.8; X=[BERTH[0]-v.x for v in slots]; pitch=X[1]-X[0]; zt=.011/SS+HB          # HB: 집게와 짐 바닥 사이(m)
    def obj(me,name,fn,gl=False):
        o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=F; I.anim(o,'fn',fn)
        if gl: o['lg']='glow'
    go=lambda t:hullm(leaving(story(t)),q0,L); arr=lambda t:hullm(coming(story(t)),q0,L)
    for me,n,gl in meshes: obj(me,'kiep_shipC'+n,go,gl); obj(me,'kiep_shipD'+n,arr,gl)
    P=[]
    for i,v in enumerate(slots):
        o=.45*i; cs=(q0+BERTH[1]-v.y-yc)/SS; ca=(yt-yc)/SS; zs=(v.z-.03)/SS+HB
        def pose(t,o=o,cs=cs,ca=ca,zs=zs): s=story(t); return (dkeys(s,[(0,0.),(4.0+o,0.),(5.2+o,1.16),(10.3+o,1.16),(11.5+o,0.)]),dkeys(s,[(0,ca),(1.35+o,ca),(2.45+o,cs),(3.2+o,cs),(4.1+o,ca)]),dkeys(s,[(0,30.),(.15+o,30.),(.85+o,zt),(1.0+o,zt),(1.7+o,37.),(2.3+o,37.),(2.95+o,zs),(3.1+o,zs),(3.7+o,38.),(4.6+o,38.),(5.8+o,30.)]))
        P.append(pose); dockcrane(R,i,X[i],yc,pose)
    run=lambda t:2*pitch*I.smooth((story(t)-4.4)/4.2)                       # 빈 운반차 두 대가 빠지고, 실은 두 대가 크레인 밑으로 온다
    mat('kiep_cty','#f0b51c',.42,coat=.2); tb=MB(); tb.b(-.066,.066,-.024,.024,.003,.0105,M['kiep_blk']); [tb.b(a-.01,a+.01,-.0255,.0255,0,.006,M['kiep_crn']) for a in(-.045,.045)]; tb=tb.obj('kiep_trk',0); tg=MB(); [container(tg,0,c*1.27*SS,k*2.6*SS,'kiep_cty') for c in(-1,1) for k in(0,1)]; tg=tg.obj('kiep_box',0)      # 눈에 띄는 노란 짐: 네 개 묶음
    for q in(tb,tg): bpy.context.scene.collection.objects.unlink(q)
    def truck(k,t): x=X[0]+k*pitch-run(t); return Matrix.Translation((x,yt,ZT))@Matrix.Scale(max(1e-4,I.smooth((x-21.64)/.24)*I.smooth((25.95-x)/.3)),4)
    gone=Matrix.Scale(1e-4,4); up=Matrix.Translation((0,0,.011)); late=lambda t:story(t)>=11.                 # 줄이 멈춘 뒤에는 같은 자리에 선 다음 바퀴의 차로 바꿔 끼운다
    for k in range(6):
        obj(tb.data,f'kiep_trk{k}',lambda t,k=k:gone if late(t) else truck(k,t))
        if k>1: obj(tg.data,f'kiep_box{k}',lambda t,k=k:gone if late(t) else truck(k,t)@up)
        if k<4: obj(tb.data,f'kiep_trn{k}',lambda t,k=k:truck(k,I.T0-SH+.01) if late(t) else gone); obj(tg.data,f'kiep_bon{k}',lambda t,k=k:truck(k,I.T0-SH+.01)@up if late(t) else gone)
    half=Matrix.Rotation(math.pi,4,'Z')
    def load(i,t):
        s=story(t); o=.45*i
        if s<.93+o: return Matrix.Translation((X[i],yt,ZT+.011))@half
        if s<3.03+o: p=P[i](t); return Matrix.Translation((X[i],yc+p[1]*SS,ZT+(p[2]-HB)*SS))@half
        return go(t)@Matrix.Translation(slots[i])
    for i in(0,1): obj(tg.data,f'kiep_box{i}',lambda t,i=i:load(i,t))
def room2(R):
    """무역통상안보실: 항만 정밀 모형 탁자 + 빛나는 항로 + 뒤집힌 선체 천장 + 교역품 진열벽"""
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(21); x0=R.PX[0]; X0,X1,Y0,Y1=21.5,30.6,5.15,9.95; q0=7.1     # q0: 안벽선
    b.b(X0+.35,X1-.35,Y0+.35,Y1-.35,.02,.12,M['kiep_blk']); b.b(X0+.12,X1-.12,Y0+.12,Y1-.12,.12,ZT-.14,M[W_]); b.b(X0,X1,Y0,Y1,ZT-.14,ZT-.045,M['kiep_walh']); b.b(X0-.004,X1+.004,Y0-.004,Y1+.004,ZT-.12,ZT-.112,M[B_])
    for a,c,d,e in((X0-.012,X1+.012,Y0-.012,Y0+.014),(X0-.012,X1+.012,Y1-.014,Y1+.012),(X0-.012,X0+.014,Y0,Y1),(X1-.014,X1+.012,Y0,Y1)): b.b(a,c,d,e,ZT-.065,ZT+.028,M[B_])
    for x in np.arange(X0+.12,X1-.3,.62): b.b(x+.02,x+.6,Y1-.125,Y1-.11,.17,ZT-.18,M['kiep_walh']); b.b(x+.29,x+.33,Y1-.111,Y1-.106,.32,.35,M[B_])
    for y in np.arange(Y0+.2,Y1-.5,.62): b.b(X0+.105,X0+.12,y+.02,y+.6,.17,ZT-.18,M['kiep_walh'])
    g.b(X0+.34,X1-.34,Y1-.35,Y1-.34,.1,.112,M['kiep_strip']); g.b(X0+.34,X0+.35,Y0+.34,Y1-.35,.1,.112,M['kiep_strip'])
    b.b(X0+.013,X1-.013,q0-.02,Y1-.013,ZT-.05,ZT-.03,M['kiep_sea']); b.b(X0+.013,X1-.013,Y0+.013,q0,ZT-.05,ZT,M['kiep_yard']); b.b(X0+.013,X1-.013,q0-.012,q0+.004,ZT-.045,ZT+.002,M['kiep_crg'])
    for x in np.arange(X0+.2,X1-.1,.15): b.b(x-.012,x+.012,q0+.004,q0+.014,ZT-.029,ZT-.003,M['kiep_blk'])
    L=lambda a,c,d,e,m='kiep_line':b.b(a,c,d,e,ZT,ZT+.0008,M[m])
    for d in(-.02,-.31): L(X0+.05,X1-.05,q0+d-.003,q0+d+.003,'kiep_steel')
    for y in(q0-.36,q0-.44,q0-.52): 
        for x in np.arange(X0+.1,X1-.1,.12): L(x,x+.06,y-.002,y+.002)
    for d in(.075,.115,.155,.195,.235): L(X0+.1,X1-.1,q0-d-.0012,q0-d+.0012)
    # 야드: 블록 2열 × 7
    for bi in range(7):
        for bj,yb in enumerate((q0-.93,q0-1.45)):
            xb=X0+.42+bi*1.2; lx=12.2*SS*1.03; wy=2.44*SS*1.03; prof=[r.randint(2,5) for _ in range(9)]
            for i in range(9):
                for j in range(9):
                    for k in range(max(0,prof[i]-(r.random()<.35)-(r.random()<.15)*2)): container(b,xb+i*lx,yb+(j-4)*wy,ZT+k*2.6*SS,f'kiep_ct{r.choice(CT)}')
            if (bi+bj)%2==0: yardcrane(b,s,xb+r.choice([2,4,6])*lx,yb,.29,.2)
            for y in(yb-.13,yb+.13): L(xb-.06,xb+1.02,y-.0015,y+.0015,'kiep_ct3')
    for i in range(34):                                             # 트럭
        x=r.uniform(X0+.2,X1-.2); y=r.choice([q0-.40,q0-.48,q0-.175,q0-.215,q0-.175]); d=r.choice([-1,1]); container(b,x,y,ZT+.011,f'kiep_ct{r.choice(CT)}'); b.b(x-.062,x+.062,y-.01,y+.01,ZT+.003,ZT+.0105,M['kiep_blk']); b.b(x+d*.064,x+d*.088,y-.0115,y+.0115,ZT+.003,ZT+.032,M[r.choice(['kiep_crn','kiep_ct0','kiep_ct3'])]); [g.sph((x+d*.0885,y+e,ZT+.01),.0022,M['kiep_dot'],5) for e in(-.008,.008)]
    for x in np.arange(X0+.35,X1-.2,.6):                             # 조명탑
        for y in(q0-1.19,q0-.6): s.rod((x,y,ZT),(x,y,ZT+.36),.0035,M['kiep_steel'],8); [g.box((x+a*.016,y+c*.016,ZT+.36),(.012,.012,.006),M['kiep_dot']) for a in(-1,1) for c in(-1,1)]
    for i in range(5): x=X0+.5+i*1.9; b.b(x,x+.9,Y0+.06,Y0+.2,ZT,ZT+r.choice([.09,.12,.15]),M['kiep_crn']); b.b(x-.01,x+.91,Y0+.05,Y0+.21,ZT+.15,ZT+.156,M['kiep_crg'])
    R.glow(26,7.4,3.2,7.6,3.4,190,(1,.92,.8))
    # 배 세 척
    def put(q,x,y,rot,nm,fn=None):
        T=Matrix.Translation((x,y,ZT-.03))@Matrix.Rotation(rot,4,'Z')
        for w,bv,sm,gl,n in((q[0],.0007,False,False,'b'),(q[1],0,True,False,'s'),(q[2],0,True,True,'g')):
            o=w.obj(nm+n,bv,sm); o.matrix_world=F@T
            if gl: o['lg']='glow'
            if fn: I.anim(o,'fn',fn)
    put(ship(396,59,33,15.5,24,9,4),26.65,q0+.36,0,'kiep_shipA'); sc=ship(212,33,20,10,12,6,9,'kiep_hul2'); slots=[slot(ship.top,x) for x in(.54,-.35)]; ms=[]
    for w,bv,sm,n in((sc[0],.0007,False,'b'),(sc[1],0,True,'s'),(sc[2],0,True,'g')): o=w.obj('kiep_shp'+n,bv,sm); ms.append((o,n,n=='g'))
    port(R,q0,[(baked(o),n,gl) for o,n,gl in ms],slots,212*SS)
    put(ship(300,42.8,25,12,18,7,6,'kiep_hul'),25.2,q0+2.07,math.pi-.06,'kiep_shipB')
    for x,y,a in((22.05,q0+2.52,2.75),(27.7,q0+1.85,.2),(29.2,q0+2.3,2.6)):   # 예인선
        t=MB(F@Matrix.Translation((x,y,ZT-.03))@Matrix.Rotation(a,4,'Z')); t.prism([(-.14,-.045),(.07,-.05),(.13,-.02),(.15,0),(.13,.02),(.07,.05),(-.14,.045)],0,.035,M['kiep_hul2'],M['kiep_yard']); t.b(-.03,.05,-.026,.026,.035,.085,M['kiep_crn']); t.b(-.02,.052,-.028,.028,.068,.078,M['kiep_blk']); t.cyl((-.05,0,.035),.011,.055,M['kiep_ct3'],10); t.obj('kiep_tug',.002)
    for x,bm,tr in((25.25,0,.35),(26.15,0,.62),(27.05,0,.28),(27.95,0,.5),(29.55,1.2,0)): crane(R,x,q0-.02,bm,tr)
    # 항로: 바다 위로 갈라지는 빛 + 허공으로 솟는 무역의 호
    lanes=[]                                                        # 뱃길: 부두와 뱃머리에서 풀려나 탁자 끝으로 휘어 나간다
    def lane(P0,P1,P2,P3): return [tuple((Vector((*P0,0))*(1-t)**3+Vector((*P1,0))*3*t*(1-t)**2+Vector((*P2,0))*3*t*t*(1-t)+Vector((*P3,0))*t**3)[:2])+(ZT-.0275,) for t in np.linspace(0,1,80)]
    for i in range(16):
        k=(i%8)/7
        if i<8: lanes.append(lane((26.45,q0+1.66+.7*k),(27.6,q0+1.9+.5*k),(28.6,q0+.75+1.6*k),(X1-.05,q0+.55+2.15*k)))
        else: lanes.append(lane((23.75-.02*k,q0+1.86+.42*k),(22.9,q0+1.9+.5*k),(22.5-.2*k,q0+.9+1.5*k),(X0+.05,q0+.62+2.1*k)))
    for i in range(6): lanes.append(lane((X0+.05,q0+1.02+.05*i),(24+.3*i,q0+1.0+.08*i),(26.5,q0+2.25+.08*i),(29.3+.16*i,Y1-.05)))
    for j_,i_ in((0,46),(4,46),(6,46),(8,73),(10,73),(12,73),(14,73)): c_=lanes[j_][i_][:2]; g.sph((*c_,ZT-.02),.008,M['kiep_dot'],6); s.cyl((*c_,ZT-.03),.012,.012,M['kiep_ct0'],10)
    flow(R,lanes[::2],.0024,'kiep_fgoldl','kiep_lane'); flow(R,lanes[1::2],.002,'kiep_fjadel','kiep_lane2')
    arcs=[]
    for i in range(7):
        x=23.6+i*.9; x1,y1=[(X0+.1,q0+1.3+.12*i),(X1-.1,q0+.9+.15*i),(X0+.1,q0+2.2)][i%3]; h=r.uniform(.8,1.15); arcs.append([(x+(x1-x)*t,q0-.2+(y1-q0+.2)*t,ZT+.22*(1-t)+h*math.sin(math.pi*t)**.9) for t in np.linspace(0,1,60)])
    flow(R,arcs[::2],.0034,'kiep_fgolda','kiep_tarc'); flow(R,arcs[1::2],.0028,'kiep_fjadea','kiep_tarc2')
    for x in(23.6,25.4,27.2,29.0,30.4): R.spot((x,10.6,3.0),(x-.2,7.6,.7),60,50,(1,.92,.8))
    # 천장: 뒤집은 배의 늑골
    yc,a_,zt,zb=6.0,5.35,3.42,.5; n_=2.7; xs=np.arange(x0+.75,R.PX[1]-.3,.8)
    prof=[(yc-a_*math.cos(t),zb+(zt-zb)*math.sin(t)**(2/n_)) if False else (yc-a_*(abs(math.cos(t))**(2/n_))*(1 if math.cos(t)>0 else -1),zb+(zt-zb)*abs(math.sin(t))**(2/n_)) for t in np.linspace(.0,math.pi,90)]; prof=[p for p in prof if p[0]<yc or p[1]>2.86]
    inn=[]
    for i,(y,z) in enumerate(prof): p,q=Vector(prof[max(i-1,0)]),Vector(prof[min(i+1,len(prof)-1)]); d=(q-p).normalized(); inn.append((y+d.y*.17,z-d.x*.17))
    m=len(prof)
    for x in xs:
        v=[(x+e,y,z) for e in(-.028,.028) for ring in(prof,inn) for y,z in ring]; I_=lambda e,k,i:e*2*m+k*m+i; f=[]
        for i in range(m-1): f+=[(I_(0,0,i),I_(0,0,i+1),I_(0,1,i+1),I_(0,1,i)),(I_(1,0,i+1),I_(1,0,i),I_(1,1,i),I_(1,1,i+1)),(I_(0,1,i),I_(0,1,i+1),I_(1,1,i+1),I_(1,1,i)),(I_(0,0,i+1),I_(0,0,i),I_(1,0,i),I_(1,0,i+1))]
        f+=[(I_(0,0,m-1),I_(0,1,m-1),I_(1,1,m-1),I_(1,0,m-1)),(I_(0,0,0),I_(1,0,0),I_(1,1,0),I_(0,1,0))]; b.add(v,f,M[W_]); b.b(x-.034,x+.034,.62,.86,.45,.62,M[B_])
    yy=[p for p in prof if p[1]>2.2]; acc=0; last=None; pl=[]
    for (ya,za),(yb,zb2) in zip(yy,yy[1:]):
        if last is None: last=(ya,za)
        if math.dist(last,(yb,zb2))>.17: pl.append((last,(yb,zb2))); last=None
    for (ya,za),(yb,zb2) in pl:
        d=Vector((yb-ya,zb2-za)).normalized(); e=.012; q=[(ya+d.x*e,za+d.y*e),(yb-d.x*e,zb2-d.y*e),(yb-d.x*e-d.y*.015,zb2-d.y*e+d.x*.015),(ya+d.x*e-d.y*.015,za+d.y*e+d.x*.015)]
        b.add([(x_,y,z) for x_ in(x0+.3,R.PX[1]-.12) for y,z in q],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],M['kiep_walh'])
    for x in(xs[:-1]+.4)[::1]:
        for ya_,yb_ in((2.4,5.6),(6.0,9.4)): g.b(x-.012,x+.012,ya_,yb_,3.325,3.34,M['kiep_led'])
    b.b(x0+.1,R.PX[1]-.1,10.93,11.1,2.72,2.95,M['kiep_walh']); b.b(x0+.1,R.PX[1]-.1,10.92,10.93,2.8,2.815,M[B_])
    vitrine(R,R.PX[1]-.09); 
    # 황동 프로펠러
    prop(R,23.4,2.5,1.42,-.35)
    # 옛 범선 유리장
    b.b(27.6,29.6,1.45,2.35,.02,.8,M[W_]); b.b(27.57,29.63,1.42,2.38,.8,.84,M['kiep_walh']); b.b(27.6,29.6,1.45,1.451,.5,.51,M[B_]); 
    for y in(1.47,2.33): b.b(27.62,29.58,y-.004,y+.004,.84,2.3,M['kiep_glass'])
    for x in(27.62,29.58): b.b(x-.004,x+.004,1.47,2.33,.84,2.3,M['kiep_glass']); [b.b(x-.01,x+.01,y-.01,y+.01,.84,2.3,M[B_]) for y in(1.47,2.33)]
    b.b(27.6,29.6,1.45,2.35,2.3,2.33,M['kiep_walh']); g.b(27.7,29.5,1.55,1.57,2.285,2.298,M['kiep_strip']); place('dutch_ship_medium',F,28.66,1.9,.98,math.pi/2,.057); R.spot((28.6,3.3,3.2),(28.6,1.9,1.5),40,34)
    windowseat(R,18.6,21.6,2); windowseat(R,30.0,32.4,3)
    R.out(b,'kiep_r2',.0015); R.out(s,'kiep_r2s',0,True); R.out(g,'kiep_r2g',0,True,glow=True)
def prop(R,x,y,z,rot):
    """선박 프로펠러(5엽) 황동 조형"""
    b=MB(); n,k=14,10
    b.lathe((0,0,-.2),[(.001,0),(.1,.01),(.17,.08),(.185,.2),(.16,.32),(.1,.4),(.04,.44),(.001,.45)],M[B_],48)
    for q in range(5):
        a0=q*2*math.pi/5; v=[]
        for i in range(n+1):
            t=i/n; r=.13+.72*t; w=.50*math.sin(math.pi*min(1,(.22+.80*t)))**.62*(1 if t<.96 else .82); pitch=math.atan2(.52,2*math.pi*max(r,.16)*.62); skew=.42*t*t
            for j in range(k+1):
                u=j/k-.5; c=u*w; th=.035*(1-t*.75)*(1-(2*u)**2)**.5; an=a0+skew+c*math.cos(pitch)/r; zz=c*math.sin(pitch)-.06*t*t; v.append((r*math.cos(an),r*math.sin(an),zz,th))
        P=[(X_,Y_,Z+t_) for X_,Y_,Z,t_ in v]+[(X_,Y_,Z-t_) for X_,Y_,Z,t_ in v]; N_=(n+1)*(k+1); f=[]
        for i in range(n):
            for j in range(k): c=i*(k+1)+j; f+=[(c,c+k+1,c+k+2,c+1),(N_+c,N_+c+1,N_+c+k+2,N_+c+k+1)]
        for j in range(k): c=n*(k+1)+j; f.append((c,N_+c,N_+c+1,c+1))
        b.add(P,f,M[B_])
    o=b.obj('kiep_prop',0,True); T=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(math.radians(-90),4,'X'); o.matrix_world=R.F@T@Matrix.Rotation(.22*I.T0,4,'Z')
    s=R.mb(); d=Vector((math.sin(rot),-math.cos(rot),0)); c=Vector((x,y,0)); s.rod(c+d*.12+Vector((0,0,z)),c+d*.62+Vector((0,0,z)),.075,M['kiep_steel'],32); q=c+d*.52; s.lathe((q.x,q.y,.02),[(.001,0),(.62,0),(.62,.1),(.58,.13),(.2,.17),(.13,.3),(.11,z-.16),(.15,z-.06),(.15,z+.08),(.001,z+.12)],M[W_],64); s.lathe((q.x,q.y,.02),[(.622,.03),(.63,.05),(.622,.07)],M[B_],64); R.out(s,'kiep_props',0,True)
    f=c-d*2.6; R.spot((f.x+.6,f.y,3.3),(x,y,z),60,40,(1,.86,.64)); R.spot((x+1.6,y+.4,3.3),(x,y,z),35,44,(1,.9,.76))
def vitrine(R,xw):
    """교역품 진열벽: 세계가 사고파는 것들. 칸마다 다른 물건"""
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(77); ya,yb=.55,11.2; nc,nr=9,4; W=(yb-ya)/nc; Z0,H=.62,.68; D=.42; xf=xw-D
    b.b(xw-.02,xw,ya,yb,.02,3.46,M['kiep_wald']); b.b(xf-.05,xw,ya-.04,yb+.04,.02,.14,M['kiep_blk']); b.b(xf-.03,xw,ya-.04,yb+.04,.14,Z0-.03,M['kiep_walh'])
    for i in range(nc): y=ya+i*W; b.b(xf-.045,xf-.03,y+.015,y+W-.015,.17,Z0-.06,M[W_]); b.b(xf-.055,xf-.045,y+W/2-.09,y+W/2+.09,Z0-.13,Z0-.12,M[B_])
    b.b(xf-.03,xw,ya-.04,yb+.04,Z0+nr*H,3.46,M['kiep_walh'])
    for j in range(nr+1): z=Z0+j*H; b.b(xf-.03,xw,ya-.04,yb+.04,z-.03,z,M['kiep_walh']); b.b(xf-.036,xf-.03,ya-.04,yb+.04,z-.02,z-.01,M[B_])
    for i in range(nc+1): y=ya+i*W; b.b(xf-.03,xw,y-.02,y+.02,Z0,Z0+nr*H,M[W_]); b.b(xf-.036,xf-.03,y-.004,y+.004,Z0,Z0+nr*H,M[B_])
    kinds=['wafer','coil','cells','coffee','crystal','cloth','chips','ingot','vase','rope','wafer2','spice','wood','gear','bottle','compass']
    seq=[0,4,7,2,10,5,1,6,3, 8,13,11,0,14,4,12,15,7, 2,5,6,9,3,13,10,1,8, 12,1,14,7,4,2,11,5,6]
    for q in range(nc*nr):
        i,j=q%nc,q//nc; y=ya+(i+.5)*W; z=Z0+j*H; k=kinds[seq[q]]; x=xf+.2; t=(k in('wafer','wafer2','crystal','chips','cells','ingot'))
        b.b(xw-.026,xw-.02,y-W/2+.02,y+W/2-.02,z,z+H-.03,M['kiep_em' if (i+j)%2 else 'kiep_ivy']); g.b(xf-.005,xf+.012,y-W/2+.05,y+W/2-.05,z+H-.045,z+H-.036,M['kiep_strip'])
        if k in('wafer','wafer2'):
            for a in(range(3) if k=='wafer' else range(1)):
                c=(x+.05*a,y+(a-1)*.27 if k=='wafer' else y,z+(.17 if k=='wafer' else .27)); R_a=.145 if k=='wafer' else .235; ax=Vector((-1,(a-1)*-.25 if k=='wafer' else .1,.22)); s.cyl(c,R_a,.004,M['kiep_wafer'],64,axis=ax); s.lathe((0,0,0),[(.001,0),(.002,0)],M[B_],3)
                e=ax.normalized(); u=e.cross(Vector((0,0,1))).normalized(); v=u.cross(e)
                for p in range(-7,8): w=math.sqrt(max(0,1-(p/7.6)**2))*R_a; d=e*.0045; [s.rod(Vector(c)+d+u_*(p/7.6*R_a)-v_*w,Vector(c)+d+u_*(p/7.6*R_a)+v_*w,.0007,M['kiep_steel'],4) for u_,v_ in((u,v),(v,u))]
                b.b(x-.02,x+.09,c[1]-.05,c[1]+.05,z,z+.03,M[B_])
        elif k=='coil':
            for a in(-1,1): s.cyl((x+.02,y+a*.22-.11,z+.17),.165,.22,M['kiep_cu' if a>0 else 'kiep_steel'],56,axis=Vector((0,1,0))); s.cyl((x+.02,y+a*.22-.112,z+.17),.06,.224,M['kiep_blk'],32,axis=Vector((0,1,0))); [s.lathe((0,0,0),[(.001,0),(.002,0)],M[B_],3)]; b.b(x-.08,x+.12,y+a*.22-.1,y+a*.22+.1,z,z+.02,M[W_])
        elif k=='cells':
            for a in range(9):
                for c in range(3): s.cyl((x-.08+c*.09,y-.34+a*.085,z),.034,.24,M['kiep_ct2' if (a+c)%3 else 'kiep_ct7'],24); s.cyl((x-.08+c*.09,y-.34+a*.085,z+.24),.012,.012,M[B_],14); s.lathe((x-.08+c*.09,y-.34+a*.085,z+.2),[(.0345,0),(.0345,.03)],M[B_],24)
        elif k in('coffee','spice'):
            for a in range(3):
                cy_=y-.3+a*.3; m='kiep_bk4' if k=='coffee' else ['kiep_ct3','kiep_ct0','kiep_bk11'][a]; s.lathe((x,cy_,z),[(.001,0),(.05,0),(.055,.02),(.13,.09),(.135,.1),(.125,.1),(.001,.07)],M[B_],36); s.lathe((x,cy_,z),[(.124,.095),(.07,.15),(.001,.2)],M[m],32)
                for _ in range(90 if k=='coffee' else 0): an=r.random()*6.28; q_=r.random()**.5*.12; s.sph((x+q_*math.cos(an),cy_+q_*math.sin(an),z+.1+(.12-q_)*.8),.0085,M['kiep_bk3' if r.random()<.4 else 'kiep_bk4'],4)
        elif k=='crystal':
            for a in range(3):
                cy_=y-.29+a*.29; m=f'kiep_x{(a+i+j)%4}'; b.b(x-.08,x+.08,cy_-.08,cy_+.08,z,z+.05,M['kiep_marb'])
                for _ in range(9):
                    an=r.random()*6.28; t_=r.uniform(.05,.55); h=r.uniform(.1,.27); d=Vector((math.cos(an)*t_,math.sin(an)*t_,1)).normalized(); p=Vector((x+.03*math.cos(an),cy_+.03*math.sin(an),z+.045)); w=r.uniform(.013,.027); b.cyl(p,w,h*.8,M[m],6,axis=d); b.cyl(p+d*h*.8,w,h*.2,M[m],6,.001,axis=d)
        elif k=='cloth':
            for a in range(4):
                for c in range(3-(a>1)): zz=z+.062+c*.108; s.cyl((x-.13,y-.33+a*.2+(c%2)*.03,zz),.055,.3,M[['kiep_ct0','kiep_ct1','kiep_vel','kiep_ct3','kiep_bk5','kiep_ct8','kiep_bk10'][(a*2+c)%7]],28,axis=Vector((1,0,0))); s.cyl((x-.134,y-.33+a*.2+(c%2)*.03,zz),.017,.31,M['kiep_page'],14,axis=Vector((1,0,0)))
        elif k=='chips':
            for a in range(2):
                for c in range(4):
                    cy_=y-.33+c*.22; zz=z+.17+a*.27; b.b(x+.06,x+.066,cy_-.09,cy_+.09,zz-.09,zz+.09,M['kiep_ct2']); b.b(x+.048,x+.06,cy_-.045,cy_+.045,zz-.045,zz+.045,M['kiep_steel']); b.b(x+.04,x+.048,cy_-.026,cy_+.026,zz-.026,zz+.026,M['kiep_wafer'])
                    for d in np.linspace(-.075,.075,8): b.b(x+.056,x+.0605,cy_+d-.004,cy_+d+.004,zz-.088,zz-.066,M[B_]); b.b(x+.056,x+.0605,cy_+d-.004,cy_+d+.004,zz+.066,zz+.088,M[B_])
                b.b(x+.0,x+.1,y-.44,y+.44,z+.055+a*.27,z+.07+a*.27,M[B_])
        elif k=='ingot':
            for c in range(3):
                for a in range(4-c): cy_=y-.33+a*.215+c*.107; zz=z+c*.075; w=.095; b.add([(x-.12,cy_-w,zz),(x+.12,cy_-w,zz),(x+.12,cy_+w,zz),(x-.12,cy_+w,zz),(x-.105,cy_-w*.8,zz+.07),(x+.105,cy_-w*.8,zz+.07),(x+.105,cy_+w*.8,zz+.07),(x-.105,cy_+w*.8,zz+.07)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M[['kiep_gold','kiep_cu','kiep_steel'][(i+j)%3]])
        elif k=='vase':
            for a,(n_,s_) in enumerate((('antique_ceramic_vase_01',1.),('ceramic_vase_03',1.),('brass_vase_02',.9))): place(n_,F,x,y-.3+a*.3,z,a,s_)
        elif k=='compass':
            place('vintage_binocular',F,x,y-.24,z+.1,1.3,1.7); place('horse_statue_01',F,x,y+.05,z,1.7,1.7); place('brass_goblets',F,x,y+.32,z,0,1.4)
        elif k=='wood':
            for a in range(5):
                for c in range(3): s.cyl((x-.14,y-.32+a*.16+(c%2)*.05,z+.075+c*.135),r.uniform(.055,.073),.3,M[['kiep_l3','kiep_l1','kiep_fig'][(a+c)%3]],26,axis=Vector((1,0,0)))
        elif k=='gear':
            for a,(rr,h) in enumerate(((.2,.24),(.13,.44),(.16,.2))):
                cy_=y-.26+a*.26; c=Vector((x+.05*a,cy_,z+h)); m=M[[B_,'kiep_steel','kiep_cu'][a]]; s.cyl(c,rr*.88,.045,m,48,axis=Vector((-1,0,0))); s.cyl(c+Vector((-.047,0,0)),rr*.25,.01,M['kiep_blk'],24,axis=Vector((-1,0,0)))
                for t_ in range(24): an=t_*math.pi/12; b.box((c.x-.022,c.y+rr*.93*math.cos(an),c.z+rr*.93*math.sin(an)),(.044,rr*.12,rr*.13),m,0,(an+math.pi/2,'X'))
                b.b(c.x-.03,c.x+.01,cy_-.01,cy_+.01,z,c.z,M['kiep_blk'])
        elif k=='bottle':
            for a in range(6): cy_=y-.36+a*.145; s.lathe((x,cy_,z),[(.001,0),(.042,0),(.044,.02),(.044,.2),(.03,.25),(.014,.28),(.014,.36),(.001,.36)],M[['kiep_x3','kiep_x0','kiep_bk0','kiep_x3','kiep_bk1','kiep_x1'][a]],28); s.cyl((x,cy_,z+.355),.015,.03,M[B_],16)
        elif k=='rope':
            for a in range(3): s.lathe((x,y-.28+a*.28,z),[(.12,.0)]+[(.12+.018*math.sin(t_*1.571*2+.0)*1.,.0+t_*.009) for t_ in range(1,22)]+[(.04,.2),(.04,.0)],M['kiep_bk9' if a!=1 else 'kiep_bk5'],36)
        if j<3 and i%2==(j%2): b.b(xf-.028,xf-.024,y-W/2+.02,y+W/2-.02,z,z+H-.03,M['kiep_glass'])
    for i in range(nc): y=ya+(i+.5)*W; g.sph((xf-.02,y,3.40),.0,M['kiep_dot'],3) if False else None
    R.out(b,'kiep_vit',.0025); R.out(s,'kiep_vits',0,True); R.out(g,'kiep_vitg',0,glow=True)
# ================= 지역연구 서고 =================
# ---- 동작(12초): 지구의가 돌아 동아시아에서 멈추면 왼쪽 서가의 지도책 세 권이 차례로 나와 펼쳐진다(유럽·중국·일본 동아시아). 지구의가 아프리카·중동으로 돌아오면 오른쪽 세 권이 펼쳐진다(대양주·인도·아프리카)
GTURN=math.radians(96); ATL=[(30,1.85),(15,2.1),(0,2.35),(270,7.45),(240,7.7),(225,7.95)]     # (서가 각도, 나오기 시작하는 때). 순서대로 지면 kiep_at0..5
def atlas(R,k,B,t0):
    """큰 지도책: 황동 받침이 서가에서 앞으로 나오고, 책이 책등을 축으로 좌우로 펼쳐졌다가 덮여 돌아간다. B: 서가 칸의 행렬(앞이 -y)"""
    w,h,th,c=.53,.90,.030,.006; T=ACT[2]; z0=1.232; cv=M['kiep_cov0' if k<3 else 'kiep_cov1']; gd=M['kiep_gold']; e=lambda t,a,d:I.smooth((I.lt(t,T)-t0-a)/d)
    out=lambda t:e(t,0.,.95)-e(t,3.0,.95); opn=lambda t:e(t,.6,1.05)-e(t,2.45,.95)
    nm=f'kiep_pg{k}'; m=mat(nm,'#ffffff',.8); N,p=nt(m); q=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); q.image=bpy.data.images.load(I.TX+f'kiep_at{k}.jpg',check_existing=True); N.t.links.new(q.outputs[0],p.inputs['Base Color']); N.t.links.new(q.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.16
    slide=lambda t:Matrix.Translation((-w/2*(1-opn(t)),.175-.43*out(t),z0))         # 덮였을 때는 책 가운데, 펼쳤을 때는 책등이 칸 가운데
    def add(b,n,fn,bv=0): o=b.obj(f'kiep_at{n}{k}',bv); o.matrix_world=B; I.anim(o,'fn',fn); return o
    def half_(s):                                                           # s=-1 앞표지 쪽(보는 이 앞), +1 뒤표지 쪽. 지면은 y=0
        b=MB(); y=lambda a,d:(min(s*a,s*d),max(s*a,s*d)); b.b(0,w-.012,*y(.0,th),.012,h-.012,M['kiep_page']); b.b(-.002,w,*y(th,th+c),0,h,cv)
        if s<0:                                                             # 표지: 금줄 두 겹과 나침반 별
            f=-(th+c+.0012)
            for i_,g_ in((.034,.009),(.058,.003)): [b.b(x0,x1,f-.0008,f+.001,a,d,gd) for x0,x1,a,d in((i_,w-i_,i_,i_+g_),(i_,w-i_,h-i_-g_,h-i_),(i_,i_+g_,i_,h-i_),(w-i_-g_,w-i_,i_,h-i_))]
            C=Vector((w/2,f,h*.56)); P=lambda a,r:C+Vector((r*math.sin(a),0,r*math.cos(a)))
            for j in range(8): a=j*math.pi/4; L=.15 if j%2==0 else .085; b.add([P(a,L)+Vector((0,-.001,0)),P(a+math.pi/8*1.1,.034),C+Vector((0,-.004,0)),P(a-math.pi/8*1.1,.034)],[(0,1,2),(0,2,3)],gd)
            [b.rod(P(a_,.105),P(a_+math.pi/20,.105),.0022,gd,5) for a_ in np.linspace(0,2*math.pi,41)[:-1]]; b.b(w*.3,w*.7,f-.0008,f+.001,h*.17,h*.176,gd); b.b(w*.36,w*.64,f-.0008,f+.001,h*.145,h*.149,gd)
        o=add(b,'c' if s<0 else 'd',lambda t:slide(t)@Matrix.Rotation(-math.pi*.955*opn(t) if s<0 else -math.pi*.045*opn(t),4,'Z'),.0012); return o
    for s in(-1,1): half_(s)
    for s in(-1,1):                                                         # 지면(그림)은 반쪽씩 따로 붙인다
        me=bpy.data.meshes.new(nm); u=lambda x:.5+s*.5*x; Y=s*-.0008; me.from_pydata([(0,Y,.012),(w-.012,Y,.012),(w-.012,Y,h-.012),(0,Y,h-.012)],[],[(0,1,2,3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[u(0),0,u(1),0,u(1),1,u(0),1]); me.materials.append(m); o=bpy.data.objects.new(f'kiep_atp{(s+1)//2}{k}',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=B; o['lg']='glow'
        I.anim(o,'fn',lambda t,s=s:slide(t)@Matrix.Rotation(-math.pi*.955*opn(t) if s<0 else -math.pi*.045*opn(t),4,'Z')@Matrix.Diagonal((1,1,1,1)))
    b=MB(); b.b(-.007,-.002,-th-c,th+c,0,h,cv); [b.b(-.0085,-.002,-th-c,th+c,h*q_,h*q_+.006,gd) for q_ in(.08,.24,.5,.76,.91)]; add(b,'s',lambda t:slide(t)@Matrix.Translation((0,(th+c+.004)*opn(t),0))@Matrix.Rotation(-math.pi/2*opn(t),4,'Z'))      # 책등
    b=MB(); b.b(-.57,.57,-.06,.05,-.016,-.004,M[B_]); b.b(-.57,.57,-.066,-.06,-.016,.006,M[B_]); [b.b(x_-.012,x_+.012,.05,.19,-.016,-.006,M[B_]) for x_ in(-.45,.45)]; add(b,'t',lambda t:Matrix.Translation((0,.175-.43*out(t),z0)))      # 받침과 레일
def globe(R,cx,cy,zc,rad):
    F=R.F; s=R.mb(); T=Matrix.Translation((cx,cy,zc))@Matrix.Rotation(-.9,4,'Z')@Matrix.Rotation(math.radians(23.4),4,'Y'); g=MB(); g.sph((0,0,0),rad,M['kiep_globe'],96); o=g.obj('kiep_globe',0,True); o.matrix_world=F@T; o.visible_glossy=False; q=o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_world=F@T@Matrix.Rotation(2.25,4,'Z')@Matrix.Scale(.985,4); q.visible_camera=q.visible_diffuse=q.visible_transmission=q.visible_shadow=False; q.visible_glossy=True          # 바닥과 천장 황동띠에 비치는 모습은 멈춘 지구의로(먼 곳까지 다시 그리지 않게)
    I.anim(o,'fn',lambda t:Matrix.Rotation(I.keys(t,[(0,2.25),(.15,2.25),(2.15,2.25-GTURN),(5.75,2.25-GTURN),(7.75,2.25)],ACT[2]),4,'Z'))
    m=MB(F@T); a0=rad+.035; n=96                                  # 자오환(양극을 잇는 황동 고리)
    pr=[(a0,-.03),(a0+.085,-.03),(a0+.085,.03),(a0,.03)]
    for i in range(n):
        u,w=2*math.pi*i/n,2*math.pi*(i+1)/n; q=[(r_*math.cos(t),y_,r_*math.sin(t)) for t in(u,w) for r_,y_ in pr]; m.add(q,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M[B_])
    for i in range(72): t=i*math.pi/36; m.box(((a0+.06)*math.cos(t),-.0305,(a0+.06)*math.sin(t)),(.045 if i%6==0 else .02,.002,.004),M['kiep_blk'],0,(-t,'Y'))
    for e in(-1,1): m.cyl((0,0,e*(rad-.0) if e>0 else -rad-.05),.022,.06,M[B_],20); m.sph((0,0,e*(rad+.15)),.03,M[B_],12)
    m.obj('kiep_merid',0,True)
    zr=zc-.02; r0=rad+.16; s.lathe((cx,cy,zr),[(r0,-.03),(r0+.24,-.03),(r0+.26,-.005),(r0+.25,.03),(r0,.03),(r0,-.03)],M[W_],96); s.lathe((cx,cy,zr),[(r0+.02,.0305),(r0+.02,.034),(r0+.2,.034),(r0+.2,.0305)],M[B_],96); s.lathe((cx,cy,zr),[(r0+.262,-.012),(r0+.27,0),(r0+.262,.012)],M[B_],96)
    for i in range(72): t=i*math.pi/36; s.rod((cx+(r0+.05)*math.cos(t),cy+(r0+.05)*math.sin(t),zr+.0345),(cx+(r0+(.17 if i%6==0 else .1))*math.cos(t),cy+(r0+(.17 if i%6==0 else .1))*math.sin(t),zr+.0345),.0016,M['kiep_blk'],4)
    for i in range(6):                                              # 깎은 다리 + 받침
        t=i*math.pi/3+.3; x,y=cx+(r0+.12)*math.cos(t),cy+(r0+.12)*math.sin(t); h=zr-.03-.14; p=[(.001,0),(.05,0),(.062,.03),(.05,.06),(.035,.08),(.06,.13),(.075,.22),(.06,.34),(.036,.42),(.05,.45),(.036,.48),(.045,.62*h/1.3),(.055,.86*h),(.04,.89*h),(.062,.93*h),(.062,h),(.001,h)]; s.lathe((x,y,.14),p,M[W_],28)
        for z_ in(.2+.0,.56): s.lathe((x,y,z_),[(.051,0),(.066,.008),(.051,.016)],M[B_],28)
        s.sph((x,y,.07),.055,M[B_],12); s.rod((x,y,.3),(cx,cy,.3),.026,M[W_],16)
    s.lathe((cx,cy,.24),[(.001,0),(.2,0),(.24,.03),(.24,.09),(.2,.12),(.09,.15),(.06,.3),(.09,.34),(.001,.4)],M[W_],48); s.lathe((cx,cy,.24),[(.242,.05),(.25,.06),(.242,.07)],M[B_],48); s.rod((cx,cy,.6),(cx,cy,zc-rad-.12),.03,M[B_],20)
    R.out(s,'kiep_gst',0,True)
def compass(R,cx,cy,r):
    """바닥 나침반 상감"""
    b=R.mb(); z=.0205; b.cyl((cx,cy,.018),r+.34,.003,M['kiep_marb'],128); s=R.mb()
    for a,w in((r+.34,.035),(r+.05,.02),(r*.52,.012)): s.lathe((cx,cy,.021),[(a,0),(a,.0022),(a+w,.0022),(a+w,0)],M[B_],128)
    for i in list(range(1,32,2))+list(range(2,32,4))+list(range(4,32,8))+list(range(0,32,8)):
        t=i*math.pi/16; L=r*(1.02 if i%8==0 else .86 if i%4==0 else .66 if i%2==0 else .5); wd=.085 if i%8==0 else .07 if i%4==0 else .05 if i%2==0 else .03; e=.0004*(4 if i%8==0 else 3 if i%4==0 else 2 if i%2==0 else 1); d,n=Vector((math.cos(t),math.sin(t),0)),Vector((-math.sin(t),math.cos(t),0)); c=Vector((cx,cy,.0212+e)); k=wd*L*2
        b.add([c,c+d*k+n*k*.5,c+d*L],[(0,2,1)],M[B_]); b.add([c,c+d*k-n*k*.5,c+d*L],[(0,1,2)],M['kiep_ivy' if i%4==0 else 'kiep_brz'])
    for i in range(72): t=i*math.pi/36; b.box((cx+(r+.2)*math.cos(t),cy+(r+.2)*math.sin(t),.0212),(.2 if i%6==0 else .1,.012,.0012),M[B_],t)
    R.out(b,'kiep_cmp',0); R.out(s,'kiep_cmps',0,True)
def room3(R):
    """세계지역연구1·2센터: 천장까지 닿는 원형 서고, 대형 지구의, 별처럼 매단 등"""
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(5); cx,cy,Rr=41.7,6.05,4.98; n=24
    A=[a for a in range(195,421,15)]; WIN=(255,285)
    for i,a in enumerate(A):
        t=math.radians(a); rot=t-math.pi/2; x,y=cx+Rr*math.cos(t),cy+Rr*math.sin(t)
        if a in WIN: cset(R,'bayo',[(lambda b:bayw(b,0,True,True),0,False,False)],x,y,0,rot)
        else:
            k_=[j for j,q in enumerate(ATL) if (q[0]-a)%360==0]; bay(R,[0,3,1,4,2,5,6,0,7,1,3,2,4,0,6,5][i%16],x,y,rot,ornament=not k_,tall=bool(k_))
            if k_: atlas(R,k_[0],F@Matrix.Translation((x,y,0))@Matrix.Rotation(rot,4,'Z'),ATL[k_[0]][1])
    for a in(A[0]-7.5,A[-1]+7.5):                                    # 끝판
        t=math.radians(a); q=Rr/math.cos(math.radians(7.5)); b.box((cx+(q+.19)*math.cos(t),cy+(q+.19)*math.sin(t),1.72),(.46,.12,3.42),M[W_],t); [b.box((cx+(q+k_)*math.cos(t)-e_*.063*math.sin(t),cy+(q+k_)*math.sin(t)+e_*.063*math.cos(t),1.72),(.014,.006,3.0),M[B_],t) for k_ in(.0,.38) for e_ in(-1,1)]; b.box((cx+(q+.19)*math.cos(t),cy+(q+.19)*math.sin(t),.09),(.5,.16,.14),M['kiep_walh'],t)
    a0,a1=A[-1]-360+7.5,A[0]-7.5; q=Rr                               # 앞쪽 열린 구간: 들보 고리 + 황동 기둥
    arc_box(b,cx,cy,q-.04,q+.3,a0,a1,3.18,3.44,M[W_],40); arc_box(b,cx,cy,q-.05,q-.04,a0,a1,3.205,3.218,M[B_],40); arc_box(b,cx,cy,q-.1,q+.36,a0,a1,3.40,3.44,M['kiep_walh'],40); arc_box(g,cx,cy,q+.02,q+.05,a0,a1,3.172,3.181,M['kiep_strip'],40)
    # 천장: 상아빛 면 + 방사 들보 + 빛 우물
    b.cyl((cx,cy,3.52),Rr+.42,.03,M['kiep_ivo'],96); 
    for i in range(n): t=math.radians(i*15+7.5); b.box((cx+3.05*math.cos(t),cy+3.05*math.sin(t),3.475),(3.8,.09,.13),M[W_],t); b.box((cx+3.05*math.cos(t),cy+3.05*math.sin(t),3.408),(3.7,.014,.005),M[B_],t)
    s.lathe((cx,cy,3.36),[(1.12,0),(1.3,0),(1.34,.05),(1.34,.17),(1.08,.17),(1.08,.04),(1.12,0)],M[W_],96); s.lathe((cx,cy,3.35),[(1.13,.008),(1.15,0),(1.19,0),(1.21,.008)],M[B_],96); g.cyl((cx,cy,3.47),1.1,.01,M['kiep_ocu'],96); s.lathe((cx,cy,3.41),[(.52,0),(.56,0),(.56,.05),(.52,.05),(.52,0)],M[B_],96)
    for i in range(12): t=i*math.pi/6; s.rod((cx+.55*math.cos(t),cy+.55*math.sin(t),3.43),(cx+1.1*math.cos(t),cy+1.1*math.sin(t),3.43),.011,M[B_],8)
    for q0,q1 in((Rr-.13,Rr-.10),): arc_box(g,cx,cy,q0,q1,A[0]-7.5,A[-1]+7.5,3.445,3.455,M['kiep_strip'],120)
    # 사다리 레일 + 사다리 2
    arc=[(cx+(Rr-.13)*math.cos(math.radians(t)),cy+(Rr-.13)*math.sin(math.radians(t)),2.44) for t in np.linspace(A[0]-7,A[-1]+7,100)]
    for p,q in zip(arc,arc[1:]): s.rod(p,q,.014,M[B_],10)
    for a in range(int(A[0]),int(A[-1])+8,15):
        t=math.radians(a+7.5); s.rod((cx+(Rr-.13)*math.cos(t),cy+(Rr-.13)*math.sin(t),2.44),(cx+(Rr+.02)*math.cos(t),cy+(Rr+.02)*math.sin(t),2.44),.012,M[B_],8); s.sph((cx+(Rr-.13)*math.cos(t),cy+(Rr-.13)*math.sin(t),2.44),.024,M[B_],10)
    for a in(201,349):                                              # 사다리는 지도책이 나오는 칸을 비켜 세운다
        t=math.radians(a); d,u=Vector((math.cos(t),math.sin(t),0)),Vector((-math.sin(t),math.cos(t),0)); c=Vector((cx,cy,0)); f=lambda k,e:c+d*(Rr-.72+.57*k)+u*e+Vector((0,0,.09+2.42*k))
        for e in(-.21,.21): s.rod(f(0,e),f(1.03,e),.019,M['kiep_walh'],12); s.cyl(f(0,e)-u*.012-Vector((0,0,.02)),.05,.024,M[B_],20,axis=u)
        for k in np.linspace(.09,.95,9): s.rod(f(k,-.21),f(k,.21),.0135,M[W_],10)
    compass(R,cx,cy,2.75); globe(R,cx,cy,1.68,.98)
    # 매단 등: 지구의를 감싸고 오르는 나선
    for i in range(66):
        k=i/65; t=k*2*math.pi*3.2+1.1; q=1.15+2.35*k**.9+r.uniform(-.12,.12); z=2.98-.02*k+.26*math.sin(k*9.5+.6)+r.uniform(-.08,.08); z=min(max(z-.08,2.5),3.2); x,y=cx+q*math.cos(t),cy+q*math.sin(t); w=r.choice([.045,.058,.075])
        s.rod((x,y,z+w),(x,y,3.52),.0016,M['kiep_brz'],5); s.lathe((x,y,z+w*.78),[(w*.62,0),(w*.55,.018),(.012,.034),(.008,.06),(.001,.06)],M[B_],20); g.sph((x,y,z),w*.62,M['kiep_bulb'],10); s.sph((x,y,z),w,M['kiep_glass'],12)
    R.glow(cx,cy,3.34,2.0,2.0,150,(1,.9,.72)); 
    for i in range(8): t=i*math.pi/4+.3; R.spot((cx+2.0*math.cos(t),cy+2.0*math.sin(t),3.3),(cx+(Rr)*math.cos(t),cy+(Rr)*math.sin(t),1.5),30,75,(1,.86,.66)) if not(45<math.degrees(t)%360<200) else None
    R.spot((38.6,9.4,3.2),(cx,cy,1.75),95,36,(1,.95,.86)); R.spot((41.0,10.2,3.2),(cx,cy,1.9),60,36,(1,.95,.86))
    for a_,c_ in((104,131),(139,166)):                               # 지구의를 바라보는 곡선 벤치
        arc_box(b,cx,cy,3.55,4.05,a_,c_,.12,.36,'x' and M['kiep_walh'],24); arc_box(b,cx,cy,3.62,3.98,a_+1,c_-1,.02,.12,M['kiep_blk'],24); arc_box(b,cx,cy,3.545,3.55,a_,c_,.31,.32,M[B_],24); arc_box(b,cx,cy,4.05,4.055,a_,c_,.31,.32,M[B_],24)
        w_=(c_-a_)/3; [arc_box(b,cx,cy,3.57,4.03,a_+k*w_+.12,a_+(k+1)*w_-.12,.36,.46,M['kiep_vel'],10) for k in range(3)]; arc_box(g,cx,cy,3.99,4.0,a_+1,c_-1,.1,.112,M['kiep_strip'],24)
    # 읽는 자리
    for a,q,rt in((206,3.55,.35),(300,3.6,0),(330,3.62,-.2),(28,3.6,.1)):
        t=math.radians(a); x,y=cx+q*math.cos(t),cy+q*math.sin(t); place('mid_century_lounge_chair',F,x,y,.022,t+math.pi/2+math.pi*0+rt+0,1.)
    for a in(221,315): t=math.radians(a); x,y=cx+3.65*math.cos(t),cy+3.65*math.sin(t); s.lathe((x,y,.02),[(.001,0),(.2,0),(.2,.015),(.03,.04),(.022,.52),(.05,.55),(.29,.555),(.29,.58),(.001,.58)],M[W_],40); s.lathe((x,y,.02),[(.291,.556),(.296,.567),(.291,.579)],M[B_],40); lamp(R,x,y,.6,t+math.pi/2,1.1); stack(R,x+.16,y-.12,.6,a,a%5,.8)
    windowseat(R,34.2,37.4,5); windowseat(R,40.2,43.2,6); windowseat(R,46.4,49.2,7)
    tree(R,34.3,2.6,s=1.25); tree(R,48.4,2.4,s=1.3,rot=2); tree(R,48.5,9.6,s=1.25,rot=4)
    # 끝벽: 다섯 도시의 시각(글자 없음)
    xe=R.END-.12; b.b(xe-.05,xe,11.3,19.5,.09,3.44,M[W_]); [b.b(xe-.056,xe-.05,y-.004,y+.004,.09,3.44,M[B_]) for y in np.arange(11.3,19.6,1.365)]
    for i,(y,h) in enumerate(((11.98,9),(13.35,1),(14.71,5.5),(16.08,19),(17.44,16))):
        c=Vector((xe-.05,y,2.05)); ax=Vector((-1,0,0)); P=lambda a,q,o:c+Vector((-o,math.sin(a)*-q,math.cos(a)*q)); s.cyl(c,.4,.05,M[B_],64,axis=ax); s.cyl(c+ax*.05,.36,.004,M['kiep_ivy'],64,axis=ax)
        for k in range(12): a=k*math.pi/6; s.rod(P(a,.29,.056),P(a,.335,.056),.006 if k%3==0 else .003,M['kiep_blk'],5)
        s.rod(P(math.pi/6*(h+10/60),-.04,.062),P(math.pi/6*(h+10/60),.2,.062),.008,M['kiep_blk'],6); s.rod(P(math.pi/3,-.05,.068),P(math.pi/3,.29,.068),.005,M['kiep_blk'],6); s.cyl(c+ax*.05,.018,.028,M[B_],16,axis=ax); R.spot((xe-1.1,y,3.4),(xe,y,1.9),14,50)
    b.b(xe-.5,xe-.06,12.0,16.4,.62,.68,M['kiep_walh']); b.b(xe-.46,xe-.06,12.05,16.35,.02,.62,M[W_])
    for y,k_,s_ in((12.4,'brass_vase_01',1.),(13.3,'marble_bust_01',1.),(15.0,'dutch_ship_medium',.022),(16.0,'brass_vase_02',1.)): place(k_,F,xe-.28,y,.68+(.06 if 'ship' in k_ else .03 if 'bust' in k_ else 0),math.pi/2 if 'bust' in k_ else 0,s_)
    R.out(b,'kiep_r3',.003); R.out(s,'kiep_r3s',0,True); R.out(g,'kiep_r3g',0,True,glow=True)
# ================= 공용: 바닥 길, 천장, 왼쪽 서가 =================
def dress(R):
    F=R.F; b=R.mb(); g=R.mb(); s=R.mb(); r=R_(9); X=[0]+R.PX+[R.END]
    for i in range(3):
        x0,x1=X[i]+(.12 if i else .02),X[i+1]-.12
        b.b(x0,x1,11.55,14.45,.019,.023,M['kiep_marb'])            # 녹색 대리석 길 + 황동 선
        for y in(11.55,14.45,11.75,14.25): b.b(x0,x1,y-(.018 if y in(11.55,14.45) else .006),y+(.018 if y in(11.55,14.45) else .006),.02,.0245,M[B_])
        # 길 위 천장: 황동 살대의 광천장(옛 은행 홀의 유리 천장처럼)
        for a,c in((11.15,11.78),(14.22,14.85)): b.b(x0,x1,a,c,3.08,3.5,M['kiep_walh']); b.b(x0,x1,a+.02,c-.02,3.074,3.08,M[W_]); b.b(x0,x1,(a+c)/2-.006,(a+c)/2+.006,3.068,3.075,M[B_])
        lay=R.mb(); lay.b(x0,x1,11.78,14.22,3.262,3.27,M['kiep_lay']); [lay.b(x0,x1,a,a+.17,3.256,3.262,M['kiep_layg']) for a in(11.80,14.03)]; R.out(lay,'kiep_layl',0)
        n=max(1,round((x1-x0)/2.36)); w=(x1-x0)/n
        for k in range(n):
            c=x0+(k+.5)*w; b.b(c-w/2-.05,c-w/2+.05,11.78,14.22,3.10,3.27,M['kiep_walh']) if k else None; b.b(c-w/2-.004,c-w/2+.004,11.78,14.22,3.094,3.1,M[B_])
            for q in(-1/3,0,1/3): b.b(c+q*w*.9-.008,c+q*w*.9+.008,11.78,14.22,3.238,3.262,M[B_])
            for y in(12.38,13.62): b.b(c-w/2,c+w/2,y-.008,y+.008,3.238,3.262,M[B_])
            for q,h in((.78,.009),(.5,.007)): s.lathe((c,13,3.236),[(q-h,0),(q+h,0),(q+h,.024),(q-h,.024),(q-h,0)],M[B_],64)
            R.light(c,13,3.22,w*.8,2.0,150,(1,.93,.82))
        for y in(11.785,14.215): g.b(x0+.1,x1-.1,y-.006,y+.006,3.082,3.09,M['kiep_led'])
        b.b(x0,x1,14.85,YW,3.46,3.5,M['kiep_ivo'])
        for x in np.arange(x0+.8,x1,1.6): b.b(x-.05,x+.05,14.85,YW,3.3,3.46,M['kiep_walh'])
        for x in np.arange(x0+1.6,x1-.5,3.2): R.light(x,17,3.27,1.2,2.6,120,(1,.91,.78))
        b.b(x0,x1,.1,11.15,3.56,3.58,M['kiep_ivo'] if i!=1 else M['kiep_wald']); R.light((x0+x1)/2,6.2,3.3,x1-x0-3,6.5,[240,330,120][i],(1,.93,.83))
    # 방1 천장: 호두나무 격자
    for x in np.arange(1.2,16.6,1.9): b.b(x-.06,x+.06,.1,11.15,3.36,3.56,M['kiep_walh'])
    for y in np.arange(1.0,11.1,1.7): b.b(.1,16.6,y-.05,y+.05,3.40,3.56,M['kiep_walh'])
    for x in np.arange(2.15,16,1.9):
        for y in(1.85,8.65,10.3): g.b(x-.32,x+.32,y-.03,y+.03,3.545,3.556,M['kiep_led']); R.light(x,y,3.5,.7,.4,34,(1,.9,.76))
    # 방3 모서리 천장등
    for x,y in((34.6,10.2),(35.0,3.0),(48.3,3.0),(48.3,9.6)): R.light(x,y,3.5,1.2,1.2,110,(1,.9,.76))
    # 왼쪽 벽: 끝없는 서가
    for i in range(3):
        x0,x1=X[i]+(.2 if i else .3),X[i+1]-(.2 if i<2 else .75); n=int((x1-x0)/BW); o=(x1-x0-n*BW)/2
        for k in range(n): bay(R,(k*5+i*3)%8,x0+o+(k+.5)*BW,YW-.42,0,ornament=k%2==0)
    lounge2(R,4.4,16.9,0); lounge2(R,11.2,16.9,1)
    for j,(x0,n) in enumerate(((20.0,4),(36.4,4))):                   # 긴 열람 탁자
        L=8.6; b.b(x0,x0+L,16.3,17.5,.7,.75,M['kiep_walh']); b.b(x0+.12,x0+L-.12,16.42,17.38,.75,.7525,M['kiep_leag']); b.b(x0-.004,x0+L+.004,16.296,17.504,.716,.726,M[B_])
        for x in(x0+.5,x0+L/2,x0+L-.5): b.b(x-.05,x+.05,16.5,17.3,.02,.7,M[W_]); b.b(x-.09,x+.09,16.4,17.4,.02,.07,M[W_])
        for k in range(n): lamp(R,x0+1.1+k*2.13,16.9,.7525,0,1.25); sheet(R,x0+1.4+k*2.05,16.66,.7527,.6,.4,r.uniform(-.2,.2)) if k%2==0 else laptop(R,x0+1.7+k*2.05,16.66,.7575,math.pi+.1)
        for k in range(8): place('dining_chair_02',F,x0+.7+k*1.03,16.0+r.uniform(-.05,.05),.02,math.pi+r.uniform(-.15,.15)); place('dining_chair_02',F,x0+.7+k*1.03,17.8,.02,r.uniform(-.15,.15))
    for x,y in((16.2,18.4),(18.0,15.4),(32.2,15.4),(34.2,15.4)): tree(R,x,y,s=r.uniform(1.1,1.3),rot=r.random()*6)
    R.out(b,'kiep_dr',.002); R.out(g,'kiep_drg',0,glow=True); R.out(s,'kiep_drs',0,True)
    # 간접광(벽·천장 채움)
    for x0,y0,w,h,e in((6.5,7,10,8,230),(25,6,12,8,300),(41.7,6,7,7,170),(8.5,17,12,3,90),(25,17,12,3,90),(41,17,12,3,90)): R.light(x0,y0,1.9,w,h,e,(1,.92,.8)).rotation_euler=(R.F@Matrix.Rotation(math.pi,4,'X')).to_euler()
def lounge2(R,x,y,seed):
    b=R.mb(); b.b(x-2.2,x+2.2,y-1.5,y+1.4,.02,.036,M['kiep_vel']); R.out(b,'kiep_rug',.006); place('sofa_03',R.F,x,y+.9,.036,math.pi); place('coffee_table_round_01',R.F,x,y-.2,.036); place('mid_century_lounge_chair',R.F,x-1.45,y-.9,.036,2.6); place('mid_century_lounge_chair',R.F,x+1.45,y-.9,.036,-2.6); stack(R,x+.12,y-.2,.525,.5,seed); place('brass_vase_03',R.F,x-.2,y-.1,.52,0,1.2)
def daylight(R):
    """창으로 드는 빛(남서향). 시간대별 조명 그룹에 붙여 그 룩에서만 보인다"""
    F=R.F; al=lambda x,y,z,w,h,e,c,d,lg,sp=180:(lambda o:(setattr(o,'matrix_world',F@(Matrix.Translation((x,y,z))@Vector(d).to_track_quat('-Z','Y').to_matrix().to_4x4())),o.__setitem__('lg',lg),setattr(o.data,'spread',math.radians(sp))))(R.light(x,y,z,w,h,e,c))
    for x in np.arange(.8,R.END-.5,1.6):
        if not 9.4<x<16.8:
            al(x,.33,1.65,1.45,2.3,420,(1,.93,.82),(-.22,.9,-.30),'sun_day',5); al(x,.33,1.65,1.45,2.3,260,(1,.95,.9),(-.34,.92,-.17),'sun_dusk',6); al(x,.33,1.65,1.45,2.3,20,(1,.85,.7),(.5,.8,-.3),'sun_dawn',8)
    for x in np.arange(2,R.END-1,4.): [al(x,.3,1.7,3.8,2.3,e,c,(0,1,-.12),lg,150) for e,c,lg in((900,(.97,.985,1),'env_day'),(150,(1,.72,.62),'env_dusk'),(200,(1,.86,.8),'env_dawn'),(46,(.34,.56,1),'env_night'))]
ACT={0:10,1:12,2:12}                                                        # 동작 한 바퀴(초)
LABS=[('macro',(4.3,13.0,1.62),(11.0,7.2,1.64),20),('trade',(20.5,12.6,1.9),(25.7,7.7,.76),21),('area',(36.2,12.6,1.62),(42.0,6.1,1.66),19)]
def hold(R,k,old):
    """방 k 에서 새로 생긴 동작은 카메라가 그 방에 있을 때만 움직인다(문 너머로 보이는 방은 쉬는 자세. 방마다 한 바퀴 길이가 다르다)"""
    Fi=R.F.inverted(); cam=lambda:bpy.context.scene.camera; here=lambda:cam() is not None and sum((Fi@cam().location).x>x for x in R.PX)==k
    for q in set(I.ANIM)-old:
        kind,B,a=I.ANIM[q]
        if kind=='fn': I.ANIM[q]=(kind,B,(lambda t,g=a[0]:g(t if here() else I.T0),))
def build(R):
    old=set(bpy.data.objects); kmats(); shell(R,fl=('kiep_floor',),ceil=('open',)*3,wall='kiep_wall',door='kiep_wal'); c=[o for o in bpy.data.objects if o.name.startswith('RB_ceil') and (o.matrix_world.translation-R.F.translation).length<.01][-1]; bpy.data.objects.remove(c)
    for k,f in enumerate((room1,room2,room3,dress,daylight)): n=set(I.ANIM); f(R); hold(R,k,n)
    for o in set(bpy.data.objects)-old:                              # 전구색이 겹쳐 주황으로 뭉치지 않게 중성 쪽으로 당김
        if o.type=='LIGHT' and o.get('lg') in(None,'int','glow'): c=o.data.color; o.data.color=[a+(b-a)*.55 for a,b in zip(c,(1,.965,.915))]
    for k in('kiep_fgoldl','kiep_fjadel','kiep_fgolda','kiep_fjadea'):         # 뱃길과 무역의 호는 흐르지 않는다(움직임은 주인공에게만)
        for n in M[k].node_tree.nodes:
            if n.name=='TIME': n.outputs[0].default_value=I.T0*.38
