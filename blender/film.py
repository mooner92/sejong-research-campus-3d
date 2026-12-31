"""영상 연출: 시간(초) → 카메라·햇빛·층 열림. 사용: python film.py <출력> still t1,t2.. | seq 시작 간격 끝"""
import sys, time, json, os
sys.path.insert(0, '/srv/campus/blender')
from lib import *
import world, exterior as X, interior as I
FPS = 24
Bp = lambda x, y, z: I.P((x, y, z), I.fb(0, 0))
Cp = lambda x, y, z: I.P((x, y, z), I.FC)
Dp = lambda x, y, z: I.P((x, y, z), I.FD)
Ap = lambda x, y, z: I.P((x, y, z), I.FA)
S = lambda s, t, z: (*st(s, t), z)
R = I.ROOMX
# (초, 카메라, 바라보는 점, 렌즈)
K = [
    (0, (-1050, 1150, 470), (-150, 160, 60), 30), (3.5, (-640, 740, 250), (-40, 30, 25), 30), (7, S(-150, 74, 48), S(40, 54, 24), 28),
    (10, S(-52, 72, 13), S(60, 54, 19), 24), (12.5, S(0, 54, 11), S(90, 52, 18), 23), (15, S(30, 52, 40), S(110, 56, 6), 24),
    (18, S(-30, -10, 125), S(72, 52, 6), 27), (21, S(-60, 110, 105), S(64, 62, 12), 29),
    (24, Bp(18, 92, 34), Bp(34, 10, 4), 30), (26.5, Bp(4, 50, 20), Bp(26, 10, 0), 27),
    (29, Bp(R[0] + 1, 25, 6.4), Bp(R[0], 8.5, 2.2), 24), (32, Bp(R[0] + 4.2, 19.5, 3.3), Bp(R[0] - .8, 9.3, 2.7), 24),
    (34.5, Bp(R[1] - 3, 24, 6), Bp(R[1], 9.5, 1.3), 24), (37, Bp(R[1] + 4.2, 17.6, 2.9), Bp(R[1] - .5, 9.8, 1.7), 24),
    (39.5, Bp(R[2] - 2.5, 24, 6.2), Bp(R[2], 9.5, .9), 24), (42, Bp(R[2] + 3.6, 17.6, 3.6), Bp(R[2] - .8, 9, .9), 24),
    (44.5, Bp(R[3] - 2.5, 23.5, 6), Bp(R[3], 9.5, .9), 24), (47, Bp(R[3] + 4, 17.4, 3.2), Bp(R[3] - .6, 9.8, 1.0), 24),
    (49.5, Bp(R[4] - 3, 23, 6), Bp(R[4], 9, 1.0), 24), (52, Bp(R[4] + 2.6, 17, 2.9), Bp(R[4] - .8, 7.6, 1.2), 24),
    (55, S(38, 44, 78), S(116, 22, 28), 26), (57.5, Cp(6, 34, 14), Cp(0, 0, 0), 26), (60, Cp(5, 16.5, 5.6), Cp(0, -1, .9), 23), (62.5, Cp(-4.5, 11.5, 3.8), Cp(.5, -2.5, 1.4), 23),
    (65.5, S(70, 74, 60), S(116, 100, 29), 26), (68, Dp(5, 20, 8.5), Dp(0, -1, .6), 23), (70.5, Dp(-3.5, 11.5, 3.9), Dp(.4, -2, 1.3), 23),
    (73.5, S(20, 62, 22), S(56, 24, 7), 24), (76, Ap(6, -14, 4.4), Ap(0, 3, 4.0), 22), (79, Ap(4.5, -4.8, 2.6), Ap(-3.5, 6, 3.8), 21),
    (81.2, Ap(-1, -12, 7), Ap(-2, 4, 5), 23), (84, S(-60, 78, 60), S(60, 52, 18), 26), (87.5, S(-330, 150, 210), S(40, 20, 0), 28), (91, S(-520, -120, 430), S(60, -260, 0), 28),
]
END = 91.
KT = np.array([k[0] for k in K]); KV = np.array([[*k[1], *k[2], k[3]] for k in K], float)


