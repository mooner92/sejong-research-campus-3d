"""반곡동 전역: 실제 고도·수면·건물·도로 + 기관 자리(sites.json)"""
from lib import *
from mathutils import noise
import exterior as X
from PIL import Image,ImageDraw,ImageFilter
DD=ROOT+'/data/'; J=lambda f:json.load(open(DD+f))
SITES=J('sites.json'); BASE=36.0           # 단지 바닥(해발 약 36m)을 z=0으로
STEP=10.; E0=4600.; N=int(2*E0/STEP)+1; AX=np.linspace(-E0,E0,N); Hg=None; WM=None
def raster(polys,grow=0,ss=1):
    im=Image.new('L',(N,N)); d=ImageDraw.Draw(im)
    for p in polys: d.polygon([((x+E0)/STEP,(y+E0)/STEP) for x,y in p],fill=255)
    if grow: im=im.filter(ImageFilter.GaussianBlur(grow))
    return np.asarray(im,float)/255
def blur(a,s): 
    r=int(3*s); k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)); k/=k.sum(); f=lambda v:np.convolve(np.pad(v,r,'edge'),k,'valid')
    return np.apply_along_axis(f,0,np.apply_along_axis(f,1,a))
# 단지 둘레 길의 높이(m). 2000년대 고도 자료는 공사 전 지형이라 4로 +19, 절재로 서쪽 -8 처럼 실제와 다르다. 사진·단면도·Copernicus 로 다시 정한 값을 길 가운뎃선에 못박고 그 사이는 얇은 막처럼 잇는다
# (x, y, z) z=None 은 옛 자료 값 그대로(길이 원래 지형과 만나는 끝). 두 번째 값은 못박는 반폭
ZY=1.2                                       # 제2연구청사 터 바닥(sur_land.ZY 가 읽는다)
RZ=[([(-337,-198,None),(-318,-174,.05),(-303,-155,.7),(-214,-42,1.2),(-190,-12,.7),(-166,19,.15),(-150,39,0),(-94,109,0),(-77,136,0),(-56,162,-.4),(-36,187,-1),(-23,203,-1.7),(23,263,-4.6)],11),     # 시청대로
    ([(-343,-194,None),(-324,-168,-.2),(-309,-149,.5),(-221,-36,1.2),(-184,10,.4),(-160,40,0),(-99,116,0),(-77,136,0)],11),
    ([(23,263,-4.6),(64,318,-7.5),(105,372,-10.3),(146,425,-12.6),(186,480,None)],17),
    ([(-221,-36,1.2),(-204,-50,1.3),(-160,-85,3.0),(-124,-114,4.6),(-98,-134,5),(-72,-155,5),(-32,-188,6.8),(18,-229,10.4)],10),                                                                            # 국책연구원4로
    ([(18,-229,10.4),(35,-198,7.9),(49,-173,6.0),(61,-151,4.2),(79,-119,1.7),(95,-90,.2),(109,-65,0),(122,-41,0),(148,6,0),(179,61,.1),(203,106,2),(234,149,None)],11),                 # 한누리대로 북서 차도
    ([(34,-237,11),(50,-208,8.7),(64,-183,6.6),(78,-158,4.6),(95,-128,2.3),(110,-100,.6),(121,-78,.2),(135,-53,.1),(165,3,.1),(194,53,.2),(216,97,2.2),(247,139,None)],11),               # 한누리대로 남동 차도
    ([(18,-229,10.4),(-20,-297,12.7),(-50,-350,14.7),(-62,-372,15.4),(-72,-392,15.8),(-97,-439,None)],11),([(34,-237,11),(13,-277,12.2),(-14,-327,14),(-32,-361,15.1),(-52,-398,15.8),(-80,-452,None)],11),
    ([(-84,211,-1.7),(-61,196,-1.3),(-36,187,-1),(-18,176,-.8),(40,145,-.5),(110,105,-.1),(161,72,.1),(179,61,.1),(194,53,.2)],12),       # 절재로. 햇무리교 받침은 강변길이 바로 밑을 지나 옛 땅 그대로 두고 다리가 받는다
    ([(194,53,.2),(211,44,.8),(224,38,1.4),(228,34,1.6),(228,27,1.8),(217,-7,2.4),(207,-42,3.0),(196,-86,3.9),(187,-111,4.5),(174,-140,5.4),(161,-170,7),(148,-199,None),(135,-229,None),(105,-296,None)],9),      # 국책연구원5로
    ([(34,-237,11),(44,-244,None),(105,-296,None)],8),([(-324,-168,-.2),(-318,-174,.05),(-305,-182,2.3),(-286,-197,5.1),(-267,-211,6.6),(-248,-226,7.55),(-229,-241,8.65),(-210,-255,9.85),(-191,-270,11.1),(-173,-285,12.3)],10),([(-173,-285,12.3),(-112,-332,14.5),(-71,-366,15.3),(-62,-372,15.4)],9),      # 5로 어귀, 3로(조세재정연·법제연 마당이 지금의 보도 높이에 맞춰 있어 앞 구간은 전과 같은 높이)
    ([(-173,-285,12.3),(-167,-278,11.9),(-78,-162,5.2),(-72,-155,5)],9)]                                                                                                                     # 국책연구원로 북쪽
