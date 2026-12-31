"""창밖 배경용 360도 파노라마 4시간대(HDR): python pano.py KEI,STEPI,..."""
import sys,time,os; sys.path.insert(0,'/srv/campus/blender')
if 'CUDA_VISIBLE_DEVICES' not in os.environ: from importlib import import_module; LOCK=import_module('try').gpu()
import full; from full import *
import inst as Q
Wd=int(os.environ.get('PW',6144)); full.build(False); W4.engine((Wd,Wd//2),int(os.environ.get('SPP',64)),6,3); s=bpy.context.scene; s.cycles.use_auto_tile=True; s.cycles.tile_size=1536; os.makedirs(W4.PANO,exist_ok=True); dn=W4.Denoiser()
from PIL import Image
for k in sys.argv[1].split(','):
    q=Q.INST[k]; B=Q.BLD[q['b']]; F=Q.frame(q['b'],q['f'])
    for b in 'BCD':
        for o in bpy.data.collections['T_'+b].objects: o.hide_render=b==q['b']
    c=s.camera; c.location=F@Vector((B['END']/2,8,1.6)); c.rotation_euler=(math.pi/2,0,-math.pi/2); c.data.type='PANO'
    try: c.data.panorama_type='EQUIRECTANGULAR'
    except Exception: c.data.cycles.panorama_type='EQUIRECTANGULAR'
    bpy.context.view_layer.update(); t=time.time(); tmp=f'/dev/shm/kei_pano{k}.exr'; s.render.filepath=tmp; bpy.ops.render.render(write_still=True); P=W4.readexr(tmp); os.remove(tmp)
    for l in W4.LOOKN:
        a=dn(W4.linear(P,'ext',l),np.clip(P['Denoising Albedo'],0,1),P['Denoising Normal'])*2**W4.LOOKS['ext'][l]['exp']; h,w,_=a.shape; im=bpy.data.images.new('p'+l,w,h,float_buffer=True); im.pixels.foreach_set(np.concatenate([a[::-1],np.ones((h,w,1),'f4')],-1).ravel().astype('f4')); im.filepath_raw=f'{W4.PANO}/{k}_{l}.hdr'; im.file_format='HDR'; im.save(); bpy.data.images.remove(im)
        Image.fromarray((W4.agx(a[::4,::4],W4.LOOKS['ext'][l])*255).astype('uint8')).save(f'{W4.PANO}/{k}_{l}.jpg',quality=90)
    print(k,round(time.time()-t,1),flush=True)
