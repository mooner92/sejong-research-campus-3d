"""CC0 소재 로더: 모델 인스턴스 + PBR 재질 + HDRI"""
from lib import *
import os
PH=ROOT+'/assets/ph/'; COL={}
def asset(name,only=None):
    k=name+(only or '')
    if k in COL: return COL[k]
    d=f'{PH}models/{name}/'; before=set(bpy.data.images)
    with bpy.data.libraries.load(d+name+'.blend',link=False) as (a,b): b.objects=[o for o in a.objects if not only or only in o]
    c=bpy.data.collections.new('A_'+k)
    for o in b.objects:
        if o and o.type in('MESH','EMPTY','CURVE'): c.objects.link(o)
    for im in set(bpy.data.images)-before:
        n=im.filepath.replace('\\','/').split('/')[-1]
        for q in(d+'textures/'+n,d+n):
            if n and os.path.exists(q): im.filepath=q; break
    for m in {x for o in c.objects if o.type=='MESH' for x in o.data.materials if x}:      # 잎: 빛 투과 + 밝기 보정
        if not m.node_tree or not any(q in name for q in('plant','calathea','anthurium','pachira','shrub','tree','grass')): continue
        if any(q in m.name for q in('pot','pebble','dirt','bark','trunk','ground','stem')): continue
        N=NT(m.node_tree); p=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
        if not p: continue
        p=p[0]; l=p.inputs['Base Color'].links
        if not l: continue
        g=N.n('ShaderNodeHueSaturation',Hue=.488 if 'tree' not in name else .53,Saturation=1.05,Value=2.1 if 'tree' not in name else 2.5,Color=l[0].from_socket); N.t.links.new(g.outputs[0],p.inputs['Base Color']); tl=N.n('ShaderNodeBsdfTranslucent',Color=N.n('ShaderNodeHueSaturation',Hue=.475,Value=1.3,Color=g.outputs[0]).outputs[0]); al=p.inputs['Alpha'].links
        o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output][0]; f=.3
        if al: f=N.math('MULTIPLY',al[0].from_socket,.3)
        if o.inputs[0].links and o.inputs[0].links[0].from_node==p: x=N.n('ShaderNodeMixShader',i0=f,i1=p.outputs[0],i2=tl.outputs[0]); N.t.links.new(x.outputs[0],o.inputs[0])
    COL[k]=c; return c
def dims(c):
    bpy.context.view_layer.update(); P=[o.matrix_world@Vector(v) for o in c.objects if o.type=='MESH' for v in o.bound_box]
    return [round(min(p[i] for p in P),2) for i in range(3)],[round(max(p[i] for p in P),2) for i in range(3)],sum(len(o.data.polygons) for o in c.objects if o.type=='MESH')
def place(name,F,x,y,z=0,rot=0,s=1.,only=None,tilt=None):
    o=bpy.data.objects.new('i_'+name,None); o.instance_type='COLLECTION'; o.instance_collection=asset(name,only); bpy.context.scene.collection.objects.link(o)
    m=F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4)
    o.matrix_world=m@tilt if tilt else m; return o
def pbr(name,tex,scale=2.,tint=None,rough=None,bump=1.,rot=0,sat=1.,val=1.,space='Object',metal=0,coat=0):
    """박스 투영 PBR. scale=텍스처 한 장이 덮는 미터"""
    if name in M: return M[name]
    m=mat(name,'#ffffff',.5,metal=metal,coat=coat); N,p=nt(m); T=PH+'tex/'+tex
    v=N.n('ShaderNodeTexCoord').outputs['Object'] if space=='Object' else N.n('ShaderNodeNewGeometry').outputs['Position']
    mp=N.n('ShaderNodeMapping',Vector=v,Scale=(1/scale,)*3,Rotation=(0,0,rot)).outputs[0]
    def im(suf,cs):
        x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.15},Vector=mp); x.image=bpy.data.images.load(f'{T}_{suf}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=im('diff','sRGB'); c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=val,Color=c).outputs[0]
    if tint: x=N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1,i6=c,i7=hexc(tint)); c=x.outputs[2]
    N.t.links.new(c,p.inputs['Base Color'])
    r=im('rough','Non-Color'); r=r if rough is None else N.math('MULTIPLY',r,rough); N.t.links.new(r,p.inputs['Roughness'])
    if bump and os.path.exists(T+'_nor.jpg'):       # 박스 투영에선 노멀맵 대신 그린채널을 범프로
        g=N.n('ShaderNodeSeparateColor',i0=im('nor','Non-Color')).outputs[1]; b=N.n('ShaderNodeBump',Strength=.25*bump,Distance=.01,Height=g); N.t.links.new(b.outputs[0],p.inputs['Normal'])
    return m
