from lib import *
R=random.Random(7)
def core_mat():
    m=mat('core','#e6e2da',.8); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; q=N.n('ShaderNodeSeparateXYZ',i0=g); cell=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',N.math('DIVIDE',q.outputs[0],5.5)),i1=N.math('FLOOR',N.math('DIVIDE',q.outputs[1],5.5)),i2=N.math('FLOOR',N.math('DIVIDE',q.outputs[2],4.0))).outputs[0]
    lit=N.math('GREATER_THAN',N.n('ShaderNodeTexWhiteNoise',Vector=cell).outputs[0],.32); k=N.n('ShaderNodeValue'); k.name='NIGHT'; k.outputs[0].default_value=0; p.inputs['Emission Color'].default_value=hexc('#ffd29a'); 
    # 방마다 다른 밝기와 색온도, 천장 쪽이 밝고 아래에는 가구 그림자
    w=N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeTexWhiteNoise',Vector=cell).outputs[1]); fz=N.math('FRACT',N.math('DIVIDE',q.outputs[2],4.0)); br=N.math('ADD',.4,N.math('MULTIPLY',w.outputs[1],.8)); gz=N.ramp(fz,[(0.,.30),(.35,.5),(.80,1.),(.86,2.4),(.93,2.4),(.95,.12)])
    f=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',N.math('MULTIPLY',q.outputs[0],1.1)),i1=N.math('FLOOR',N.math('MULTIPLY',q.outputs[1],1.1)),i2=N.math('FLOOR',N.math('DIVIDE',q.outputs[2],4.0))).outputs[0]; hg=N.math('MULTIPLY',N.n('ShaderNodeTexWhiteNoise',Vector=f).outputs[0],.52); sh=N.math('SUBTRACT',1,N.math('MULTIPLY',N.math('LESS_THAN',fz,hg),.72))
    e=N.math('MULTIPLY',N.math('MULTIPLY',lit,k.outputs[0]),N.math('MULTIPLY',N.math('MULTIPLY',br,N.n('ShaderNodeSeparateColor',i0=gz).outputs[0]),sh)); N.t.links.new(e,p.inputs['Emission Strength']); N.t.links.new(N.mix(w.outputs[2],hexc('#ffb877'),hexc('#ffe3c2')),p.inputs['Emission Color'])
