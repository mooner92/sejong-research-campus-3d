"""열리는 층의 내부 (배치·인물·사물은 전부 창작). 방 좌표: x=가로, y=카메라 쪽(+), z=바닥 0"""
from lib import *
import exterior as X
from exterior import st, U, V
TX = ROOT + '/data/tex/'
ANIM = {}  # 이름 → (종류, 기준행렬, 파라미터)


def frame(o, e1, e2, z):
    return Matrix(((e1[0], e2[0], 0, o[0]), (e1[1], e2[1], 0, o[1]), (0, 0, 1, z), (0, 0, 0, 1)))


BO, BE1, BE2 = (21., 69.), (-.724, .690), (-.690, -.724)
ZB, ZC, ZD = 8 * 4 + .35, 7 * 4 + .35, 7 * 4 + .35


def fb(x, y=10.):
    return frame((BO[0] + BE1[0] * x + BE2[0] * y, BO[1] + BE1[1] * x + BE2[1] * y), BE1, BE2, ZB)


ROOMX = [9.5, 26.5, 43.5, 60.5, 77.0]
FC = frame(st(116, 8), V, -U, ZC)
FD = frame(st(115, 107), V, -U, ZD)
FA = frame(st(53, 21.5), -U, -V, .42)  # 로비: +y 가 건물 안쪽(-t)


def P(local, F):
    return tuple(F @ Vector(local))


