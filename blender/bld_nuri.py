"""누리뜰어린이집(세종국책연구단지 E동, 지도 way 608956732): 2층 타원형 건물, 동쪽 마당, 놀이터 네 곳, 둘레 화단과 굽은 보행로
===============================================================================
build()      campus.build 가 땅·길·나무(sur_land, sur_road, sur_wood)를 놓은 뒤에 부른다. 이 자리의 배경 땅과 나무를 치우고 놓는다
[높이]       Z0 하나로 정한다(1층 바닥 = 마당). 둘레 비탈과 보행로는 그때그때 땅·길 메시의 높이에 맞춰 이어지므로 길 높이가 바뀌어도 따로 고칠 것이 없다
[좌표]       건물 좌표 (a,b,z): 원점 CC, a 북서→남동, b 남서→북동(단지 격자와 같은 방향), z 는 1층 바닥 위 높이. F 가 월드로 보내는 행렬, loc() 이 월드→(a,b)
             외벽은 Way(부드러운 선)를 따라 잰 거리 s 와 높이 z 로 그린다. s 는 북쪽 끝에서 시작해 서→남→동으로 돈다(반시계). I(i) 는 둘레를 240 으로 나눈 눈금 i 의 s
[읽은 것]    위성사진(계측만): 지붕 외곽선(PX_), 태양광 6 x 3장, 놀이터 자리, 보행로 가장자리. 지붕은 땅보다 2.8 m 남서쪽으로 밀려 찍혀 있어 SHF 로 되돌린다
             설계사 항공사진(보기만 함, 카메라를 역산해 잼): 난간벽 위까지 9.2, 동쪽 띠 아래 6.9, 옥탑 6.5 x 9 x 4.4, 북동쪽이 높은 태양광 철골, 2층 유리 상자 두 개(바닥 위 3.3~8.6, 폭 7.2 와 3.8), ㄱ자 주황 벽판, 남동쪽 필로티 폭 6 높이 6.9
             옹벽: 북서쪽 찻길이 마당보다 낮은 만큼 yard() 의 edge() 가 높이를 맞춰 세운다(찻길이 높아지면 경계석으로 줄어든다)
[재질]       nr_*. 외벽 nr_wall, 안쪽 벽 nr_deep, 유리 상자 nr_lime, 난간벽 두겁과 옥탑 nr_cream, 고무 바닥 nr_e*
===============================================================================
"""
from lib import *
import os, facade as K, land as L
Z0=4.7                                                   # 1층 바닥 높이(월드 m). 길 높이가 바뀌면 여기만 고친다
SHF=np.array([2.17,1.72]); CC=np.array([-83.7,-114.])+SHF; DX=np.array([.7764,-.6302]); DY=np.array([.6302,.7764]); AN=math.atan2(DX[1],DX[0])
HT,ZR,ZS,F2=9.2,8.2,6.9,4.1                              # 두겁 위, 옥상 바닥, 동쪽 띠 아래(처마 밑), 2층 바닥
# SHF: 위성사진에서 지붕이 땅보다 남서쪽으로 2.8 m 밀려 찍힌 만큼 건물을 되돌린다(항공사진 두 장의 카메라를 다시 맞춰 확인). 놀이터·길·PAD 는 땅에서 읽은 값이라 그대로다
F=Matrix.Translation((CC[0],CC[1],Z0))@Matrix.Rotation(AN,4,'Z'); LOT=[]
def loc(x,y): dx,dy=np.asarray(x)-CC[0],np.asarray(y)-CC[1]; return dx*DX[0]+dy*DX[1],dx*DY[0]+dy*DY[1]
def lp(P): return [tuple(float(v) for v in loc(*p)) for p in P]
def wo(a,b): p=CC+DX*a+DY*b; return float(p[0]),float(p[1])
def put(me,m=None,k='panel',f=0,lit=None,lg=None,u=.5):
    if lg is None and lit is None and any(q and q.name.split('.')[0] in('l_lens','l_lampw','l_upl','k_lampc','k_lamp') for q in me.materials): lg='city'
    return K.put(me,F if m is None else F@m,'nuri',f,k,u,lit,lg)
T_=lambda x,y,z=0.,r=0.,s=1.:Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')@(Matrix.Scale(s,4) if not isinstance(s,tuple) else Matrix.Diagonal((*s,1)))
def fin(k,name,smooth=True):
    """메시로 만들고 면의 앞뒤를 바깥으로 맞춘다"""
    import bmesh; me=k.mesh('nr_'+name,smooth,''); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update(); return me
def one(name,fn,m=None,k='panel',f=0,smooth=True,**a): q=K.Kit(); fn(q); return put(fin(q,name,smooth),m,k,f,**a)
def me_(*key,fn,smooth=True):
    if key not in K.CA or K.CA[key].name not in bpy.data.meshes: q=K.Kit(); fn(q); K.CA[key]=fin(q,'_'.join(map(str,key))[:40],smooth)
    return K.CA[key]
# ================================================================ 재질
def mats():
    K.mats(); L.plantmats(); L.hardmats(); from assets import pbr
    if 'nr_wall' in M:
        try: M['nr_wall'].name; return
        except ReferenceError:
            for q in[q for q in M if q[:3]=='nr_']: del M[q]
    def plaster(name,c0,c1,rough=.78,streak=.16,splash=.45,top=9.,grain=.05):
        """바른 벽: 고운 알갱이, 붓자국 같은 얼룩, 두겁 밑에서 흘러내린 물때, 땅에서 튄 흙물"""
        m=mat(name,c0,rough,spec=.28); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; z=N.n('ShaderNodeSeparateXYZ',i0=o).outputs[2]
        q=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=o); q.inputs[1].default_value=(1.9,1.9,.10); c=N.mix(N.ramp(N.noise(o,.55,5.,.62),[(.30,0.),(.70,1.)]),hexc(c0),hexc(c1))
        mk=N.n('ShaderNodeMapRange',Value=z,**{'From Min':top-5.5,'From Max':top,'To Min':.25,'To Max':1.}).outputs[0]; s=N.math('MULTIPLY',N.ramp(N.noise(q.outputs[0],1.,5.,.62),[(.50,0.),(.74,1.)]),N.math('MULTIPLY',mk,streak))
        g=N.ramp(N.noise(o,70.,3.,.7),[(.3,1-grain),(.7,1+grain)]); c=K._vm(N,'SCALE',c,sc=N.math('MULTIPLY',g,N.math('SUBTRACT',1,s)))
        d=N.math('MULTIPLY',N.n('ShaderNodeMapRange',Value=N.math('ADD',z,N.math('MULTIPLY',N.math('SUBTRACT',N.noise(o,1.6,5.,.7),.5),1.1)),**{'From Min':.15,'From Max':1.05,'To Min':1.,'To Max':0.}).outputs[0],splash); N.t.links.new(N.mix(d,c,hexc('#6f5a47')),p.inputs['Base Color'])
        N.t.links.new(N.n('ShaderNodeBump',Strength=.22,Distance=.004,Height=N.math('ADD',N.noise(o,120.,3.),N.math('MULTIPLY',N.noise(o,16.,3.),.6))).outputs[0],p.inputs['Normal']); return m
    plaster('nr_wall','#c08a69','#cb9877'); plaster('nr_deep','#ba6e4a','#c57b57',.74,.10,.40,7.); plaster('nr_cream','#e6dcc6','#dccfb6',.7,.20,.0,13.); plaster('nr_sof','#d8d0c0','#cfc6b5',.8,0.,0.); plaster('nr_plinth','#8d877e','#9a948a',.8,0.,.5); plaster('nr_conc','#9c9a94','#a9a69f',.82,.22,.35,1.5,.07)
    K.metal('nr_lime','#c5c995',.46,.05,jit=.03,streak=.14,tilt=.006); K.metal('nr_cap','#e9e0cd',.50,.05,jit=.02,streak=.12,tilt=.004); K.metal('nr_duct','#aeb6bc',.34,.85,jit=.07,streak=.12,tilt=.02); K.metal('nr_louv','#4c4b4c',.55,.1,jit=.06,streak=.14); K.metal('nr_pipe','#b98a68',.5,.1,jit=.02,streak=.1)
    pbr('nr_rock','rock_boulder_dry',2.,rough=1.,bump=2.2,sat=.50,val=.80,tint='#efe4d2'); m=mat('nr_pv','#090b12',.32,spec=.06); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs; fr=lambda a,w:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',a),.5)),.5-w); N.t.links.new(N.mix(N.math('MAXIMUM',fr(q[0],.025),fr(q[1],.025)),N.mix(K._hash(N)[0],hexc('#0c0d14'),hexc('#13141d')),hexc('#34363f')),p.inputs['Base Color'])      # 태양광 모듈: uv 한 칸 = 셀 하나
    mat('nr_pvf','#5d6068',.45,.6); mat('nr_joint','#5a3d2b',.9); mat('nr_vrf','#d6d6d0',.5); mat('nr_grill','#33363a',.5,.3); mat('nr_ins','#23262a',.8)
    # 옥상 방수: 상아색 도막, 이음 줄, 물이 고였던 자리, 가장자리 먼지
    m=mat('nr_roof','#e2d6c0',.72,spec=.3); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; s=N.n('ShaderNodeSeparateXYZ',i0=o).outputs; ln=lambda v,w:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',v),.5)),.5-w); jn=N.math('MAXIMUM',ln(N.math('DIVIDE',s[0],3.6),.004),ln(N.math('DIVIDE',s[1],3.6),.004))
    c=N.mix(N.ramp(N.noise(o,.22,6.,.66),[(.32,0.),(.62,1.)]),hexc('#d3c4aa'),hexc('#e8ddca')); c=K._vm(N,'SCALE',c,sc=N.math('MULTIPLY',N.ramp(N.noise(o,2.6,5.,.7),[(.25,.93),(.7,1.03)]),N.math('SUBTRACT',1,N.math('MULTIPLY',jn,.28)))); pd=N.noise(o,.40,3.,.5); ring=N.ramp(pd,[(.60,0.),(.615,1.),(.64,.35),(.70,.25)]); N.t.links.new(N.mix(N.math('MULTIPLY',ring,.30),c,hexc('#a8977b')),p.inputs['Base Color'])
    N.t.links.new(N.n('ShaderNodeBump',Strength=.25,Distance=.004,Height=N.noise(o,40.,3.)).outputs[0],p.inputs['Normal'])
    # 고무 알갱이 바닥
    def epdm(name,c0,c1,c2):
        m=mat(name,c0,.92,spec=.2); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; r=N.n('ShaderNodeTexVoronoi',Vector=o,Scale=150.).outputs['Color']; r=N.n('ShaderNodeSeparateColor',i0=r).outputs; c=N.mix(r[0],hexc(c0),hexc(c1)); c=N.mix(N.math('GREATER_THAN',r[1],.93),c,hexc(c2))
        c=K._vm(N,'SCALE',c,sc=N.math('MULTIPLY',N.ramp(N.noise(o,.5,6.,.65),[(.28,.80),(.6,1.04)]),N.ramp(N.noise(o,7.,4.,.7),[(.3,.93),(.7,1.05)]))); N.t.links.new(N.mix(N.ramp(N.noise(o,.9,5.,.7),[(.50,0.),(.80,.28)]),c,hexc('#a59a86')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.5,Distance=.003,Height=r[2]).outputs[0],p.inputs['Normal'])
    epdm('nr_eg','#1f7048','#2c8257','#4f9b74'); epdm('nr_el','#649a66','#7cae78','#a5c79a'); epdm('nr_ey','#c9962a','#d8a93f','#e6c675'); epdm('nr_er','#9c4a35','#ad5a43','#c98470'); epdm('nr_ed','#164a3c','#1e5a49','#3b7563'); epdm('nr_eb','#b89467','#c7a67b','#ded0b0')
    # 바닥 블록: 분홍빛 도는 베이지(마당), 밝은 회색과 짙은 회색(보행로)
    def paver(name,c0,c1,jo,pw,ph,jc='#6d6358'):
        m=mat(name,c0,.84,spec=.28); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; s=N.n('ShaderNodeSeparateXYZ',i0=o).outputs; d=N.n('ShaderNodeCameraData').outputs['View Distance']; near=N.n('ShaderNodeMapRange',Value=d,**{'From Min':35.,'From Max':130.,'To Min':1.,'To Max':0.}).outputs[0]
        row=N.math('FLOOR',N.math('DIVIDE',s[1],ph)); u=N.math('ADD',N.math('DIVIDE',s[0],pw),N.math('MULTIPLY',N.math('FLOORED_MODULO',row,2.),.5)); fr=lambda a,k:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',a),.5)),.5-k); line=N.math('MAXIMUM',fr(u,jo/pw),fr(N.math('DIVIDE',s[1],ph),jo/ph))
        r=N.n('ShaderNodeTexWhiteNoise',Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',u),i1=row).outputs[0]).outputs[0]; lm=N.math('MULTIPLY',line,near); base=N.mix(N.math('ADD',.5,N.math('MULTIPLY',N.math('SUBTRACT',r,.5),N.math('ADD',.35,N.math('MULTIPLY',near,.65)))),hexc(c0),hexc(c1)); c=N.mix(lm,base,hexc(jc))
        c=K._vm(N,'SCALE',c,sc=N.math('MULTIPLY',N.math('MULTIPLY',N.ramp(N.noise(o,.16,6.,.65),[(.28,.84),(.6,1.03)]),N.ramp(N.noise(o,90.,2.,.7),[(.3,.90),(.7,1.08)])),N.ramp(N.noise(o,.8,4.,.7),[(.62,1.),(.80,.86)]))); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.4,Distance=.006,Height=N.math('SUBTRACT',1,lm)).outputs[0],p.inputs['Normal'])
    paver('nr_pave','#b8a08a','#c8b19b',.004,.2,.1); paver('nr_walk','#9c9992','#aaa7a0',.004,.6,.3); paver('nr_walkd','#5f6062','#737374',.004,.6,.3)
    # 놀이기구: 통나무, 고밀도 폴리에틸렌 판, 회전 성형 플라스틱, 맑은 폴리카보네이트
    L.woodmat('nr_log','#4b2c1c','#5f3a26',.5,(22.,22.,1.3)); L.woodmat('nr_slat','#452a1e','#5b3a2a',.6,(24.,24.,1.2)); L.woodmat('nr_plank','#5a3826','#70492f',.42,(1.4,24.,24.))
    def poly(name,c,rough=.38,coat=.15):
        m=mat(name,c,rough,coat=coat,spec=.45); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; h=K._hash(N); N.t.links.new(K._vm(N,'SCALE',N.mix(N.ramp(N.noise(o,3.,5.,.7),[(.45,0.),(.85,.22)]),hexc(c),hexc('#9a8f7c')),sc=N.math('ADD',.95,N.math('MULTIPLY',h[0],.1))),p.inputs['Base Color']); N.t.links.new(N.math('ADD',rough-.05,N.math('MULTIPLY',N.noise(o,6.,4.,.7),.18)),p.inputs['Roughness'])
    poly('nr_plime','#7fb81f'); poly('nr_pgreen','#3f8f2a'); poly('nr_pyel','#e2a916'); poly('nr_pred','#b51d1a'); poly('nr_por','#d4641c'); poly('nr_pblu','#4a6fb0'); poly('nr_ppur','#7a4f9a'); poly('nr_pwhi','#e8e6de'); poly('nr_pbrn','#3a1c14'); poly('nr_ivory','#cfc3ab',.30,.3); mat('nr_blk','#141517',.42,.3); mat('nr_rope','#8e1f1d',.85); K.metal('nr_stl','#2a2826',.42,.4,jit=.03); K.coated('nr_clear',.07,(.95,.98,1.),(.80,.86,.88))
    # 커튼: 안의 불빛을 받아 은은하게 비친다
    for i,c in enumerate(('#e9e1cf','#d9c89a','#c5cfae','#e3c3a6')):
        m=mat(f'nr_cur{i}',c,.9,spec=.1); N,p=nt(m); l,cl=K._lit(N); x=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=hexc(c),i7=cl).outputs[2]; N.t.links.new(x,p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',l,.26),p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
# ================================================================ 선을 따라 그리기
PX_=[(515,218),(560,228),(600,262),(632,315),(655,372),(672,430),(682,490),(679,550),(666,610),(645,662),(613,704),(575,725),(535,727),(495,709),(455,679),(415,642),(378,602),(350,556),(333,508),(328,465),(336,420),(358,375),(388,330),(420,285),(452,248),(482,227)]      # 위성사진(12.5 화소 = 1 m)에서 읽은 지붕 가장자리
def egg(n=720):
    """읽은 점을 낮은 차수의 곡선 하나로 다듬는다(벽이 물결치지 않게)"""
    P=np.array([lp([(-124+x/12.5+SHF[0],-76-y/12.5+SHF[1])])[0] for x,y in PX_]); c=P.mean(0); q=P-c; t=np.arctan2(q[:,1],q[:,0]); r=np.hypot(*q.T); B=lambda t:np.stack([np.ones_like(t)]+[f(j*t) for j in range(1,6) for f in(np.cos,np.sin)],1); A=B(t); w=np.diag([0.]+[j**4*.035 for j in range(1,6) for _ in(0,1)]); k=np.linalg.solve(A.T@A+w,A.T@r)
    a0=math.atan2(*(np.array(loc(-85.4+SHF[0],-94.2+SHF[1]))-c)[::-1]); u=a0+np.linspace(0,2*math.pi,4001); R=B(u)@k; Q=np.c_[c[0]+R*np.cos(u),c[1]+R*np.sin(u)]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; x=np.linspace(0,s[-1],n+1); return np.c_[np.interp(x,s,Q[:,0]),np.interp(x,s,Q[:,1])]
class Way:
    """평면 위의 선. at(s) 는 점과 바깥(진행 방향의 오른쪽) 방향. 닫힌 선은 s 가 한 바퀴를 넘어도 된다"""
    def __init__(w,P,closed=False,step=.4):
        w.P=np.array(P,float); w.c=closed
        if closed and np.hypot(*(w.P[0]-w.P[-1]))>1e-6: w.P=np.vstack([w.P,w.P[:1]])
        d=np.diff(w.P,axis=0); l=np.hypot(*d.T); w.s=np.r_[0,np.cumsum(l)]; w.L=float(w.s[-1]); n=np.c_[d[:,1],-d[:,0]]/l[:,None]
        a=np.vstack([n[-1:] if closed else n[:1],n]); b=np.vstack([n,n[:1] if closed else n[-1:]]); w.n=a+b; w.n/=np.hypot(*w.n.T)[:,None]; w.n/=np.maximum(np.sum(w.n*b,1),.5)[:,None]; w.step=step; w.straight=len(w.P)==2
    def at(w,s):
        s=np.asarray(s,float); s=np.mod(s,w.L) if w.c else s; g=lambda A:np.stack([np.interp(s,w.s,A[:,0]),np.interp(s,w.s,A[:,1])],-1); return g(w.P),g(w.n)
    def pt(w,s,y=0.): p,n=w.at(s); return p+n*np.asarray(y)[...,None] if np.ndim(y) else p+n*y
    def div(w,a,b): return np.array([a,b]) if w.straight else np.linspace(a,b,max(1,math.ceil((b-a)/w.step-1e-6))+1)
    def corners(w,a,b): q=w.s[(w.s>a+1e-4)&(w.s<b-1e-4)]; return np.r_[a,q,b]            # 꺾은선의 꼭짓점 그대로
    def mx(w,s,z=0.,y=0.): p,n=w.at(s); n=n/np.hypot(*n); p=p+n*y; return Matrix(((n[1],n[0],0,p[0]),(-n[0],n[1],0,p[1]),(0,0,1,z),(0,0,0,1)))      # 로컬 +x 벽을 따라(밖에서 보면 왼쪽), +y 바깥
def run(k,w,s0,s1,prof,m,cap=True,S=None,mz=None):
    """단면 prof [(바깥 거리, 높이)..] 를 선을 따라 민다. mz: 변마다 다른 재질"""
    S=w.div(s0,s1) if S is None else S; n=len(prof); p,nr=w.at(S); vs=[(p[j,0]+nr[j,0]*y,p[j,1]+nr[j,1]*y,z) for j in range(len(S)) for y,z in prof]; fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(S)-1) for i in range(n)]
    if mz: v0=len(k.v); k.add(vs,[],m); [k.f.append(tuple(v0+q for q in f)) or k.m.append(k.mi(mz[i%n] or m)) for i,f in enumerate(fs)]; cap and k.add([vs[i] for i in range(n)]+[vs[-n+i] for i in range(n)],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],m)
    else: k.add(vs,fs+([tuple(range(n)),tuple(range((len(S)-1)*n+n-1,(len(S)-1)*n-1,-1))] if cap else []),m)
