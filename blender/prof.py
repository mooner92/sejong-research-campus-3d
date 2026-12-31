import sys,time,os; sys.argv=['x','/tmp/campus/prof','still','1']; sys.path.insert(0,'/srv/campus/blender')
import film; from lib import *; import world,area
bpy.ops.wm.read_factory_settings(use_empty=True); world.setup(); area.build(); world.haze(); world.engine((1920,1080),64); s=bpy.context.scene; s.render.filepath='/tmp/campus/prof.jpg'
print('objs',len(s.objects),flush=True)
def go(n,t):
    a=time.time(); film.state(t); b=time.time(); bpy.context.view_layer.update(); c=time.time(); bpy.ops.render.render(write_still=True); print(n,'state',round(b-a,2),'dg',round(c-b,2),'render',round(time.time()-c,2),flush=True)
go('first',35); go('next',35.04)
s.cycles.samples=1; go('spp1',35.08); s.cycles.samples=64
for o in s.objects:
    if o.name.startswith('TF'): o.hide_render=True
go('nofar-first',35.12); go('nofar',35.16)
