# "stranded on an island": key stills.  usage: python3 scene.py OUT.png SHOT WIDTH SAMPLES     SHOT = a b c d
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
sys.path[:0] = [R + '/pigeon', R + '/angler', R + '/humans', R + '/dandruff', R + '/crust']
import numpy as np, bpy
from mathutils import Vector, Matrix
import look
look.reset()
from kit import *
import hload, hmotion, hface, hacts
LIB = os.environ.get('HLIB', '/tmp/hlib'); MOC = R + '/humans/mocap/'
G = np.random.default_rng

# ---------- ground ----------
def hgt(x, y):
    """the island: a low sandy dome, beach falling under the water at radius about 11 m"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.sqrt((x / 1.15) ** 2 + y ** 2) * (1 + .10 * fb(x * .16, y * .16, 3))
    z = 1.15 * (1 - ss(r, 1.0, 12.5)) - .28 - 1.6 * ss(r, 11.0, 17)
    flat = 1 - ss(np.sqrt(x ** 2 + (y + 6.5) ** 2), 1.5, 4.5)            # a level patch of beach where the story happens
    z = z * (1 - flat) + .22 * flat
    return z + .035 * fb(x * 1.3, y * 1.3, 4) * ss(z, -.1, .15)
def sandmat():
    m, n = look.new('sand'); P = n('ShaderNodeNewGeometry').outputs['Position']
    s = n('ShaderNodeSeparateXYZ'); n.link(P, s.inputs[0]); wet = n.ramp(n.m('ADD', s.outputs[2], n.m('MULTIPLY', n.noise(P, 1.4, 3), .10)), .17, .05)
    c = n.mix(n.ramp(n.noise(P, .55, 5, .6), .35, .65), (.62, .45, .24), (.48, .33, .17))
    c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(P, 240, 2), .56, .68), .8), c, (.16, .10, .055))
    c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(P, 310, 2), .60, .72), .8), c, (.92, .82, .62))
    c = n.mix(wet, c, n.mix(1.0, c, (.42, .38, .34), blend='MULTIPLY'))
    b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .25}); n.link(c, b.inputs['Base Color']); n.link(n.mix(wet, .95, .32, 'FLOAT'), b.inputs['Roughness'])
    mp = n('ShaderNodeMapping', i={'Scale': (1, 3.4, 1)}); n.link(P, mp.inputs[0])
    h = n.m('ADD', n.m('MULTIPLY', n.noise(P, 110, 4, .65), .35), n.m('ADD', n.m('MULTIPLY', n.noise(mp.outputs[0], 3.2, 3, .5, 1.2), 1.6), n.noise(P, 14, 4, .6)))
    q = n('ShaderNodeBump', i={'Strength': .75, 'Distance': .035}); n.link(h, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
def ground(prints=()):
    n = 720; u = np.linspace(-1, 1, n); w = np.sign(u) * (np.abs(u) ** 1.9) * 20     # fine near the story, coarse far away
    X, Y = np.meshgrid(w, w); Y = Y - 0; Z = hgt(X, Y)
    for px, py, a in prints:                                                             # footprints pressed into the sand
        c, s_ = math.cos(a), math.sin(a); dx, dy = X - px, Y - py; l = dx * c + dy * s_; t = -dx * s_ + dy * c; d = (l / .13) ** 2 + (t / .06) ** 2
        Z = Z - .022 * np.exp(-d * d) + .006 * np.exp(-((np.sqrt(d) - 1.35) ** 2) * 8)
    v = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; i = np.arange(n * n).reshape(n, n)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); sandmat(); poly('ground', v, f, 'sand')

# ---------- sea ----------
def watermat(name='sea'):
    m, n = look.new(name); geo = n('ShaderNodeNewGeometry'); P = geo.outputs['Position']
    s = n('ShaderNodeSeparateXYZ'); n.link(P, s.inputs[0])
    r = n.m('SQRT', n.m('ADD', n.m('POWER', n.m('DIVIDE', s.outputs[0], 1.15), 2), n.m('POWER', s.outputs[1], 2)))
    r = n.m('MULTIPLY', r, n.m('ADD', 1.0, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(P, .16, 3), .5), .2)))
    shallow = n.ramp(r, 19, 10.5); col = n.mix(shallow, (.004, .050, .105), (.015, .30, .30))
    foam_at = n.attr('foam'); lace = n.ramp(n.noise(P, 5.5, 6, .72, .8), .44, .62)
    shore = n.m('MULTIPLY', n.m('MULTIPLY', n.ramp(r, 11.75, 11.15), n.ramp(r, 9.8, 10.6)), lace); band = n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', r, 13.6)), .55, .05), n.ramp(n.noise(P, 3.0, 6, .7, 1.5), .52, .66))
    foam = n.m('MAXIMUM', n.m('MAXIMUM', shore, band), n.m('MULTIPLY', n.ramp(foam_at, .25, .9), lace), clamp=True)
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .07, 'IOR': 1.33, 'Transmission Weight': .0}); n.link(col, b.inputs['Base Color'])
    q = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .05}); n.link(n.m('ADD', n.noise(P, 3.5, 4, .6), n.m('MULTIPLY', n.noise(P, 14, 3), .3)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    tr = n('ShaderNodeBsdfTransparent', i={'Color': (.55, .93, .90, 1)}); clear = n.m('MULTIPLY', n.ramp(r, 15.0, 11.0), .82); x = n('ShaderNodeMixShader'); n.link(clear, x.inputs[0]); n.link(b.outputs[0], x.inputs[1]); n.link(tr.outputs[0], x.inputs[2])
    fb_ = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.86, .90, .90, 1), 'Roughness': .75}); y = n('ShaderNodeMixShader'); n.link(foam, y.inputs[0]); n.link(x.outputs[0], y.inputs[1]); n.link(fb_.outputs[0], y.inputs[2]); out(n, y.outputs[0], False)
def sea(t=2.0, res=14):
    watermat(); me = bpy.data.meshes.new('sea'); o = link(bpy.data.objects.new('sea', me))
    m = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.resolution = res; m.viewport_resolution = res; m.spatial_size = 60; m.size = 1.0
    m.repeat_x = 5; m.repeat_y = 5; m.wave_scale = .55; m.wave_scale_min = .05; m.choppiness = 1.1; m.wind_velocity = 9; m.wave_alignment = .6; m.random_seed = 4; m.time = t
    m.use_foam = True; m.foam_coverage = -.08; m.foam_layer_name = 'foam'
    o.location = (-150, -150, 0); me.materials.append(M['sea'])
    far = 900; poly('seafar', [(-far, -far, -.35), (far, -far, -.35), (far, far, -.35), (-far, far, -.35)], np.array([[0, 1, 2, 3]]), 'sea', False)

# ---------- plants, rocks, props ----------
def mats():
    plain('trunk', (.20, .12, .065), .9, (.09, .055, .03), 26, 1.0, .02, haze=False, dirt=(.30, .23, .15), dk=.6, dsc=9)
    m, n = look.new('leaf'); P = n('ShaderNodeNewGeometry').outputs['Position']; c = n.mix(n.ramp(n.noise(P, 2.5, 4, .6), .35, .65), (.028, .14, .012), (.11, .27, .022)); c = n.mix(n.ramp(n.noise(P, 1.1, 3), .60, .72), c, (.36, .28, .04))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .55, 'Specular IOR Level': .3}); n.link(c, b.inputs['Base Color']); tl = n('ShaderNodeBsdfTranslucent'); n.link(c, tl.inputs['Color']); x = n('ShaderNodeMixShader', i={0: .32}); n.link(b.outputs[0], x.inputs[1]); n.link(tl.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
    plain('rock', (.17, .14, .11), .9, (.07, .06, .05), 5, 1.0, .05, haze=False, dirt=(.34, .27, .17), dk=.5, dsc=2.5)
    plain('shell', (.82, .66, .50), .55, (.55, .36, .26), 60, .5, .003, haze=False)
    plain('coco', (.13, .065, .025), .9, (.06, .03, .012), 120, 1.0, .004, haze=False)
    plain('wood', (.26, .16, .085), .85, (.12, .07, .035), 14, 1.0, .006, haze=False, dirt=(.42, .34, .24), dk=.5, dsc=5)
    plain('rope', (.48, .36, .18), .95, (.28, .20, .09), 300, 1.0, .002, haze=False)
    plain('tin', (.30, .31, .32), .45, (.16, .15, .14), 30, .5, .001, metal=.9, haze=False, dirt=(.22, .10, .04), dk=.7, dsc=12)
    plain('bucket', (.03, .20, .52), .48, (.02, .13, .36), 18, .4, .001, haze=False, dirt=(.35, .27, .17), dk=.6, dsc=7)
    plain('csand', (.60, .43, .22), .95, (.34, .22, .10), 180, 1.0, .006, haze=False)
    plain('fsand', (.82, .70, .46), .95, (.62, .50, .30), 380, 1.0, .004, haze=False)
    plain('pebble', (.34, .30, .26), .7, (.14, .12, .11), 40, .8, .003, haze=False)
    plain('black', (.012, .010, .009), .9, haze=False)
    emit('flame', (1.0, .28, .015), 3.2); emit('flame2', (1.0, .62, .10), 5.0); emit('ember', (1.0, .14, .01), 6)
def rock(c, r, seed, sq=.62, mat='rock', sub=4):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); v = np.array([q.co for q in bm.verts]); f = [[q.index for q in p.verts] for p in bm.faces]; bm.free()
    v = v * (1 + .30 * fb3(v * 1.4 + seed * 7.3, 4)[:, None] + .07 * fb3(v * 7 + seed, 3)[:, None]) * np.array((1, 1, sq)) * r
    return poly('rk', v + np.array(c), f, mat, False)
def tube(pts, rad, k=10):
    pts = np.asarray(pts, float); rad = np.broadcast_to(rad, len(pts)); n = len(pts); V_, F = [], []
    for i in range(n):
        d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a)
        for j in range(k): t = 2 * math.pi * j / k; V_.append(pts[i] + rad[i] * (math.cos(t) * a + math.sin(t) * b))
    for i in range(n - 1):
        for j in range(k): F.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
    F.append(tuple(range(k))[::-1]); F.append(tuple((n - 1) * k + j for j in range(k)))
    return np.array(V_), F
def pipe_(name, pts, rad, mat, k=10, smooth=True):
    v, f = tube(pts, rad, k); return poly(name, v, f, mat, smooth)
def frond(base, az, length, droop, seed):
    g = G(seed); u = np.linspace(0, 1, 40); d = np.array((math.cos(az), math.sin(az), 0))
    P = np.array(base) + d * (u * length)[:, None] + np.c_[0 * u, 0 * u, length * (.55 * u - droop * u * u)]
    pipe_('rib', P, .028 * (1 - .85 * u), 'leaf', 6)
    V_, F = [], []; side = np.array((-d[1], d[0], 0))
    for i in range(2, 39):
        L = length * .30 * math.sin(math.pi * min(1, u[i] * .92 + .05)) ** .7
        for s in (-1, 1):
            tip = P[i] + side * s * L * .9 + d * L * .55 + np.array((0, 0, -L * g.uniform(.25, .6)))
            mid = (P[i] + tip) / 2 + np.array((0, 0, .05 * L)); w = d * .030
            k = len(V_); V_ += [P[i] - w * .5, P[i] + w * .5, mid + w, mid - w, tip]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    poly('leaves', np.array(V_), F, 'leaf', False)
def palm(x, y, h, lean, az, seed):
    g = G(seed); base = np.array((x, y, float(hgt(x, y)) - .15)); u = np.linspace(0, 1, 60); d = np.array((math.cos(az), math.sin(az), 0))
    P = base + np.c_[0 * u, 0 * u, u * h] + d * (lean * u ** 2)[:, None]
    rad = (.19 - .09 * u) * (1 + .09 * (np.sin(u * h * 34) > .55))
    pipe_('trunk', P, rad, 'trunk', 16, False); top = P[-1]
    for i in range(11):
        a = 2 * math.pi * i / 11 + g.uniform(-.2, .2); frond(top, a, g.uniform(1.7, 2.3), g.uniform(.55, 1.05), seed * 31 + i)
    for i in range(5): rock(top + (math.cos(i * 1.3) * .14, math.sin(i * 1.3) * .14, -.14), .10, i, .95, 'coco', 3)
def clutter(seed=5):
    g = G(seed)
    for i in range(900):
        a = g.uniform(0, 6.28); r = g.uniform(1.0, 11.0); x, y = r * math.cos(a) * 1.15, r * math.sin(a)
        rock((x, y, float(hgt(x, y))), g.uniform(.008, .030), i, .5, 'shell' if g.random() < .25 else 'pebble', 1)
    for x, y, r in ((-5.5, -1.0, .75), (-4.6, -1.8, .40), (5.8, .5, .95), (6.4, -.9, .45), (3.2, 4.8, .7), (-2.0, 6.0, .9), (-7.5, -6.0, .5), (8.0, -5.0, .6)):
        rock((x, y, float(hgt(x, y)) + r * .15), r, int(abs(x * 13 + y)), .66)
    for i in range(260):                                  # beach grass tufts under the palms
        cx, cy = ((-2.6, 1.0), (2.4, 2.2), (.2, 3.4))[i % 3]; x, y = cx + g.normal() * 1.1, cy + g.normal() * .9; z = float(hgt(x, y))
        a = g.uniform(0, 6.28); L = g.uniform(.15, .42); u = np.linspace(0, 1, 6)
        P = np.array((x, y, z)) + np.c_[math.cos(a) * L * .7 * u * u, math.sin(a) * L * .7 * u * u, L * (u - .35 * u * u)]
        pipe_('grass', P, .006 * (1 - .9 * u), 'leaf', 4)
def raft(c, yaw, tilt=(0, 0), broken=True):
    g = G(8); Mx = Matrix.Translation(Vector(c)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y')
    O = []
    for i in range(6):
        y = (i - 2.5) * .19; L = g.uniform(1.5, 1.95); O.append(pipe_('log', [(-L / 2, y, 0), (0, y + g.uniform(-.02, .02), .005), (L / 2, y, 0)], .088, 'wood', 14))
    for x in (-.55, .55): O.append(pipe_('tie', [(x, -.60, .085), (x, 0, .115), (x, .60, .085)], .032, 'wood', 10))
    for x in (-.55, .55):
        for y in (-.47, -.09, .28): O.append(pipe_('rp', [(x + .05 * math.cos(a), y + .02 * math.sin(a * 2), .10 + .06 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)], .009, 'rope', 6))
    for o in O: o.matrix_world = Mx
def droplets(c, spread, n, up, seed, r=(.006, .022)):
    g = G(seed); m, q = look.new('drop') if 'drop' not in M else (M['drop'], None)
    if q: b = q('ShaderNodeBsdfPrincipled', i={'Base Color': (.85, .95, 1, 1), 'Roughness': .02, 'IOR': 1.33, 'Transmission Weight': .9}); out(q, b.outputs[0], False)
    for i in range(n):
        p = np.array(c) + g.normal(size=3) * spread + (0, 0, abs(g.normal()) * up); rock(p, g.uniform(*r), i, 1.5, 'drop', 1)

# ---------- people ----------
def person(name, loc, yaw, clip='82_08', frame=30, suffix=None, seed=1):
    rig = hload.load_character(name, LIB, location=loc, yaw=yaw, suffix=suffix)
    hmotion.apply_bvh(rig, MOC + clip + '.bvh', frame_start=1, src_start=frame, src_end=frame, in_place=True)
    if name == 'pal': repaint(rig)
    bpy.context.view_layer.update(); return rig
def repaint(rig):
    """the friend's suit carries a printed logo and stripes: paint them out and turn the shirt terracotta"""
    for o in rig.children_recursive:
        if 'casualsuit02' not in o.name: continue
        for ms in o.material_slots:
            for nd in ms.material.node_tree.nodes:
                if nd.type != 'TEX_IMAGE' or not nd.image or nd.image.colorspace_settings.name == 'Non-Color': continue
                im = nd.image; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)
                r, g_, b = a[:, 0], a[:, 1], a[:, 2]; mx = np.maximum(np.maximum(r, g_), b); mn = np.minimum(np.minimum(r, g_), b); sat = (mx - mn) / (mx + 1e-6)
                orange = (r > .35) & (r > g_ * 1.15) & (g_ > b * 1.1) & (sat > .4)
                shirt = ((b > r * 1.7) & (sat > .55) & (b > .28)) | orange | ((mx > .55) & (sat < .25))
                lum = np.where(orange | (sat < .25), .42, mx)
                a[shirt, :3] = (lum[shirt, None] * np.array((.95, .42, .24), np.float32))
                new = bpy.data.images.new(im.name + '_p', im.size[0], im.size[1], alpha=True); new.pixels.foreach_set(a.ravel()); new.pack(); nd.image = new