RO=[(-345,-172),(-322,-122),(-306,-60),(-292,0),(-244,38),(-205,82),(-162,132),(-134,168),(-112,200),(-98,215),(-92,234),(-70,262),(-20,312),(40,384),(100,452),(186,492),(300,385),(332,300),(300,212),(262,160),(284,60),(292,-60),(266,-130),(236,-182),(196,-206),(150,-204),(135,-229),(105,-296),(60,-332),(-10,-404),(-72,-440),(-112,-430),(-138,-376),(-173,-285),(-318,-174)]      # 다시 잇는 범위: 이 밖은 옛 지형 그대로
def reroad(H,pads):
    """H 의 RO 안쪽을 길 높이(RZ)와 못박은 부지(pads: [(다각형들, z)])를 지나는 막으로 바꾼다"""
    i0,i1,j0,j1=[int((v+E0)/STEP) for v in(-420,400,-480,540)]; sl=(slice(j0,j1),slice(i0,i1)); X,Y=np.meshgrid(AX[i0:i1],AX[j0:j1]); O=H[sl]; Z=O.copy(); fix=raster([RO])[sl]<.5
    def old(x,y): fx,fy=(x+E0)/STEP,(y+E0)/STEP; i,j=int(fx),int(fy); u,v=fx-i,fy-j; return H[j,i]*(1-u)*(1-v)+H[j,i+1]*u*(1-v)+H[j+1,i]*(1-u)*v+H[j+1,i+1]*u*v
    for ps,z in pads: m=raster(ps)[sl]>.5; Z[m]=z; fix|=m
    d=np.full(X.shape,1e9); zz=np.zeros(X.shape)
    for L,w in RZ:
        P=[(x,y,old(x,y) if z is None else z) for x,y,z in L]
        for (x0,y0,a),(x1,y1,b) in zip(P,P[1:]): l2=(x1-x0)**2+(y1-y0)**2; t=np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/l2,0,1); q=np.hypot(X-x0-t*(x1-x0),Y-y0-t*(y1-y0)); m=(q<w)&(q<d); d[m]=q[m]; zz[m]=(a+(b-a)*t)[m]
    m=(d<1e8)&~fix; Z[m]=zz[m]; fix|=m
    k=np.full(X.shape,-1); u=np.argwhere(~fix); k[~fix]=np.arange(len(u)); A=np.zeros((len(u),len(u)),'f4'); r=np.zeros(len(u),'f4')      # 라플라스: 못박지 않은 칸은 네 이웃의 평균
    for n,(j,i) in enumerate(u):
        A[n,n]=4
        for p,q in((j-1,i),(j+1,i),(j,i-1),(j,i+1)):
            if k[p,q]<0: r[n]+=Z[p,q]
            else: A[n,k[p,q]]=-1
    Z[~fix]=np.linalg.solve(A,r); o=H.copy(); o[sl]=Z; return o