box_=lambda y0,y1,z0,z1,c=.0:[(y0,z0),(y1-c,z0),(y1,z0+c),(y1,z1-c),(y1-c,z1),(y0,z1)] if c else [(y0,z0),(y1,z0),(y1,z1),(y0,z1)]
def sheet(k,w,s0,s1,z0,z1,y,m):
    S=w.div(s0,s1); p=w.pt(S,y); n=len(S); k.add([(*q,z0) for q in p]+[(*q,z1) for q in p],[(j,j+1,n+j+1,n+j) for j in range(n-1)],m)
def skin(k,w,s0,s1,z0,z1,holes,m,js=(),jz=(),g=.006):
    """바른 벽: 줄눈(폭 12 mm, 깊이 14 mm)으로 나뉜 판과 뒤의 바탕. holes=[(s0,s1,z0,z1)]"""
    S=sorted({s0,s1,*[q for q in js if s0<q<s1],*[q for h in holes for q in h[:2] if s0<q<s1]}); Z=sorted({z0,z1,*[q for q in jz if z0<q<z1],*[q for h in holes for q in h[2:4] if z0<q<z1]}); J=set(js); Jz=set(jz)
    for a,b in zip(S,S[1:]):
        for c,d in zip(Z,Z[1:]):
            if b-a<1e-4 or d-c<1e-4 or any(h[0]<=a+1e-6 and h[1]>=b-1e-6 and h[2]<=c+1e-6 and h[3]>=d-1e-6 for h in holes): continue
            sheet(k,w,a+(g if a in J else 0),b-(g if b in J else 0),c+(g if c in Jz else 0),d-(g if d in Jz else 0),0.,m); sheet(k,w,a,b,c,d,-.014,'nr_joint')
WIN=[]
def window(w,s0,s1,z0,z1,mt='nr_wall',cols=None,rows=(),door=False,cur=None,lit=(.6,.3),depth=.24,room=True,seed=0,sill=True,rw=None,glass='k_glass'):
    """벽에 파인 창 하나: 옆면, 창틀, 유리(칸마다 따로), 물끊기 있는 창대, 커튼, 뒤의 방"""
    k=K.Kit(); r=random.Random(seed*7+int(s0*10)); e=.03; W=s1-s0; run(k,w,s0-e,s1+e,box_(-depth-.06,0,z1,z1+e),mt); run(k,w,s0-e,s0,box_(-depth-.06,0,z0,z1),mt,S=np.array([s0-e,s0])); run(k,w,s1,s1+e,box_(-depth-.06,0,z0,z1),mt,S=np.array([s1,s1+e]))
    if sill: run(k,w,s0-.05,s1+.05,[(-depth,z0+.012),(.05,z0-.012),(.05,z0-.05),(.036,z0-.05),(.036,z0-.026),(-depth,z0-.004)],'nr_cap')
    y0,y1=-depth-.05,-depth+.03; t=.055; fr='k_frame'; [run(k,w,s0,s1,box_(y0,y1,a,b,.004),fr) for a,b in((z0,z0+t),(z1-t,z1))]; n=cols or max(1,round(W/1.05)); X=[s0+W*i/n for i in range(n+1)]; Zs=[z0,*[z0+(z1-z0)*q for q in rows],z1]
    for i,x in enumerate(X): h=t/2; c=min(max(x,s0+h),s1-h); run(k,w,c-h,c+h,box_(y0,y1,z0+t,z1-t,.004),fr,S=np.array([c-h,c+h]))
    for q in Zs[1:-1]: run(k,w,s0+t,s1-t,box_(y0,y1,q-t/2,q+t/2,.004),fr)
    for a,b in zip(X,X[1:]):
        for c,d in zip(Zs,Zs[1:]): sheet(k,w,a+t*.6,b-t*.6,c+t*.6,d-t*.6,-depth-.01,glass)
        if not door and r.random()<.35: c,d=Zs[0],Zs[1]; [run(k,w,a+t*.6,b-t*.6,box_(y1,y1+.02,u,v),fr) for u,v in((c+t*.6,c+t*.6+.045),(d-t*.6-.045,d-t*.6))]; [run(k,w,u,v,box_(y1,y1+.02,c+t*.6,d-t*.6),fr,S=np.array([u,v])) for u,v in((a+t*.6,a+t*.6+.045),(b-t*.6-.045,b-t*.6))]; q=(a+b)/2; run(k,w,q-.05,q+.05,box_(y1+.02,y1+.05,c+t+.03,c+t+.055),'k_mull',S=np.array([q-.05,q+.05]))
    if door:
        for x in X[1:-1]: [run(k,w,x+o-.012,x+o+.012,box_(y1+.03,y1+.055,.95,1.45),'k_sus',S=np.array([x+o-.012,x+o+.012])) for o in(-.10,.10)]
    cu=r.choice([0,1,1,2]) if cur is None else cur; mc=f'nr_cur{r.randrange(4)}'
    def drape(a,b):
        n=max(4,int((b-a)/.026)); S=np.linspace(a,b,n+1); y=-depth-.17+.035*np.sin(S*2*math.pi/.15)+.012*np.sin(S*9.7); p=w.pt(S,y); q=w.pt(S,-depth-.17+(y+depth+.17)*1.25); k.add([(*v,z0+.03) for v in q]+[(*v,z1-.02) for v in p],[(j,j+1,n+1+j+1,n+1+j) for j in range(n)],mc)
    if cu and not door: q=W*r.uniform(.16,.34); drape(s0+.05,s0+q); cu>1 and drape(s1-q*r.uniform(.7,1.),s1-.05)
    put(fin(k,'win'),k='bay',f=int(z0>3.6),lit=lit)
    if room: h=max(z1-z0+.35,2.5); hz=(0. if z0<3.6 else F2); H=max(z1+.25-hz,2.6); put(nursery((rw or W+1.1),min(5.2,2.6+W),H,(seed+int(s0))%5),w.mx((s0+s1)/2,hz,-depth+.02),'room',int(z0>3.6),lit=lit)
def nursery(w,D,H,var):
    """보육실(사람 없음): 낮은 교구장, 색 상자, 낮은 탁자와 의자, 놀이 매트, 벽 그림, 천장등"""
    key=('nr_room',round(w,1),round(D,1),round(H,1),var)
    if key in K.CA and K.CA[key].name in bpy.data.meshes: return K.CA[key]
    w,D,H=key[1:4]; r=random.Random(f'{key}'); s=K.RoomKit(w,D,H,r); s.z0=.02; wl=('#e9dfc8','#dfe4cf','#ecd9c0','#e4e0d6','#d9e2e0')[var]; s.shell('#c9a878' if var%2 else '#d2bd94',wl,('#e6cf9a','#cfdcae','#e8c3a0','#dcd3bf','#bfd6d2')[var],'ceil'); C_=['#d9a32a','#6fae3a','#c8452e','#4a86b8','#e07b2c','#8b67a8','#efe9dc']
    x=-w/2+.25
    while x<w/2-1.: q=min(r.choice([1.2,1.6]),w/2-.2-x); s.shelf(x,x+q,D-.42,D-.08,r.choice([.78,.95,1.15]),3,'deskw'); [s.bx(x+.08+i*.36,x+.36+i*.36,D-.40,D-.14,.98,.98+r.uniform(.12,.3),r.choice(C_)) for i in range(int(q/.4)) if r.random()<.5]; x+=q+.12
    for i in range(int(w*1.1)): a=r.uniform(-w/2+.3,w/2-.7); z=r.uniform(1.35,min(H-.7,2.2)); s.bx(a,a+r.uniform(.25,.5),D-.03,D-.012,z,z+r.uniform(.25,.42),r.choice(C_+['#f6f3ea']*3),skip='k')
    if w>2.6:
        for i in range(int(w/2.2)):
            a=-w/2+1.2+i*2.1; d=r.uniform(1.6,max(1.7,D-1.6)); s.bx(a-.55,a+.55,d-.32,d+.32,.46,.49,'#e3c99a'); [s.bx(a+u-.02,a+u+.02,d+v-.02,d+v+.02,0,.46,'#efe9dc') for u in(-.5,.5) for v in(-.27,.27)]
            for u,v in((-.28,-.5),(.28,-.5),(-.28,.5),(.28,.5)): q=r.choice(C_[:5]); s.bx(a+u-.14,a+u+.14,d+v-.13,d+v+.13,.24,.27,q); s.bx(a+u-.14,a+u+.14,d+v+(.11 if v>0 else -.13),d+v+(.13 if v>0 else -.11),.27,.54,q)
    for i in range(3): a=r.uniform(-w/2+.4,w/2-1.); d=r.uniform(.4,D-1.4); s.bx(a,a+.6,d,d+.6,.002,.022,r.choice(C_),skip='b')
    s.lamps(max(1,round(w/2.4)),max(1,round(D/2.2)),1.2,.2); K.CA[key]=s.room('nr_room'); return K.CA[key]