def plant(rig, x, y, z=None):
    """stand the posed character so its lowest point rests on the sand"""
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); zs = []
    for o in rig.children_recursive:
        if o.type == 'MESH' and (o.name.endswith('.body') or 'shoes' in o.name):
            ev = o.evaluated_get(dg); me = ev.to_mesh(); a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); Mw = np.array(ev.matrix_world); zs.append((a @ Mw[:3, :3].T + Mw[:3, 3])[:, 2].min()); ev.to_mesh_clear()
    g = float(hgt(x, y)) if z is None else z; rig.location.z += g - min(zs) - .012; bpy.context.view_layer.update()
def reach(rig, side, elbow, hand, tag='r'):
    hacts.aim_arm(rig, side, elbow, hand, 0, 1, 90, 91, tag=tag + side)
def face(rig, expr):
    if hface.meshes(rig): hface.key(rig, 1, expr)

# ---------- camera, light ----------
def cam(p, at, lens, focus=None, fstop=None):
    c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); o.location = p; o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    c.lens = lens; c.clip_start = .02; c.clip_end = 3000; bpy.context.scene.camera = o
    if fstop: c.dof.use_dof = True; c.dof.focus_distance = (Vector(at if focus is None else focus) - Vector(p)).length; c.dof.aperture_fstop = fstop