def mats():
    mat('lac', '#f3f3f1', .25, coat=.4); mat('ink', '#1a2027', .35); mat('navy', '#16283c', .3, coat=.3); mat('teal', '#1f8f8a', .5)
    mat('fab1', '#48525c', .95); mat('fab2', '#c96f3b', .95); mat('fab3', '#6f9a63', .95); mat('fab4', '#e2b84d', .95); mat('fab5', '#3f6f9c', .95); mat('fab6', '#b9555c', .95)
    mat('skin', '#d9a582', .55); mat('hair', '#1d1714', .6); mat('hair2', '#5b4032', .6)
    for i, c in enumerate(['#26364d', '#e8e6e1', '#6b7785', '#9a5644', '#3f6b5c', '#c4b59c', '#2a2f37', '#8fa8bf']): mat(f'cl{i}', c, .85)
    mat('walnut', '#7a5335', .4); mat('ply', '#dcbf95', .55); mat('ply2', '#c7a677', .55); mat('chrome', '#d8dce0', .12, 1); mat('rob', '#f07d2a', .32, coat=.5)
    mat('terr', '#d5d6d4', .3); mat('carpet', '#8a97a5', .9); mat('carpet2', '#c9b99c', .8); mat('carpet3', '#a7bb98', .9)
    mat('glowc', '#5fe0ee', .5, emit=4); mat('glowo', '#ff9a45', .5, emit=4); mat('glowg', '#a4ec7e', .5, emit=3); mat('gloww', '#fff0dc', .5, emit=5); mat('sea', '#1f6f98', .08, coat=1); mat('wglow', '#0f86c6', .08, emit=.45, coat=1)
    m = mat('mini', '#f4f4f2', .6)
    for i, c in enumerate(['#d9493a', '#2f6db3', '#f0a22e', '#3c9a62', '#e9e9e6', '#7a4a9c']): mat(f'cont{i}', c, .45)
    # 흐름선: u 방향으로 흐르는 발광
    m = mat('flow', '#0a1a22', .4); N, p = nt(m); u = N.n('ShaderNodeSeparateXYZ', i0=N.n('ShaderNodeUVMap').outputs[0]); t = N.n('ShaderNodeValue'); t.name = 'TIME'
    f = N.math('FRACT', N.math('SUBTRACT', N.math('ADD', N.math('MULTIPLY', u.outputs[0], 2.2), N.math('MULTIPLY', u.outputs[1], 7.31)), t.outputs[0])); s = N.math('POWER', f, 2.2)
    N.t.links.new(N.ramp(u.outputs[0], [(0, '#49d8f0'), (.45, '#7af0c8'), (.7, '#ffc24a'), (1, '#ff7a3a')]), p.inputs['Emission Color']); N.t.links.new(N.math('ADD', .35, N.math('MULTIPLY', s, 5)), p.inputs['Emission Strength'])
    m = mat('globe', '#ffffff', .35, coat=.6); N, p = nt(m); q = N.n('ShaderNodeSeparateXYZ', i0=N.n('ShaderNodeTexCoord').outputs['Object']); im = N.n('ShaderNodeTexEnvironment', Vector=N.n('ShaderNodeCombineXYZ', i0=q.outputs[0], i1=N.math('MULTIPLY', q.outputs[1], -1), i2=q.outputs[2]).outputs[0]); im.image = bpy.data.images.load(TX + 'globe.png')
    N.t.links.new(im.outputs[0], p.inputs['Base Color']); N.t.links.new(im.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .55


def scr(F, c, w, h, img, rot=0, tilt=0, e=1.25, frame_=True):
    k = 'scr_' + img
    if k not in M:
        m = mat(k, '#000000', .2, coat=.3); N, p = nt(m); t = N.n('ShaderNodeTexImage', Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image = bpy.data.images.load(TX + img + '.png')
        N.t.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e
    L = Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    me = bpy.data.meshes.new('scr'); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', [1, 0, 0, 0, 0, 1, 1, 1]); me.materials.append(M[k])
    o = bpy.data.objects.new('scr', me); o['lg'] = 'glow'; bpy.context.scene.collection.objects.link(o); o.matrix_world = F @ L @ Matrix.Translation((0, .035, 0))
    if frame_:
        b = MB(F @ L); b.box((0, 0, 0), (w + .06, .05, h + .06), M['ink']); b.obj('scrf')


def person(b, x, y, rot=0, sit=False, seed=0, z=0, k=1.):
    r = random.Random(seed); top = M[f'cl{r.randrange(8)}']; bot = M[r.choice(['cl0', 'cl6', 'cl6', 'cl2', 'cl5'])]; hair = M[r.choice(['hair', 'hair', 'hair2'])]; k *= r.uniform(.94, 1.04)
    c, s = math.cos(rot), math.sin(rot)
    T = lambda px, py, pz: (x + (px * c - py * s) * k, y + (px * s + py * c) * k, z + pz * k)
    rod = lambda a, e, q, m: (b.rod(T(*a), T(*e), q * k, m, 10), b.sph(T(*e), q * k, m, 6))
    H = .47 if sit else .88
    for sd in (-1, 1):
        if sit: rod((sd * .09, 0, H + .05), (sd * .1, .42, H + .05), .075, bot); rod((sd * .1, .42, H + .05), (sd * .1, .44, .06), .055, bot); b.box(T(sd * .1, .5, .04), (.1 * k, .25 * k, .08 * k), M['ink'], rot)
        else: st_ = r.uniform(-.1, .1) * sd; rod((sd * .085, 0, H), (sd * .095, st_, .08), .072, bot); b.box(T(sd * .095, st_ + .05, .04), (.1 * k, .26 * k, .08 * k), M['ink'], rot)
    b.lathe(T(0, 0, H - .06), [(.02, 0), (.15 * k, .02 * k), (.165 * k, .15 * k), (.175 * k, .34 * k), (.19 * k, .5 * k), (.14 * k, .6 * k), (.055 * k, .645 * k), (.05 * k, .72 * k)], top, 14)
    for sd in (-1, 1):
        q = r.random()
        if sit or q > .5: rod((sd * .2, 0, H + .47), (sd * .24, .08, H + .2), .05, top); rod((sd * .24, .08, H + .2), (sd * .13, .34, H + .22), .042, top)
        else: rod((sd * .2, 0, H + .47), (sd * .25, .02, H + .18), .05, top); rod((sd * .25, .02, H + .18), (sd * .25, .08, H - .08), .042, top)
    b.sph(T(0, .015, H + .78), .108 * k, M['skin'], 9, 1.2); b.sph(T(0, -.02, H + .815), .117 * k, hair, 9, 1.05)


PROTO = {}


def proto(name, fn, bevel=.012):
    if name not in PROTO:
        b = MB(); fn(b); o = b.obj('p_' + name, bevel, True); o.location = (0, 0, -9500); PROTO[name] = o
    return PROTO[name]


def put(name, F, x, y, rot=0, z=0, s=1.):
    o = PROTO[name].copy(); bpy.context.scene.collection.objects.link(o); o.matrix_world = F @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(s, 4); return o


def protos():
    def chair(b, f='fab1'):
        b.box((0, 0, .46), (.5, .5, .08), M[f]); b.box((0, -.24, .8), (.46, .06, .5), M[f], tilt=(-.12, 'X')); b.cyl((0, 0, .1), .03, .34, M['chrome'], 10)
        for i in range(5): a = i * 1.2566; b.rod((0, 0, .1), (.28 * math.cos(a), .28 * math.sin(a), .05), .018, M['chrome'], 6)
        for sd in (-1, 1): b.box((sd * .28, -.02, .66), (.05, .3, .03), M['ink'])
    for i, f in enumerate(['fab1', 'fab5', 'fab3', 'fab2']): proto(f'chair{i}', lambda b, f=f: chair(b, f))

    def desk(b):
        b.box((0, 0, .73), (1.8, .8, .04), M['ply']); [b.box((sd * .82, 0, .355), (.05, .7, .71), M['lac']) for sd in (-1, 1)]; b.box((.55, .1, .33), (.42, .55, .6), M['lac'])
        b.box((-.35, -.12, .755), (.45, .15, .015), M['ink']); b.cyl((.2, -.1, .75), .04, .1, M['lac'], 12); b.box((.62, -.05, .775), (.24, .32, .05), M['cl1'], .3)
        for x in (-.55, .05): b.cyl((x, .24, .75), .02, .2, M['chrome'], 8); b.cyl((x, .24, .75), .11, .012, M['chrome'], 16)
    proto('desk', desk)

    def sofa(b, f='fab1', w=2.):
        b.box((0, 0, .24), (w, .82, .3), M[f]); b.box((0, -.34, .58), (w, .2, .5), M[f]); [b.box((sd * (w / 2 - .1), 0, .44), (.2, .82, .36), M[f]) for sd in (-1, 1)]; [b.box((x, .06, .43), (w / 2 - .24, .6, .12), M[f]) for x in (-(w / 4 - .05), w / 4 - .05)]
    for i, f in enumerate(['fab1', 'fab3', 'fab2', 'fab5']): proto(f'sofa{i}', lambda b, f=f: sofa(b, f), .05)
    proto('table', lambda b: (b.cyl((0, 0, .4), .5, .035, M['ply'], 32), b.cyl((0, 0, .02), .03, .38, M['chrome'], 10), b.cyl((0, 0, 0), .26, .02, M['chrome'], 24)))
    r = random.Random(3)

    def plant(b):
        b.cyl((0, 0, 0), .27, .55, M['lac'], 28, .33); b.cyl((0, 0, .5), .3, .03, M['trunk'], 24)
        for i in range(70):
            a = r.random() * 6.28; l = r.uniform(.5, 1.1); h = r.uniform(.7, 1.9); q = r.uniform(.1, .5); c = Vector((q * math.cos(a), q * math.sin(a), h)); u = Vector((math.cos(a), math.sin(a), r.uniform(-.5, .5))) * .24 * l; v = Vector((-math.sin(a), math.cos(a), 0)) * .09
            b.add([c - u, c - v, c + u, c + v], [(0, 1, 2, 3)], M[f'leaf{r.randrange(3)}'])
        for i in range(6): a = i * 1.05; b.rod((0, 0, .5), (.3 * math.cos(a), .3 * math.sin(a), 1.5), .012, M['trunk'], 5)
    proto('plant', plant, 0)

    def shelf(b):
        b.b(-1.2, 1.2, -.17, .17, 0, .08, M['walnut']); [b.b(x - .02, x + .02, -.17, .17, 0, 2.5, M['walnut']) for x in (-1.2, -.4, .4, 1.2)]; b.b(-1.2, 1.2, -.17, -.15, 0, 2.5, M['walnut'])
        for z in np.arange(.08, 2.51, .4):
            b.b(-1.2, 1.2, -.17, .17, z, z + .03, M['walnut'])
            if z > 2.3: break
            x = -1.16
            while x < 1.12:
                w = r.uniform(.025, .06); h = r.uniform(.22, .34)
                if r.random() < .88: b.b(x, x + w * .92, -.12, r.uniform(.06, .12), z + .03, z + .03 + h, M[r.choice(['cl0', 'cl1', 'cl2', 'cl3', 'cl4', 'cl5', 'cl7', 'cont1', 'cont0', 'lac'])])
                x += w
    proto('shelf', shelf, 0)
    proto('pend', lambda b: (b.lathe((0, 0, 0), [(.02, .32), (.1, .3), (.26, .06), (.3, 0)], M['ink'], 28), b.sph((0, 0, .06), .11, M['gloww'], 8), b.cyl((0, 0, .3), .008, 2.2, M['ink'], 6)), 0)


def ws(F, x, y, rot, i, img=('lines', 'bars'), sit=True, pb=None):
    """책상+의자+모니터+연구원. 사람은 +y(로컬) 방향을 본다"""
    put('desk', F, x, y, rot); c, s = math.cos(rot), math.sin(rot); T = lambda a, b_: (x + a * c - b_ * s, y + a * s + b_ * c)
    for k, dx in enumerate((-.55, .05)): scr(F, (*T(dx, .22), 1.13), .56, .33, img[k % len(img)], rot + math.pi)
    put(f'chair{i % 4}', F, *T(-.25, -.72), rot)
    if sit and pb: person(pb, *T(-.25, -.66), rot, True, i * 7 + 3)


def glasswall(b, x0, y0, x1, y1, h=2.9):
    L = math.dist((x0, y0), (x1, y1)); a = math.atan2(y1 - y0, x1 - x0); m = ((x0 + x1) / 2, (y0 + y1) / 2)
    b.box((*m, h / 2), (L, .025, h), M['glassC'], a); b.box((*m, h), (L, .07, .07), M['walnut'], a); b.box((*m, .04), (L, .07, .08), M['walnut'], a)
    n = max(1, int(L / 2.4))
    for i in range(n + 1): b.box((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, h / 2), (.055, .06, h), M['walnut'], a)


def tubes(F, paths, rad, m, name):
    v = []; f = []; uv = []; n = 6
    for k, p in enumerate(paths):
        base = len(v); L = len(p); ks = (k * .618) % 1
        for i, c in enumerate(p):
            c = Vector(c); d = (Vector(p[min(i + 1, L - 1)]) - Vector(p[max(i - 1, 0)])).normalized(); a = d.cross(Vector((0, 0, 1))); a = a.normalized() if a.length > 1e-4 else Vector((1, 0, 0)); e = a.cross(d)
            v += [tuple(c + (a * math.cos(q * 2 * math.pi / n) + e * math.sin(q * 2 * math.pi / n)) * rad) for q in range(n)]
        for i in range(L - 1):
            for q in range(n): f.append((base + i * n + q, base + i * n + (q + 1) % n, base + (i + 1) * n + (q + 1) % n, base + (i + 1) * n + q)); uv += [(i / (L - 1), ks), (i / (L - 1), ks), ((i + 1) / (L - 1), ks), ((i + 1) / (L - 1), ks)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for x in uv for c in x]); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = F; return o


def anim(o, kind, *a):
    ANIM[o.name] = (kind, o.matrix_world.copy(), a)


T0 = 5.                                                     # 정지 화면의 시각. 동작은 여기서 시작해 T 초 뒤 같은 자세로 돌아온다


def lt(t, T=8.):
    """동작 안에서의 시각 0..T(초)"""
    return (t - T0) % T


def smooth(u):
    u = min(max(u, 0.), 1.); return u * u * u * (u * (u * 6 - 15) + 10)


def keys(t, K, T=8.):
    """자세 표 K=[(초, 값 또는 튜플), ...] 사이를 부드럽게 잇는다. 같은 값을 두 번 쓰면 멈춰 있는다. 마지막 뒤에는 처음 값으로 돌아간다(K[0] 의 시각은 0)"""
    x = lt(t, T); K = list(K) + [(T, K[0][1])]
    for (a, p), (b, q) in zip(K, K[1:]):
        if x <= b:
            u = smooth((x - a) / max(b - a, 1e-6)); return tuple(i + (j - i) * u for i, j in zip(p, q)) if isinstance(p, (tuple, list)) else p + (q - p) * u
    return K[0][1]


def room_climate(F):
    b = MB(F); s = MB(F); b.b(-7.9, 7.9, -9, 9.6, 0, .03, M['carpet'])
    b.cyl((0, 0, .03), 4.6, .03, M['navy'], 72)
    for r in (4.6, 3.5): s.lathe((0, 0, .06), [(r - .04, 0), (r - .04, .02), (r, .02), (r, 0)], M['glowc'], 96)
    s.lathe((0, 0, .05), [(2.3, 0), (2.2, .5), (1.5, .62), (.3, .66)], M['lac'], 64); s.lathe((0, 0, .5), [(2.26, 0), (2.26, .04), (2.2, .05)], M['glowc'], 72); s.cyl((0, 0, .6), .28, .5, M['chrome'], 24)
    s.lathe((0, 0, 3.2), [(2.72, -.05), (2.8, -.05), (2.8, .05), (2.72, .05), (2.72, -.05)], M['chrome'], 96)
    g = MB(); g.sph((0, 0, 0), 2.35, M['globe'], 48); o = g.obj('globe', smooth=True); o.matrix_world = F @ Matrix.Translation((0, 0, 3.2)) @ Matrix.Rotation(.41, 4, 'Y'); anim(o, 'rotz', .13, 1.4)
    for i in range(7):
        a = math.radians(205 + i * 21.7); r = 5.9; ws(F, r * math.cos(a), r * math.sin(a), a + math.pi / 2, i, ('air', 'lines') if i % 2 else ('trade', 'bars'), i not in (2, 5), s)
    scr(F, (-7.6, 1.5, 1.75), 3.6, 1.9, 'water', -math.pi / 2); scr(F, (7.6, 1.5, 1.75), 3.6, 1.9, 'air', math.pi / 2)
    person(s, 3.5, 3.6, 2.4, seed=11); person(s, 4.3, 3.1, 1.9, seed=12); person(s, -3.7, 3.9, -2.4, seed=13); put('plant', F, -7, 8.6); put('plant', F, 7, 8.6)
    b.obj('clim'); s.obj('clim_s', smooth=True)


def room_air(F):
    b = MB(F); s = MB(F); b.b(-7.9, 7.9, -9, 9.6, 0, .03, M['carpet2']); r = random.Random(8)
    b.b(-6, 6, -2.4, 2.4, .03, .75, M['lac']); b.b(-6.03, 6.03, -2.43, 2.43, .18, .24, M['glowc']); b.b(-5.8, 5.8, -2.2, 2.2, .75, .8, M['ink'])
    tw = []
    for i in range(-7, 8):
        for j in range(-2, 3):
            if r.random() < .2: continue
            x, y = i * .62 + r.uniform(-.06, .06), j * .72; h = r.choice([.25, .35, .5, .7, 1.0, 1.35]) * (1.2 - abs(i) / 14); w = r.uniform(.3, .44); b.b(x - w / 2, x + w / 2, y - w / 2, y + w / 2, .8, .8 + h, M['mini']); tw.append((x, y, h))
    for x in (-6, 6):
        for y in (-2.4, 2.4): b.b(x - .05, x + .05, y - .05, y + .05, .75, 3.5, M['chrome'])
    for y in (-2.4, 2.4): b.b(-6, 6, y - .012, y + .012, .8, 3.45, M['glassC']); b.b(-6, 6, y - .05, y + .05, 3.42, 3.52, M['chrome'])
    for x in (-6, 6): b.b(x - .05, x + .05, -2.4, 2.4, 3.42, 3.52, M['chrome'])
    paths = []
    for k in range(46):
        y0 = r.uniform(-2.1, 2.1); z0 = r.uniform(1.0, 3.2); p = []; ph = r.random() * 6
        for i in range(60):
            x = -5.8 + 11.6 * i / 59; top = max([.8 + h + .12 for tx, ty, h in tw if abs(tx - x) < .5 and abs(ty - y0) < .4] or [.8]); p.append([x, y0 + .12 * math.sin(x * 1.1 + ph), max(z0 + .08 * math.sin(x * 1.7 + ph), top)])
        for _ in range(4): p = [p[0]] + [[(a[q] + 2 * c[q] + e[q]) / 4 for q in range(3)] for a, c, e in zip(p, p[1:], p[2:])] + [p[-1]]
        paths.append(p)
    tubes(F, paths, .013, M['flow'], 'air_flow')
    for i in range(4): ws(F, -5.4 + i * 3.6, -6.6, math.pi, i, ('air', 'lines'), i != 1, s)
    for x in (-6.7, 6.7): s.lathe((x, 5.6, 0), [(.45, 0), (.45, .1), (.12, .16), (.1, 2.0), (.34, 2.05), (.36, 2.4), (.1, 2.6)], M['lac'], 32); s.lathe((x, 5.6, 2.2), [(.37, 0), (.37, .08)], M['glowo'], 32)
    person(s, -2.2, 3.6, 3.0, seed=21); person(s, -1.3, 3.7, 3.4, seed=22); person(s, 3.6, 3.5, 3.1, seed=23); put('plant', F, 7, 8.7); put('sofa3', F, -5.2, 7.6, math.pi)
    b.obj('air'); s.obj('air_s', smooth=True)


def relief(F, x0, x1, y0, y1, z, H, step, m1, m2, name):
    """적층 등고 모형: 실제 세종 지형 고도"""
    n, k = H.shape[1], H.shape[0]; b = MB(F); dx = (x1 - x0) / n; dy = (y1 - y0) / k; Q = np.round(H / step) * step
    for j in range(k):
        for i in range(n):
            q = Q[j, i]; a, c = x0 + i * dx, y0 + j * dy; m = m1 if int(round(q / step)) % 2 else m2; b.add([(a, c, z + q), (a + dx, c, z + q), (a + dx, c + dy, z + q), (a, c + dy, z + q)], [(0, 1, 2, 3)], m)
            for (u, w), e in (((i + 1, j), ((a + dx, c), (a + dx, c + dy))), ((i, j + 1), ((a + dx, c + dy), (a, c + dy)))):
                o = Q[w, u] if u < n and w < k else 0
                if abs(o - q) > 1e-6: b.add([(*e[0], z + min(o, q)), (*e[1], z + min(o, q)), (*e[1], z + max(o, q)), (*e[0], z + max(o, q))], [(0, 1, 2, 3)], m)
            for cond, e in ((i == 0, ((a, c + dy), (a, c))), (j == 0, ((a, c), (a + dx, c)))):
                if cond: b.add([(*e[0], z), (*e[1], z), (*e[1], z + q), (*e[0], z + q)], [(0, 1, 2, 3)], m)
    b.obj(name)


def room_water(F):
    b = MB(F); s = MB(F); b.b(-7.9, 7.9, -9, 9.6, 0, .03, M['terr'])
    b.b(-5.7, 5.7, -3.4, 3.4, .03, .12, M['ink']); b.b(-5.5, 5.5, -3.2, 3.2, .12, .78, M['walnut']); b.b(-5.52, 5.52, -3.22, 3.22, .7, .73, M['glowc'])
    import area
    n, k = 176, 102; xs = np.linspace(-1750, 1750, n); ys = np.linspace(-700, 1330, k); H = np.array([[area.h(-x, -y + 600) for x in xs] for y in ys]); H = np.clip((H + 22) / 150, 0.012, 1.6)
    relief(F, -5.4, 5.4, -3.1, 3.1, .78, H, .045, M['ply'], M['ply2'], 'relief'); b.b(-5.38, 5.38, -3.08, 3.08, .79, .834, M['wglow'])
    for i in range(7):
        x = -6 + i * 2; lv = [1.1, 1.7, 1.35, 2.1, 1.55, 1.9, 1.2][i]
        s.cyl((x, -6.9, 0), .42, .25, M['ink'], 32); s.cyl((x, -6.9, .25), .33, lv, M['wglow'], 32); s.cyl((x, -6.9, .25), .37, 2.55, M['glassC'], 32); s.cyl((x, -6.9, 2.8), .42, .12, M['chrome'], 32)
    scr(F, (7.6, -1, 1.75), 4.4, 2.2, 'water', math.pi / 2); scr(F, (-7.6, -1, 1.75), 4.4, 2.2, 'lines', -math.pi / 2)
    person(s, -3.2, 4.2, 3.1, seed=31); person(s, -2.3, 4.3, 3.3, seed=32); person(s, 2.6, 4.2, 2.9, seed=33); person(s, 6.4, .6, 1.5, seed=34)
    ws(F, 5.2, 6.9, math.pi, 1, ('water', 'lines'), True, s); ws(F, -5.4, 6.9, math.pi, 2, ('water', 'bars'), True, s); put('plant', F, 0, 8.8)
    b.obj('water'); s.obj('water_s', smooth=True)


LOOP = (3.6, 2.0)  # 직선 반길이, 반지름


def loop_pos(u):
    a, r = LOOP; L = 4 * a + 2 * math.pi * r; d = (u % 1) * L
    if d < 2 * a: return -a + d, -r, 0
    d -= 2 * a
    if d < math.pi * r: q = d / r; return a + r * math.sin(q), -r * math.cos(q), q
    d -= math.pi * r
    if d < 2 * a: return a - d, r, math.pi
    q = (d - 2 * a) / r; return -a - r * math.sin(q), r * math.cos(q), math.pi + q


def room_circular(F):
    b = MB(F); s = MB(F); b.b(-7.9, 7.9, -9, 9.6, 0, .03, M['carpet3']); n = 120
    for i in range(n):
        (x0, y0, a0), (x1, y1, a1) = loop_pos(i / n), loop_pos((i + 1) / n + 1e-6)
        pr = lambda x, y, a, o: (x + math.sin(a) * o, y - math.cos(a) * o)
        for o0, o1, z0, z1, m in ((-.42, .42, .82, .86, 'ink'), (-.5, -.42, .72, .95, 'lac'), (.42, .5, .72, .95, 'lac')):
            q = [pr(x0, y0, a0, o0), pr(x0, y0, a0, o1), pr(x1, y1, a1, o1), pr(x1, y1, a1, o0)]; b.add([(*p, z) for z in (z0, z1) for p in q], [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 7, 6)], M[m])
        q = [pr(x0, y0, a0, .505), pr(x1, y1, a1, .505)]; b.add([(*q[0], .76), (*q[1], .76), (*q[1], .8), (*q[0], .8)], [(0, 1, 2, 3)], M['glowg'])
        if i % 8 == 0: b.box((x0, y0, .38), (.1, .8, .72), M['chrome'], a0)
    for i in range(30):
        g = MB(); k = i % 6; m = M[f'cont{k}']
        if i % 3 == 0: g.box((0, 0, .17), (.34, .34, .34), m)
        elif i % 3 == 1: g.cyl((0, 0, 0), .15, .42, m, 20)
        else: g.box((0, 0, .12), (.5, .32, .24), M['ply'] if k == 5 else m)
        o = g.obj(f'item{i}', .02, True); o.matrix_world = F @ Matrix.Translation((0, 0, .86)); anim(o, 'loop', i / 30)
    for i, x in enumerate((-2.7, 0, 2.7)):
        g = MB(); g.cyl((0, 0, 0), .42, .3, M['ink'], 32); g.cyl((0, 0, .3), .3, .35, M['rob'], 28); g.sph((0, 0, .8), .27, M['rob'], 12); g.rod((0, 0, .8), (.0, .55, 1.95), .15, M['rob'], 18); g.sph((0, .55, 1.95), .2, M['ink'], 12); g.rod((0, .55, 1.95), (0, 1.55, 1.75), .11, M['rob'], 16); g.sph((0, 1.55, 1.75), .13, M['ink'], 10); g.rod((0, 1.55, 1.75), (0, 1.68, 1.42), .06, M['chrome'], 12)
        for sd in (-1, 1): g.box((sd * .1, 1.7, 1.33), (.04, .1, .22), M['chrome'])
        o = g.obj(f'arm{i}', smooth=True); o.matrix_world = F @ Matrix.Translation((x, 0, .03)); anim(o, 'arm', i * 2.1)
    for i in range(6):
        x = -6.2 + i * 2.5; b.b(x - .85, x + .85, -7.6, -6.2, .03, .95, M['lac']); b.b(x - .76, x + .76, -7.5, -6.3, .9, .96, M['ink']); r = random.Random(i)
        for _ in range(26): b.box((x + r.uniform(-.6, .6), -6.9 + r.uniform(-.45, .45), 1.0 + r.random() * .28), (.24, .24, .24), M[f'cont{i}'], r.random() * 3, (r.random(), 'X'))
        b.b(x - .5, x + .5, -6.19, -6.17, .4, .6, M[f'cont{i}'])
    person(s, -5, 4.2, 2.8, seed=41); person(s, 1.3, 4.1, 3.2, seed=42); person(s, 2.2, 4.3, 3.0, seed=43); scr(F, (7.6, 0, 1.75), 3.8, 2, 'bars', math.pi / 2); put('sofa1', F, -5, 7.8, math.pi); put('plant', F, 6.9, 8.6); ws(F, 4.6, 7.0, math.pi, 3, ('bars', 'lines'), True, s)
    b.obj('circ'); s.obj('circ_s', smooth=True)


