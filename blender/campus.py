"""새 전체 장면(2026-12-30~): 새 건물 네 동 + 조경 + 사람·차 + 새 배경(sur_*.py). 옛 full.py 를 대신한다
  build(open_floors={'B':(..),..}, only=None)   다른 스크립트가 불러 쓴다
  python campus.py "home;B;s:84,14,14:103,5,12:28" [looks] [WxH] [spp]   시험 렌더 → $OUT/campus.jpeg
배경 부품이 아직 없으면 area.py 의 옛 것을 임시로 쓴다"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
from importlib import import_module
if __name__=='__main__': LOCK=import_module('try').gpu(True)
from lib import *
import world4 as W4, exterior as X, interior as I, area, detail
HERE=ROOT+'/blender/'; have=lambda m:os.path.exists(HERE+m+'.py')
SUR=('sur_sky','sur_land','sur_road','sur_apt','sur_wood')
SITEB=('kdi','krihs','kipf','klri','epis')                                  # 주변 연구원 건물: bld_<키>.py
def step(n,f,*a,**k): t=time.time(); f(*a,**k); print(f'  {n} {time.time()-t:.1f}초',flush=True)
def build(open_floors=None,only=None,life=True):
    """open_floors: {'B':(2,5,8)} 처럼 안이 열린 층. only: 쓸 배경 부품 이름들(시험용)"""
    if only is None and os.environ.get('ONLY') is not None: only=os.environ['ONLY'].split(',')
    t=time.time(); of=open_floors or {}; bpy.ops.wm.read_factory_settings(use_empty=True); W4.setup(); X.materials(); I.mats(); detail.materials(); step('땅 높이',area.ground)
    use=[m for m in SUR if have(m) and(only is None or m in only)]
    for k in 'abcd': step('bld_'+k,import_module('bld_'+k).build,of.get(k.upper(),()))
    step('land',import_module('land').build)
    if 'sur_sky' in use: step('sur_sky',import_module('sur_sky').build)
    if 'sur_land' in use: step('sur_land',import_module('sur_land').build)
    else: step('옛 지형',area.terrain)
    if 'sur_road' in use: step('sur_road',import_module('sur_road').build)
    if 'sur_apt' in use: step('sur_apt',import_module('sur_apt').build); roofs()
    if 'sur_wood' in use: step('sur_wood',import_module('sur_wood').build); clear_lot(TRAIL,'산자락 흙길'); import_module('sur_wood').vinetone()
    if have('sur_hill') and(only is None or 'sur_hill' in only): step('sur_hill',import_module('sur_hill').build)        # 북서쪽 공원의 정자 언덕(땅과 나무를 놓은 뒤에)
    if not {'sur_road','sur_apt','sur_wood'}<=set(use):                                                        # 임시: 옛 배경
        feet=[] if 'sur_apt' in use else area.city(); c,s=([],[]) if 'sur_road' in use else area.roads()
        if 'sur_wood' not in use: import full; full.scatter=scatter; old=full.trees; inside=lambda p:-46<to_st(*p[:2])[0]<180 and -48<to_st(*p[:2])[1]<132; F=[p for p in s if not inside(p)]+area.forest(feet,s); d=[math.hypot(p[0]-10,p[1]-10) for p in F]; P=[X.treeproto(f'tm{i}',M[f'leaf{i%3}'],420,9,3.4,.55,40+i,i==2) for i in range(3)]; full.merged('TM',[p for p,q in zip(F,d) if q<1100],P,1); full.merged('TF',[p for p,q in zip(F,d) if q>=1100],[X.treeproto(f'tf{i}',M[f'leaf{i%3}'],46,9,3.6,1.7,20+i,i==2) for i in range(4)],2)
    for k in SITEB:
        if not have('bld_'+k) or os.environ.get('NB','1')!='1': continue
        try:
            m=import_module('bld_'+k); getattr(m,'LOT',None) and k!='krihs' and clear_lot(m.LOT,k); step('bld_'+k,m.build)
        except Exception as e: print('  건너뜀 bld_'+k,type(e).__name__,str(e)[:120],flush=True)                       # 만드는 중인 파일
    if have('sur_deck') and(only is None or 'sur_deck' in only): step('sur_deck',import_module('sur_deck').build)        # 단지 남서쪽 2층 주차 건물(땅·길·나무를 놓은 뒤에)
    if have('bld_nuri') and(only is None or 'bld_nuri' in only):                                                    # 단지 남서쪽 누리뜰어린이집(땅·길·나무를 놓은 뒤에)
        try: step('bld_nuri',import_module('bld_nuri').build)
        except Exception as e: print('  건너뜀 bld_nuri',type(e).__name__,str(e)[:120],flush=True)
    if 'sur_road' in use: step('land.after',import_module('land').after)                                           # 단지 남동쪽 끝에서 한누리대로 보도까지의 풀밭, 4로 보행로의 동쪽 갈래(길·나무·어린이집을 놓은 뒤에)
    if 'sur_road' in use: hedges()
    if life and have('life'): step('life',import_module('life').build)
    A={o for o in bpy.data.objects if o.type=='MESH' and any(m and m.name=='apt' for m in o.data.materials)}
    W4.assign(lambda o:o.get('lg')=='city' or o in A or o.name.startswith(('Apt','StreetLamps'))); O=[o for o in bpy.data.objects if o.type=='MESH']; U={o.data.name:len(o.data.polygons) for o in O}; print('전체 장면',round(time.time()-t,1),'초, 물체',len(O),'메시',len(U),'면',sum(U.values()),flush=True)
TRAIL=[(194.6,-107.6),(213,-111.6),(229,-116.6),(244,-118.6),(243,-127.4),(226.6,-125.4),(210.6,-120.4),(192.2,-116.4)]      # 5로에서 숲으로 오르는 흙길. 땅(sur_land)에 칠한 길을 덩굴이 덮지 않게 비운다(덩굴 한 자락의 반지름이 4~5 m 라 길 가운데에서 4.5 m 까지 비운다)
def roofs():
    """아파트·상가 옥상의 흙빛과 풀빛을 조금 가라앉힌다(한낮에 분홍빛과 연두색으로 떠 보였다). sur_apt.py 를 고치면 아파트를 다시 굽고 나무까지 다시 심으므로 불러온 재질만 여기서 바꾼다"""
    m=bpy.data.materials.get('ap_roof') or M.get('ap_roof')
    if not m or m.node_tree.nodes.get('roof_tone'): return
    t=m.node_tree; i=t.nodes['Principled BSDF'].inputs['Base Color']; q=i.links[0].from_socket; h=t.nodes.new('ShaderNodeHueSaturation'); h.name='roof_tone'; h.inputs['Saturation'].default_value=.78; h.inputs['Value'].default_value=.74; t.links.new(q,h.inputs['Color']); t.links.new(h.outputs[0],i)
def hedges():
    """길가 생울타리는 점의 자리가 아니라 행렬(tm)로 선다. 주차 건물·어린이집·풀밭이 점을 내리거나 숨긴 것을 행렬에도 옮긴다(전에는 낮춘 길 위에 뜨거나 비탈 속에 남았다)"""
    o=bpy.data.objects.get('Road_hedge')
    if not o or 'tm' not in o.data.attributes: return
    n=len(o.data.vertices); c=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); A=o.data.attributes['tm'].data; m=np.empty(n*16,'f4'); A.foreach_get('value',m); m=m.reshape(n,16); k=np.abs(m[:,12:15]-c).max(1)>.005; m[k,12:15]=c[k]; A.foreach_set('value',m.ravel()); o.data.update(); print('  생울타리 자리 맞춤',int(k.sum()),'숨김',int((c[:,2]<-50).sum()),flush=True)
def clear_lot(LOT,k):
    """이웃 연구원 부지 안에 선 배경 나무(sur_wood 의 점 인스턴스)를 땅 밑으로 치운다"""
    import land as L; c0=np.mean(np.array(LOT),0); R=max(math.dist(c0,p) for p in LOT)+5; t=0
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith('Wood_') or 'tm' not in o.data.attributes: continue
        n=len(o.data.vertices); c=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',c); c=c.reshape(-1,3); near=np.nonzero(np.hypot(c[:,0]-c0[0],c[:,1]-c0[1])<R)[0]
        if not len(near): continue
        i=near[L.pip(c[near,0].astype(float),c[near,1].astype(float),[tuple(map(float,p)) for p in LOT])]
        if not len(i): continue
        A=o.data.attributes['tm'].data; m=np.empty(n*16,'f4'); A.foreach_get('value',m); m=m.reshape(n,16); m[i]=0; m[i,0]=m[i,5]=m[i,10]=1e-3; m[i,12:15]=c[i]; m[i,14]=-60; m[i,15]=1; A.foreach_set('value',m.ravel()); o.data.update(); t+=len(i)
    print('  부지 안 배경 나무 치움',k,t,flush=True)
def cam(s):
    import clips as C
    if s in C.STOP: return C.STOP[s]
    st_=s.startswith('s:'); p=(s[2:] if st_ else s).split(':'); f=lambda q:(lambda v:(*st(v[0],v[1]),v[2]) if st_ else tuple(v))(list(map(float,q.split(',')))); return f(p[0]),f(p[1]),float(p[2])
if __name__=='__main__':
    from PIL import Image
    looks=(sys.argv[2] if len(sys.argv)>2 else 'day,dusk,night').split(','); res=tuple(map(int,(sys.argv[3] if len(sys.argv)>3 else '960x540').split('x'))); spp=int(sys.argv[4]) if len(sys.argv)>4 else 32; o=os.environ.get('ONLY'); build(only=None if o is None else o.split(','),life=os.environ.get('LIFE','1')=='1'); W4.engine(res,spp,7,3); out=os.environ.get('OUT','/tmp/campus'); os.makedirs(out,exist_ok=True); F=[]
    for i,c in enumerate(sys.argv[1].split(';')): t=time.time(); a,b_,l=cam(c); W4.aim(a,b_,l); W4.render4(f'{out}/v{i}','ext',looks=looks); F.append([f'{out}/v{i}_{k}.jpg' for k in looks]); print('시점',c,round(time.time()-t,1),flush=True)
    w=960; h=int(960*res[1]/res[0]); Z=Image.new('RGB',((w+4)*len(looks),(h+4)*len(F)))
    for r,fs in enumerate(F):
        for j,f in enumerate(fs): Z.paste(Image.open(f).resize((w,h),Image.LANCZOS),(j*(w+4),r*(h+4)))
    Z.save(f'{out}/campus.jpeg',quality=90); print('시트',f'{out}/campus.jpeg')