# ================================================================ 건물
def geo():
    """외벽 선과 동쪽으로 파인 자리의 벽들"""
    E=Way(egg(),True); I=lambda i:E.L*i/240; S=np.linspace(I(120),I(160),4000); sA=float(S[np.argmin(np.abs(E.pt(S)[:,1]+6.24))]); S=np.linspace(I(196),I(222),4000); p=E.pt(S); sB=float(S[np.argmin(np.abs(p[:,1]-17.5))]); A=E.pt(sA); B=E.pt(sB); f=lambda *p:Way(p,step=9.)
    return dict(E=E,I=I,sA=sA,sB=sB,w1=f((A[0],-6.24),(12.,-6.24)),w2=f((12.,-6.24),(12.,11.42)),w3=f((12.,11.42),(3.07,11.42)),w4=f((3.07,11.42),(3.07,17.5)),w5=f((3.07,17.5),(B[0],17.5)))
G={}
B2=(6.,15.1,4.85,12.0,3.25,8.5); B1=(-4.6,3.95,14.7,18.45,3.5,8.6)            # 유리 상자(a0,a1,b0,b1,z0,z1)
def shell():
    E,I,sA,sB=G['E'],G['I'],G['sA'],G['sB']; Lc=E.L; s0=sB-Lc
    # 창: (눈금 i, 폭, 아래, 위) 북서·남서·남쪽 외벽
    U=[(-21,.75,4.9,6.7),(-14,.75,4.9,6.7),(-8,.75,4.7,6.5),(0,.75,5.0,6.8),(4,.75,4.7,6.5),(10.5,.75,5.0,6.8),(21,3.4,4.5,7.0),(33.5,.8,4.8,6.6),(37.5,.55,4.8,6.6),(45,2.8,5.1,6.4),(53.5,.75,4.7,6.5),(57.5,.75,5.0,6.8),(65,3.9,4.9,6.1),(74,.75,4.7,6.5),(78.5,.75,5.0,6.8),(82,.55,4.7,6.5),(90,2.9,5.0,6.2),(98,.75,4.7,6.5),(112,4.9,4.0,5.3)]
    D=[(-17,.75,.95,2.7),(-10,1.9,1.2,2.5),(-3,.75,.95,2.7),(8,.75,.95,2.7),(21,3.6,0.,3.0),(32,.75,.95,2.7),(43.5,1.6,1.4,2.7),(51,.75,.95,2.7),(58.5,2.7,1.2,2.4),(68,.75,.95,2.7),(72,.75,.95,2.7),(80,3.2,1.2,2.4),(88,.55,.95,2.7),(94,.75,.95,2.7),(101,1.5,1.2,2.5),(118,4.9,.8,2.1)]
    ho=[]; r=random.Random(11)
    for i,(n,w,a,b) in enumerate(U+D):
        c=I(n); h=(c-w/2,c+w/2,a,b); ho.append(h); dr=a==0.; lt=(r.choice([0.,.35,.7,.9,.55]),r.uniform(.1,.5))
        window(E,*h,cols=4 if dr else None,rows=(.72,) if dr else (.36,) if w<1. or b-a>2 else (),door=dr,lit=lt,seed=i,sill=not dr,cur=0 if dr else None)
    jz=(3.95,6.9); js=[I(q) for q in range(-28,137,10) if s0+.5<I(q)<sA-.5]
    js=[next((h[0]-.3 for h in ho if h[0]-.25<q<h[1]+.25),q) for q in js]; js=[q for q in js if not any(h[0]-.05<q<h[1]+.05 for h in ho)]
    Sn=np.linspace(s0,s0+4.,800); sn=float(Sn[np.argmin(np.abs(E.pt(Sn)[:,1]-B1[3]+.1))]); one('wall',lambda k:skin(k,E,s0,sA,-.5,HT-.2,ho+[(s0,sn,B1[4]+.1,B1[5]-.1)],'nr_wall',js,jz)); S_=np.linspace(sA,sB,3000); b_=E.pt(S_)[:,1]; sb=lambda v:float(S_[np.argmin(np.abs(b_-v))]); hb=[(sb(q[2]+.1),sb(q[3]-.1),ZS-.1,q[5]-.1) for q in(B2,B1[:3]+(17.4,)+B1[4:])]
    one('band',lambda k:(skin(k,E,sA,sB,ZS,HT-.2,hb,'nr_wall',[sA+(sB-sA)*q/8 for q in range(1,8)]),[run(k,E,a,b,[(-.42,ZS+.02),(-.42,ZS-.05),(0.,ZS-.05),(0.,ZS+.02)],'nr_wall') for a,b in((sA,hb[0][0]),(hb[0][1],hb[1][0]),(hb[1][1],sB))],[sheet(k,E,a,b,c,HT-.3,-.40,'nr_joint') for a,b,c in((sA,hb[0][0],ZS-.02),(hb[0][0],hb[0][1],B2[5]),(hb[0][1],hb[1][0],ZS-.02),(hb[1][0],hb[1][1],B1[5]),(hb[1][1],sB,ZS-.02))]))
    # 벽 밑동, 자갈 도랑
    def base(k):
        S=[s0]+sorted([v for q in ho if q[2]==0. for v in(q[0]-.1,q[1]+.1)])+[sA]
        for a,b in zip(S[::2],S[1::2]): run(k,E,a,b,[(-.05,-.6),(.045,-.6),(.045,.30),(.03,.33),(-.05,.33)],'nr_plinth'); n=max(1,round((b-a)/1.2)); q=np.linspace(a,b,n+1); [run(k,E,u+.004,v-.004,[(.52,-.3),(.62,-.3),(.62,.045),(.61,.055),(.53,.055),(.52,.045)],'l_gl') for u,v in zip(q,q[1:])]; run(k,E,a,b,[(.04,-.3),(.53,-.3),(.53,.015),(.04,.015)],'l_peb')
    one('base',base)
    # 난간벽 두겁(토막마다 줄눈), 안쪽 면, 옥상 도랑
    def cope(k):
        n=48; q=np.linspace(0,Lc,n+1)
        for a,b in zip(q,q[1:]): run(k,E,a+.004,b-.004,[(-.62,HT-.20),(-.60,HT-.20),(-.60,HT-.045),(-.03,HT-.02),(.055,HT-.02),(.055,HT-.24),(.072,HT-.24),(.075,HT-.012),(.065,HT),(-.05,HT),(-.61,HT-.03),(-.62,HT-.04)],'nr_cap')
        run(k,E,0,Lc,[(-.5,ZR-.2),(-.5,HT-.05),(-.0,HT-.05),(-.0,HT-.22),(-.4,HT-.22),(-.4,ZR-.2)],'nr_cream',cap=False)
        run(k,E,0,Lc,[(-.5,ZR+.18),(-.52,ZR+.18),(-.535,ZR+.02),(-.86,ZR-.03),(-.90,ZR+.045),(-.98,ZR+.045),(-.98,ZR-.2),(-.5,ZR-.2)],'nr_plinth',cap=False)
    one('cope',cope,k='roof',f=2)
    q=E.pt(np.linspace(0,Lc,241)[:-1],-.92); one('roof',lambda k:k.add([(*p,ZR+.02) for p in q],[tuple(range(240))],'nr_roof'),k='roof',f=2,smooth=False)
    # 빗물 홈통: 두겁 밑의 받이통, 네모 관, 고정쇠, 밑의 꺾임
    def dp(k):
        k.cb(-.13,.13,.0,.13,7.62,7.93,'nr_pipe',.012); k.cb(-.145,.145,-.01,.145,7.93,7.97,'nr_pipe',.004); k.b(-.10,.10,-.02,.05,7.99,8.10,'nr_joint'); k.cb(-.05,.05,.02,.095,.30,7.63,'nr_pipe',.008); [k.cb(-.065,.065,.0,.105,z-.02,z+.02,'nr_pipe',.004) for z in(1.2,3.2,5.2,7.0)]; k.at(Matrix.Translation((0,.08,.30))@Matrix.Rotation(-.7,4,'X')); k.cb(-.055,.055,-.045,.045,-.30,.04,'nr_pipe',.008); k.at()
    for n in(29.6,61.4,86.): put(me_('nr_dp',fn=dp),E.mx(I(n),0,.0),'panel')
    # 북서쪽 문: 얇은 철판 차양, 디딤 단, 벽등
    m=E.mx(I(21)); put(me_('nr_can',fn=lambda k:(k.cb(-2.2,2.2,-.05,1.5,3.12,3.20,'k_steel',.006),k.cb(-2.2,2.2,1.44,1.5,3.06,3.24,'k_steel',.006),[k.rod((x,1.35,3.2),(x,.0,3.95),.014,M['k_steel'],8) for x in(-1.9,1.9)],[k.b(x-.09,x+.09,.6,.78,3.108,3.121,'k_lamp') for x in(-1.1,1.1)])),m,'panel'); put(me_('nr_step',fn=lambda k:(k.cb(-2.6,2.6,-.1,2.2,-.45,-.02,'l_gl',.008),k.cb(-2.9,2.9,-.1,2.55,-.6,-.17,'l_gl',.008))),m,'land')
def recess():
    w1,w2,w3,w4,w5=[G['w%d'%i] for i in range(1,6)]; E,sA,sB=G['E'],G['sA'],G['sB']; sb=lambda b:b+6.24
    H2=[(sb(-5.5),sb(-1.1),0.,3.0),(sb(-5.5),sb(-1.1),3.45,6.4),(sb(-.35),sb(.75),.45,2.6),(sb(.9),sb(2.1),4.35,5.85),(sb(4.6),sb(10.6),.45,2.35)]; H3=[(1.2,3.4,.5,2.6),(5.6,7.9,0.,2.5)]; H4=[(.45,2.15,0.,2.5)]; H5=[(1.1,2.3,.9,2.5),(3.4,4.4,.9,2.5)]
    for w,Ho,g in((w1,[],0),(w2,H2,1),(w3,H3,2),(w4,H4,3),(w5,H5,4)):
        js=[q for q in np.arange(2.4,w.L-.8,2.4) if not any(h[0]-.06<q<h[1]+.06 for h in Ho)]; Hx=Ho+([(sb(B2[2]+.15),w.L,B2[4]+.15,ZS+.1)] if g==1 else [(0.,6.,B2[4]+.15,ZS+.1)] if g==2 else [(B1[2]-11.42+.1,w.L,B1[4]+.15,ZS+.1)] if g==3 else [(0.,w.L,B1[4]+.15,ZS+.1)] if g==4 else []); one(f'rw{g}',lambda k:(skin(k,w,0,w.L,-.4,ZS+.03,Hx,'nr_wall' if w is w5 else 'nr_deep',js,(3.25,)),[run(k,w,a,b,[(-.03,-.3),(.018,-.3),(.018,.14),(-.03,.14)],'nr_plinth') for a,b in zip([0]+[h[1]+.05 for h in Ho if h[2]==0.],[h[0]-.05 for h in Ho if h[2]==0.]+[w.L])]))
        for i,h in enumerate(Ho): dr=h[2]==0.; window(w,*h,mt='nr_deep',cols=4 if h[1]-h[0]>4 else None,rows=(.8,) if dr else (.4,) if h[3]-h[2]>2 else (),door=dr,lit=(.85,.25) if g<2 else (.6,.3),seed=40+g*5+i,sill=not dr,cur=0 if dr or(g==1 and i==1) else None,rw=(h[1]-h[0]+.4) if g>1 else None)
    # 처마 밑: 판 이음과 매입등
    S=E.div(sA,sB); P=[tuple(p) for p in E.pt(S,-.05)]+[(w5.P[1][0]+.3,17.3),(2.9,17.3),(2.9,11.2),(11.8,11.2),(11.8,-6.4),(w1.P[0][0]-.05,-6.4)]
    rc=lambda q:[(q[0],q[2]+.1),(q[1]-.1,q[2]+.1),(q[1]-.1,q[3]-.1),(q[0],q[3]-.1)]; mosaic('soffit',P,[(rc(B2),None),(rc(B1),None)],ZS-.03,'nr_sof','soffit')
    def sf(k):
        for x,y in((13.4,-4.6),(13.4,-2.),(13.4,.6),(15.2,-4.4),(15.2,-1.8),(14.6,1.8),(4.4,12.4),(6.6,12.4)):
            if L.pip([x],[y],P)[0]: k.lathe((x,y,ZS-.045),[(.095,0),(.095,.012),(.075,.016),(.072,.05)],M['k_mull'],18); k.add([(x+.072*math.cos(t),y+.072*math.sin(t),ZS-.034) for t in np.linspace(0,2*math.pi,13)[:-1]],[tuple(range(12))],'k_lamp')
    one('downlight',sf,k='soffit',smooth=False)
    # 필로티의 네모 기둥
    q=E.pt(G['I'](148.),-.5); one('col',lambda k:(k.at(T_(*q,0.)),k.cb(-.30,.30,-.42,.42,.30,ZS-.02,'nr_cream',.012),k.cb(-.32,.32,-.44,.44,-.3,.30,'nr_plinth',.012),k.at()),k='col')
    # ㄱ자 주황 벽판
    def slab(k):
        t=.26; Z=[-.3,2.15,4.3,6.2]; A1,BL,BS=12.3,13.84,12.4
        for c,d in zip(Z,Z[1:]): k.cb(3.05,A1,BL,BL+t,c+.006,d-.006,'nr_deep',.012); k.cb(A1-t,A1,BS,BL+.01,c+.006,d-.006,'nr_deep',.012)
        k.b(3.2,A1-.05,BL+.03,BL+t-.03,-.3,Z[-1]-.04,'nr_joint'); k.b(A1-t+.03,A1-.03,BS+.05,BL+.06,-.3,Z[-1]-.04,'nr_joint'); k.cb(3.05,A1+.04,BL-.04,BL+t+.04,Z[-1],Z[-1]+.05,'nr_deep',.01); k.cb(A1-t-.04,A1+.04,BS-.04,BL-.04,Z[-1],Z[-1]+.05,'nr_deep',.01)
    one('fin',slab,k='fin')
