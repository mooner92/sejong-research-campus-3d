"""한국법제연구원 전환 두 개가 함께 쓰는 것: 길의 좌표, 킥보드가 달리는 길, 눕는 담"""
from morph2 import *
import inst_klri as Z
from inst_klri import NB,M0,DV,NV,AN,LW,GC,S0_,HW,XP,W1,C0
pi=math.pi; ND=W1(-40,0)                                                                          # ND: 길을 따라 잰 거리를 C.cut 의 r 로 쓰기 위한 먼 중심(r = 40 + s)
SX=(XP+.35-M0.x)/DV.x; RT_=.75; LA_=RT_*(pi/2+AN); SB=Z.SB; DEND=SX+LA_+2.05; ALEN=1.85*(pi/2-AN)
def scoot(d):
    """킥보드의 자리(다음 또는 앞 방의 층 좌표). d<0 오른쪽 밖에서 돌아 들어오는 길, 0 길 어귀, 그 뒤 문 안으로"""
    ra=1.85; nv=lambda h:Vector((-math.sin(h),math.cos(h))); c0=M0-NV*ra
    if d<-ALEN: h=pi/2; p=c0+nv(h)*ra+Vector((0,d+ALEN))
    elif d<0: h=AN-d/ra; p=c0+nv(h)*ra
    elif d<=SX: h=AN; p=M0+DV*d
    elif d<SX+LA_: h=AN-(d-SX)/RT_; p=M0+DV*SX-NV*RT_+nv(h)*RT_
    else: h=-pi/2; p=M0+DV*SX-NV*RT_+Vector((RT_,-(d-SX-LA_)))
    return TR((p[0],p[1],.0215))@Matrix.Rotation(h,4,'Z')
SC0=scoot(0.).inverted()
def along(p,off):
    """점(앞 방 좌표) → 길을 따라 s, 왼쪽으로 w. off 는 그 길이 있는 방까지의 거리"""
    x,y=p[...,0]+off[0]-M0.x,p[...,1]+off[1]-M0.y; return x*DV.x+y*DV.y,x*NV.x+y*NV.y
def nb_put(C,b,name,layer='AB',light='int',bevel=0,smooth=False):
    """NB 로 만든 새 물건"""
    class W:
        def obj(s,n,**k):
            o=bpy.data.objects.new(n,b.mesh(n,smooth)); bpy.context.scene.collection.objects.link(o)
            if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=2; q.limit_method='ANGLE'
            return o
    return C.put(W(),name,layer=layer,light=light)
class Isl:
    """한 메시로 묶인 담들을 조각마다 오르내린다. 메시를 가르지 않으므로 조각마다 다른 돌무늬가 정지 화면과 같게 남는다. s: 조각마다 길을 따라 잰 가장 가까운 자리, c: 가운데"""
    def __init__(s,C,o,layer,off):
        me=o.data; assert max(abs(v) for r in(C.inv@o.matrix_world-Matrix.Identity(4)) for v in r)<1e-4; q=o.copy(); q.data=me.copy(); q.name='mo_isl_'+o.name; bpy.context.scene.collection.objects.link(q); q.hide_render=True; C.clones.add(q); C.only([o],layer); h=Put(); h.o,h.l,h.on=q,layer,True; C.helpers.append(h); L=C._lit(); C._link(o,q,L)
        f=islands(me); n=len(me.vertices); tot=get(me.polygons,'loop_total',len(me.polygons),1,'i4'); s.l=np.zeros(n,int); s.l[get(me.loops,'vertex_index',len(me.loops),1,'i4')]=np.repeat(f,tot); s.P=get(me.vertices,'co',n,3,'f4').astype('f8'); s.n=int(s.l.max())+1; s.src,s.o,s.T=o,q,TR((-off[0],-off[1],0)); al=(s.P[:,0]-M0.x)*DV.x+(s.P[:,1]-M0.y)*DV.y; s.s=np.full(s.n,1e9); np.minimum.at(s.s,s.l,al); s.c=np.stack([np.bincount(s.l,s.P[:,k])/np.bincount(s.l) for k in(0,1)],-1); s.last=None
    def set(s,C,dz):
        dz=np.asarray(dz,'f8'); on=np.abs(dz).max()>1e-5; C.show(s.src,not on); C.show(s.o,on); C.move([s.o],s.T)                      # 다 서면 원래 담을 쓴다(맞닿은 자리의 그늘까지 정지 화면과 같게)
        if s.last is None or np.abs(dz-s.last).max()>1e-6: P=s.P.copy(); P[:,2]+=dz[s.l]; s.o.data.vertices.foreach_set('co',P.astype('f4').ravel()); s.o.data.update(); s.last=dz