def lights(az=215, el=34, power=4.6, col=(1.0, .86, .62)):
    sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', sun_az=60, light=.62, view=1.0, sat=1.2, top=(.32, .58, .98), topk=.45, gam=1.0); sun(az, el, power, col, .7)
def render_(path, wd, smp):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04
    s.cycles.max_bounces = 8; s.cycles.transparent_max_bounces = 24; s.render.resolution_x = wd; s.render.resolution_y = wd * 16 // 9
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = EXPO
    s.render.filepath = os.path.abspath(path); s.frame_set(1); bpy.ops.render.render(write_still=True)
EXPO = 0.0

# ---------- the four key pictures ----------
def base(prints=(), t=2.0, az=215, el=34, res=14):
    mats(); lights(az, el); ground(prints); sea(t, res); clutter()
    palm(-3.3, .6, 4.3, 1.2, 2.9, 3); palm(3.6, 1.8, 3.7, 1.0, .3, 5); palm(-.2, 3.8, 4.9, -.7, .1, 9); palm(-5.0, 3.0, 3.2, .9, 2.2, 12)

def wave(x0, x1, y, h, seed=4):
    """a curling breaker: a swept profile, green water with white lips"""
    nu, nv = 160, 60; u = np.linspace(0, 1, nu); v = np.linspace(0, 1, nv)
    U, W = np.meshgrid(u, v, indexing='ij'); x = x0 + (x1 - x0) * U
    env = np.sin(np.pi * np.clip(U * .92 + .06, 0, 1)) ** .6
    ang = W * 1.45 * np.pi; rad = h * (.55 + .12 * fb(U * 5, W * 3, 3)) * env
    Y = y - .9 * h * (1 - W) ** 2 + np.where(W > .35, rad * np.sin(np.clip((W - .35) / .65, 0, 1) * np.pi * .9), 0)
    Z = -.15 + h * env * np.sin(np.clip(W / .78, 0, 1) * np.pi / 2) - np.where(W > .78, h * .5 * ((W - .78) / .22) ** 2 * env, 0)
    Y = y - .8 * h + 1.5 * h * W + .05 * fb(U * 14, W * 9, 3); Z = Z + .07 * fb(U * 11, W * 11, 4)
    P = np.stack([x, Y, Z], -1).reshape(-1, 3); i = np.arange(nu * nv).reshape(nu, nv)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    m, n = look.new('wavew'); g_ = n('ShaderNodeNewGeometry').outputs['Position']; lip = n.attr('lip')
    foam = n.m('MAXIMUM', n.m('MULTIPLY', lip, n.ramp(n.noise(g_, 7, 6, .75, 1.0), .36, .52), clamp=True), n.ramp(n.noise(g_, 3.2, 7, .78, 2.0), .53, .62))
    b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.01, .20, .22, 1), 'Roughness': .08, 'IOR': 1.33, 'Transmission Weight': .55}); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .06}); n.link(n.noise(g_, 8, 4), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    w = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.9, .94, .95, 1), 'Roughness': .8}); mx = n('ShaderNodeMixShader'); n.link(n.ramp(foam, .1, .5), mx.inputs[0]); n.link(b.outputs[0], mx.inputs[1]); n.link(w.outputs[0], mx.inputs[2]); out(n, mx.outputs[0], False)
    poly('wave', P, f, 'wavew', tags={'lip': (1.6 * ss(W, .45, .72) + .9 * ss(W, .22, 0)).ravel()})
    plain('wfoam', (.88, .92, .94), .85, (.70, .80, .82), 30, .5, .003, haze=False)
    g = G(seed)
    for k in range(2200):
        uu = g.uniform(.05, .95); j = int(uu * (nu - 1)); c = P[j * nv + max(0, min(nv - 1, int(nv * g.uniform(.5, .95))))]
        rock(c + g.normal(size=3) * (.10, .10, .16) + (0, 0, .05), g.uniform(.006, .034) if k % 2 else g.uniform(.012, .05), k, .8, 'drop' if k % 2 else 'wfoam', 1)