def bay(a0,a1,b0,b1,z0,z1,cols,rows,seed):
    """앞으로 튀어나온 유리 상자: 연두색 금속판(이음 있는 지붕·옆면·밑면), 두꺼운 테, 깊이 물린 창살 창"""
    t=.34; q='nr_lime'; E,S_=G['E'],np.linspace(G['sA'],G['sB']+2.,2400); P_=E.pt(S_); rim=lambda b:float(np.interp(b,P_[:,1],P_[:,0]))          # rim(b): 그 자리의 난간벽 바깥면. 지붕판은 난간벽 두께 안에서 끝난다
    def slab(k,u,v,c,d,m,in_=.32): A,B=rim(u)-in_,rim(v)-in_; X=a1-.365 if m==q else a1-.2; k.add([(A,u,c),(X,u,c),(X,v,c),(B,v,c),(A,u,d),(X,u,d),(X,v,d),(B,v,d)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def f(k):
        n=max(2,round((a1-a0)/1.15)); X=np.linspace(a0,a1-.36,n+1); bn=max(2,round((b1-b0)/.62)); B=np.linspace(b0,b1,bn+1)
        for u,v in zip(B,B[1:]): slab(k,u+.004,v-.004,z1-.10,z1-.012,q); slab(k,v-.012,v+.012,z1-.02,z1+.030,q)      # 돌출 이음 지붕
        for u,v in zip(X,X[1:]):
            [k.cb(u+.005,v-.005,c,d,z0+.06,z1-.10 if u>rim(e)-.45 else ZR-.12,q,.006) for c,d,e in((b1-.06,b1,b1),(b0,b0+.06,b0))]; k.cb(u+.005,v-.005,b0+.004,b1-.004,z0,z0+.06,q,.006)
        [slab(k,u,v,z1-.30,z1-.11,'nr_joint') for u,v in zip(np.linspace(b0+.03,b1-.03,9),np.linspace(b0+.03,b1-.03,9)[1:])]; k.b(a0,a1-.2,b0+.03,b1-.03,z0+.05,z0+.25,'nr_joint'); [k.b(a0,a1-.2,c,d,z0+.06,ZR-.14,'nr_joint') for c,d in((b0+.03,b0+.2),(b1-.2,b1-.03))]; [k.b(rim(e)-.32,a1-.2,c,d,ZR-.14,z1-.12,'nr_joint') for c,d,e in((b0+.03,b0+.2,b0),(b1-.2,b1-.03,b1))]
        for u,v,c,d in((b0,b1,z1-t,z1+.03),(b0,b1,z0-.03,z0+t),(b0,b0+t,z0+t+.006,z1-t-.006),(b1-t,b1,z0+t+.006,z1-t-.006)): k.cb(a1-.36,a1,u,v,c,d,q,.014)          # 테
        k.b(a1-.62,a1-.35,b0+t-.012,b1-t+.012,z0+t-.02,z0+t+.004,q); k.b(a1-.62,a1-.35,b0+t-.012,b1-t+.012,z1-t-.004,z1-t+.02,'nr_joint'); [k.b(a1-.62,a1-.35,u,v,z0+t,z1-t,q) for u,v in((b0+t-.02,b0+t+.004),(b1-t-.004,b1-t+.02))]
        x=a1-.55; Bm=np.linspace(b0+t,b1-t,cols+1); Zm=np.linspace(z0+t,z1-t,rows+1); m=.032
        for v in Bm: v=min(max(v,b0+t+m),b1-t-m); k.cb(x-.05,x+.09,v-m,v+m,z0+t,z1-t,'k_frame',.004)
        for z in Zm: z=min(max(z,z0+t+m),z1-t-m); k.cb(x-.05,x+.075,b0+t,b1-t,z-m,z+m,'k_frame',.004)
        for u,v in zip(Bm,Bm[1:]):
            for c,d in zip(Zm,Zm[1:]): k.add([(x,u+.02,c+.02),(x,v-.02,c+.02),(x,v-.02,d-.02),(x,u+.02,d-.02)],[(0,1,2,3)],'k_glass')
        r=random.Random(seed)                                                    # 안쪽 커튼
        for u,v in((b0+t+.05,b0+t+(b1-b0)*.13),(b1-t-(b1-b0)*.10,b1-t-.05)):
            n_=int((v-u)/.03); S=np.linspace(u,v,n_+1); y=x-.30+.045*np.sin(S*2*math.pi/.17); k.add([(p,s,z0+t+.03) for p,s in zip(y,S)]+[(p,s,z1-t-.02) for p,s in zip(y,S)],[(j,j+1,n_+2+j,n_+1+j) for j in range(n_)],'nr_cur0')
    lt=(.95,.28); one(f'bay{seed}',f,k='box',f=1,lit=lt); w=Way([(a1,b0),(a1,b1)]); put(nursery(b1-b0-.5,6.,z1-z0-1.05,seed%5),w.mx((b1-b0)/2,z0+.30,-.60),'room',1,lit=lt)
def rooftop():
    z=ZR+.02; a0,a1,b0,b1=-4.3,2.2,-6.2,2.8; zt=12.6
    def ph(k):                                                                 # 옥탑: 바른 벽, 두겁, 낮은 지붕 바닥, 문, 환기 루버
        for A,B in(((a0,b0),(a1,b0)),((a1,b0),(a1,b1)),((a1,b1),(a0,b1)),((a0,b1),(a0,b0))):
            w=Way([A,B]); ho=[(1.0,2.0,z,z+2.1)] if A==(a1,b1) else [(1.2,3.4,z+1.9,z+3.1),(5.4,7.4,z+1.9,z+3.1)] if A==(a1,b0) else []; skin(k,w,0,w.L,z-.1,zt-.15,ho,'nr_cream',[w.L/3,w.L*2/3] if not ho else [w.L*.5],(z+2.4,)); n=max(2,round(w.L/1.5)); q=np.linspace(-.05,w.L+.05,n+1)
            [run(k,w,u+.004,v-.004,[(-.30,zt-.16),(.05,zt-.16),(.05,zt),(-.30,zt-.025)],'nr_cap') for u,v in zip(q,q[1:])]; run(k,w,0,w.L,box_(-.26,-.24,zt-.8,zt-.1),'nr_cream')
            for h in ho:
                if h[2]==z: run(k,w,h[0],h[1],box_(-.12,-.07,h[2],h[3]),'nr_vrf'); run(k,w,h[1]-.16,h[1]-.06,box_(-.07,-.03,z+1.0,z+1.03),'k_sus'); [run(k,w,u,v,box_(-.16,.02,h[2],h[3]),'nr_louv') for u,v in((h[0],h[0]+.05),(h[1]-.05,h[1]))]
                else:
                    run(k,w,h[0],h[1],box_(-.3,-.28,h[2],h[3]),'k_dark'); [run(k,w,h[0],h[1],[(-.16,c),(-.02,c-.06),(-.02,c-.045),(-.16,c+.015)],'nr_louv') for c in np.arange(h[2]+.08,h[3],.085)]; [run(k,w,u,v,box_(-.18,.02,h[2]-.04,h[3]+.04),'nr_louv') for u,v in((h[0]-.04,h[0]),(h[1],h[1]+.04))]; [run(k,w,h[0],h[1],box_(-.18,.02,u,u+.04),'nr_louv') for u in(h[2]-.04,h[3])]
        k.b(a0+.2,a1-.2,b0+.2,b1-.2,zt-.55,zt-.45,'nr_roof')
        x=a0+1.2; [k.rod((x+o,b1+.18,z),(x+o,b1+.18,zt+.9),.022,M['k_galv'],8) for o in(-.22,.22)]; [k.rod((x-.22,b1+.18,c),(x+.22,b1+.18,c),.012,M['k_galv'],6) for c in np.arange(z+.3,zt+.1,.3)]; [k.rod((x+o,b1+.18,c),(x+o,b1,c),.014,M['k_galv'],6) for o in(-.22,.22) for c in(z+1.,z+3.,zt-.3)]
    one('pent',ph,k='roof',f=2)
    # 태양광: 철골 위 6 x 3 장
    pa,pb,W,D=8.45,-9.5,2.16,1.53; tl=-.10; tb=.134; hh=3.55; P0=T_(pa,pb,z)
    def pv(k):
        k.at(Matrix.Translation((0,0,hh+.55))@Matrix.Rotation(-tl,4,'Y')@Matrix.Rotation(tb,4,'X'))
        for i in range(3):
            for j in range(6):
                a,b=i*W,j*D; k.cb(a+.012,a+W-.012,b+.012,b+D-.012,.06,.10,'nr_pvf',.003); k.quad([(a+.04,b+.04,.1008),(a+W-.04,b+.04,.1008),(a+W-.04,b+D-.04,.1008),(a+.04,b+D-.04,.1008)],'nr_pv',[(0,0),(12,0),(12,9),(0,9)]); k.quad([(a+.04,b+D-.04,.0585),(a+W-.04,b+D-.04,.0585),(a+W-.04,b+.04,.0585),(a+.04,b+.04,.0585)],'k_white')
        for i in range(3):
            for o in(.45,W-.45): k.cb(i*W+o-.025,i*W+o+.025,-.05,6*D+.05,.0,.06,'k_galv',.003)
        for y in(.2,3*D,6*D-.2): k.cb(-.1,3*W+.1,y-.06,y+.06,-.16,.0,'k_steel',.004)
        k.at()
        for x in(.25,1.5*W,3*W-.25):
            for y in(.2,3*D,6*D-.2): t=hh+.55+x*math.sin(tl)+y*math.sin(tb)-.17; k.cb(x-.06,x+.06,y-.06,y+.06,.02,t,'k_steel',.005); k.cb(x-.16,x+.16,y-.16,y+.16,.10,.125,'k_galv',.004); k.cb(x-.26,x+.26,y-.26,y+.26,-.02,.10,'nr_plinth',.012)
        for y in(.2,3*D,6*D-.2): e=y*math.sin(tb); k.rod((.25,y,.3),(1.5*W,y,hh+.1+e),.03,M['k_steel'],6); k.rod((3*W-.25,y,.3),(1.5*W,y,hh+.1+e),.03,M['k_steel'],6)
        for x in(.25,3*W-.25): [k.cb(x-.05,x+.05,a,b,c-.05,c+.05,'k_steel',.004) for a,b,c in((.2,6*D-.2,2.3),)]
    one('pv',pv,P0,'pv',2)
    # 설비 가림 루버(짙은 회색)와 비스듬한 버팀대
    def scr(k,x0,y0,x1,y1,h,z1=.25):
        w=Way([(x0,y0),(x1,y1)]); n=max(1,round(w.L/1.9))
        for i in range(n+1): c=w.L*i/n; run(k,w,c-.04,c+.04,box_(-.10,-.02,0,h),'k_steel',S=np.array([c-.04,c+.04]))
        for c in np.arange(z1,h-.06,.125): run(k,w,0,w.L,[(-.02,c+.09),(.055,c),(.055,c+.012),(-.02,c+.105)],'nr_louv')
        for i in range(0,n+1,2): q,nr=w.at(w.L*i/n); b=q-nr*1.3; k.rod((*(q-nr*.08),h-.2),(*b,.05),.028,M['k_steel'],6); k.cb(b[0]-.12,b[0]+.12,b[1]-.12,b[1]+.12,0,.06,'nr_plinth',.006)
    one('screen',lambda k:(k.at(Matrix.Translation((0,0,z))),scr(k,15.0,-8.2,15.0,-.8,3.3,.14),scr(k,14.9,-.75,8.6,-.75,3.3,.14),scr(k,8.0,2.95,2.4,2.95,3.3),scr(k,1.4,-9.5,8.3,-9.5,3.7),[k.cb(1.4+q*1.725+.006,1.4+(q+1)*1.725-.006,-9.74,-9.68,.35,3.74,'nr_cream',.008) for q in range(4)],scr(k,12.0,-12.6,12.0,-10.4,1.25,.12),k.cb(10.3,11.7,-12.4,-10.6,.12,1.1,'nr_vrf',.02),[k.cb(x-.17,x+.17,y-.17,y+.17,-.02,.24,'nr_cream',.012) for x,y in((15.02,-8.15),(15.02,-4.5),(15.02,-.85))],k.at()),k='roof',f=2)
    # 공조 덕트: 아연도금 네모관, 1.2 m 마다 이음 테, 받침
    def duct(k,P,w,h):
        P=[Vector(p) for p in P]
        for a,b in zip(P,P[1:]):
            d=(b-a); l=d.length; d.normalize(); X=Matrix.Translation(a)@d.to_track_quat('X','Z').to_matrix().to_4x4(); k.at(X); n=max(1,round(l/1.2)); e=w/2
            for i in range(n): u,v=-e+(l+2*e)*i/n,-e+(l+2*e)*(i+1)/n; k.cb(u,v,-w/2,w/2,-h/2,h/2,'nr_duct',.012); k.cb(v-.022,v+.022,-w/2-.03,w/2+.03,-h/2-.03,h/2+.03,'nr_duct',.004); k.add([(u+.05,-w/2+.05,h/2+.002),(v-.05,-w/2+.05,h/2+.002),((u+v)/2,0,h/2+.022),(v-.05,w/2-.05,h/2+.002),(u+.05,w/2-.05,h/2+.002)],[(0,1,2),(1,3,2),(3,4,2),(4,0,2)],'nr_duct')
            k.at()
            if abs(d.z)<.3: [(k.rod(tuple(a+d*q+Vector((-d.y,d.x,0))*(w/2+.05)*g-Vector((0,0,h/2))),(*(a+d*q+Vector((-d.y,d.x,0))*(w/2+.05)*g)[:2],z),.022,M['k_steel'],6)) for q in np.arange(.4,l,1.8) for g in(-1,1)]
    y=z+2.55; one('duct',lambda k:(duct(k,[(2.1,-1.5,y+.35),(3.2,-1.5,y+.35),(3.2,-8.6,y+.35),(5.7,-8.6,y+.35),(5.7,-5.2,y+.35),(5.7,-5.2,z+.6)],.86,.62),duct(k,[(2.1,-2.9,y-.55),(5.0,-2.9,y-.55),(5.0,-4.4,y-.55),(5.0,-4.4,z+.6)],.70,.5),duct(k,[(2.1,-.35,y-.2),(5.6,-.35,y-.2),(5.6,-.35,z+.5)],.55,.46),[duct(k,[(2.1,b,z+h),(e,b,z+h),(e,b,z+.35)],.5,.42) for b,h,e in((.55,1.35,7.6),(1.35,1.1,7.9),(2.15,1.35,7.3))]),k='roof',f=2)
    # 실외기: 앞뒤 그릴, 위 송풍구, 방진 받침. 냉매관 묶음
    def vrf(k):
        k.cb(-.62,.62,-.38,.38,.16,1.78,'nr_vrf',.02); [k.cb(x-.05,x+.05,-.42,.42,0,.16,'k_steel',.004) for x in(-.5,.5)]
        for g in(-1,1):
            k.b(-.55,.55,g*.375,g*.3815,.30,1.62,'nr_grill'); [k.b(-.56,.56,g*.383,g*.396,c,c+.014,'nr_vrf') for c in np.arange(.32,1.62,.055)]; k.b(-.012,.012,g*.38,g*.40,.28,1.64,'nr_vrf')
        for x in(-.31,.31): k.lathe((x,0,1.78),[(.29,0),(.29,.10),(.27,.11),(.255,.10),(.25,.0)],M['nr_vrf'],28); k.lathe((x,0,1.78),[(.25,.02),(.0,.02)],M['nr_grill'],20); [k.lathe((x,0,1.87),[(q,0),(q+.008,.004),(q,.008)],M['nr_grill'],24) for q in(.06,.12,.18,.235)]; [k.rod((x-.25*math.cos(t),-.25*math.sin(t),1.874),(x+.25*math.cos(t),.25*math.sin(t),1.874),.004,M['nr_grill'],4) for t in(0,.785,1.57,2.356)]; [k.add([(x+.05*math.cos(t),.05*math.sin(t),1.84),(x+.23*math.cos(t),.23*math.sin(t),1.83),(x+.23*math.cos(t+.55),.23*math.sin(t+.55),1.86),(x+.05*math.cos(t+.9),.05*math.sin(t+.9),1.86)],[(0,1,2,3)],'nr_ins') for t in(0,2.09,4.19)]
    for i in range(5): put(me_('nr_vrf',fn=vrf),T_(9.4+.0*i,-8.6+i*1.42,z,math.pi/2),'roof',2)
    for i in range(3): put(me_('nr_vrf',fn=vrf),T_(12.6,-8.2+i*1.42,z,math.pi/2),'roof',2)
    for i in range(2): put(me_('nr_vrf',fn=vrf),T_(3.7+i*1.5,-8.4,z,0),'roof',2)
    one('pipes',lambda k:[k.rod((10.2+j*.09,-9.2,z+.18),(10.2+j*.09,-1.2,z+.18),.034-.004*(j%2),M['nr_ins' if j%3 else 'nr_duct'],8) for j in range(5)]+[k.rod((2.2,-1.4+j*.09,z+.18),(10.4,-1.4+j*.09,z+.18),.032,M['nr_ins'],8) for j in range(4)]+[k.cb(9.95,10.8,y_-.04,y_+.04,z,z+.14,'k_galv',.004) for y_ in np.arange(-9,-1,1.6)],k='roof',f=2)
    # 배수구, 통기관, 피뢰침, 점검용 디딤판
    E=G['E']; [put(me_('nr_drain',fn=lambda k:k.lathe((0,0,0),[(.15,0),(.15,.015),(.11,.02),(.09,.09),(.03,.11),(.001,.11)],M['nr_louv'],16)),T_(*E.pt(E.L*q,-.70),ZR-.02),'roof',2) for q in np.arange(.03,1,.125)]
    vent=me_('nr_vent',fn=lambda k:(k.lathe((0,0,0),[(.10,0),(.10,.03),(.055,.05),(.055,.62)],M['k_galv'],14),k.lathe((0,0,.60),[(.13,.0),(.13,.03),(.02,.12),(.0,.12)],M['k_galv'],16),k.cb(-.16,.16,-.16,.16,-.02,.05,'nr_cream',.01))); [put(vent,T_(x,y,z),'roof',2) for x,y in((-8.5,4.),(-6.,9.),(1.5,8.5),(-11.,-1.),(4.6,6.2))]
    [put(K.mast(3.2),T_(x,y,zt-.4),'roof',2) for x,y in((-3.6,-5.4),)]; [put(me_('nr_tile',fn=lambda k:k.cb(-.24,.24,-.24,.24,0,.045,'nr_plinth',.006)),T_(-1.2+.0*i,3.4+i*.72,z,.04*math.sin(i*3)),'roof',2) for i in range(12)]
# ================================================================ 마당: 색 바닥, 비탈, 울타리
def smooth(P,n=8):
    """닫힌 점 목록을 지나는 부드러운 곡선(Catmull-Rom)"""
    P=np.array(P,float); m=len(P); o=[]
    for i in range(m):
        a,b,c,d=[P[(i+j)%m] for j in(-1,0,1,2)]
        for t in np.arange(n)/n: o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o
def oval(cx,cy,rx,ry,rot=0.,n=48,wob=0.,seed=0):
    r=random.Random(seed); f=[r.uniform(0,6.28) for _ in range(3)]; o=[]
    for i in range(n): t=2*math.pi*i/n; q=1+wob*(math.sin(2*t+f[0])+.6*math.sin(3*t+f[1])); x,y=rx*q*math.cos(t),ry*q*math.sin(t); o.append((cx+x*math.cos(rot)-y*math.sin(rot),cy+x*math.sin(rot)+y*math.cos(rot)))
    return o
def mosaic(name,outer,shapes,z,base,k='land'):
    """바닥 한 장을 곡선 경계로 나눠 칠한다. shapes=[(다각형, 재질)] 뒤의 것이 위. 재질 None 은 구멍"""
    from mathutils.geometry import delaunay_2d_cdt as cdt
    V=[];E_=[]
    for p in[outer]+[s[0] for s in shapes]: n=len(V); V+=[Vector(q) for q in p]; E_+=[(n+i,n+(i+1)%len(p)) for i in range(len(p))]
    v,_,f,_,_,_=cdt(V,E_,[],0,1e-4); v=np.array([tuple(q) for q in v]); C=np.array([v[list(q)].mean(0) for q in f]); ins=L.pip(C[:,0],C[:,1],outer); mi=np.zeros(len(f),int)
    for i,(p,m) in enumerate(shapes): mi[L.pip(C[:,0],C[:,1],p)]=i+1
    kt=K.Kit(); ms=[base]+[s[1] for s in shapes]
    for j in range(len(ms)):
        q=[f[i] for i in np.nonzero(ins&(mi==j))[0]]
        if q and ms[j]:
            u=sorted({a for t in q for a in t}); g={a:i for i,a in enumerate(u)}; kt.add([(*v[a],z) for a in u],[tuple(g[a] for a in t) for t in q],ms[j])
    me=kt.mesh('nr_'+name,False,''); me.polygons and me.polygons[0].normal.z<0 and me.flip_normals(); bad=[p.index for p in me.polygons if p.normal.z<0]
    if bad: import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm,faces=[bm.faces[i] for i in bad]); bm.to_mesh(me); bm.free()
    return put(me,k=k)
def curb(k,P,w=.12,h=.06,m='l_gl',closed=True,piece=1.,z=0.,skip=()):
    W=Way(P,closed); n=max(1,round(W.L/piece)); q=np.linspace(0,W.L,n+1); [run(k,W,a+.003,b-.003,[(-w/2,z-.2),(w/2,z-.2),(w/2,z+h-.008),(w/2-.008,z+h),(-w/2+.008,z+h),(-w/2,z+h-.008)],m,S=np.linspace(a+.003,b-.003,max(2,round((b-a)/.25)+1))) for a,b in zip(q,q[1:]) if not any(L.pip([c[0]],[c[1]],v)[0] for c in(W.pt((a+b)/2),) for v in skip)]
def fence(P,closed=False,z=0.,h=1.12):
    """가슴 높이 나무 세로살 울타리: 검은 철 기둥과 가로대, 폭 90 mm 나무 살"""
    W=Way(P,closed); n=max(1,round(W.L/1.9)); w=W.L/n
    def f(k,q=round(w,2)):
        k.cb(-.03,.03,-.03,.03,-.15,h+.07,'nr_stl',.004); k.lathe((0,0,h+.07),[(.036,0),(.036,.02),(.0,.03)],M['nr_stl'],10); [k.cb(.03,q-.03,-.018,.018,c-.02,c+.02,'nr_stl',.003) for c in(.20,h-.17)]
        m=max(2,round((q-.10)/.118)); [k.cb(.05+(q-.10)*(i+.5)/m-.045,.05+(q-.10)*(i+.5)/m+.045,.018,.040,.07,h+.018*math.sin(i*2.7),'nr_slat',.005) for i in range(m)]
    me=me_('nr_fence',round(w,2),h,fn=f)
    for i in range(n): a,b=W.pt(w*i),W.pt(min(w*(i+1),W.L-(1e-6 if closed else 0))); d=b-a; put(me,T_(*a,z,math.atan2(d[1],d[0]),(float(np.hypot(*d))/round(w,2),1.,1.)),'rail')
    if not closed: put(me_('nr_fpost',h,fn=lambda k:k.cb(-.03,.03,-.03,.03,-.15,h+.09,'nr_stl',.004)),T_(*W.pt(W.L),z),'rail')
PAD=[(-69,-75.4),(-76,-77.),(-81,-80.2),(-86.5,-85.5),(-91,-91.5),(-96,-98.5),(-100.3,-105),(-102.6,-110),(-102.6,-114.8),(-100.2,-119.4),(-95.6,-124.8),(-90.6,-129.4),(-86,-133.2),(-82,-137.),(-77.5,-139.4),(-73,-139.6),(-70,-137.6),(-66.5,-132.5),(-63,-126.5),(-60.2,-120.5),(-59.2,-112),(-59.2,-104),(-59.8,-96),(-60.2,-88),(-60.6,-80),(-63.6,-76)]
WL=[(-58.2,-70),(-58,-76),(-56.6,-88),(-55.6,-100),(-55.6,-110.4),(-56.8,-120),(-60.8,-127.2),(-65.6,-134.4),(-68.,-139.),(-71.,-143.)]      # 보행로 서쪽 가장자리
WR=[(-52.4,-70),(-52.4,-76),(-52.4,-88),(-49.6,-95.),(-48.4,-102.4),(-48.8,-110.4),(-51.6,-117.6),(-55.6,-125.6),(-60.8,-132.2),(-63.6,-137.4),(-66.4,-142.5)]      # 밝은 띠의 동쪽 가장자리
RUB=dict(p1=oval(-68.9,-85.4,6.9,8.8,-.12,64,.012,3),p2=smooth([(-66.6,-98.9),(-63.2,-98.4),(-60.9,-100.6),(-60.6,-104.4),(-62.2,-106.6),(-64.6,-106.),(-66.4,-103.4)]),p3=oval(-65.3,-119.7,3.5,3.7,0,40,.02,5))
class Ground:
    """자리를 치우기 전의 땅·길 메시에서 높이를 읽는다"""
    def __init__(g):
        from mathutils.bvhtree import BVHTree; g.B=[]; g.road=None
        for nm in('Roads','Land'):
            o=bpy.data.objects.get(nm)
            if not o or o.type!='MESH': continue
            m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); k=(np.abs(c[:,0]+80)<75)&(np.abs(c[:,1]+108)<75); nf=len(m.polygons); a=np.empty(nf,'i4'); t=np.empty(nf,'i4'); m.polygons.foreach_get('loop_start',a); m.polygons.foreach_get('loop_total',t); l=np.empty(len(m.loops),'i4'); m.loops.foreach_get('vertex_index',l); ix=np.nonzero(k)[0]; mp=np.full(n,-1); mp[ix]=np.arange(len(ix)); f=[mp[l[a[i]:a[i]+t[i]]].tolist() for i in np.nonzero(k[l[a]])[0]]; f=[q for q in f if min(q)>=0]
            if f: g.B.append(BVHTree.FromPolygons([tuple(map(float,c[i])) for i in ix],f)); nm=='Roads' and setattr(g,'road',BVHTree.FromPolygons([(float(c[i,0]),float(c[i,1]),0.) for i in ix],f))
        try: import sur_land as S; g.H=S.H
        except Exception: import sur_data as D; g.H=lambda x,y:float(D.h(x,y))
    def z(g,x,y):
        q=[h[0].z for h in(b.ray_cast(Vector((x,y,200.)),Vector((0,0,-1.))) for b in g.B) if h[0]]; return max(q) if q else g.H(x,y)
    def on(g,x,y):
        """길(보도·길섶 포함) 위인지"""
        if not g.road: return False
        d=g.road.find_nearest(Vector((x,y,0.)))[3]; return d is not None and d<.02
