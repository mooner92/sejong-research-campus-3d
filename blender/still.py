import sys,time; sys.path.insert(0,'/srv/campus/blender'); from lib import *; import world,area
OUT=sys.argv[1]; t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); world.setup(); area.build(); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/blender/exterior.blend'); print('build',time.time()-t)
world.engine((1280,720),40)
S={'aerial':((230,-330,150),(-20,30,10),30,28,150),'district':((-900,-900,620),(0,-420,0),30,32,230),'west':((-620,-560,170),(-200,-200,0),32,30,230),'kdi':((60,-1950,260),(455,-1450,10),30,32,200),'plan':((0,-600,3600),(0,-599,0),50,55,180),'plaza':((*st(-46,74),17),(*st(60,52),20),24,38,20)}
if len(sys.argv)>2: S={k:S[k] for k in sys.argv[2].split(',')}
for k,(p,q,l,e,a) in S.items(): t=time.time(); world.tod(e,a); world.aim(p,q,l); bpy.context.scene.render.filepath=f'{OUT}/{k}.jpg'; bpy.ops.render.render(write_still=True); print(k,time.time()-t)