def shot_a():
    """a wave throws the raft on the beach, the two of us land in the sand"""
    base(prints=(), t=3.1, az=238, el=30)
    droplets((1.1, -8.0, 1.2), (.55, .35, .25), 260, .45, 2)
    raft((1.25, -7.3, .80), .55, (.50, -.38))
    wave(.35, 6.0, -7.7, 1.85)
    you = person('man', (-.55, -7.0, 0), 28, '13_01', 1822); face(you, hface.SCARED)
    you.rotation_euler.x = math.radians(-33)
    reach(you, 'l', (.42, -.05, 1.38), (.62, -.40, 1.62)); reach(you, 'r', (-.42, -.05, 1.34), (-.66, -.35, 1.56)); plant(you, -.55, -7.0)
    pal = person('pal', (.55, -5.9, 0), -38, '16_15', 90); face(pal, hface.SURPRISE)
    pal.rotation_euler.x = math.radians(52)
    reach(pal, 'l', (.26, -.55, 1.15), (.30, -.95, .95)); reach(pal, 'r', (-.26, -.55, 1.15), (-.30, -.95, .95)); plant(pal, .55, -5.9)
    droplets((.1, -7.8, .30), (.8, .3, .12), 180, .2, 3)
    cam((-.65, -11.6, .95), (.22, -6.8, 1.02), 32, (-.3, -6.8, .8), 4.0)