def hit(P,c,t):
    """c 에서 각 t 로 나간 반직선이 다각형 P 와 만나는 거리"""
    P=np.array(P,float)-c; Q=np.roll(P,-1,0); d=np.array([math.cos(t),math.sin(t)]); e=Q-P; dn=d[0]*e[:,1]-d[1]*e[:,0]; dn=np.where(np.abs(dn)<1e-9,1e-9,dn); s=(P[:,0]*e[:,1]-P[:,1]*e[:,0])/dn; u=(P[:,0]*d[1]-P[:,1]*d[0])/dn; ok=(s>0)&(u>=-1e-9)&(u<=1+1e-9); return float(s[ok].max()) if ok.any() else 0.
C0=np.array([-79.,-108.]); NT=240
def rims(g):
    """마당 가장자리(안)와 비탈이 땅·길과 만나는 선(밖)"""
    O_=WL[1:-1]+[(-74.5,-146.),(-81.5,-141.5),(-90,-134.5),(-97.5,-128),(-104,-122),(-108.5,-116),(-106.6,-111),(-100.5,-102.4),(-92,-91.5),(-84,-81.5),(-77.5,-73.),(-68,-70.)]; A=[];B=[]
    for i in range(NT):
        t=2*math.pi*i/NT; d=np.array([math.cos(t),math.sin(t)]); a,b=hit(PAD,C0,t),hit(O_,C0,t); b=max(b,a+.8); q=a-3.
        while q<b and not g.on(*(C0+d*(q+.1))): q+=.15
        if q<b: b=q-.02
        a=min(a,b-.8); A.append(a); B.append(b)
    f=lambda v,n:np.convolve(np.r_[v[-n:],v,v[:n]],np.ones(2*n+1)/(2*n+1),'same')[n:-n]; B=np.minimum(np.array(B),f(np.array(B),1)); A=np.minimum(f(np.array(A),2),B-.6); T=2*np.pi*np.arange(NT)/NT; D=np.c_[np.cos(T),np.sin(T)]; return C0+D*A[:,None],C0+D*B[:,None],A,B,T
def clear(g,A,B,T,zo):
    """배경 땅을 마당과 비탈 밑으로 누르고, 이 자리의 풀·나무를 치운다"""
    D=np.c_[np.cos(T),np.sin(T)]; LOT[:]=[tuple(map(float,p)) for p in C0+D*(B+.3)[:,None]]; walk=[*WL,*WR[::-1]]
    o=bpy.data.objects.get('Land')
    if o:
        m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); i=np.nonzero((np.abs(c[:,0]+80)<60)&(np.abs(c[:,1]+108)<60))[0]; x,y=c[i,0].astype(float),c[i,1].astype(float); t=np.mod(np.arctan2(y-C0[1],x-C0[0]),2*math.pi); r=np.hypot(x-C0[0],y-C0[1]); f=lambda v:np.interp(t,np.r_[T,2*math.pi],np.r_[v,v[:1]]); a,b,z1=f(A),f(B),f(zo); u=np.clip((r-a)/(b-a),0,1); s=Z0+(z1-Z0)*u; h=r<b+.4
        c[i[h],2]=np.minimum(c[i[h],2],s[h]-.45-.9*(u[h]<.9)); w=L.pip(x,y,walk)&~h; c[i[w],2]-=.25; e=(r>=b+.4)&(r<b+2.3)&~w; c[i[e],2]-=.28; m.vertices.foreach_set('co',c.ravel()); m.update(); print('  어린이집 자리의 땅 점',int(h.sum()),flush=True)
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith(('WeedG','WeedS')) or len(o.data.vertices)%4: continue
        m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,4,3); q=c.mean(1).astype(float); i=L.pip(q[:,0],q[:,1],LOT)|L.pip(q[:,0],q[:,1],walk)
        if i.any(): c[i,:,2]=-60; m.vertices.foreach_set('co',c.ravel()); m.update()
    try: import campus; campus.clear_lot(LOT,'nuri'); campus.clear_lot(walk,'nuri 길')
    except Exception as e: print('  나무 치우기 건너뜀',repr(e)[:100])
def SH(): return [L.plant('azalea',v,.55,.62) for v in range(3)]+[L.plant('hedge',v,1.2,.55,.55) for v in range(2)]
def inside(Q,poly,m=.45):
    """점들을 다각형 안쪽 m 까지 끌어들인다"""
    c=np.array(lp([tuple(C0)])[0]); Q=np.array(Q,float)
    for _ in range(60):
        o=~L.pip(Q[:,0],Q[:,1],poly)|(L.pdist(Q[:,0],Q[:,1],poly)<m)
        if not o.any(): break
        v=c-Q[o]; Q[o]+=v/np.maximum(np.hypot(*v.T),1e-6)[:,None]*.12
    return [tuple(map(float,q)) for q in Q]