def materials():
    m=mat('oak','#cfae84',.42); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; r=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=g,Angle=-ANG).outputs[0]
    b=N.n('ShaderNodeTexBrick',Vector=r,Color1=hexc('#d8b88f'),Color2=hexc('#bf9b70'),Mortar=hexc('#8f7350'),Scale=1,Mortar_Size=.006,Brick_Width=2.2,Row_Height=.22); N.t.links.new(b.outputs[0],p.inputs['Base Color'])
    def panel(name,col,w=1.8,h=1.0,rough=.38):
        m=mat(name,col,rough); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']
        r=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=g,Angle=-ANG).outputs[0]; q=N.n('ShaderNodeSeparateXYZ',i0=r)
        c=N.n('ShaderNodeCombineXYZ',i0=N.math('ADD',q.outputs[0],q.outputs[1]),i1=q.outputs[2]).outputs[0]
        b=N.n('ShaderNodeTexBrick',{'offset':0},Vector=c,Color1=(1,1,1,1),Color2=(.93,.93,.94,1),Mortar=(.35,.36,.38,1),Scale=1,Mortar_Size=.018,Brick_Width=w,Row_Height=h)
        x=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=hexc(col),i7=b.outputs[0]); N.t.links.new(x.outputs[2],p.inputs['Base Color'])
    panel('panel','#e9ebec'); panel('stone','#cfc8bd',1.2,.6,.6); panel('red','#b5545a'); panel('blue','#9cc9dc'); panel('green','#bcd79a'); panel('orange','#e0a560')
    mat('white','#eceeef',.4); mat('conc','#bfc0be',.75); mat('slab','#d9d9d6',.7); core_mat(); mat('dark','#23272b',.35); mat('mull','#c9ced2',.3,.6)
    mat('solar','#0d1a33',.12,.3,coat=1); mat('steel','#b9bec4',.28,1); mat('asphalt','#3b3d40',.85); mat('line','#e8e8e4',.6); mat('curb','#a9a8a4',.8); mat('trunk','#5b4636',.9)
    glass('glass','#7f9fb2',.16,.015,.38); glass('glassD','#3f5a6e',.2,.015,.55); glass('glassC','#e6f2f4',.03,.01,.03)
    m=mat('lamp','#ffd9a6',.5,emit=1.5); mat('lampw','#fff1dc',.5,emit=2); mat('street','#ffc98a',.5,emit=.01)
    m=mat('paver','#b9b4ab',.8); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; r=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=g,Angle=-ANG).outputs[0]
    b=N.n('ShaderNodeTexBrick',Vector=r,Color1=hexc('#c6c1b7'),Color2=hexc('#a29d94'),Mortar=hexc('#77736c'),Scale=1,Mortar_Size=.02,Brick_Width=1.2,Row_Height=.6)
    s=N.n('ShaderNodeSeparateXYZ',i0=r).outputs[0]; band=N.math('GREATER_THAN',N.math('FRACT',N.math('DIVIDE',s,9)),.86); N.t.links.new(N.mix(band,b.outputs[0],hexc('#6f6d6a')),p.inputs['Base Color'])
    m=mat('grass','#6f9440',.95); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']
    N.t.links.new(N.ramp(N.noise(g,.6,8,.75),[(.25,'#4d7030'),(.5,'#6c913f'),(.75,'#8dab55')]),p.inputs['Base Color']); bp=N.n('ShaderNodeBump',Strength=.6,Distance=.15,Height=N.noise(g,7,4)); N.t.links.new(bp.outputs[0],p.inputs['Normal'])
    m=mat('land','#6d8a4a',1); N,p=nt(m); G=N.n('ShaderNodeNewGeometry'); g=G.outputs['Position']
    N.t.links.new(N.ramp(N.noise(g,.012,9,.68),[(.3,'#33502a'),(.45,'#4a6b34'),(.6,'#6d8647'),(.78,'#94995f')]),p.inputs['Base Color']); at=N.n('ShaderNodeAttribute',{'attribute_name':'urban'}); src=p.inputs['Base Color'].links[0].from_socket; N.t.links.new(N.mix(at.outputs['Fac'],src,N.ramp(N.noise(g,.05,8,.7),[(.35,'#8f8d86'),(.6,'#b3afa6'),(.75,'#8a9670')])),p.inputs['Base Color']); bp=N.n('ShaderNodeBump',Strength=.35,Distance=4,Height=N.noise(g,.09,5,.6)); N.t.links.new(bp.outputs[0],p.inputs['Normal'])
    m=mat('water','#2c5160',.06); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; bp=N.n('ShaderNodeBump',Strength=.12,Distance=1,Height=N.noise(g,.12,5)); N.t.links.new(bp.outputs[0],p.inputs['Normal'])
    for i,(a,b_) in enumerate([('#3f6a2c','#7fa446'),('#4c7a34','#96b552'),('#37602f','#6c9440'),('#b0702c','#dda348')]):
        m=mat(f'leaf{i}',a,.7); N,p=nt(m); r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; N.t.links.new(N.mix(r,hexc(a),hexc(b_)),p.inputs['Base Color']); p.inputs['Subsurface Weight'].default_value=0
    # 아파트: UV(m) 기반 창문
    m=mat('apt','#e4e2dd',.6); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0])
    ua=N.math('DIVIDE',q.outputs[0],4.2); ub=N.math('DIVIDE',q.outputs[1],2.95); a=N.math('FRACT',ua); b=N.math('FRACT',ub)
    w=N.math('MULTIPLY',N.math('MULTIPLY',N.math('GREATER_THAN',a,.1),N.math('LESS_THAN',a,.9)),N.math('MULTIPLY',N.math('GREATER_THAN',b,.26),N.math('LESS_THAN',b,.86)))
    fr=N.math('LESS_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('MULTIPLY',ua,2)),.5)),.47); w=N.math('MULTIPLY',w,fr)
    cv=N.n('ShaderNodeTexWhiteNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',ua),i1=N.math('FLOOR',ub)).outputs[0]).outputs[0]; gl=N.ramp(cv,[(0,'#566b7a'),(.5,'#627886'),(.8,'#6d828e'),(1,'#8e9a9c')])
    tn=N.n('ShaderNodeAttribute',{'attribute_name':'tint'}).outputs['Fac']; band=N.math('MULTIPLY',N.math('LESS_THAN',N.math('FRACT',N.math('DIVIDE',q.outputs[0],25.2)),.166),.6); slab=N.math('MULTIPLY',N.math('LESS_THAN',b,.06),.35)
    wall=N.mix(band,N.ramp(tn,[(.0,'#ebe8e2'),(.35,'#e0d8cb'),(.65,'#d5d5d2'),(1,'#d8c3ab')]),hexc('#8f8678')); wall=N.mix(slab,wall,hexc('#77746f'))
    N.t.links.new(N.mix(w,wall,gl),p.inputs['Base Color']); N.t.links.new(N.math('SUBTRACT',.65,N.math('MULTIPLY',w,.5)),p.inputs['Roughness'])
    cell=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',ua),i1=N.math('FLOOR',ub),i2=7.3).outputs[0]
    lit=N.math('GREATER_THAN',N.n('ShaderNodeTexWhiteNoise',Vector=cell).outputs[0],.62); k=N.n('ShaderNodeValue'); k.name='NIGHT'; k.outputs[0].default_value=0
    p.inputs['Emission Color'].default_value=hexc('#ffc887'); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',w,lit),k.outputs[0]),p.inputs['Emission Strength'])

