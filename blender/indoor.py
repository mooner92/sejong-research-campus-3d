"""실내 전용 장면: 해당 동의 열린 층 + 하늘. 사용: python indoor.py <출력> still n1,n2 | seq a,step,b"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
from lib import *
import world, exterior as X, interior as I, real, area
import world4 as W4
SUN_B={'dawn':(17,70),'day':(38,58),'dusk':(11,18)}      # 실내용 빛 방향(창이 북동향이라 연출상 조정)
def scene(k='KEI'):
    import inst as Q
    if k=='LOBBY': Q.module(k).scene(); return
    if k=='KACCC': import annex; annex.inside(); return
    if Q.INST[k]['b']=='A':                                               # A동: 새 건물(bld_a)의 그 층을 열고 안을 넣는다
        import detail,importlib; bpy.ops.wm.read_factory_settings(use_empty=True); have=os.path.exists(f'{W4.PANO}/{k}_dawn.hdr'); W4.setup(k if have else 'KLI',{'dawn':(17,215),'day':(40,205),'dusk':(12,238)}); X.materials(); area.ground(); I.mats(); I.protos(); real.mats(); detail.materials(); I.ANIM.clear()
        importlib.import_module('bld_a').build((Q.INST[k]['f']+1,)); Q.module(k).build(Q.room(k)); W4.assign(lambda o:o.get('lg')=='city'); return
    q=Q.INST[k]; b,f=q['b'],q['f']; bpy.ops.wm.read_factory_settings(use_empty=True); have=os.path.exists(f'{W4.PANO}/{k}_dawn.hdr'); W4.setup(k if have else 'KEI' if b in Q.NBR else None,SUN_B); X.materials(); area.ground(); X.OPEN={b:{f}}
    if b in Q.NBR:                                                      # 단지 밖 연구원: 건물 대신 창틀만(inst_<키>.py 의 windows(R) 가 있으면 그것을)
        I.build([k],False); m=Q.module(k); (getattr(m,'windows',None) or real.windows)(Q.room(k)); W4.assign(); return
    X.tower(b,Q.foot(b))
    for o in list(bpy.data.collections['T_'+b].objects):
        if o.get('floor',0) not in(0,f+1,f+2): bpy.data.objects.remove(o)
    I.build([k],False); W4.assign()