def spline(t):
    """비균일 Catmull-Rom(Hermite), 과도한 튐 방지를 위해 접선 축소"""
    i = int(np.clip(np.searchsorted(KT, t, 'right') - 1, 0, len(KT) - 2)); h = KT[i + 1] - KT[i]; u = (t - KT[i]) / h

    def tan(j):
        if j == 0 or j == len(KT) - 1: return np.zeros(7)
        a, b = KT[j] - KT[j - 1], KT[j + 1] - KT[j]; d0, d1 = (KV[j] - KV[j - 1]) / a, (KV[j + 1] - KV[j]) / b; m = (d0 * b + d1 * a) / (a + b)
        for sl in (slice(0, 3), slice(3, 6)):
            lim = 2.2 * min(np.linalg.norm(d0[sl]), np.linalg.norm(d1[sl])); n = np.linalg.norm(m[sl])
            if n > lim: m[sl] *= lim / (n + 1e-9)
        return m
    p0, p1, m0, m1 = KV[i], KV[i + 1], tan(i) * h, tan(i + 1) * h
    return (2 * u**3 - 3 * u**2 + 1) * p0 + (u**3 - 2 * u**2 + u) * m0 + (-2 * u**3 + 3 * u**2) * p1 + (u**3 - u**2) * m1


sm = lambda t, a, b: (lambda x: x * x * x * (x * (x * 6 - 15) + 10))(min(max((t - a) / (b - a), 0), 1))
lerp = lambda t, ks: float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))
OPENT = {'B': (22.2, 27.6, 53.2, 57.5), 'C': (55.2, 59.2, 63.2, 67), 'D': (63.8, 67.6, 71.4, 75)}


def state(t):
    v = spline(t); fs = lerp(t, [(26, 6), (28.5, .3), (53, .3), (54, 6), (57, 6), (59.5, .3), (63, .3), (64, 6), (66.5, 6), (68, .3), (71, .3), (72.5, 6), (74, 6), (76, .5), (79.5, .5), (81, 6)]); world.aim(v[:3], v[3:6], v[6], fs if fs < 5.9 else None)
    el = lerp(t, [(0, 8), (7, 17), (14, 30), (22, 42), (54, 42), (72, 30), (79, 13), (84, 4), (87.5, -1), (91, -2.5)]); az = lerp(t, [(0, 92), (7, 100), (12, 150), (20, 212), (72, 240), (84, 262), (91, 268)]); night = .85 * sm(t, 80.5, 87)
    world.tod(el, az, night)
    for k, (a, b, c, d) in OPENT.items():
        o_ = X.OPEN[k]; hide = b <= t <= c
        for ob in bpy.data.collections['T_' + k].objects:
            f = ob.get('floor', 0)
            if f <= o_: continue
            i = f - o_; n = 13 - o_                      # 위층부터 차례로 들려 올라감
            up = sm(t, a + (n - i) * .22, b - .35 + (n - i) * .06); dn = sm(t, c + (i - 1) * .12, d - (n - i) * .1); e = up * (1 - dn)
            ob.location.z = e * (75 + i * 16); ob.hide_render = hide
    I.animate(t)


ANCH = {'A': S(33, 0, 56), 'B': (-20, 92, 58), 'C': (6, -69, 58), 'D': (86, 25, 58)}


def project():
    import bpy_extras; sc = bpy.context.scene; out = {}
    for k, p in list(ANCH.items()) + [(s['id'], (*s['center'], s.get('z', 0) + s['floors'] * 4 + 10)) for s in SITES]:
        q = bpy_extras.object_utils.world_to_camera_view(sc, sc.camera, Vector(p)); out[k] = [round(q.x, 4), round(1 - q.y, 4), round(q.z, 1)]
    return out


def main():
    global SITES
    out, mode, arg = sys.argv[1:4]; res = os.environ.get('RES', '1920x1080').split('x'); spp = int(os.environ.get('SPP', 96)); os.makedirs(out, exist_ok=True)
    import area; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); world.setup(); area.build(); SITES = [s for s in area.SITES if s['id'] != 'SNRC']; world.haze(); world.engine(tuple(map(int, res)), spp); print('build', round(time.time() - t0, 1), flush=True)
    sc = bpy.context.scene
    if mode == 'still': fr = [(f't{float(x):05.1f}', float(x)) for x in arg.split(',')]
    elif mode == 'proj':
        r = []
        for f in range(int(END * FPS)): state(f / FPS); bpy.context.view_layer.update(); r.append(project())
        json.dump(r, open(out + '/proj.json', 'w')); return
    else: a, st_, b = map(int, arg.split(',')); fr = [(f'f{f:05d}', f / FPS) for f in range(a, min(b, int(END * FPS)), st_)]
    for n, t in fr:
        p = f'{out}/{n}.jpg'
        if os.path.exists(p): continue
        t1 = time.time(); state(t); sc.render.filepath = p + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.jpg', p); print(n, round(time.time() - t1, 1), flush=True)


if __name__ == '__main__': main()