def yard():
    g=Ground(); Pi,Po,A,B,T=rims(g); wz=walkway(g); zo=np.array([(wz(p) or g.z(*(p+(p-C0)/np.linalg.norm(p-C0)*.12))) for p in Po]); zo=np.convolve(np.r_[zo[-1:],zo,zo[:1]],[.25,.5,.25],'same')[1:-1]; clear(g,A,B,T,zo); rs=np.random.RandomState(8); G.update(Po=Po,zo=zo)
    loq=lambda P:lp(P); E=G['E']; pad=loq(Pi)
    S4=np.linspace(G['I'](108),G['I'](133),40); Y=np.arange(.9,3.7,.1); g4=np.array([[E.pt(v,y) for y in Y] for v in S4]); ok=L.pip(g4[...,0],g4[...,1],pad)&(L.pdist(g4[...,0],g4[...,1],pad)>.55); lim=np.where(ok,Y,.9).max(1); lim=np.convolve(np.r_[[lim[0]]*3,lim,[lim[-1]]*3],np.ones(7)/7,'valid')*np.clip(np.sin(np.linspace(.12,math.pi-.12,40))*2.2,.25,1.); q4=[tuple(E.pt(v,max(y,.75))) for v,y in zip(S4,lim)]; pS=[tuple(p) for p in E.pt(S4,.66)]+q4[::-1]; G['lim']=(S4,lim)
    R={k:loq(v) for k,v in RUB.items()}; R['p4']=pS
    pv=loq(smooth([(-88.,-88.),(-84,-82.6),(-79.4,-80.4),(-76.8,-83.),(-76.6,-89.5),(-73.,-94.6),(-67.4,-95.6),(-66.4,-98.),(-67.2,-103.),(-64.4,-107.),(-61.4,-108.4),(-61.2,-112.4),(-63.4,-115.4),(-69.,-117.4),(-69.6,-121.6),(-67.4,-124.6),(-65.6,-127.),(-68.,-131.5),(-70.6,-136.5),(-74.4,-137.4),(-74.6,-133.4),(-80,-126),(-84,-118),(-84,-104),(-80,-97.5),(-83.,-93.6)],5)); pv=inside(pv,pad)
    def edge(k):
        """북서쪽 보도의 찻길 쪽 끝: 찻길이 낮은 만큼 콘크리트 옹벽(1.9 m 마다 줄눈), 화강석 두겁, 높은 곳에는 세로살 난간. 높이가 같아지면 경계석이 된다"""
        pt=lambda q,z,o,n:Vector((*(np.array(lp([Po[q]])[0])+n*o),z)); H8=[(0,1,2,3),(7,6,5,4),(3,2,6,7),(0,3,7,4),(1,5,6,2)]; run_=[i for i in sorted(FR) if i+1 in FR]; d_=0.
        def seg(a,b,n,ta,tb,fa,fb,o0,o1,m,g0,g1): e=(b-a); a,b=a+e*g0,b-e*g1; P=lambda p,o,z:(p[0]+n[0]*o,p[1]+n[1]*o,z); k.add([P(a,o0,fa),P(b,o0,fb),P(b,o0,tb),P(a,o0,ta),P(a,o1,fa),P(b,o1,fb),P(b,o1,tb),P(a,o1,ta)],H8,m)
        for i in run_:
            a,b=[np.array(lp([Po[q]])[0]) for q in(i,i+1)]; e=b-a; l=float(np.hypot(*e)); n=np.array([e[1],-e[0]])/l; n*=np.sign(n@(a-np.array(lp([tuple(C0)])[0]))); ta,tb=ZT[i],ZT[i+1]; fa,fb=zo[i]-Z0-.5,zo[i+1]-Z0-.5; w=lambda q,m_:(q/l if i%m_==0 else 0.)
            seg(a,b,n,ta+.05,tb+.05,fa,fb,-.26,.0,'nr_conc',w(.007,4),w(.007,1) if i%4==3 else 0.); seg(a,b,n,ta+.05,tb+.05,fa,fb,-.24,-.02,'nr_joint',0,0); seg(a,b,n,ta+.12,tb+.12,ta+.05,tb+.05,-.30,.035,'l_gl',w(.004,2),.004/l if i%2 else 0.)
            if min(ta-fa,tb-fb)>1.15:
                A,B=[Vector((*(p-n*.13),t+.12)) for p,t in((a,ta),(b,tb))]; U=Vector((0,0,1)); [k.rod(tuple(A+U*h),tuple(B+U*h),q,M['nr_stl'],8) for h,q in((1.02,.024),(.14,.014))]; m=max(2,round(l/.115)); [k.rod(tuple(A.lerp(B,(v+.5)/m)+U*.14),tuple(A.lerp(B,(v+.5)/m)+U*1.02),.0075,M['nr_stl'],5) for v in range(m)]
                if i%3==0: k.rod(tuple(A-U*.02),tuple(A+U*1.08),.026,M['nr_stl'],10); k.rod(tuple(A),tuple(A+U*.02),.055,M['nr_stl'],10)
        if run_:                                                                    # 북동쪽 끝의 날개벽
            i=run_[0]; a,b=[np.array(lp([p])[0]) for p in(Pi[i],Po[i])]; e=b-a; n=np.array([e[1],-e[0]])/np.hypot(*e); seg(a,b,n,ZT[i]+.05,ZT[i]+.05,-.6,zo[i]-Z0-.5,-.13,.13,'nr_conc',0,0); seg(a,b,n,ZT[i]+.12,ZT[i]+.12,ZT[i]+.05,ZT[i]+.05,-.165,.165,'l_gl',0,0)
    # 색 바닥 무늬: 구역마다 물결 모양 띠와 둥근 섬
    def blobs(key,L_): return [([p for p in b],m) for b,m in L_]
    def clipto(P,Z): 
        from mathutils.geometry import delaunay_2d_cdt
        return P
    zone=[]; big=lambda x,y,rx,ry,rot,s:lp(oval(x,y,rx,ry,rot,40,.07,s))
    sd=np.linspace(G['I'](-13),G['I'](35),44); dr=[tuple(p) for p in E.pt(sd,.02)]+inside(E.pt(sd,11.),pad,.001)[::-1]; R['door']=dr; FR={i for i in range(66,114) if zo[i]-Z0<1.2}; ZT=np.maximum(zo,Z0)-Z0
    mosaic('pad',pad,[(dr,'nr_walk' if FR else 'nr_pave'),(pv,'nr_pave'),(R['p1'],None),(R['p2'],None),(R['p3'],None),(R['p4'],None)],-.005,'l_lawn')
    mosaic('p1',R['p1'],[(big(-71.8,-89.6,4.4,3.4,.5,1),'nr_ey'),(big(-64.2,-82.2,3.4,5.6,.3,2),'nr_el'),(big(-70.6,-78.6,4.6,2.6,.2,3),'nr_eb'),(big(-66.6,-91.6,3.2,2.2,-.4,4),'nr_eg'),(big(-74.6,-84.,1.9,3.6,.1,5),'nr_er'),(big(-69.4,-84.4,2.6,4.6,.8,6),'nr_ed')],0.,'nr_eg')
    mosaic('p2',R['p2'],[(big(-62.4,-104.6,2.2,2.0,.3,7),'nr_er'),(big(-65.6,-100.2,1.8,1.6,.2,8),'nr_el')],0.,'nr_eg'); mosaic('p3',R['p3'],[(big(-67.2,-121.2,2.0,1.7,.4,9),'nr_eb'),(big(-63.6,-118.2,1.4,2.2,.3,10),'nr_el')],0.,'nr_eg')
    mosaic('p4',R['p4'],[(big(-83.4,-135.6,2.2,1.6,-.6,11),'nr_el'),(big(-76.6,-137.4,2.6,1.2,.1,12),'nr_ey'),(big(-80.8,-137.6,1.2,1.,.3,13),'nr_ed')],0.,'nr_eg')
    one('curbs',lambda k:(curb(k,R['p1'],.34,.05,'nr_er',piece=2.),[curb(k,R[q],.14,.07) for q in('p2','p3','p4')],curb(k,pv,.10,.035,piece=.5,skip=[dr,R['p4'],[tuple(p) for p in E.pt(np.linspace(0,E.L,120)[:-1],.6)],lp([(-76,-141),(-69.4,-141),(-69.4,-136.4),(-75,-136.4)])]),edge(k)),k='land')
    # 울타리: 큰 놀이터 바깥쪽, 남쪽 좁은 놀이터 바깥쪽, 작은 두 곳의 길 쪽
    c=np.array([-68.9,-85.4]); W=lp([tuple(c+np.array([math.cos(t)*7.35,math.sin(t)*9.3])) for t in np.linspace(-1.25,2.75,46)]); fence(W); fence([tuple(E.pt(v,y+.22)) for v,y in zip(S4[1:-1:2],lim[1:-1:2])]); fence(lp([(-65.4,-98.),(-62.6,-97.9),(-60.35,-100.3),(-60.05,-104.6),(-61.7,-107.3)])); fence(lp([tuple(np.array([-65.3,-119.7])+3.95*np.array([math.cos(t),math.sin(t)])) for t in np.linspace(-2.1,.75,16)]))
    # 둘레 비탈: 흙과 풀, 높이 차가 크면 자연석을 쌓고 관목을 심는다
    n=9; V=[]
    for a,b,z in zip(Pi,Po,zo):
        z=max(z,Z0-.03) if len(V)//n in FR else z
        for j in range(n): t=j/(n-1); p=a+(b-a)*t; h=Z0+(z+.03-Z0)*(t*t*(3-2*t)*.5+t*.5); V.append((*lp([p])[0],h-Z0-.006+(0 if j in(0,n-1) or len(V)//n in FR else .05*math.sin(p[0]*1.3)*math.sin(p[1]*1.7))))
    me=bpy.data.meshes.new('nr_bank'); me.from_pydata(V,[],[(i*n+j,i*n+j+1,((i+1)%NT)*n+j+1,((i+1)%NT)*n+j) for i in range(NT) for j in range(n-1)]); me.materials.append(M['l_lawn']); me.materials.append(M['nr_pave']); me.materials.append(M['nr_walk']); gate=lambda p:p[1]<-133.5 and -75.5<p[0]<-69.; me.polygons.foreach_set('material_index',[2 if i in FR and i+1 in FR else int(gate(Po[i])) for i in range(NT) for j in range(n-1)]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update(); sum(f.normal.z for f in me.polygons)<0 and me.flip_normals(); put(me,k='land')
    V2=[]                                                                       # 길·땅과 닿는 바깥 자락
    for i in range(NT): d=(Po[i]-C0)/np.linalg.norm(Po[i]-C0); V2+=[(*lp([Po[i]+d*e])[0],(zo[i]+.0 if e<=0 else g.z(*(Po[i]+d*e)))-Z0-(.0 if e<=0 else .035)) for e in(-.05,.8,1.7,2.7)]
    me=bpy.data.meshes.new('nr_apron'); me.from_pydata(V2,[],[(i*4+j,i*4+j+1,((i+1)%NT)*4+j+1,((i+1)%NT)*4+j) for i in range(NT) for j in range(3)]); me.materials.append(M['l_lawn']); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update(); sum(f.normal.z for f in me.polygons)<0 and me.flip_normals(); put(me,k='land')
    H=SH(); RK=[L.rock(i,4,((1.,.62,.74),(1.,.70,.58),(.86,.66,.82))[i%3],.24,'nr_rock',9) for i in range(20,26)]; nr=ns=0; tf=[L.plant('turf',v,1.) for v in range(3)]
    for i in range(0,NT):
        a,b,z=Pi[i],Po[i],zo[i]; dz=z-Z0; run_=np.linalg.norm(b-a); lp_=lambda t:(*lp([a+(b-a)*t])[0],(z-Z0)*(t*t*(3-2*t)*.5+t*.5)); arc_=np.linalg.norm(b-Po[i-1]); sl=math.atan2(dz,run_); az=math.atan2(*(np.array(lp([b])[0])-lp([a])[0])[::-1])
        if gate(b) or i in FR: continue
        if abs(dz)>1.3:                                                         # 자연석: 낮은 쪽 끝에 한두 줄
            for t in((.93,.70) if abs(dz)>2.6 else (.93,)) if dz<0 else((.08,.34,.6) if dz>2.6 else (.08,)):
                if rs.rand()<arc_/1.25*(1. if t in(.93,.08) else .6): x,y,h=lp_(t); q=rs.uniform(.5,.95); put(RK[rs.randint(6)],T_(x,y,h-.42*q,rs.rand()*6.28,(q,q,q)),'land'); nr+=1
        for t in((.12,.32,.52,.72,.9) if run_>2 else (.5,)):
            t+=rs.uniform(-.1,.1)
            if noise.noise(Vector((i*.11,t*2.,7.)))>-.22 and rs.rand()<arc_/(1.7 if abs(dz)>1. else 2.8): x,y,h=lp_(t); put(H[rs.choice(5,p=(.28,.28,.28,.08,.08))],T_(x,y,h-.03,rs.rand()*6.28,float(rs.uniform(.75,1.3))),'tree'); ns+=1
        for t in np.arange(.45,run_,.92)/run_:
            if rs.rand()<arc_/.92: x,y,h=lp_(t); put(tf[rs.randint(3)],Matrix.Translation((x,y,h+.01))@Matrix.Rotation(az,4,'Z')@Matrix.Rotation(-sl,4,'Y')@Matrix.Rotation(rs.randint(4)*math.pi/2,4,'Z'),'land')
        if i%8==3 and run_>2.2 and not(100<i<172): x,y,h=lp_(.55); kd=('zelkova','fringe','zelkova','maple','fringe')[(i//8)%5]; put(L.tree(kd,(i//8)%2),T_(x,y,h-.06,rs.rand()*6.28,(.9 if kd=='maple' else .56)*rs.uniform(.9,1.1)),'tree')
    print('  비탈 돌',nr,'관목',ns,'둘레 땅 높이',zo.min().round(1),zo.max().round(1),flush=True)
    plants(pad,pv,R,rs,H,g)
def walkway(g):
    """단지로 올라오는 굽은 보행로: 짙은 회색 띠를 두른 밝은 회색 블록과 경계석. 북쪽 끝의 단지 바닥에서 남쪽 끝의 길까지 고르게 오르고, 땅이 더 높으면 땅을 따른다
    돌려주는 것: 서쪽 가장자리 위의 점에서 높이를 읽는 함수"""
    def res(P,n): W=Way(smooth_open(P)); return W.pt(np.linspace(0,W.L,n))
    n=72; A,B=res(WL,n),res(WR,n); d=np.gradient(B,axis=0); d/=np.hypot(*d.T)[:,None]; o=np.c_[-d[:,1],d[:,0]]; o*=np.where(np.sum(o*(B-A),1)>0,1,-1)[:,None]; C=B+o*1.15; m=9
    X=np.stack([A+(B-A)*t for t in np.linspace(0,1,m)],1); i0=A+(B-A)*np.minimum(1.25/np.hypot(*(B-A).T),.4)[:,None]; X[:,1]=i0; X[:,2:m-1]=np.stack([i0+(B-i0)*t for t in np.linspace(0,1,m-1)[1:-1]],1); X=np.concatenate([X,B[:,None],C[:,None]],1)
    Z=np.array([[g.z(*p) for p in r] for r in X]); L_=np.r_[0,np.cumsum(np.hypot(*np.diff((A+B)/2,axis=0).T))]; t=L_/L_[-1]; z0,z1=float(np.median(Z[0])),min(float(np.median(Z[-1])),Z0+.7); D=(z0+(z1-z0)*t)[:,None]; hi=[i for i in range(n//2,n) if Z[i].mean()>D[i,0]+1.3]
    if hi: n=max(hi[0],8); A,B,C,o,X,Z,D=[v[:n] for v in(A,B,C,o,X,Z,D)]                # 남쪽 길이 아직 높아 땅이 솟아 있으면 비탈 밑에서 멈춘다
    q=np.maximum(D,Z); q[:,1:]=np.maximum(q[:,1:],q.mean(1)[:,None]-.25)
    for _ in range(6): q=(np.vstack([q[:1],q[:-1]])+2*q+np.vstack([q[1:],q[-1:]]))/4; q=(np.hstack([q[:,:1],q[:,:-1]])+2*q+np.hstack([q[:,1:],q[:,-1:]]))/4
    q=np.maximum(q,Z)+.06; w=X.shape[1]; V=[(*lp([X[i,j]])[0],q[i,j]-Z0) for i in range(n) for j in range(w)]; fs=[(i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j) for i in range(n-1) for j in range(w-1) if j!=m-1]
    me=bpy.data.meshes.new('nr_walk'); me.from_pydata(V,[],fs); [me.materials.append(M[k]) for k in('nr_walk','nr_walkd')]; me.polygons.foreach_set('material_index',[int(f[0]%w>=m or f[0]%w==0) for f in fs]); me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.update(); sum(f.normal.z for f in me.polygons)<0 and me.flip_normals(); put(me,k='land')
    def cb(k):
        for j in(0,w-1):
            for i in range(n-1): a,b=Vector(V[i*w+j]),Vector(V[(i+1)*w+j]); e=(b-a); s=Vector((-e.y,e.x,0)).normalized()*.075; u=Vector((0,0,.05)); k.add([a-s-u*8,b-s-u*8,b-s+u,a-s+u,a+s-u*8,b+s-u*8,b+s+u,a+s+u],[(0,1,2,3),(7,6,5,4),(3,2,6,7)],'l_gl')
    one('walkcurb',cb,k='land',smooth=False)
    E_=[0.,.9,1.9,3.,4.2]; V=[]                                                  # 동쪽으로 내려가는(또는 올라가는) 풀 비탈
    for i in range(n):
        for j,e in enumerate(E_): x=C[i]+o[i]*(e+.04); h=g.z(*x); u=e/E_[-1]; V.append((*lp([x])[0],(q[i,-1]-.02)*(1-u)+(h+.04)*u-Z0))
    r=len(E_); me=bpy.data.meshes.new('nr_ebank'); me.from_pydata(V,[],[(i*r+j,i*r+j+1,(i+1)*r+j+1,(i+1)*r+j) for i in range(n-1) for j in range(r-1)]); me.materials.append(M['l_lawn']); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update(); sum(f.normal.z for f in me.polygons)<0 and me.flip_normals(); put(me,k='land')
    H=SH(); rs=np.random.RandomState(5)
    for i in range(2,n-2):
        for u in(.25,.6):
            if rs.rand()<.33: x=C[i]+o[i]*u*4.2; put(H[rs.randint(3)],T_(*lp([x])[0],q[i,-1]*(1-u)+(g.z(*x)+.04)*u-Z0-.05,rs.rand()*6.28,float(rs.uniform(.8,1.3))),'tree')
        if i%9==4: x=C[i]+o[i]*1.6; kd=('zelkova','fringe','maple')[(i//9)%3]; put(L.tree(kd,i%2),T_(*lp([x])[0],q[i,-1]*.6+(g.z(*x)+.04)*.4-Z0-.08,rs.rand()*6.28,.58 if kd!='maple' else .9),'tree')
    def at(p): d=np.hypot(*(A-p).T); i=int(np.argmin(d)); return float(q[i,0]) if d[i]<.75 else None
    return at
def smooth_open(P,n=8):
    P=[2*np.array(P[0])-np.array(P[1])]+[np.array(p) for p in P]+[2*np.array(P[-1])-np.array(P[-2])]; o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for t in np.arange(n)/n: o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(P[-2])]
def plants(pad,pv,R,rs,H,g):
    """마당의 풀, 관목, 어린 나무, 공원등, 긴 의자"""
    E=G['E']; foot=[tuple(p) for p in E.pt(np.linspace(0,E.L,120)[:-1],.75)]; no=[pv,foot,*R.values()]
    def free(Q,m):
        Q=np.asarray(Q,float); x,y=Q[:,0],Q[:,1]; o=L.pip(x,y,pad)
        for q in no: o&=~L.pip(x,y,q)&(L.pdist(x,y,q)>m)
        return Q[o]
    a=np.array(pad); t=[L.plant('turf',v,1.) for v in range(3)]; Q=free([(x,y) for x in np.arange(a[:,0].min(),a[:,0].max(),.92) for y in np.arange(a[:,1].min(),a[:,1].max(),.92)],.45); n=len(Q)
    for x,y in Q: put(t[rs.randint(3)],T_(x,y,-.012,rs.randint(4)*math.pi/2),'land')
    for x,y in free(L.poisson([tuple(p) for p in pad],1.5,3,.5),.65):                 # 관목 무더기: 화단 곳곳에 모여 난다
        if noise.noise(Vector((x*.16,y*.16,3.)))>-.02: put(H[rs.randint(3)],T_(x,y,-.03,rs.rand()*6.28,float(rs.uniform(.7,1.25))),'tree')
    TR=[('zelkova',-60.6,-117.4,.52),('maple',-61.6,-114.2,.85),('zelkova',-60.1,-111.3,.44),('fringe',-60.2,-97.2,.62),('fringe',-62.4,-95.6,.60),('maple',-65.,-125.4,.9),('zelkova',-64.4,-128.4,.55),('fringe',-67.4,-132.6,.66),('zelkova',-60.9,-124.,.5),('pine',-78.6,-78.9,.55),('fringe',-81.4,-81.6,.6),('zelkova',-97.4,-103.,.5),('fringe',-88.4,-90.6,.55),('maple',-101.,-112.,.85),('zelkova',-99.,-117.6,.55),('fringe',-94.6,-123.6,.62),('pine',-90.6,-127.2,.55),('fringe',-86.6,-131.,.6)]
    for i,(kd,x,y,s) in enumerate(TR):
        p=lp([(x,y)])[0]
        if not L.pip([p[0]],[p[1]],pad)[0] or L.pip([p[0]],[p[1]],R['door'])[0] or L.pdist([p[0]],[p[1]],foot)[0]<1.3: continue
        red=i==5; put(L.tree(kd,2 if red else i%2,'l_leafr' if red else None),T_(*p,-.03,rs.rand()*6.28,s*rs.uniform(.95,1.08)),'tree'); kd!='pine' and put(L.prop(),T_(*p,0,rs.rand()*6.28,min(1.,s*1.35)),'tree')
    for p,r in(((-80.4,-87.6),1.),((-61.7,-112.2),2.8),((-71.8,-134.6),2.2),((-101.2,-108.),.4)): put(L.lamp(5.4),T_(*lp([p])[0],0,r),'light')
    for x,y,r in((-66.6,-128.6,.95),): put(L.backbench(),T_(*lp([(x,y)])[0],.0,r-AN),'land')
    # 입구 앞의 낮은 화분대(상아색 테)와 자전거 거치대 자리의 안내 기둥
    q=lp(oval(-70.0,-125.6,1.9,1.0,.75,30)); one('planter',lambda k:(curb(k,q,.22,.45,'nr_cream',piece=30.),k.add([(*p,.36) for p in q],[tuple(range(len(q)))],'l_soil')),k='land'); [put(H[rs.randint(3)],T_(q[i][0]*.55+.45*np.mean([u[0] for u in q]),q[i][1]*.55+.45*np.mean([u[1] for u in q]),.33,rs.rand()*6,.8),'tree') for i in range(0,30,4)]
    print('  잔디',n,flush=True)
# ================================================================ 놀이기구
def disc(k,x,z,r,y0,y1,m,n=26,sq=1.): k.add([(x+r*math.cos(2*math.pi*i/n),y,z+sq*r*math.sin(2*math.pi*i/n)) for y in(y0,y1) for i in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],m)
def board(k,P,y0,y1,m,ch=.006):
    """세운 판: 윤곽 P [(x,z)..] 을 두께 y0..y1 로. 모서리를 둥글게 깎는다"""
    P=np.array(P,float); n=len(P); d=np.roll(P,-1,0)-np.roll(P,1,0); d/=np.maximum(np.hypot(*d.T),1e-9)[:,None]; nr=np.c_[d[:,1],-d[:,0]]; nr*=np.sign(np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])) or 1; Q=P-nr*ch; R_=[(Q,y0),(P,y0+ch),(P,y1-ch),(Q,y1)]
    k.add([(x,y,z) for A,y in R_ for x,z in A],[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(3) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(3*n,4*n))],m)
def tube(k,P,r,m,n=18,a0=0.,a1=360.,th=0.):
    """점 P 를 따라가는 관(a0..a1 도만 그리면 반원 홈). th 를 주면 안쪽 면과 테두리까지"""
    P=[Vector(p) for p in P]; full=a1-a0>=359; N=n if full else n+1; V=[]; up=Vector((0,0,1))
    for rr in((r,) if not th else (r,r-th)):
        for i,p in enumerate(P):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); s=t.cross(up).normalized() if abs(t.z)<.99 else Vector((1,0,0)); u=s.cross(t); V+=[tuple(p+s*(rr*math.cos(math.radians(a0+(a1-a0)*j/n)))+u*(rr*math.sin(math.radians(a0+(a1-a0)*j/n)))) for j in range(N)]
    c=len(P); f=[(b*c*N+i*N+j,b*c*N+i*N+(j+1)%N,b*c*N+(i+1)*N+(j+1)%N,b*c*N+(i+1)*N+j) for b in range(2 if th else 1) for i in range(c-1) for j in range(n)]
    if th and not full: f+=[(i*N+j,(i+1)*N+j,c*N+(i+1)*N+j,c*N+i*N+j) for i in range(c-1) for j in(0,N-1)]+[(e*N+j,e*N+j+1,c*N+e*N+j+1,c*N+e*N+j) for e in(0,c-1) for j in range(n)]
    k.add(V,f,m)
def log(k,x,y,z0,z1,r=.065): k.lathe((x,y,0),[(r,z0),(r,z1-.03),(r*.8,z1-.006),(.0,z1)],M['nr_log'],14)
WING=[(-.48,.32),(-.50,.45),(-.42,.58),(-.28,.62),(-.12,.60),(0,.62),(.10,.72),(.24,.80),(.38,.78),(.48,.66),(.50,.50),(.44,.36),(.34,.27),(.1,.23),(-.2,.22),(-.38,.24)]
def rider(kind):
    """용수철 흔들놀이. fly: 나비(빨간 날개, 노란 무늬), duck: 노란 것"""
    def f(k):
        k.cb(-.2,.2,-.2,.2,-.02,.012,'nr_blk',.004); H=[(.085*math.cos(t),.085*math.sin(t),.03+.30*t/(2*math.pi*5.5)) for t in np.linspace(0,2*math.pi*5.5,100)]; tube(k,H,.015,'nr_blk',7); k.cb(-.16,.16,-.12,.12,.33,.352,'nr_blk',.004); S=lambda P,g=1.:smooth([(x*g,(z-.5)*g+.5) for x,z in P],5); U=[(x,z+.20) for x,z in WING]; c=lambda P:[(x,z) for x,z in smooth(P,5)]
        a,b=('nr_pyel','nr_pred') if kind=='fly' else ('nr_pyel','nr_pyel')
        for g in(-1,1):
            y=g*.17; board(k,[(x*1.07,.70+(z-.70)*1.10) for x,z in c(U)],min(y,y+g*.019),max(y,y+g*.019),a); y2=y+g*.019; board(k,c(U),min(y2,y2+g*.012),max(y2,y2+g*.012),b,.003); y3=y2+g*.012
            if kind=='fly': [disc(k,x,z+.20,r,min(y3,y3+g*.006),max(y3,y3+g*.006),'nr_pyel',20) for x,z,r in((-.30,.42,.09),(.08,.60,.055),(.24,.68,.048),(.38,.52,.045),(.37,.64,.036))]
            else: disc(k,.33,.86,.035,min(y3,y3+g*.006),max(y3,y3+g*.006),'nr_blk',14); disc(k,-.1,.66,.12,min(y3,y3+g*.008),max(y3,y3+g*.008),'nr_por',20)
            [disc(k,x,.42,.012,min(y3,y3+g*.01),max(y3,y3+g*.01),'k_sus',8) for x in(-.2,.2)]
        tube(k,[(-.46,0,.40),(-.2,0,.385),(.1,0,.385),(.42,0,.40)],.085,'nr_pbrn' if kind=='fly' else 'nr_por',16); disc(k,.50,.41,.10,-.05,.05,'nr_pbrn' if kind=='fly' else 'nr_por',20); [tube(k,[(x-.018,0,.388),(x+.018,0,.388)],.089,'nr_pyel',16) for x in(-.32,-.14,.04,.22)]
        k.cb(-.30,.06,-.16,.16,.60,.625,'nr_pyel',.008); k.rod((.17,-.30,.86),(.17,.30,.86),.016,M['nr_blk'],10); k.rod((.12,-.32,.50),(.12,.32,.50),.016,M['nr_blk'],10)
    return me_('nr_rider',kind,fn=f)
def leafring():
    """나뭇잎 모양 통과 놀이틀: 연두색 판 두 장, 맑은 통, 통나무 기둥"""
    def f(k):
        n=48; T=np.linspace(0,2*math.pi,n,endpoint=False); O_=[]
        for t in T: r=.66+.30*math.exp(-((t-math.radians(48))/.24)**2); O_.append((r*math.cos(t)*1.05,.86+r*math.sin(t)))
        I_=[(.46*math.cos(t),.84+.46*math.sin(t)) for t in T]
        for y in(-.48,.46):
            V=[(x,y+d,z) for d in(0,.022) for P in(O_,I_) for x,z in P]; k.add(V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(2*n+i,2*n+(i+1)%n,3*n+(i+1)%n,3*n+i) for i in range(n)]+[(i,(i+1)%n,2*n+(i+1)%n,2*n+i) for i in range(n)]+[(n+i,n+(i+1)%n,3*n+(i+1)%n,3*n+i) for i in range(n)],'nr_plime'); g=-1 if y<0 else 1; q=y if y<0 else y+.022; tube(k,[(0,q,.84),(0,q+g*.02,.84)],.50,'nr_pgreen',32,th=.05)
            [k.rod((.40*math.cos(a)+.10,q+g*.004,1.30+.2*i),(.62+.05*i,q+g*.004,1.42+.09*i),.008,M['nr_pgreen'],6) for i,a in enumerate((.9,1.2))]
        tube(k,[(0,-.47,.84),(0,0,.84),(0,.47,.84)],.455,'nr_clear',32); [(log(k,x,y,-.1,h)) for x,h in((-.66,1.22),(.70,.92)) for y in(-.40,.40)]
    return me_('nr_leaf',fn=f)
def smallslide():
    """작은 미끄럼틀: 연두 기둥과 잎 모양 지붕, 빨간 미끄럼판, 뒤 계단"""
    def f(k):
        for x in(-.45,.45):
            for y in(-.45,.45): k.lathe((x,y,0),[(.045,-.1),(.045,1.95),(.0,1.98)],M['nr_pgreen'],14)
        k.cb(-.5,.5,-.5,.5,.93,.98,'nr_pyel',.01); board(k,[(-.46,1.0),(.46,1.0),(.46,1.5),(.25,1.62),(0,1.66),(-.25,1.62),(-.46,1.5)],.44,.46,'nr_plime'); board(k,[(-.46,.1),(.46,.1),(.46,.9),(-.46,.9)],-.46,-.44,'nr_pyel'); k.at(Matrix.Rotation(math.pi/2,4,'Z')); [board(k,smooth([(-.42,1.02),(.42,1.02),(.44,1.35),(.2,1.55),(-.2,1.55),(-.44,1.35)],4),y,y+.02,'nr_plime') for y in(-.47,.45)]; k.at()
        for g in(-1,1): k.at(Matrix.Translation((0,0,2.05))@Matrix.Rotation(g*.42,4,'Y')); k.add([(*p,z) for z in(0,.022) for p in smooth([(0,-.62),(g*.45,-.55),(g*.78,-.1),(g*.72,.45),(g*.3,.7),(0,.62)],5)],[tuple(range(30)),tuple(range(59,29,-1))]+[(i,(i+1)%30,30+(i+1)%30,30+i) for i in range(30)],'nr_plime' if g<0 else 'nr_pyel'); k.at()
        P=[(0,-.42,1.02),(0,-.62,.98),(0,-1.3,.60),(0,-1.95,.24),(0,-2.3,.13),(0,-2.62,.12)]; P=smooth_open([Vector(p)+Vector((0,0,.24)) for p in P],5); tube(k,P,.27,'nr_pred',16,190,350,.02); [k.rod(*[tuple(Vector(p)+Vector((g*.268,0,-.05))) for p in q],.024,M['nr_pred'],8) for g in(-1,1) for q in zip(P,P[1:])]
        for i in range(4): k.cb(-.36,.36,.52+.24*(3-i)-.12,.52+.24*(3-i)+.12,.2+i*.22-.02,.2+i*.22+.02,'nr_plank',.006)
        [k.rod((x,.5,.92),(x,1.45,.05),.03,M['nr_log'],10) for x in(-.38,.38)]; [k.rod((x,.5,1.65),(x,1.45,.85),.018,M['nr_blk'],8) for x in(-.42,.42)]; [k.rod((x,1.42,-.05),(x,1.42,.88),.018,M['nr_blk'],8) for x in(-.42,.42)]
    return me_('nr_slide',fn=f)
def caterpillar():
    """애벌레 모양 놀이대: 나무 비탈과 애벌레 판, 밧줄 다리, 연두 잎 지붕의 망루 두 채, 상아색 원통 미끄럼틀, 투명 관, 무지개 널"""
    def f(k):
        rnd_=random.Random(3)
        # 비탈(널판)과 난간, 아래 흰 발판
        k.at(Matrix.Translation((-4.7,0,.04))@Matrix.Rotation(-.245,4,'Y')); [k.cb(.45+i*.125,.45+i*.125+.118,-.62,.62,0,.04,'nr_plank',.005) for i in range(15)]; [k.cb(.4,2.36,y-.04,y+.04,-.12,0,'nr_log',.006) for y in(-.55,.55)]; k.cb(-.25,.44,-.60,.60,-.015,.012,'nr_pwhi',.004); k.at()
        k.cb(-2.45,-1.45,-.65,.65,.53,.58,'nr_plank',.006)
        for x,h in((-4.25,.95),(-2.45,1.65),(-1.45,1.75)):
            for y in(-.70,.70): log(k,x,y,-.1,h)
        for y in(-.70,.70): k.rod((-4.25,y,.85),(-2.45,y,1.38),.035,M['nr_log'],10); k.rod((-4.25,y,.5),(-2.45,y,1.0),.022,M['nr_log'],8)
        # 애벌레: 몸 판, 눈, 더듬이, 배의 둥근 잎
        for g,x0 in((-1,-2.6),(1,-2.0)):
            y=g*.80; a,b=min(y,y+.022*g),max(y,y+.022*g); k.at(Matrix.Translation((x0,0,0))); board(k,smooth([(-.55,.10),(-.62,.45),(-.50,.78),(-.34,1.0),(-.42,1.35),(-.25,1.72),(.08,1.84),(.38,1.66),(.44,1.32),(.30,1.02),(.46,.76),(.58,.42),(.48,.10),(0,.04)],5),a,b,'nr_plime')
            c,d=min(y+.022*g,y+.040*g),max(y+.022*g,y+.040*g); disc(k,-.12,.50,.36,c,d,'nr_pgreen',32,1.1); disc(k,.02,1.42,.20,c,d,'nr_pwhi',26); c2,d2=min(y+.040*g,y+.050*g),max(y+.040*g,y+.050*g); disc(k,-.02,1.40,.10,c2,d2,'nr_blk',20); disc(k,.18,1.18,.05,c,d,'nr_pred',16); [k.rod((-.02+o,y,1.80),(.02+o*2.2,y,2.08),.012,M['nr_pgreen'],6) for o in(-.1,.14)]; [k.sph((.02+o*2.2,y,2.1),.04,M['nr_pyel'],8) for o in(-.1,.14)]; k.at()
        # 밧줄 다리
        n=9
        for i in range(n): t=(i+.5)/n; x=-1.45+t*2.05; z=.56+t*.74-.10*math.sin(math.pi*t); k.at(Matrix.Translation((x,0,z))@Matrix.Rotation(-.34+.2*(t-.5),4,'Y')); k.cb(-.085,.085,-.58,.58,-.02,.02,'nr_plank',.006); k.at()
        for y in(-.66,.66):
            top=[(-1.45+t*2.05,y,1.45+t*.72-.12*math.sin(math.pi*t)) for t in np.linspace(0,1,9)]; bot=[(-1.45+t*2.05,y,.60+t*.74-.10*math.sin(math.pi*t)) for t in np.linspace(0,1,9)]; mid=[tuple((Vector(a)+Vector(b))/2) for a,b in zip(top,bot)]; [tube(k,q,.014,'nr_rope',7) for q in(top,mid,bot)]; [k.rod(a,b,.010,M['nr_rope'],6) for a,b in list(zip(top,mid[1:]))+list(zip(top[1:],mid))+list(zip(mid,bot[1:]))+list(zip(mid[1:],bot))]
        # 망루 두 채
        for x0,z,tp in((.6,1.32,'a'),(2.05,1.55,'b')):
            x1=x0+1.3
            for x in(x0,x1):
                for y in(-.65,.65): log(k,x,y,-.1,z+1.75,.07)
            [k.cb(x0+.02+i*.128,x0+.02+i*.128+.12,-.62,.62,z-.04,z,'nr_plank',.005) for i in range(10)]; [k.cb(x0,x1,y-.04,y+.04,z-.16,z-.04,'nr_log',.006) for y in(-.62,.62)]
            pc='nr_pyel' if tp=='a' else 'nr_pgreen'
            for g in(-1,1):
                y=g*.66
                if tp=='a' and g<0: board(k,[(x0+.06,z+.02),(x0+.24,z+.02),(x0+.24,z+.82),(x1-.24,z+.82),(x1-.24,z+.02),(x1-.06,z+.02),(x1-.06,z+1.12),(x0+.06,z+1.12)],y-.02,y,pc); continue
                m=5; [k.cb(x0+.10+i*(1.10/m),x0+.10+i*(1.10/m)+.15,y-.01,y+.01,z+.10,z+.80,pc,.004) for i in range(m)]; k.cb(x0+.05,x1-.05,y-.015,y+.015,z+.02,z+.12,pc,.004); k.cb(x0+.05,x1-.05,y-.015,y+.015,z+.76,z+.88,pc,.004)
            if tp=='b': k.at(Matrix.Translation((x1,0,0))@Matrix.Rotation(math.pi/2,4,'Z')); board(k,smooth([(-.60,z+.02),(.60,z+.02),(.60,z+.8),(.35,z+1.05),(0,z+1.12),(-.35,z+1.05),(-.60,z+.8)],4),-.01,.012,'nr_plime'); k.at()
            board(k,[(x0+.12,.12),(x1-.12,.12),(x1-.12,z-.22),(x0+.45,z-.22),(x0+.12,z*.55)],-.66,-.64,'nr_por' if tp=='a' else 'nr_pgreen')
            for g in(-1,1):                                                    # 잎 지붕
                k.at(Matrix.Translation((x0+.65,0,z+1.98))@Matrix.Rotation(-g*.52,4,'X')); P=smooth([(-.86,0),(-.55,g*.55),(.0,g*.86),(.52,g*.72),(.98,g*.12),(.9,-g*.02)],5); n_=len(P); k.add([(*p,h+.05*math.sin(p[0]*2.6)) for h in(0,.022) for p in P],[tuple(range(n_)),tuple(range(2*n_-1,n_-1,-1))]+[(i,(i+1)%n_,n_+(i+1)%n_,n_+i) for i in range(n_)],'nr_plime' if (g<0)==(tp=='a') else 'nr_pgreen'); k.at()
        # 원통 미끄럼틀(이음 테, 가운데 맑은 토막, 끝의 열린 홈통)
        z=1.32; Q=smooth_open([(1.25,-.62,z+.42),(1.30,-1.15,z+.36),(1.62,-1.85,z+.05),(2.10,-2.55,.90),(2.55,-3.15,.58),(2.85,-3.62,.46)],6); c=len(Q); s=[0,8,14,20,c-1]
        for i,(a,b) in enumerate(zip(s,s[1:])): tube(k,Q[a:b+1],.385,'nr_clear' if i==1 else 'nr_ivory',26,th=0. if i==1 else .012)
        for a in s[:-1]: a=min(max(a,1),c-2); d=(Vector(Q[a+1])-Vector(Q[a-1])).normalized()*.028; tube(k,[tuple(Vector(Q[a])-d),tuple(Vector(Q[a])+d)],.425,'nr_ivory',26,th=.05)
        e=Vector(Q[-1]); d=(Vector((2.85,-3.62,0))-Vector((2.55,-3.15,0))).normalized(); tube(k,[tuple(e+d*q+Vector((0,0,-.03*q))) for q in(0,.25,.5,.72,.85)],.40,'nr_ivory',18,172,368,.022); [k.rod((x,y,-.05),(x,y,h),.03,M['nr_blk'],10) for x,y,h in((2.10,-2.55,.52),(2.95,-3.9,.10))]
        # 무지개 널, 꽃 기둥, 기어오르는 그물 사다리
        for i,m in enumerate(('nr_pred','nr_por','nr_pyel','nr_pgreen','nr_pblu','nr_ppur')): k.cb(-1.30+i*.17,-1.30+i*.17+.15,.95,.97,.12,1.55+.18*math.sin(i*.7),m,.006)
        [log(k,x,1.02,-.1,1.75) for x in(-1.42,-.18)]; k.cb(-1.42,-.18,.99,1.03,.30,.38,'nr_log',.006); k.cb(-1.42,-.18,.99,1.03,1.20,1.28,'nr_log',.006)
        log(k,-5.0,1.3,-.1,2.45); k.at(Matrix.Translation((-5.0,1.22,2.75))); [disc(k,.17*math.cos(a),.17*math.sin(a),.10,-.012,.012,'nr_pyel',16) for a in np.arange(0,6.28,1.047)]; disc(k,0,0,.09,-.02,.02,'nr_por',18); k.at(); log(k,-3.2,1.3,-.1,2.1); k.rod((-5.0,1.3,2.2),(-3.2,1.3,1.95),.04,M['nr_log'],10)
        [k.rod((3.36,-.5+.25*j,.05),(3.36+.55,-.5+.25*j,-.05),.0,M['nr_rope'],4) for j in range(0)]; [tube(k,[(3.35,y,1.5),(3.75,y,.75),(4.1,y,.0)],.014,'nr_rope',7) for y in np.linspace(-.5,.5,5)]; [tube(k,[(3.35+.75*(1-t),y,1.5*t) for y in(-.5,0,.5)],.012,'nr_rope',7) for t in(.2,.4,.6,.8)]
    return me_('nr_cat',fn=f)
def play():
    P=lambda me,x,y,r,s=1.: put(me,T_(*lp([(x,y)])[0],0.,r-AN,s),'land')
    P(caterpillar(),-69.4,-84.6,.86); P(smallslide(),-63.4,-102.6,.70); P(rider('duck'),-66.1,-119.,.5); P(rider('fly'),-64.3,-121.2,2.2); P(rider('fly'),-65.4,-90.8,2.4)
    E,I=G['E'],G['I']; 
    for n,r,m in((115.5,.4,rider('fly')),(119.,1.9,rider('fly')),(128.,.8,rider('fly')),(123.6,.15,leafring())): y=.66+(float(np.interp(I(n),*G['lim']))-.66)*.52; q=E.pt(I(n),y); a=E.at(I(n))[1]; put(m,T_(*q,0.,math.atan2(a[1],a[0])+math.pi/2+r),'land')
def build():
    import time; t=time.time(); mats(); G.clear(); G.update(geo()); c=bpy.data.collections.get('T_nuri') or bpy.data.collections.new('T_nuri'); K.CO['nuri']=c; sc=bpy.context.scene.collection.children
    if c.name in sc: sc.unlink(c)
    for f in(shell,recess,lambda:bay(*B2,6,4,2),lambda:bay(*B1,3,4,1),rooftop,yard,play): q=time.time(); f(); os.environ.get('NRT') and print('   ',getattr(f,'__name__','?'),round(time.time()-q,1),flush=True)
    sc.link(c); O_=list(c.objects); print('누리뜰어린이집: 물체',len(O_),'면',sum({o.data.name:len(o.data.polygons) for o in O_ if o.type=='MESH'}.values()),round(time.time()-t,1),'초',flush=True)