FH=4.0
def footprints():
    d={}
    for e in json.load(open(ROOT+'/data/buildings.json'))['elements']:
        if e['id'] in(587613063,587613064,587613066): d[{587613066:'B',587613063:'C',587613064:'D'}[e['id']]]=[ll(q['lon'],q['lat']) for q in e['geometry']][:-1]
    for k,p in d.items():
        if sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))<0: d[k]=p[::-1]
    return d
ACC={'B':'blue','C':'green','D':'orange'}
BOX={'B':[(11,1,.42,.62),(9,2,.62,.55),(6,2,.36,.58),(3,1,.6,.6),(1,1,.4,.5)],'C':[(11,1,.45,.75),(8,2,.64,.52),(6,1,.4,.7),(3,2,.58,.6),(1,1,.4,.6)],'D':[(11,1,.55,.7),(8,2,.42,.62),(4,2,.62,.55),(1,1,.56,.6)]}
OPEN={}      # 내부가 있는 층(동 → 0부터 센 층들). I.build 가 채운다
def tower(key,P,nf=12):  # 열리는 층은 맑은 유리·양끝 전면 유리
    n=len(P); ctr=np.mean(P,0); objs=[]; E=[]
    for i in range(n):
        a,b=np.array(P[i]),np.array(P[(i+1)%n]); L=np.linalg.norm(b-a); d=(b-a)/L; E.append((a,b,L,d,np.array([d[1],-d[0]])))
    plaza=np.array(st(85,56)); ends=[e for e in E if e[2]>5 and abs(e[3]@V)>.7 or (key=='D' and e[2]>5 and e[2]<30)]
    coll=bpy.data.collections.new('T_'+key); bpy.context.scene.collection.children.link(coll)
    inn=[tuple(ctr+(np.array(p)-ctr)*.8) for p in P]
    for f in range(nf):
        b=MB(); z=f*FH; r=random.Random(f*31+ord(key))
        op=f in OPEN.get(key,())
        if op:
            sb=MB(); sb.prism(P,z,z+.35,M['slab'],M['oak']); so=sb.obj(f'{key}_OPEN{f}',coll=coll); so['floor']=0
        else: b.prism(P,z,z+.35,M['slab']); b.prism(inn,z+.35,z+FH,M['core'])
        for a,q,L,d,no in E:
            ang=math.atan2(d[1],d[0]); mid=(a+q)/2
            b.box((*(mid+no*.12),z+.1),(L+.24,.4,.75),M['white'],ang)
            op=f in OPEN.get(key,()); isend=L<26 and L>5; near=np.linalg.norm(mid-plaza)<np.linalg.norm(ctr-plaza)
            va=[(*(a),z+.4),(*(q),z+.4),(*(q),z+FH),(*(a),z+FH)]
            if isend and not near and not op:
                b.box((*(mid),z+FH/2),(L,.3,FH),M['panel'],ang); b.box((*(mid+no*.05),z+FH/2),(L*.18,.3,FH-.7),M['glassD'],ang); continue
            b.add(va,[(0,1,2,3)],M['glassC' if op else 'glass' if not isend else 'glassD'])
            if L<5: b.box((*(mid),z+FH/2),(L,.25,FH),M['panel'],ang); continue
            step=1.6; k=int(L/step); long=L>26
            for j in range(k+1):
                c=a+d*(L*j/k); u=j/k
                band=long and 3<=f<=6 and .12<u<.86       # 중앙 커튼월 띠
                if isend or band: b.box((*(c+no*.08),z+FH/2),(.07,.22,FH),M['mull'],ang)
                else:
                    w=.72 if (j+f//2)%2 or r.random()<.25 else .3
                    b.box((*(c+no*.16),z+FH/2),(w,.42,FH),M['white'],ang)
            if long:
                for h in(.33,.72): b.box((*(mid+no*.04),z+FH*h),(L,.1,.06),M['mull'],ang)
            # 실내 천장 조명
        for q in range(0 if op else 26):
            i=r.randrange(n); a,c,L,d,no=E[i]
            if L<10: continue
            c0=a+d*L*r.uniform(.05,.95)-no*r.uniform(.5,1.7); b.box((*c0,z+FH-.12),(2.2,.3,.06),M['lampw'],math.atan2(d[1],d[0]))
        o=b.obj(f'{key}_F{f+1:02d}',coll=coll); o['floor']=f+1; objs.append(o)
    # 지붕
    b=MB(); z=nf*FH; b.prism(P,z,z+.4,M['slab'],M['conc'])
    for a,q,L,d,no in E: b.box((*((a+q)/2-no*.1),z+.8),(L,.35,1.7),M['white'],math.atan2(d[1],d[0]))
    lp=[e for e in E if e[2]>26]
    for a,q,L,d,no in lp[:3]:
        ang=math.atan2(d[1],d[0]); 
        for j in range(int(L/5)):
            for w in(6,10.5):
                c=a+d*(5*j+3)-no*w; b.box((*c,z+3.6),(4.6,4.1,.14),M['solar'],ang,tilt=(.16,'X')); b.rod((*c,z),(*c,z+3.5),.08,M['steel'],6)
        c=(a+q)/2-no*4; b.box((*c,z+.45),(L*.8,3,.2),M['grass'],ang)
    b.box((*ctr,z+1.8),(16,8,3.4),M['panel'],ANG); o=b.obj(f'{key}_ROOF',coll=coll); o['floor']=nf+1; objs.append(o)
    # 포인트 컬러 박스
    no=U if key=='B' else -U; pr=[float(np.array(p)@no) for p in P]; ext=max(pr); wv=[float(np.array(p)@V) for p,k in zip(P,pr) if k>ext-9]; d=V; L=max(wv)-min(wv); a=no*(ext-1.2)+V*min(wv)
    for f,h,u,w in BOX[key]:
        b=MB(); c=a+d*L*u+no*1.0; ang=math.atan2(d[1],d[0]); b.box((*c,(f)*FH+h*FH/2+.1),(L*w,5.0,h*FH-.3),M[ACC[key]],ang)
        o=b.obj(f'{key}_box{f}',.04,coll=coll); o['floor']=f+1; o['accent']=1; objs.append(o)
    return objs

def buildingA():
    F=Matrix.Translation((O[0],O[1],0))@Matrix.Rotation(ANG,4,'Z'); coll=bpy.data.collections.new('T_A'); bpy.context.scene.collection.children.link(coll)
    b=MB(F); W=M['panel']
    # 상부 매스: (s,z) 단면을 t방향으로 돌출
    pr=[(-4,25),(27,25),(43,31.5),(70,31.5),(70,43),(-4,51)]; t0,t1=-12,14
    vs=[(s,t0,z) for s,z in pr]+[(s,t1,z) for s,z in pr]; n=6
    b.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n) if i!=5]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],W)
    b.add([(-3.2,t0,25),(-3.2,t1,25),(-3.2,t1,50.5),(-3.2,t0,50.5)],[(0,3,2,1)],M['glassD'])
    for y in np.linspace(t0+1,t1-1,12): b.box((-3.3,y,37.5),(.15,.09,25),M['mull'])
    for z in np.arange(27,50,2): b.box((-3.3,1,z),(.15,25,.08),M['mull'])
    for y in(t0+.4,t1-.4): b.box((-3.9,y,38),(1.2,.8,26),W)
    b.box((-3.9,1,25.4),(1.2,26,.8),W); b.box((-3.9,1,50.6),(1.2,26,.8),W)
    r=random.Random(3)
    for sd,y in((1,t1),(-1,t0)):
        for z0,hh in((26.4,5.2),(33,5.4),(40,3.6)):
            for s in np.arange(2,68,1.35):
                lo=25 if s<27 else min(31.5,25+(s-27)*.41); hi=51-(s+4)*8/74
                if z0<lo+.6 or z0+hh>hi-1 or r.random()<.24: continue
                b.box((s,y+sd*.03,z0+hh/2),(.55,.16,hh),M['glassD'])
        for s in np.arange(4,62,9): 
            for k in range(3): b.box((s+k*1.3,y+sd*.03,51-(s+4)*8/74-1.9),(.6,.16,2),M['dark'])
    # 필로티 + 중간 띠
    for s in(0,7,14):
        for t in(-9,-2,5,12):
            b.cyl((s,t,18.5),.85,6.6,M['conc'],24); 
            if t in(-9,12) or s==0: b.rod((s-1.2,t,0),(s+.9,t,14),1.0,M['conc'],24)
    b.b(-7,27,-14,17,13.5,18.6,M['stone'])
    for y in(17.03,-14.03):
        for s in np.arange(-5,25,5): b.box((s+1.9,y,16.2),(4.2,.12,1.9),M['glassD'])
    for t in np.arange(-12,16,5): b.box((-7.03,t+1.9,16.2),(.12,4.2,1.9),M['glassD'])
    # 유리 코어
    b.b(12,70,-10,11.5,.2,31.5,M['core']) ; b.b(11,71,-11.5,13,.2,31.6,M['glass'])
    for z in np.arange(2,31,2):
        for y in(13.05,-11.55): b.box((41,y,z),(60,.12,.09),M['mull'])
    for s in np.arange(11,71.5,2):
        for y in(13.05,-11.55): b.box((s,y,16),(.09,.12,31),M['mull'])
    b.b(45,65,12,19,22,30.5,M['red'])
    for s in np.arange(46.5,64,1.5): b.box((s,19.03,26.3),(.45,.14,5.6),M['glassD'])
    # 로비 파빌리온
    b.b(38,68,13,31,11.2,12.2,M['white']); b.b(39,67,13,30,0,.4,M['slab'])
    b.add([(38.5,30.5,0),(67.5,30.5,0),(67.5,30.5,11.2),(38.5,30.5,11.2)],[(3,2,1,0)],M['glass']); b.add([(38.5,13,0),(38.5,30.5,0),(38.5,30.5,11.2),(38.5,13,11.2)],[(3,2,1,0)],M['glass'])
    for s in np.arange(38.5,68,1.8): b.box((s,30.55,5.6),(.08,.16,11.2),M['mull'])
    for t in np.arange(13,31,1.8): b.box((38.45,t,5.6),(.16,.08,11.2),M['mull'])
    for z in(2.8,5.6,8.4): b.box((53,30.55,z),(29,.16,.08),M['mull']); b.box((38.45,22,z),(.16,17,.08),M['mull'])
    # 링 캐노피
    ring=20; cx,cy,ri=26,25,3.6; X0,X1,Y0,Y1=14,38.5,14,34
    for z0,flip in((6.3,0),(5.7,1)):
        inn=[(cx+ri*math.cos(a),cy+ri*math.sin(a),z0) for a in np.linspace(0,2*math.pi,33)[:-1]]; out=[]
        for a in np.linspace(0,2*math.pi,33)[:-1]:
            c,s_=math.cos(a),math.sin(a); k=min((X1-cx)/c if c>0 else (X0-cx)/c if c<0 else 1e9,(Y1-cy)/s_ if s_>0 else (Y0-cy)/s_ if s_<0 else 1e9); out.append((cx+c*k,cy+s_*k,z0))
        fs=[(i,i+32,(i+1)%32+32,(i+1)%32) for i in range(32)]; b.add(inn+out,[q[::-1] if flip else q for q in fs],W)
    b.lathe((cx,cy,5.7),[(ri,0),(ri,.6),(ri+.2,1.0),(ri+2.0,.9),(ri+2.2,.6)],M['white'],48)
    b.b(X0,X1,Y1-.1,Y1,5.7,6.3,M['white']); b.b(X0,X0+.1,Y0,Y1,5.7,6.3,M['white'])
    for s,t in((16,32),(24,32.5),(32,32.5),(16,22)): b.rod((s,t,0),(s-1.8,t,5.7),.32,M['white'],16); b.rod((s,t,0),(s+1.8,t,5.7),.32,M['white'],16)
    # 남서측 저층부 + 옥상정원
    for s0,s1,t0_,t1_,h in((24,58,-30,-12,9),(50,78,-40,-24,7)):
        b.b(s0,s1,t0_,t1_,0,h,W); b.b(s0+1,s1-1,t0_+1,t1_-1,h,h+.25,M['grass']); b.box(((s0+s1)/2,t0_-.03,h/2),((s1-s0)*.7,.2,h*.45),M['glassD'])
    # 지붕 태양광
    for s in np.arange(2,64,5):
        for t in(-7,-1,6): z=51-(s+4)*8/74; b.box((s,t,z+2.6),(4.7,5.2,.14),M['solar'],0,(.1,'Y')); b.rod((s,t,z),(s,t,z+2.5),.09,M['steel'],6)
    o=b.obj('A_main',coll=coll,smooth=True); return [o]

