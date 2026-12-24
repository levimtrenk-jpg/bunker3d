# hanging shirts: real cloth dropped on a hanger, once; the film only reads garments.npz.   python3 garsim.py OUT.npz
import sys, os; D1 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D1 + '/../pigeon')
from kit import *; from robesim import loft, remesh, cutv, cloth, group, arr, collide, mk, apply
from scipy.interpolate import PchipInterpolator as Pc
KIND = dict(tee=dict(L=.68, w=.245, sl=.22, sa=40, sr=.082), long=dict(L=.70, w=.245, sl=.56, sa=48, sr=.066), dress=dict(L=1.02, w=.235, sl=.16, sa=36, sr=.070), loose=dict(L=.74, w=.275, sl=.26, sa=42, sr=.092))
def make(L, w, sl, sa, sr, seed):
    """z=0 is the shoulder point of the hanger; the neck sits a little above"""
    g = np.random.default_rng(seed); z = np.linspace(-L, .045, 50); zz = np.array([-L, -L * .6, -.24, -.12, -.05, 0, .045]); fl = 1.12 if L > .9 else 1.02
    rx = Pc(zz, np.array([w * fl, w, w * .97, w * .96, w * .90, w * .62, .085]))(z); ry = Pc(zz, np.array([.040 * fl, .034, .032, .030, .028, .024, .050]))(z); P = [loft(np.stack([0 * z, 0 * z, z], -1), rx, ry, 72)]
    for s in (-1, 1):
        a = math.radians(sa); p0 = V(s * w * .72, 0, -.045); d = V(s * math.cos(a), 0, -math.sin(a)); u = np.linspace(0, sl + .05, 24); P.append(loft(p0 + u[:, None] * d, np.interp(u, [0, .1, sl + .05], [sr * .8, sr, sr * .92]), np.interp(u, [0, .1, sl + .05], [.024, .026, .026]), 36))
    v, f, n = [], [], 0
    for a, b in P: v.append(a); f += [tuple(i + n for i in q) for q in b]; n += len(a)
    o = remesh(np.vstack(v), f, .0105)
    def keep(c):
        for s in (-1, 1):
            a = math.radians(sa); d = V(s * math.cos(a), 0, -math.sin(a)); p = V(s * w * .72, 0, -.045) + d * sl
            if (c - p) @ d > 0 and c[0] * s > w * fl + .012: return False          # only the sleeve is cut, never the side of the body
        return -L + .012 < c[2] < .032 - .035 * math.exp(-(c[0] / .05) ** 2) * (c[1] < 0)          # scooped front of the neck
    cutv(o, keep); v0 = arr(o); hx = np.abs(v0[:, 0]); top = v0[:, 2] > np.interp(hx, [0, .06, .19, .24], [.02, .012, -.030, -.055]); pin = (top & (hx < .205)).astype(float)
    # a hanger inside carries it; small random push so no two hang alike
    t = np.linspace(-1, 1, 30); hv, hf = tube(np.stack([.200 * t, 0 * t, .006 - .052 * np.abs(t) ** 1.4], -1), .008, 10); c = mk('hang', hv, hf.tolist()); collide(c, .003)
    wd = D.objects.new('w', None); link(wd); wd.location = (g.normal() * .3, 1.2 * (1 if seed % 2 else -1), -.4); wd.rotation_euler = (math.radians(90 if seed % 2 else -90), 0, 0); bpy.context.view_layer.update()
    with bpy.context.temp_override(object=wd, active_object=wd): 
        bpy.context.view_layer.objects.active = wd; bpy.ops.object.forcefield_toggle(); wd.field.type = 'WIND'; wd.field.strength = g.uniform(1.5, 4); wd.field.noise = 2.0; wd.field.seed = seed
    cloth(o, 42, .22, None, group(o, 'pin', pin), mass=.16, damp=1.6, q=5); m = o.modifiers.new('sm', 'SMOOTH'); m.iterations = 2; m.factor = .4; apply(o); r = arr(o); F = [tuple(p.vertices) for p in o.data.polygons]; D.objects.remove(o); D.objects.remove(c); D.objects.remove(wd); return v0, r, F
if __name__ == '__main__':
    begin(300, 16, .1, 0, None); q = {}; i = 0
    for k, a in KIND.items():
        if len(sys.argv) > 2 and k != sys.argv[2]: i += 1; continue
        for s in range(2 if k != 'dress' else 1): r, v, f = make(**a, seed=i * 3 + s + 1); q[f'{k}{s}_v'] = v.astype(np.float32); q[f'{k}{s}_r'] = r.astype(np.float32); q[f'{k}{s}_f'] = np.array([p + (-1,) * (4 - len(p)) for p in f], np.int32); print(k, s, v.shape, v.min(0).round(3), v.max(0).round(3), flush=True)
        i += 1
    np.savez_compressed(sys.argv[1], **q)