def ground():
    global Hg,WM
    z=np.load(DD+'dem.npz'); a=z['ax']; D=np.clip(z['H'],8,400).astype(float); XX,YY=np.meshgrid(AX,AX)
    fx=np.clip((AX-a[0])/20,0,len(a)-1.001); i=fx.astype(int); u=fx-i
    R=D[:,i]*(1-u)+D[:,i+1]*u; R=R[i]*(1-u[:,None])+R[i+1]*u[:,None]
    S=blur(R,7); k=np.clip((S-58)/25,0,1); H=S*(1-k)+R*k-BASE           # 도심은 건물 노이즈 제거, 산은 원본
    wp=[]
    for e in J('water.json')['elements']:
        gs=[e['geometry']] if e.get('geometry') and e['tags'].get('natural')=='water' else [m['geometry'] for m in e.get('members',[]) if m.get('geometry')]
        wp+=[[ll(q['lon'],q['lat']) for q in g if q] for g in gs]
    WM=raster(wp); wb=np.clip(blur(WM,2)*1.3,0,1); bank=np.clip(blur(WM,14)*2.2,0,1)
    H=np.minimum(H,(H*(1-bank)+(-14)*bank)); H=H*(1-wb)+(-24)*wb          # 수면 z=-20
    nz=np.random.RandomState(0).normal(0,1,H.shape); H+=blur(nz,2)*6*k
    # 기관 부지는 평탄화(나중에 상세 모델을 얹을 자리)
    camp=[X.st(-46,-48),X.st(180,-48),X.st(180,132),X.st(-46,132)]
    def pad(H,polys,z,m): w=np.clip(blur(raster(polys),max(1,m/STEP/1.5))*2.2,0,1); w=np.maximum(w,raster(polys)); return H*(1-w)+z*w
    Hg=H
    Q={}                                       # 연구원 부지의 높이는 건물이 묶여 있어 옛 지형에서 잰 값을 지킨다
    for s in SITES:
        if s['id']=='SNRC': continue
        ps=s['footprint'] or [s['lot']]; c=np.array(s['center']); Q[s['id']]=[[tuple(c+(np.array(p)-c)*(1+2*s['pad_margin']/max(s['size_m']))) for p in pp] for pp in ps]
        s['z']=ZY if s['id']=='SNRC2' else float(np.median([h(*p) for pp in ps for p in pp])); Hg=H=H if s['id']=='SNRC2' else pad(H,Q[s['id']],s['z'],s['pad_margin'])
    lot=next(s for s in SITES if s['id']=='SNRC2')['lot']; ep=next(s for s in SITES if s['id']=='EPIS')
    H=reroad(H,[(Q['EPIS'],ep['z']),([[tuple(np.mean(lot,0)+(np.array(p)-np.mean(lot,0))*.8) for p in lot]],ZY),([camp],-.35)]); w=raster([camp]); Hg=H*(1-w)-.35*w
def h(x,y):
    fx=min(max((x+E0)/STEP,0),N-1.001); fy=min(max((y+E0)/STEP,0),N-1.001); i,j=int(fx),int(fy); u,v=fx-i,fy-j
    return float(Hg[j,i]*(1-u)*(1-v)+Hg[j,i+1]*u*(1-v)+Hg[j+1,i]*(1-u)*v+Hg[j+1,i+1]*u*v)
