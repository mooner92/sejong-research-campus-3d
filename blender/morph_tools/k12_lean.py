H_=[]; I.animate(I.T0); m.pose(C,0.); bpy.context.view_layer.update(); KEEP={o for o,*_ in m.G['car'][1]+m.G['car'][2]}
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render or o in C.A or o in C.B or o in KEEP: continue
    b=[C.inv@o.matrix_world@Vector(v) for v in o.bound_box]
    if min(v.x for v in b)>-3 and max(v.x for v in b)<17.95 and min(v.z for v in b)>-.5 and max(v.z for v in b)<4.2 and min(v.y for v in b)>-.5 and max(v.y for v in b)<24: o.hide_render=True; H_.append(o.name)
bpy.context.scene.render.use_simplify=True; bpy.context.scene.cycles.texture_limit_render='2048'; print('가볍게',len(H_),H_[:400:12],flush=True)