def room_assess(F):
    b = MB(F); s = MB(F); b.b(-7.9, 7.9, -9, 9.6, 0, .03, M['carpet']); r = random.Random(12)
    b.b(-5.5, 5.5, -3.2, 3.2, .03, .7, M['lac']); b.b(-5.52, 5.52, -3.22, 3.22, .2, .24, M['glowg'])
    Z = lambda x, y: .74 + max(0, 1.25 * math.exp(-((x + 3) / 1.9) ** 2 - ((y + 1.7) / 1.4) ** 2) + .95 * math.exp(-((x - .4) / 1.7) ** 2 - ((y + 2.3) / 1.1) ** 2) + .7 * math.exp(-((x - 4) / 1.5) ** 2 - ((y + 1.9) / 1.2) ** 2) + .05 * math.sin(x * 2.3) * math.cos(y * 3))
    n, k = 90, 54; v = [(-5.4 + 10.8 * i / n, -3.1 + 6.2 * j / k) for j in range(k + 1) for i in range(n + 1)]; g = MB(F); g.add([(x, y, Z(x, y)) for x, y in v], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], M['grass']); g.obj('model_land', smooth=True)
    b.b(-5.4, 5.4, -3.1, 3.1, .7, .75, M['ply'])
    riv = [[-5.4 + 10.8 * i / 40, 1.5 + .55 * math.sin(i / 40 * 6)] for i in range(41)]; b.add([(x, y + d, Z(x, y) + .025) for x, y in riv for d in (-.28, .28)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(40)], M['wglow'])
    for _ in range(420):
        x, y = r.uniform(-5.2, 5.2), r.uniform(-3, 3); z = Z(x, y)
        if z < .95 and r.random() < .8 or (x > 2 and y > 2) or abs(y - 1.5 - .55 * math.sin((x + 5.4) / 10.8 * 6)) < .42: continue
        s.cyl((x, y, z), r.uniform(.05, .09), r.uniform(.16, .28), M[f'leaf{r.randrange(3)}'], 7, .005)
    for i in range(6):
        for j in range(4): b.box((2.3 + i * .42, 2.35 + j * .2, .93), (.36, .17, .015), M['solar'], 0, (.35, 'X'))
    for i in range(26): x, y = r.uniform(-4.6, 1.2), r.choice([-.1, .15, .4, 2.5, 2.75]); q = r.uniform(.12, .5); b.b(x - .08, x + .08, y - .08, y + .08, .74, .8 + q, M['mini'])
    for i, (x, y) in enumerate(((-3.9, -1.6), (-2.6, -2.1), (-.9, -2.2), (.7, -2.3), (3.3, -1.9), (4.6, -1.8))):
        z = Z(x, y); s.cyl((x, y, z), .035, 1.35, M['lac'], 12, .02); s.rod((x, y - .06, z + 1.36), (x, y + .08, z + 1.36), .035, M['lac'], 10); g = MB()
        for q in range(3): a = q * 2.0944; d = Vector((math.cos(a), 0, math.sin(a))); e = Vector((-math.sin(a), 0, math.cos(a))); g.add([d * .02 - e * .02, d * .16 + e * .045, d * .66, d * .16 - e * .02], [(0, 1, 2, 3), (3, 2, 1, 0)], M['lac'])
        g.cyl((0, 0, 0), .03, .03, M['lac'], 10, axis=Vector((0, 1, 0))); o = g.obj(f'blade{i}'); o.matrix_world = F @ Matrix.Translation((x, y + .1, z + 1.36)); anim(o, 'roty', 1.6 + i * .13, i)
    for i, im in enumerate(('land', 'air', 'water')): scr(F, (-5 + i * 5, -8.2, 1.85), 4.4, 2.47, im)
    person(s, -3.5, 4.3, 3.0, seed=51); person(s, -4.5, 4.1, 3.3, seed=52); person(s, 3.6, 4.2, 3.0, seed=53); person(s, 6.3, -.5, 1.6, seed=54); put('sofa3', F, 4.6, 7.8, math.pi); put('plant', F, -6.9, 8.6); ws(F, -4.4, 7.1, math.pi, 1, ('land', 'lines'), True, s)
    b.obj('ass'); s.obj('ass_s', smooth=True)