def terrain():
    XX,YY=np.meshgrid(AX,AX); me=bpy.data.meshes.new('Land'); idx=np.arange(N*N).reshape(N,N); F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
    me.vertices.add(N*N); me.vertices.foreach_set('co',np.stack([XX,YY,Hg],-1).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(calc_edges=True); me.materials.append(M['land'])
    ub=[]
    for e in J('wide_buildings.json')['elements']:
        if e.get('geometry'): ub.append([ll(q['lon'],q['lat']) for q in e['geometry']])
    U_=np.clip(blur(raster(ub),2.6)*2.6,0,1); me.attributes.new('urban','FLOAT','POINT').data.foreach_set('value',U_.ravel().astype('f4'))
    R_=40000; g=MB(); q=[(-R_,-R_),(R_,-R_),(R_,R_),(-R_,R_)]; e=[(-E0,-E0),(E0,-E0),(E0,E0),(-E0,E0)]
    for i in range(4): j=(i+1)%4; g.add([(*q[i],-12),(*q[j],-12),(*e[j],-12),(*e[i],-12)],[(0,1,2,3)],M['land'])
    g.obj('Far')
    o=bpy.data.objects.new('Land',me); bpy.context.scene.collection.objects.link(o)
    b=MB(); b.add([(-E0,-E0,-20),(E0,-E0,-20),(E0,E0,-20),(-E0,E0,-20)],[(0,1,2,3)],M['water']); b.obj('River')
ROOFS=[]; STREET=[]
def city():
    ROOFS.clear()
    r=random.Random(5); b=[];uv=[];f=[];mi=[];feet=[];tint=[]; sid={k for s in SITES for k in s['osm']}
    for e in J('wide_buildings.json')['elements']:
        if e['id'] in sid or not e.get('geometry'): continue
        p=[ll(q['lon'],q['lat']) for q in e['geometry']][:-1]
        if len(p)<3: continue
        a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
        if a<0: p=p[::-1]
        ar=abs(a); c=np.mean(p,0); s,t=to_st(*c)
        if ar<30 or (-41<s<176 and -10<t<128 and e['id'] not in(608956732,)): continue
        T=e['tags']; ty=T.get('building'); nm=T.get('name',''); lv=T.get('building:levels','')
        if lv.isdigit(): H=float(lv)*(2.95 if ty=='apartments' else 3.8)
        elif T.get('amenity')=='parking': H=.3
        elif ty=='apartments': H=r.choice([48,57,66,75]) if ar<1100 else 40
        elif ty in('kindergarten','house','detached') or ar<260: H=7.5
        elif ty=='school' or T.get('amenity')=='place_of_worship': H=17
        elif ty in('commercial','retail'): H=30 if ar>900 else 20
        else: H=r.choice([13,18,24])
        z=min(h(*q) for q in p); L=0; k=len(p); feet.append((c,ar)); ROOFS.append((p,z,H,ar,ty))
        for i in range(k):
            x,y=p[i],p[(i+1)%k]; l=math.dist(x,y); q=len(b); b+=[(*x,z-4),(*y,z-4),(*y,z+H),(*x,z+H)]; f.append((q,q+1,q+2,q+3)); uv+=[(L,-4),(L+l,-4),(L+l,H),(L,H)]; L+=l; mi.append(2 if T.get('amenity')=='parking' else 0)
        if ar>300 and H>12:      # 옥탑
            for _ in range(2 if ar>800 else 1):
                cx,cy=c+np.array([r.uniform(-.15,.15),r.uniform(-.15,.15)])*math.sqrt(ar); w=math.sqrt(ar)*.16; q=len(b); b+=[(cx+dx*w,cy+dy*w,zz) for zz in(z+H-1,z+H+3.5) for dx,dy in((-1,-1),(1,-1),(1,1),(-1,1))]; fs=[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; f+=[tuple(q+v for v in ff) for ff in fs]; uv+=[(0,0)]*20; mi+=[1]*5
        q=len(b); b+=[(*x,z+H) for x in p]; f.append(tuple(range(q,q+k))); uv+=[(0,0)]*k; mi.append(1); tint+=[r.random()]*(len(f)-len(tint))
    me=bpy.data.meshes.new('City'); me.from_pydata(b,[],f)
    mat('cityroof','#8b8f8d',.85)
    for m in('apt','cityroof','stone'): me.materials.append(M[m])
    me.polygons.foreach_set('material_index',mi); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for x in uv for c in x]); me.attributes.new('tint','FLOAT','FACE').data.foreach_set('value',tint); o=bpy.data.objects.new('City',me); bpy.context.scene.collection.objects.link(o); print('city',len(feet)); return feet
def slots():
    """SITE_<id> 컬렉션: 상세 모델이 생기면 blender/site_<id>.py 의 build(site)가 대체"""
    import importlib.util,os
    for s in SITES:
        if s['id']=='SNRC': continue
        coll=bpy.data.collections.new('SITE_'+s['id']); bpy.context.scene.collection.children.link(coll); f=f"{ROOT}/blender/site_{s['id'].lower()}.py"
        if os.path.exists(f):
            sp=importlib.util.spec_from_file_location(s['id'],f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.build(s,coll); continue
        b=MB(Matrix.Translation((0,0,s['z'])))
        if s['status']=='reserved':
            b.prism([tuple(p) for p in s['lot']],.02,.14,M['grass'])
        for P in s['footprint']:
            P=[tuple(p) for p in P]; n=len(P); a=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))
            if a<0: P=P[::-1]
            H=s['floors']*4; b.prism(P,-4,H,M['glass'],M['conc']); c_=np.mean(P,0); b.prism([tuple(c_+(np.array(p)-c_)*.93) for p in P],-4,H-.3,M['core'])
            for i in range(n):
                p,q=np.array(P[i]),np.array(P[(i+1)%n]); L=np.linalg.norm(q-p)
                if L<.5: continue
                d=(q-p)/L; no=np.array([d[1],-d[0]]); g=math.atan2(d[1],d[0]); mid=(p+q)/2
                for k in range(s['floors']+1): b.box((*(mid+no*.1),k*4+(.6 if k==s['floors'] else .2)),(L+.3,.4,1.3 if k==s['floors'] else .9),M['white'],g)
                m=max(1,int(L/2.4))
                for j in range(m+1): b.box((*(p+d*L*j/m+no*.12),H/2),(.6 if j%2 else .35,.42,H),M['white'],g)
        o=b.obj('PLACEHOLDER_'+s['id'],coll=coll)