def shot_b():
    """from high above: a tiny island, sea on every side"""
    base(t=1.2, az=200, el=48, res=16)
    raft((1.0, -8.6, .16), .7, (.06, 0))
    you = person('man', (-.5, -7.2, 0), 200, '82_08', 40); pal = person('pal', (.35, -7.0, 0), 160, '82_08', 160)
    plant(you, -.5, -7.2); plant(pal, .35, -7.0)
    cam((2.0, -27.0, 22.0), (-.2, 1.0, 0), 33)

def shot_d():
    """the fire, the pot, steam, and drops running down the tilted lid"""
    base(t=2.4, az=190, el=13, res=12)
    z = float(hgt(0, -6.6)); c = np.array((0, -6.6, z)); g = G(3)
    for i in range(12):
        a = 2 * math.pi * i / 12; rock(c + (.40 * math.cos(a), .40 * math.sin(a), .03), g.uniform(.075, .11), i, .8)
    for i in range(6):
        a = 2 * math.pi * i / 6 + .3; pipe_('fw', [c + (.34 * math.cos(a), .34 * math.sin(a), .03), c + (.02 * math.cos(a), .02 * math.sin(a), .13)], .032, 'wood', 10)
    for i in range(46):
        a = g.uniform(0, 6.28); r = abs(g.normal()) * .11; h = g.uniform(.14, .40) * (1 - r * 2.2); u = np.linspace(0, 1, 9)
        P = c + (r * math.cos(a), r * math.sin(a), .07) + np.c_[.035 * np.sin(u * 6 + i) * u, .035 * np.cos(u * 5 + i) * u, u * max(h, .05)]
        pipe_('fl', P, .022 * np.sin(np.pi * np.clip(u * .85 + .1, 0, 1)) * (1 - u * .5), 'flame2' if r < .06 else 'flame', 6)
    for i in range(60): a = g.uniform(0, 6.28); r = g.uniform(0, .24); rock(c + (r * math.cos(a), r * math.sin(a), .015), .014, i, .6, 'ember' if i % 2 else 'black', 1)
    pl = look.D.lights.new('fire', 'POINT'); pl.energy = 26; pl.color = (1, .42, .10); pl.shadow_soft_size = .12; o = link(look.D.objects.new('fire', pl)); o.location = c + (0, 0, .2)
    for a in (0.5, 2.6, 4.7): rock(c + (.20 * math.cos(a), .20 * math.sin(a), .20), .085, int(a * 9), .9)
    prof = [(.001, .30), (.16, .30), (.20, .33), (.21, .50), (.215, .52), (.195, .515), (.185, .34), (.001, .33)]
    nt = 56; v = np.array([(r * math.cos(t), r * math.sin(t), h) for r, h in prof for t in np.linspace(0, 2 * np.pi, nt, endpoint=False)]); f = [(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(len(prof) - 1) for j in range(nt)]
    poly('pot', v + c, f, 'tin')
    lid = Matrix.Translation(Vector(c + (.03, 0, .70))) @ Matrix.Rotation(math.radians(24), 4, 'Y')
    o = pipe_('lid', [(-.29, 0, 0), (.29, 0, 0)], .012, 'tin', 8); o.hide_render = True
    lv = [(0, 0, .055)] + [(.31 * math.cos(t), .31 * math.sin(t), 0) for t in np.linspace(0, 2 * np.pi, 40, endpoint=False)]
    q = poly('lidd', np.array(lv), [(0, 1 + j, 1 + (j + 1) % 40) for j in range(40)], 'tin'); q.matrix_world = lid
    for sx, sy in ((-.27, .16), (-.27, -.16), (.27, .18)):
        top_ = lid @ Vector((sx, sy, -.012)); foot = Vector((c[0] + sx * 1.75, c[1] + sy * 2.3, z - .03)); pipe_('prop', [np.array(foot), np.array((foot + top_) / 2 + Vector((0, .02, 0))), np.array(top_)], [.018, .014, .012], 'wood', 8)
    for i in range(26):
        t = g.uniform(-1.0, 1.0); rr = g.uniform(.12, .29); p = lid @ Vector((rr * math.cos(t), rr * math.sin(t), -.008)); droplets(p, .002, 1, 0, 40 + i, (.007, .013))
    ex = np.array(lid @ Vector((.31, 0, -.01)))
    for i in range(5): droplets(ex + (0, 0, -.06 * i), .002, 1, 0, 90 + i, (.012, .016))
    poly_shell = c + (.33, -.03, .06)
    for k in range(1):
        nt = 30; prof = [(.001, 0), (.07, .012), (.115, .055), (.122, .075), (.108, .068), (.06, .025), (.001, .016)]
        v = np.array([(r * math.cos(t) * (1 + .04 * math.cos(9 * t)), r * math.sin(t) * (1 + .04 * math.cos(9 * t)), h) for r, h in prof for t in np.linspace(0, 2 * np.pi, nt, endpoint=False)])
        poly('cup', v + poly_shell + (.02, 0, .16), [(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(len(prof) - 1) for j in range(nt)], 'shell')
    rock(poly_shell + (.02, 0, .06), .11, 71, .8)
    for i in range(70):                                  # steam: soft see-through puffs rising from the pot
        m, n = look.new('st%d' % i); tr = n('ShaderNodeBsdfTransparent'); em = n('ShaderNodeEmission', i={'Color': (.93, .95, 1, 1), 'Strength': .9}); lw = n('ShaderNodeLayerWeight', i={'Blend': .5})
        fac = n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1.0, lw.outputs['Facing']), 2.2), float(.20 * (1 - i / 80))); x = n('ShaderNodeMixShader'); n.link(fac, x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(em.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
        u = i / 70; side = (-1) ** i; p = c + (-.19 * side * (1 - u * .3) + .10 * math.sin(i * 1.7) * u - .22 * u, g.normal() * .05, .56 + .75 * u ** 1.2)
        rock(p, .025 + .085 * u, i, 1.0, 'st%d' % i, 3)
    you = person('man', (-.74, -6.25, 0), 52, '13_01', 1822); face(you, hface.FOCUS); plant(you, -.74, -6.25, z - .02)
    pal = person('pal', (.80, -6.20, 0), -52, '13_01', 1822); face(pal, hface.SMILE); plant(pal, .80, -6.20, z - .02)
    rock((-.82 - .06, -6.35 + .06, z + .12), .30, 11, .8); rock((.90 + .06, -6.30 + .06, z + .12), .30, 12, .8)
    cam((.05, -10.0, z + 1.30), (.0, -6.55, z + .60), 46, c + (0, 0, .5), 2.6)

def shot_c():
    """the bucket, cut open: sea water poured in, gravel, coarse sand, fine sand, clear water dripping out"""
    base(t=2.0, az=228, el=40, res=12)
    z = float(hgt(0, -6.6)); c = np.array((0, -6.6, z + .36)); g = G(7)
    CUT = (math.radians(225), math.radians(315))       # the side toward the camera is open
    T = np.linspace(CUT[1], CUT[0] + 2 * math.pi, 72)
    def shell_(name, prof, mat, caps=True):
        nt = len(T); v = np.array([(r * math.cos(t), r * math.sin(t), h) for r, h in prof for t in T]) + c
        f = [(i * nt + j, i * nt + j + 1, (i + 1) * nt + j + 1, (i + 1) * nt + j) for i in range(len(prof) - 1) for j in range(nt - 1)]
        poly(name, v, f, mat, False)
    shell_('bk', [(.001, 0), (.165, 0), (.225, .46), (.238, .47), (.238, .485), (.212, .485), (.155, .016), (.001, .016)], 'bucket')
    pipe_('rim', [c + (.232 * math.cos(t), .232 * math.sin(t), .48) for t in np.linspace(0, 2 * math.pi, 60)], .013, 'bucket', 8)
    pipe_('handle', [c + (.235 * math.cos(t), .06 * math.sin(t), .48 + .20 * math.sin(t)) for t in np.linspace(0, math.pi, 24)], .008, 'tin', 8)
    rad = lambda h: .153 + (h - .016) * (.210 - .153) / .47
    def layer(h0, h1, mat, grain, n, sq):
        for i in range(n):
            h = g.uniform(h0, h1); a = g.uniform(0, 6.28); r = (rad(h) - grain) * math.sqrt(g.uniform()) if i % 2 else (rad(h) - grain)
            if CUT[0] < a < CUT[1]: a = CUT[1] if a > 1.5 * math.pi else CUT[0]; r = g.uniform(0, rad(h) - grain)
            if i % 3 == 0: a = g.uniform(*CUT); r = (rad(h) - grain) * math.cos(a - 1.5 * math.pi) ** 0 * g.uniform(.55, .92)
            rock(c + (r * math.cos(a), r * math.sin(a), h), grain * g.uniform(.7, 1.3), i, sq, mat, 1)
    layer(.035, .085, 'pebble', .024, 260, .8)
    layer(.11, .19, 'csand', .0095, 1900, .9)
    layer(.20, .30, 'fsand', .0055, 3600, .9)
    m, n = look.new('clearw'); lw = n('ShaderNodeLayerWeight', i={'Blend': .3}); tr = n('ShaderNodeBsdfTransparent', i={'Color': (.72, .93, .96, 1)}); gl = n('ShaderNodeBsdfGlossy', i={'Roughness': .05}); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', lw.outputs['Facing'], .55), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(gl.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
    shell_('water', [(.001, .31), (.200, .31), (.205, .375), (.001, .378)], 'clearw')
    droplets(c + (.04, -.06, .39), (.05, .04, .015), 90, .03, 5, (.004, .011))
    pipe_('spout', [c + (0, -.10, .0), c + (0, -.11, -.07)], .016, 'bucket', 10)
    for i in range(5): droplets(c + (0, -.11, -.10 - .045 * i), .003, 1, 0, 50 + i, (.011, .016))
    nt = 36; prof = [(.001, 0), (.09, .015), (.14, .07), (.15, .095), (.132, .088), (.075, .032), (.001, .02)]; base_ = c + (0, -.11, -.36)
    v = np.array([(r * math.cos(t) * (1 + .04 * math.cos(9 * t)), r * math.sin(t) * (1 + .04 * math.cos(9 * t)), h) for r, h in prof for t in np.linspace(0, 2 * np.pi, nt, endpoint=False)])
    poly('cup', v + base_, [(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(len(prof) - 1) for j in range(nt)], 'shell')
    poly('cupw', np.array([base_ + (.115 * math.cos(t), .115 * math.sin(t), .055) for t in np.linspace(0, 2 * np.pi, nt, endpoint=False)]), [tuple(range(nt))], 'clearw', False)
    for sx in (-.20, .20): rock(c + (sx, 0, -.20), .17, int(sx * 100 + 40), 1.05)
    pal = person('pal', (.60, -6.22, 0), -30, '13_01', 1822); face(pal, hface.SMILE); plant(pal, .60, -6.22, z - .02)
    reach(pal, 'r', (-.30, -.22, .86), (-.16, -.55, .98)); reach(pal, 'l', (.24, -.22, .80), (.10, -.45, .70))
    you = person('man', (-.50, -6.12, 0), 30, '13_01', 1822); face(you, hface.SURPRISE); plant(you, -.50, -6.12, z - .02)
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    hb = pal.matrix_world @ pal.pose.bones['hand_r'].head; mid = pal.matrix_world @ pal.pose.bones['middle_01_r'].head
    grip = np.array((hb + mid) / 2) + (0, -.02, -.01)
    lip = np.array((c[0] + .06, c[1] - .05, z + .36 + .66))
    ax = grip - lip; ax /= np.linalg.norm(ax)
    pipe_('tinc', [lip, lip + ax * .24], [.070, .062], 'tin', 24, False)
    pipe_('tinrim', [lip + ax * .004 + .072 * (math.cos(t) * np.cross(ax, (0, 1, 0)) + math.sin(t) * np.cross(ax, np.cross(ax, (0, 1, 0)))) for t in np.linspace(0, 2 * math.pi, 40)], .006, 'tin', 6)
    end = c + (.0, -.05, .378)
    pour = [lip + (end - lip) * np.array((u, u, u * u)) for u in np.linspace(0, 1, 30)]
    pipe_('pour', pour, [.017 + .006 * math.sin(i * 1.9) for i in range(30)], 'clearw', 12)
    droplets(lip + (end - lip) * .55, (.02, .02, .05), 40, .01, 61, (.004, .009))
    area((-1.2, -8.2, z + 1.2), tuple(c + (0, 0, .2)), 26, 1.0, (1.0, .93, .84))
    cam((.04, -8.55, z + 1.02), tuple(c + (.03, 0, .31)), 44, c + (0, -.12, .22), 3.5)

if __name__ == '__main__':
    out_, shot, wd, smp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    globals()['shot_' + shot](); render_(out_, wd, smp); print('DONE', shot, flush=True)