def floor_b(P9):
    """KEI 층: 방 5개 + 복도"""
    F = fb(0, 0); b = MB(F); s = MB(F); inv = F.inverted(); L = [inv @ Vector((*p, 0)) for p in P9]; n = len(L)
    for i in range(n):
        p, q = L[i], L[(i + 1) % n]; d = (q - p).length
        if d < 1.5: continue
        sw = (p.y + q.y) / 2 > 19; k = .985
        a = math.atan2(q.y - p.y, q.x - p.x); m = (p + q) / 2; h = 1.1 if sw else 3.1
        b.box((m.x, m.y, h / 2), (d, .03, h), M['glassC'], a); b.box((m.x, m.y, h), (d, .06, .05), M['chrome'], a)
        for j in range(int(d / 3) + 1): c = p + (q - p) * j / max(1, int(d / 3)); b.box((c.x, c.y, h / 2), (.06, .08, h), M['lac'], a)
    for i in range(6): x = 1 + 17 * i - (.6 if i == 5 else 0); glasswall(b, x, .8, x, 19.6)
    for i, x in enumerate(ROOMX[:-1]): put('plant', F, x + 8.4, 21.2)
    r = random.Random(77)
    for i in range(11): x = 4 + i * 7.6; y = r.uniform(21.5, 25 if x < 60 else 22.5); person(s, x, y, r.choice([1.57, -1.57, 1.3, -1.8]), seed=60 + i)
    for i, x in enumerate((14, 31, 47, 63)): put(f'sofa{i % 4}', F, x, 26.2 if x < 50 else 23.8, math.pi); put('table', F, x, 24.8 if x < 50 else 22.4)
    b.obj('b_shell'); s.obj('b_people', smooth=True)
    for x, fn in zip(ROOMX, (room_climate, room_air, room_water, room_circular, room_assess)): fn(fb(x))