def site():
    F=Matrix.Translation((O[0],O[1],0))@Matrix.Rotation(ANG,4,'Z'); b=MB(F)
    b.b(-42,176,-44,128,-.3,.02,M['paver'])
    # 대계단·데크
    for i in range(20): b.b(26+i*.9,45,37,70,i*.25,(i+1)*.25,M['conc'])
    b.b(44,100,31,90,.0,5,M['stone']); b.b(44,100,31,90,5,5.04,M['paver'])
    b.b(36,70,71,90,0,5,M['panel']); b.b(38,68,73,88,5,5.12,M['grass']); b.b(36,70,70.6,71,5,6,M['white'])
    b.b(70,86,42,64,5.04,5.1,M['grass']); b.b(72,84,45,50,5.1,5.16,M['water'])
    b.b(89,97,34,80,8.6,9.2,M['white']); b.b(90,96,36,78,5,8.6,M['glass']); 
    for t,c in((44,'red'),(54,'orange'),(64,'blue'),(73,'green')): b.b(88.6,89.6,t-3,t+3,7.7,8.4,M[c])
    # 잔디
    lawns=[(-36,-6,28,54),(-36,-4,66,98),(2,24,74,100),(-30,8,-34,-18),(-34,-8,108,124),(4,60,121,127)]
    for s0,s1,t0,t1 in lawns: b.b(s0,s1,t0,t1,.02,.16,M['grass'])
    for i in range(7):     # 동측 정원: 잔디 띠
        s0=106+i*9.2; b.b(s0,s0+7,28,54,.02,.18,M['grass']); b.b(s0,s0+7,59,88,.02,.18,M['grass'])
    b.b(118,131,36,50,.1,.24,M['water'])
    for t in(43,):                                           # 정자
        for a in range(6): b.cyl((124.5+2.6*math.cos(a*math.pi/3),t+2.6*math.sin(a*math.pi/3),.2),.14,3,M['trunk'],8)
        b.lathe((124.5,t,3.1),[(4,0),(3.6,.35),(1.6,1.3),(.1,2.3)],M['dark'],6)
    # 표석
    b.b(-16,-13,57,64,.02,.7,M['stone']); o=b.obj('Site')
    r=MB(F); r.sph((-14.5,60.5,2.1),1,M['conc'],14,1.35); ro=r.obj('Rock',smooth=True)
    for v in ro.data.vertices:
        l=F.inverted()@v.co; l.y=60.5+(l.y-60.5)*2.7; l.x=-14.5+(l.x+14.5)*.75; v.co=F@l; v.co+=noise.noise_vector(v.co*.7)*.28
    # 표석 글자
    cu=bpy.data.curves.new('sign','FONT'); cu.body='세종국책연구단지'; cu.font=bpy.data.fonts.load('/usr/share/fonts/truetype/nanum/NanumSquareRoundB.ttf'); cu.size=.62; cu.extrude=.05; cu.align_x='CENTER'; cu.materials.append(M['dark'])
    t=bpy.data.objects.new('sign',cu); bpy.context.scene.collection.objects.link(t); t.matrix_world=F@Matrix.Translation((-15.45,60.5,2.0))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')

