from lib import *
def setup():
    s=bpy.context.scene; w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; T=w.node_tree; T.nodes.clear(); N=NT(T)
    sky=N.n('ShaderNodeTexSky'); types=[i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items]; print('sky',types)
    sky.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in types else types[-1]; sky.name='SKY'; sky.sun_disc=False; dv=N.n('ShaderNodeTexCoord').outputs['Generated']; ds=N.n('ShaderNodeSeparateXYZ',i0=dv); N.t.links.new(N.n('ShaderNodeCombineXYZ',i0=ds.outputs[0],i1=ds.outputs[1],i2=N.math('MAXIMUM',ds.outputs[2],.004)).outputs[0],sky.inputs[0])
    d=N.n('ShaderNodeTexCoord').outputs['Generated']; q=N.n('ShaderNodeSeparateXYZ',i0=d); z=N.math('MAXIMUM',q.outputs[2],.02)
    c=N.n('ShaderNodeCombineXYZ',i0=N.math('DIVIDE',q.outputs[0],N.math('ADD',z,.12)),i1=N.math('DIVIDE',q.outputs[1],N.math('ADD',z,.12)),i2=.0).outputs[0]
    m=N.ramp(N.noise(c,.85,9,.58),[(.5,0.),(.68,1.)]); fade=N.ramp(q.outputs[2],[(.01,0.),(.16,1.)]); f=N.math('MULTIPLY',N.math('MULTIPLY',m,fade),.8)
    cc=N.n('ShaderNodeRGB'); cc.name='CLOUD'; cc.outputs[0].default_value=(6,6,6.3,1)
    b=N.n('ShaderNodeBackground',Color=N.mix(f,sky.outputs[0],cc.outputs[0]),Strength=.1); b.name='BG'; N.n('ShaderNodeOutputWorld',Surface=b.outputs[0])
    l=bpy.data.lights.new('Sun','SUN'); l.angle=.012; o=bpy.data.objects.new('Sun',l); s.collection.objects.link(o)
    cam=bpy.data.cameras.new('Cam'); c=bpy.data.objects.new('Cam',cam); s.collection.objects.link(c); s.camera=c; cam.clip_end=20000; cam.clip_start=.05; cam.sensor_width=36
def tod(elev,azim,night=0):
    """elev/azim(도, 북=0 시계방향), night 0~1"""
    s=bpy.context.scene; T=s.world.node_tree.nodes; e=math.radians(elev); a=math.radians(azim); sk=T['SKY']
    sk.sun_elevation=max(e,math.radians(-4)); sk.sun_rotation=a
    k=max(0,min(1,(elev+1)/22)); warm=np.array([1,.52,.24])*(1-k)+np.array([1,.95,.88])*k
    o=bpy.data.objects['Sun']; d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(max(e,.02)))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.color=warm; o.data.energy=(3.4+1.4*k)*(1-night)
    cl=np.array([5.5,3.2,2.4])*(1-k)+np.array([7,7,7.3])*k; cl=cl*(1-night)+np.array([.25,.3,.5])*night; T['CLOUD'].outputs[0].default_value=(*cl,1); T['BG'].inputs[1].default_value=(.17-.06*k)*(1+2.2*night)
    M=bpy.data.materials; M['apt'].node_tree.nodes['NIGHT'].outputs[0].default_value=2.0*night; M['core'].node_tree.nodes['NIGHT'].outputs[0].default_value=1.5*night
    M['street'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.02+22*night
    for o_ in bpy.data.objects:
        if o_.name.startswith('plz'): o_.data.energy=9000*o_['e']*night; o_.hide_render=night<.01
    if HAZE: hc=np.array([1.0,.66,.44])*.95*(1-k)+np.array([.62,.76,.94])*.78*k; hc=hc*(1-night)+np.array([.10,.13,.25])*night; HAZE.nodes['HZ'].inputs[0].default_value=(*hc,1)
    for n,v in(('lamp',1.5),('lampw',1.4)): M[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v*(1+4*night)
HAZE=None
def haze(L=6500):
    '''거리 안개: 카메라 광선에만 적용(노이즈 없음)'''
    global HAZE
    g=bpy.data.node_groups.new('Haze','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader'); N=NT(g)
    i=N.n('NodeGroupInput'); d=N.n('ShaderNodeCameraData').outputs['View Distance']; f=N.math('SUBTRACT',1,N.math('EXPONENT',N.math('MULTIPLY',N.math('MAXIMUM',N.math('SUBTRACT',d,120),0),-1/L))); f=N.math('MULTIPLY',f,N.n('ShaderNodeLightPath').outputs['Is Camera Ray'])
    e=N.n('ShaderNodeEmission'); e.name='HZ'; m=N.n('ShaderNodeMixShader',i0=f,i1=i.outputs[0],i2=e.outputs[0]); o=N.n('NodeGroupOutput'); g.links.new(m.outputs[0],o.inputs[0]); HAZE=g
    for m in bpy.data.materials:
        if not m.node_tree: continue
        T=m.node_tree; o=[n for n in T.nodes if n.type=='OUTPUT_MATERIAL'][0]; l=o.inputs[0].links
        if not l: continue
        x=T.nodes.new('ShaderNodeGroup'); x.node_tree=g; T.links.new(l[0].from_socket,x.inputs[0]); T.links.new(x.outputs[0],o.inputs[0])
def engine(res=(1920,1080),spp=64,gpu=None):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=d.type=='OPTIX'
    c.device='GPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPTIX'; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=16; c.sample_clamp_indirect=6; c.caustics_reflective=c.caustics_refractive=False
    s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100; s.render.use_persistent_data=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.view_settings.exposure=.38; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=94
def aim(p,t,lens=28,fstop=None):
    c=bpy.context.scene.camera; c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; d=c.data.dof; d.use_dof=fstop is not None; d.focus_distance=(Vector(t)-Vector(p)).length; d.aperture_fstop=fstop or 8