def roads():
    b=MB(); cars=[]; street=[]; r=random.Random(9)
    for e in J('wide_ways.json')['elements']:
        T=e['tags']; hw=T.get('highway')
        if not hw or 'geometry' not in e: continue
        p=[np.array(ll(q['lon'],q['lat'])) for q in e['geometry']]; w={'tertiary':11.5,'secondary':12,'trunk':13}.get(hw,X.WID.get(hw,5)); br='bridge' in T; lay='asphalt' if hw not in('footway','pedestrian') else 'curb'; off={'trunk':.34,'primary':.34,'secondary':.32,'tertiary':.3,'residential':.26,'service':.22}.get(hw,.18)
        Q=[p[0]]
        for a,c in zip(p,p[1:]): n=max(1,int(np.linalg.norm(c-a)/9)); Q+=[a+(c-a)*(i+1)/n for i in range(n)]
        cum=np.r_[0,np.cumsum([np.linalg.norm(y-x) for x,y in zip(Q,Q[1:])])]; z0,z1=h(*Q[0]),h(*Q[-1])
        if cum[-1]<1: continue
        Z=[(z0+(z1-z0)*c/cum[-1]) if br else h(*q) for q,c in zip(Q,cum)]
        if br and min(z0,z1)<-8: Z=[max(z,-8) for z in Z]
        prev=None
        for i,(q,z) in enumerate(zip(Q,Z)):
            t=Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]; t=t/(np.linalg.norm(t)+1e-9); n=np.array([-t[1],t[0]]); L_,R_=q+n*w/2,q-n*w/2
            zl,zr=(z,z) if br else (max(z,h(*L_)),max(z,h(*R_))); cur=((*L_,zl+off),(*R_,zr+off)); s,tt=to_st(*q); inside=-40<s<174 and -42<tt<126
            if prev and not inside:
                b.add([prev[0],prev[1],cur[1],cur[0]],[(0,1,2,3)],M[lay])
                if br:
                    mid=(Q[i-1]+q)/2; g=math.atan2(t[1],t[0]); l=np.linalg.norm(q-Q[i-1])+.1; b.box((*mid,(z+Z[i-1])/2+off-.9),(l,w+.6,1.6),M['conc'],g)
                    for sd in(-1,1): b.box((*(mid+n*sd*(w/2+.1)),z+off+.5),(l,.2,1),M['white'],g)
                    if i%5==0 and z-h(*q)>5: b.box((*q,(z+h(*q))/2-1),(1.8,w*.6,z-h(*q)),M['conc'],g)
                elif w>=11:
                    if i%2: b.box((*((Q[i-1]+q)/2),(z+Z[i-1])/2+off+.04),(3.5,.16,.03),M['line'],math.atan2(t[1],t[0]))
                    for sd in(-1,1): u=q+n*sd*(w/2+2.4); street.append((*u,h(*u),r.uniform(.7,1.0)))
                if w>=11 and r.random()<.13: u=q-n*w*.22; cars.append((*u,z+off,math.atan2(t[1],t[0])))
            prev=cur
    lb=MB()
    for x,y,z,_ in street[::3]: lb.box((x,y,z+7.5),(.9,.35,.12),M['street']); lb.rod((x,y,z),(x,y,z+7.55),.07,M['mull'],6)
    lb.obj('StreetLamps')
    b.obj('Roads'); print('cars',len(cars)); return cars,street