def treeproto(name,leaf,n=420,h=7,w=2.6,size=.42,seed=0,con=False):
    r=random.Random(seed); b=MB(); b.cyl((0,0,0),.05*w,h*.55,M['trunk'],7,.025*w)
    blobs=[(r.gauss(0,.33)*w,r.gauss(0,.33)*w,h*r.uniform(.5,.85),w*r.uniform(.42,.68)) for _ in range(7)]
    for i in range(n):
        if con: z=r.random()**1.3; a=r.random()*6.28; q=w*(1-z)*.8*r.uniform(.6,1); c=Vector((q*math.cos(a),q*math.sin(a),h*(.15+.85*z)))
        else:
            x,y,z,q=blobs[r.randrange(7)]; d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); c=Vector((x,y,z))+d*q*r.uniform(.75,1.05)
        u=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.6))).normalized(); v=u.orthogonal().normalized()*size*r.uniform(.6,1.1); u=u*size*r.uniform(.6,1.1)
        b.add([c-u,c-v*.6,c+u,c+v*.6],[(0,1,2,3)],leaf)
    o=b.obj(name); o.location=(0,0,-9000); return o

WID={'primary':22,'tertiary':13,'residential':8,'service':5.5,'pedestrian':5,'footway':2.4,'secondary':16,'trunk':22}
def cars(lst):
    r=random.Random(2); cols=['#e8e9ea','#17191c','#8b9096','#f4f4f2','#2c4a78','#9e2f2f','#c9ccd0']; protos=[]
    for i,c in enumerate(cols):
        m=mat(f'car{i}',c,.25,.3,coat=1); b=MB(); b.box((0,0,.62),(4.5,1.8,.6),m); 
        b.add([(-1.7,-.82,.92),(1.1,-.82,.92),(1.1,.82,.92),(-1.7,.82,.92),(-1.1,-.68,1.45),(.35,-.68,1.45),(.35,.68,1.45),(-1.1,.68,1.45)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M['dark'])
        for x in(-1.4,1.4):
            for y in(-.8,.8): b.rod((x,y-.12,.33),(x,y+.12,.33),.33,M['dark'],14)
        o=b.obj(f'carp{i}',.12); o.location=(0,0,-9000); protos.append(o)
    for x,y,z,a in lst:
        o=r.choice(protos).copy(); o.location=(x,y,z); o.rotation_euler=(0,0,a); bpy.context.scene.collection.objects.link(o)
def trees(_,street,forest):
    r=random.Random(4); near=[treeproto(f'tn{i}',M[f'leaf{i}'],2600,8,3.0,.24,i) for i in range(3)]+[treeproto('tp',M['leaf2'],1600,9,2.2,.26,9,True)]
    far=[treeproto(f'tf{i}',M[f'leaf{i%3}'],90,9,3.6,1.25,20+i,i==2) for i in range(4)]
    P=[]
    def S(s,t,k=1): x,y=st(s,t); P.append((x,y,.1,k*r.uniform(.6,.95)))
    for s in np.arange(107,170,9.2):
        for t in(30,40,63,73,85): 
            if r.random()<.8 and not(115<s<134 and t==40): S(s+r.uniform(1,5),t+r.uniform(-2,2))
    for s in np.arange(-34,-8,8):
        for t in(30,51,68,95): S(s+r.uniform(-1,1),t)
    for s in np.arange(4,24,5): S(s,77); S(s,96)
    for s in np.arange(-36,170,9): S(s,-42,1.1); S(s,126,1.1)
    for t in np.arange(-38,124,9): S(174,t,1.1)
    for t in np.arange(-38,20,9): S(-39,t,1.1)
    for t in np.arange(105,124,9): S(-39,t,1.1)
    for t in(75,80,86): P.append((*st(42+t%7,t),5.1,.5))
    scatter('TN',P+[p for p in street if abs(p[0])<420 and abs(p[1])<420 and not(-41<to_st(*p[:2])[0]<176 and -43<to_st(*p[:2])[1]<127)],near)
    Q=[p for p in street if not(abs(p[0])<420 and abs(p[1])<420)]+forest; scatter('TF',Q,far)
