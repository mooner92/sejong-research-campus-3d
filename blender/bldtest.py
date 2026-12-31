"""새 건물 시험 렌더: bldtest.py <모듈[,모듈]> "<카메라>;<카메라>" [day,dusk,night] [960x540] [32]"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
from importlib import import_module; t0=time.time(); LOCK=import_module('try').gpu(True); print('gpu',os.environ['CUDA_VISIBLE_DEVICES'],'대기',round(time.time()-t0),flush=True)
from lib import *
import world4 as W4, exterior as X, interior as I, detail
from PIL import Image
mods=sys.argv[1].split(','); looks=(sys.argv[3] if len(sys.argv)>3 else 'day,dusk,night').split(','); res=tuple(map(int,(sys.argv[4] if len(sys.argv)>4 else '960x540').split('x'))); spp=int(sys.argv[5]) if len(sys.argv)>5 else 32
if os.environ.get('ALL')=='1': mods+=[m for m in('bld_a','bld_b','bld_c','bld_d','land','life') if m not in mods and os.path.exists(f'{ROOT}/blender/{m}.py')]
t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); W4.setup(); X.materials(); I.mats(); detail.materials()
if 'land' not in mods: b=MB(); b.b(-600,600,-600,600,-.5,0,M['paver']); b.obj('TestGround')
for m in mods:
    q=time.time(); import_module(m).build(); print(m,'build',round(time.time()-q,1),flush=True)
O=[o for o in bpy.data.objects if o.type=='MESH']; U={o.data.name:len(o.data.polygons) for o in O}; print('물체',len(O),'서로 다른 메시',len(U),'면',sum(U.values()),flush=True)
W4.assign(lambda o:o.get('lg')=='city'); W4.engine(res,spp,7,3); print('준비',round(time.time()-t,1),flush=True)
def cam(s):
    st_=s.startswith('s:'); p=(s[2:] if st_ else s).split(':'); f=lambda q:(lambda v:(*st(v[0],v[1]),v[2]) if st_ else tuple(v))(list(map(float,q.split(',')))); return f(p[0]),f(p[1]),float(p[2])
out=os.environ.get('OUT','/tmp/bldtest'); os.makedirs(out,exist_ok=True); F=[]
for i,c in enumerate(sys.argv[2].split(';')):
    a,b_,l=cam(c); W4.aim(a,b_,l); q=time.time(); W4.render4(f'{out}/{mods[0]}_{i}','ext',looks=looks); F.append([f'{out}/{mods[0]}_{i}_{k}.jpg' for k in looks]); print('시점',i,round(time.time()-q,1),flush=True)
w,h=(960,int(960*res[1]/res[0])) if len(looks)<3 else (800,int(800*res[1]/res[0])); Z=Image.new('RGB',((w+4)*len(looks),(h+4)*len(F)))
for r,fs in enumerate(F):
    for j,f in enumerate(fs): Z.paste(Image.open(f).resize((w,h),Image.LANCZOS),(j*(w+4),r*(h+4)))
Z.save(f'{out}/{mods[0]}.jpeg',quality=90); print('시트',f'{out}/{mods[0]}.jpeg')