def shell(F, w, d, name, fl):
    b = MB(F); b.b(-w / 2, w / 2, -d / 2, d / 2, 0, .03, M[fl])
    for x in (-w / 2, w / 2): b.b(x - .015, x + .015, -d / 2, d / 2, 0, 3.0, M['glassC']); b.b(x - .03, x + .03, -d / 2, d / 2, 3.0, 3.06, M['walnut'])
    for x in (-w / 2, w / 2):
        for y in np.linspace(-d / 2, d / 2, 9): b.b(x - .035, x + .035, y - .035, y + .035, 0, 3, M['walnut'])
    b.b(-w / 2, w / 2, d / 2 - .015, d / 2 + .015, 0, 1.1, M['glassC']); b.b(-w / 2, w / 2, d / 2 - .03, d / 2 + .03, 1.1, 1.15, M['chrome'])
    b.b(-w / 2, w / 2, -d / 2 - .1, -d / 2 + .1, 0, 3.6, M['lac']); return b


def floor_c():
    """경제정책동: 통상·산업·노동"""
    F = FC; b = shell(F, 26, 24, 'c', 'carpet2'); s = MB(F); r = random.Random(5)
    scr(F, (0, -11.75, 2.0), 11.5, 3.0, 'trade'); scr(F, (-9.4, -11.75, 1.9), 4.6, 2.5, 'lines'); scr(F, (9.4, -11.75, 1.9), 4.6, 2.5, 'bars')
    b.b(-8, 8, -4, 4, .03, .6, M['navy']); b.b(-8.03, 8.03, -4.03, 4.03, .25, .29, M['glowo']); b.b(-7.8, 7.8, -.6, 3.8, .6, .66, M['sea']); b.b(-7.8, 7.8, -3.8, -.6, .6, .78, M['conc'])
    for i in range(17):
        for j in range(5):
            for k in range(r.randrange(0, 5)): x, y = -7.2 + i * .88, -3.4 + j * .42; b.b(x, x + .76, y, y + .3, .78 + k * .27, 1.04 + k * .27, M[f'cont{r.randrange(5)}'])
    for x in (-5, -1, 3):   # 갠트리 크레인
        for dx in (-.55, .55):
            for y in (-1.25, -.7): b.b(x + dx - .04, x + dx + .04, y - .04, y + .04, .78, 3.0, M['rob'])
        b.b(x - .6, x + .6, -1.3, -.65, 2.95, 3.1, M['rob']); b.b(x - .08, x + .08, -2.0, 1.9, 3.1, 3.24, M['rob']); b.rod((x, -.95, 3.9), (x, 1.8, 3.2), .025, M['chrome'], 6); b.b(x - .05, x + .05, -1.0, -.9, 3.1, 3.95, M['rob']); b.b(x - .3, x + .3, .5, .8, 1.9, 2.05, M['ink']); [b.rod((x + q, .65, 2.0), (x + q, .65, 3.1), .01, M['ink'], 5) for q in (-.2, .2)]
    g = MB(); hull = [(-4.2, -.62), (3.4, -.62), (4.6, 0), (3.4, .62), (-4.2, .62)]; g.prism(hull, 0, .55, M['navy']); g.prism([(x * .99, y * .96) for x, y in hull], .55, .62, M['cont0']); g.b(-3.9, -3.1, -.5, .5, .6, 1.9, M['lac']); g.b(-3.95, -3.05, -.6, .6, 1.6, 1.75, M['ink'])
    for i in range(7):
        for j in range(3):
            for k in range(r.randrange(2, 5)): x, y = -2.7 + i * .82, -.52 + j * .36; g.b(x, x + .76, y, y + .32, .62 + k * .27, .87 + k * .27, M[f'cont{r.randrange(5)}'])
    o = g.obj('ship', .01); o.matrix_world = F @ Matrix.Translation((0, 1.0, .5)); anim(o, 'slide', .5)
    paths = [[(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.4 + h * math.sin(math.pi * t)) for t in np.linspace(0, 1, 40)] for x0, y0, x1, y1, h in [(r.uniform(-7, 7), r.uniform(-3, 3), r.uniform(-7, 7), r.uniform(-3, 3), r.uniform(2, 3.6)) for _ in range(14)]]
    tubes(F, paths, .02, M['flow'], 'trade_flow')
    for i in range(4): ws(F, -10.8 + (i % 2) * 3.1, 6.2 + (i // 2) * 3, math.pi, i, ('trade', 'lines'), i != 2, s); ws(F, 7.6 + (i % 2) * 3.1, 6.2 + (i // 2) * 3, math.pi, i + 1, ('bars', 'lines'), i != 1, s)
    for i, (x, y, a) in enumerate(((-4, 5, 3.1), (-3, 5.2, 3.3), (2.4, 5, 2.9), (9.8, 0, 1.6), (-10, -1, -1.6), (0.2, 7.8, 1.2), (1.1, 8.2, -1.9))): person(s, x, y, a, seed=80 + i)
    put('sofa2', F, -1.8, 10, math.pi); put('sofa0', F, 1.8, 10, math.pi); put('plant', F, -12, 11); put('plant', F, 12, 11); put('plant', F, 12, -10.6); put('plant', F, -12, -10.6)
    b.obj('c_room'); s.obj('c_s', smooth=True)


def floor_d():
    """사회정책동: 보건·복지·청소년·직업교육"""
    F = FD; b = shell(F, 24, 24, 'd', 'oak'); s = MB(F); r = random.Random(15)
    for x in np.arange(-10.4, 11, 2.42): put('shelf', F, x, -11.6)
    scr(F, (0, -11.3, 1.9), 6.4, 2.7, 'people')
    n = 48                                                       # 원형 계단 라운지
    for k in range(4):
        r0, r1, z = 3.6 + k * .95, 3.6 + (k + 1) * .95, .42 * (k + 1); a0, a1 = math.radians(150), math.radians(390)
        for i in range(n):
            u, w = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; q = [(r0 * math.cos(u), r0 * math.sin(u)), (r1 * math.cos(u), r1 * math.sin(u)), (r1 * math.cos(w), r1 * math.sin(w)), (r0 * math.cos(w), r0 * math.sin(w))]
            q = [(x, y - .5) for x, y in q]; b.add([(*p, h) for h in (0, z) for p in q], [(4, 5, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1), (2, 6, 7, 3)], M['ply' if k % 2 else 'ply2'])
        for i in range(13):
            if r.random() < .35: continue
            a = math.radians(158 + i * 17.5); q = (r0 + r1) / 2; x, y = q * math.cos(a), q * math.sin(a) - .5
            s.lathe((x, y, z), [(.01, 0), (.27, .02), (.29, .07), (.2, .12), (.01, .13)], M[f'fab{r.randrange(1, 7)}'], 20)
            if r.random() < .55: person(s, x, y, a + math.pi / 2, True, 100 + k * 20 + i, z=z - .36, k=r.choice([1, 1, .82, .7]))
    b.cyl((0, -.5, .03), 3.2, .02, M['carpet3'], 60); s.lathe((0, -.5, 4.2), [(3.0, 0), (3.0, .16), (3.14, .16), (3.14, 0), (3.0, 0)], M['gloww'], 96)
    s.cyl((0, -.5, 0), .8, .45, M['lac'], 40, .95); tr = X.treeproto('d_tree', M['leaf0'], 1500, 4.6, 1.5, .15, 77); tr.matrix_world = F @ Matrix.Translation((0, -.5, .35))
    for i, a in enumerate((.6, 1.5, 2.5)): person(s, 2.2 * math.cos(a), 2.2 * math.sin(a), a + 1.2, seed=140 + i, k=(1, .8, .66)[i])
    for i, (x, y) in enumerate(((-9, 6), (-9.4, 9.4), (9, 6), (9.4, 9.4))):
        put('table', F, x, y); [put(f'chair{(i + q) % 4}', F, x + 1.0 * math.cos(q * 2.09), y + 1.0 * math.sin(q * 2.09), q * 2.09 + 1.57) for q in range(3)]; [person(s, x + 1.0 * math.cos(q * 2.09), y + 1.0 * math.sin(q * 2.09), q * 2.09 + 1.57, True, 150 + i * 3 + q, k=(1, .9, .8)[q]) for q in range(2)]
    for i, (x, y, a) in enumerate(((-3, 8.6, 1.7), (-2.2, 9, 1.4), (4, 9.5, -1.2))): person(s, x, y, a, seed=170 + i, k=(1, .72, 1)[i])
    put('plant', F, -11, 11); put('plant', F, 11, 11); put('sofa2', F, 0, 10.8, math.pi); b.obj('d_room'); s.obj('d_s', smooth=True)


def lobby():
    """연구지원동 로비: 높은 아트리움, 격자 유리, 천창 (정림건축 준공 사진의 분위기 참고)"""
    F = FA; b = MB(F); s = MB(F); r = random.Random(25)   # x -14..14, y -8.5(유리)..8.5(안쪽)
    b.b(-14, 14, -8.8, 8.4, 0, .03, M['terr'])
    for x in np.arange(-14, 14.1, 3.5): b.b(x - .02, x + .02, -8.8, 8.4, .03, .034, M['chrome'])
    b.b(-14, 14, 8.2, 8.4, 0, 10.7, M['walnut'])
    for k in range(4):
        for x in np.arange(-12.4, 13, 2.45): put('shelf', F, x, 7.95, math.pi, .05 + k * 2.6)
    for z in (5.2,): b.b(-14, 14, 5.6, 8.2, z - .16, z, M['lac']); b.b(-14, 14, 5.6, 5.63, z, z + 1.05, M['glassC']); b.b(-14, 14, 5.57, 5.66, z + 1.05, z + 1.1, M['chrome'])
    for x in (-10.5, -3.5, 3.5, 10.5): s.cyl((x, 3.6, 0), .42, 10.7, M['lac'], 40); s.cyl((x, 3.6, 0), .5, .12, M['chrome'], 40)
    for x in np.arange(-13, 13.1, 2.0): b.b(x - .12, x + .12, -8.4, 5.4, 9.6, 10.6, M['lac'])
    for x in np.arange(-12, 13, 4): b.b(x - .5, x + .5, -7.5, 4.5, 10.55, 10.6, M['gloww'])
    b.b(-3.6, 3.6, 3.9, 4.9, 0, 1.05, M['walnut']); b.b(-3.75, 3.75, 3.75, 5.0, 1.05, 1.12, M['lac']); b.b(-3.6, 3.6, 3.88, 3.9, .1, .16, M['gloww'])
    person(s, -1.4, 5.3, math.pi, seed=201); person(s, 1.3, 5.3, math.pi, seed=202)
    for x in (-9, 8.4):
        for i in range(2): put('sofa0', F, x - 1.2 + i * 2.5, .9, math.pi); put('sofa0', F, x - 1.2 + i * 2.5, -1.7, 0)
        put('table', F, x - 1.1, -.4); put('table', F, x + 1.3, -.4); person(s, x - 1.6, -1.6, 0, True, 210 + int(x)); person(s, x + 1.7, .8, math.pi, True, 220 + int(x))
    for i in range(7): put('pend', F, -9 + i * 3, 2.0, z=5.6 + (i % 3) * .7, s=1.7)
    for i in range(12): person(s, r.uniform(-12, 12), r.uniform(-6.5, 2.5), r.random() * 6.28, seed=230 + i)
    for i in range(6): person(s, -11 + i * 4.3, 6.6, r.choice([1.57, -1.57, 3.14]), seed=250 + i, z=5.2)
    for x in (-13, -5.6, 5.6, 13): put('plant', F, x, 3.2, s=1.35)
    b.obj('lobby'); s.obj('lobby_s', smooth=True)


def build(keys=None, lobby_=True):
    """keys: 내부를 넣을 기관(기본: 만들어진 것 전부)"""
    import real, inst as Q
    mats(); protos(); real.mats()
    for k in (Q.ready() if keys is None else keys): R = Q.room(k); real.common(R, sum(map(ord, k))); Q.module(k).build(R)
    if lobby_: lobby()


def animate(t):
    """t: 초"""
    M['flow'].node_tree.nodes['TIME'].outputs[0].default_value = t * .55
    for name, (k, B, a) in ANIM.items():
        o = bpy.data.objects[name]
        if k == 'rotz': o.matrix_world = B @ Matrix.Rotation(a[1] + a[0] * t, 4, 'Z')
        elif k == 'roty': o.matrix_world = B @ Matrix.Rotation(a[1] + a[0] * t, 4, 'Y')
        elif k == 'arm': o.matrix_world = B @ Matrix.Rotation((math.pi if a[0] > 2 and a[0] < 3 else 0) + .55 * math.sin(t * 1.1 + a[0]), 4, 'Z')
        elif k == 'loop': x, y, r = loop_pos(a[0] + t * .022); o.matrix_world = B @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, 'Z')
        elif k == 'fn': o.matrix_world = B @ a[0](t)
        elif k == 'slide': o.matrix_world = B @ Matrix.Translation((a[0] * math.sin(t * .25), 0, 0))