def forest(feet,street=()):
    """위성사진의 녹지 색으로 숲 분포만 참고(텍스처로는 사용하지 않음)"""
    zz,x0,y0=map(int,open(DD+'sat_ref_meta.txt').read().split()); n=2**zz; im=np.asarray(Image.open(DD+'sat_ref_z17.png').convert('RGB').filter(ImageFilter.GaussianBlur(3))).astype(float); lum=im.sum(-1)/3; G=(im[...,1]>im[...,2]+6)&(im[...,1]>im[...,0]*.93)&(lum<105)&(lum>18)
    rs=np.random.RandomState(1); X_=np.r_[rs.uniform(-4500,4500,150000),rs.uniform(-1500,1650,70000)]; Y_=np.r_[rs.uniform(-4500,4500,150000),rs.uniform(-1500,1600,70000)]; r=random.Random(4); out=[]
    cells={}
    for c,a in feet: cells.setdefault((int(c[0]//60),int(c[1]//60)),[]).append((c,math.sqrt(a)*.75+4))
    sb=[(np.array(s['center']),max(s['size_m'])/2+16) for s in SITES if s['id']!='SNRC']
    for x,y in zip(X_,Y_):
        s,t=to_st(x,y)
        if -46<s<180 and -48<t<132: continue
        z=h(x,y)
        if z<-19: continue
        lo=127.3047+x/(111320*math.cos(math.radians(36.495))); la=math.radians(36.495+y/110950); px=int(((lo+180)/360*n-x0)*256); py=int(((1-math.asinh(math.tan(la))/math.pi)/2*n-y0)*256)
        if 0<=px<im.shape[1] and 0<=py<im.shape[0]:
            if not G[py,px]: continue
        elif z<18 and r.random()>.12: continue
        if any(math.hypot(x-c[0],y-c[1])<d for c,d in sb): continue
        i,j=int(x//60),int(y//60)
        if any(math.hypot(x-c[0],y-c[1])<d for a in(-1,0,1) for q in(-1,0,1) for c,d in cells.get((i+a,j+q),())): continue
        out.append((x,y,z-.4,r.uniform(.75,1.35)*(1.7 if math.hypot(x,y)>1700 else 1)))
    # 단지 주변 빈 땅: 무리 지은 나무와 덤불(도로·건물은 피함)
    rd={}
    for q in street: rd.setdefault((int(q[0]//20),int(q[1]//20)),[]).append(q)
    k0=len(out)
    for _ in range(26000):
        a,d=r.random()*6.283,760*math.sqrt(r.random()); x,y=12+d*math.cos(a),11+d*math.sin(a); s,t=to_st(x,y); nz=noise.noise(Vector((x/75,y/75,3.1)))+.45*noise.noise(Vector((x/21,y/21,9.7)))
        if nz<.06 or r.random()>min(1,(nz+.02)*1.4) or(-46<s<180 and -48<t<132): continue
        z=h(x,y)
        if z<-15 or any(math.hypot(x-c[0],y-c[1])<d_ for c,d_ in sb): continue
        i,j=int(x//60),int(y//60); g=(int(x//20),int(y//20))
        if any(math.hypot(x-c[0],y-c[1])<d_ for a_ in(-1,0,1) for q in(-1,0,1) for c,d_ in cells.get((i+a_,j+q),())): continue
        if any(math.hypot(x-q[0],y-q[1])<13 for a_ in(-1,0,1) for b_ in(-1,0,1) for q in rd.get((g[0]+a_,g[1]+b_),())): continue
        out.append((x,y,z-.3,r.uniform(.6,1.15) if r.random()<.6 else r.uniform(.22,.4)))
    print('forest',k0,'meadow',len(out)-k0); return out
def lights():
    for i,(s_,t_,z,e) in enumerate([(10,55,14,1),(60,55,18,1),(90,56,16,.8),(130,40,12,.8),(130,75,12,.8),(-15,60,10,.7),(26,24,5,.35),(53,22,9,.5)]):
        l=bpy.data.lights.new(f'plz{i}','AREA'); l.size=9; l.color=(1,.74,.46); o=bpy.data.objects.new(f'plz{i}',l); o.location=(*st(s_,t_),z); o['e']=e; bpy.context.scene.collection.objects.link(o)
def build():
    X.materials(); fp=X.footprints()
    for k,p in fp.items(): X.tower(k,p)
    X.buildingA(); X.site(); ground(); terrain(); feet=city(); slots(); c,s=roads(); STREET[:]=s; X.cars(c); X.trees(None,s,forest(feet,s)); import interior; interior.build(); lights()
