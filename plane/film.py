# the plane cut into slices.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]
import sys, os; FD = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, FD); import time; from model import *; E = os.environ.get; S = C.scene
def world(sun=(-52, 26), power=5.2, hdr='kloofendal_48d_partly_cloudy_puresky_2k', view=.62):
    w = D.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; L = nt.links.new; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sx.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); L(sx.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (1.0, .70, .44, 1); e[1].position = .8; e[1].color = (.030, .115, .42, 1)
    for p, c in ((.05, (.90, .72, .58)), (.14, (.46, .62, .82)), (.32, (.12, .32, .72))): q = e.new(p); q.color = (*c, 1)
    L(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = view; l = D.lights.new('sun', 'SUN'); l.energy = power; l.angle = math.radians(.8); l.color = (1, .82, .60); o = D.objects.new('sun', l); C.collection.objects.link(o); a, el = map(math.radians, sun); o.rotation_euler = Vector((-math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), -math.sin(el))).to_track_quat('-Z', 'Y').to_euler()
def fbm(x, y, o=6, seed=0):
    g = np.random.default_rng(seed); r = 0; a = 1; tot = 0
    for i in range(o): T_ = g.random((64, 64)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); q = lambda i_, j_: T_[(xi + i_) % 64, (yi + j_) % 64]; n = (q(0, 0) * (1 - fx) + q(1, 0) * fx) * (1 - fy) + (q(0, 1) * (1 - fx) + q(1, 1) * fx) * fy; r = r + a * (1 - np.abs(2 * n - 1)) ; tot += a; a *= .5; x, y = x * 2.03 + 7.1, y * 2.03 + 3.7
    return r / tot
def cloudmat():
    m = D.materials.new('cloud'); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = nt.nodes['Principled BSDF']; tn = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); L(tn.outputs['Object'], no.inputs['Vector']); no.inputs['Scale'].default_value = .16; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .68; bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .75; bu.inputs['Distance'].default_value = 5; L(no.outputs['Fac'], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); b.inputs['Base Color'].default_value = (.93, .94, .96, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Color'].default_value = (.40, .56, .92, 1); b.inputs['Emission Strength'].default_value = .13; cd = nt.nodes.new('ShaderNodeCameraData'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L(cd.outputs['View Distance'], mr.inputs[0]); mr.inputs[1].default_value = 120; mr.inputs[2].default_value = 1500; mr.inputs[4].default_value = .92; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.92, .74, .62, 1); e.inputs[1].default_value = .62
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader'); L(mr.outputs[0], x.inputs[0]); L(b.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); y = nt.nodes.new('ShaderNodeMixShader'); p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 3; L(lw.outputs['Facing'], p.inputs[0]); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'soft'; at.attribute_type = 'OBJECT'; k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L(p.outputs[0], k.inputs[0]); k.inputs[1].default_value = .9; L(k.outputs[0], y.inputs[0]); L(x.outputs[0], y.inputs[1]); L(t.outputs[0], y.inputs[2]); L(y.outputs[0], nt.nodes['Material Output'].inputs[0]); M['cloud'] = m
def clouds(z=-70, y0=-900, y1=2200):
    cloudmat(); n = 520; u = np.linspace(-1, 1, n); X, Y = np.meshgrid(np.sign(u) * np.abs(u) ** 1.8 * 1700, np.sign(u) * np.abs(u) ** 1.8 * 1900 + 60); a = fbm(X / 260 + 5, Y / 260 + 9, 7, 1); b = fbm(X / 900 + 3, Y / 900 + 2, 3, 2); Z = z - 40 + 120 * (a - .45) * ss(b, .42, .75) + 26 * fbm(X / 60, Y / 60, 5, 3); mesh('sea', np.stack([X, Y, Z], -1).reshape(-1, 3), grid(n, n), [M['cloud']])
def puff(c, r, seed, flat=.62):
    """a cumulus: smooth union of lobes with fine billows"""
    g = np.random.default_rng(seed); k = 15; P = np.stack([g.uniform(-1.1, 1.1, k), g.uniform(-.6, .6, k), g.uniform(-.1, .55, k)], -1); Q = g.uniform(.24, .56, k); d = np.random.default_rng(seed + 1); th, ph = np.meshgrid(np.linspace(0, np.pi, 200), np.linspace(0, 2 * np.pi, 400, endpoint=False), indexing='ij'); u = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1).reshape(-1, 3); t = np.zeros(len(u))
    for p, q in zip(P, Q): b = u @ p; h = b * b - p @ p + q * q; t = np.maximum(t, np.where(h > 0, b + np.sqrt(np.clip(h, 0, None)), 0))
    t = np.maximum(t, .3); v = u * t[:, None]; tri = lambda q, sd: (fbm(v[:, 0] * q + 20, v[:, 1] * q + 20, 5, sd) * u[:, 2] ** 2 + fbm(v[:, 1] * q + 20, v[:, 2] * q + 20, 5, sd + 1) * u[:, 0] ** 2 + fbm(v[:, 0] * q + 20, v[:, 2] * q + 20, 5, sd + 2) * u[:, 1] ** 2); nz = .62 * tri(2.6, seed) + .38 * tri(7.5, seed + 5) + .5 - .35; v = v * (1 + .62 * (nz - .5))[:, None]; v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * .35, v[:, 2] * flat * 1.5); f = grid(200, 400, True); o = mesh('puff', v * r, f, [M['cloud']]); o['soft'] = 1.; o.location = c; m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 1; return o
SHOTS = {}; shot = lambda f: SHOTS.__setitem__(f.__name__, f) or f
def cam(loc, tgt, lens, fs=11, roll=0, focus=None):
    c = GF.cam(loc, tgt, lens, fs); c.clip_end = 6000; c.dof.focus_distance = focus or (Vector(loc) - Vector(tgt)).length; o = S.camera; o.rotation_euler = (o.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler(); return c
def fill(loc, tgt, w, size=1.6):
    if 'fill' not in D.objects: l = D.lights.new('fill', 'AREA'); o = D.objects.new('fill', l); C.collection.objects.link(o); o.visible_camera = False; l.color = (1, .90, .78)
    o = D.objects['fill']; o.data.energy = w; o.data.size = size; o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
@shot
def p01(P): P.explode(0); P.root.rotation_euler = (math.radians(4), math.radians(-14), 0); cam((-13.5, -40, -4.2), (.4, -4, 1.0), 40, roll=-8)
@shot
def p02(P): P.explode(2.5); P.root.rotation_euler = (0, math.radians(-3), 0); cam((-26, -48, 27), (1.2, .5, -.5), 42, roll=-10)
@shot
def p03(P): P.explode([0] + [3] * 6); P.hinge.rotation_euler = (math.radians(-78), 0, 0); y = P.off[0]; cam((-2.7, y - 5.0, .25), (.0, y + 1.0, -.10), 30, 5.6); fill((-3, y - 4, 2), (0, y + 1, -.4), 90)
@shot
def p04(P): P.explode([3, 7, 3, 3, 3, 3, 3]); y = P.off[1]; cam((-1.7, y + 9.0, .65), (.02, y + 3.4, -.55), 32, 5.6); fill((-1, y + 8, 1.2), (0, y + 3, -.6), 70)
@shot
def p05(P): P.explode([3, 7.5, 3, 3, 3, 3, 3]); y = P.off[2]; cam((-1.7, y - .2, .45), (.03, y + 5.4, -.30), 31, 5.6); fill((-1.5, y + .8, 1.2), (0, y + 5, -.5), 85)
@shot
def p06(P): P.explode([3, 3, 9, 4, 3, 3, 3]); P.root.rotation_euler = (0, math.radians(11), 0); P.slosh(-12, 0, .030, 1.); y = P.off[3]; cam((-2.3, y + 8.0, .15), (.0, y + 13.4, -.70), 32, 5.6, roll=4); fill((-1.5, y + 8.5, .6), (0, y + 13.4, -1), 110)
@shot
def p07(P): P.explode([3, 3, 3, 9, 4, 3, 3]); y = P.off[4]; cam((-2.1, y + 14.6, -1.9), (.05, y + 20.4, -.75), 33, 5.6); fill((-1.5, y + 15.5, -1.8), (0, y + 21, -1), 130)
@shot
def p08(P): P.explode([3, 3, 3, 3, 3, 8, 4]); y = P.off[6]; cam((-1.9, y + 25.6, 1.2), (.03, y + 31.4, .15), 33, 5.6); fill((-1.5, y + 27, 1.4), (0, y + 32, .2), 90)
@shot
def p09(P): P.explode([3, 3, 3, 3, 3, 3, 8]); y = P.off[7]; cam((-2.3, y + 29.4, 1.5), (.05, y + 34.0, 1.25), 38, 5.6); fill((-1.6, y + 30.5, 1.8), (0, y + 34.5, 1), 100)
@shot
def p10(P): P.explode(0); P.root.rotation_euler = (math.radians(5), math.radians(10), 0); cam((21, 36, 8), (0, 1, 1.6), 38, roll=7)
def spin(P, a):
    for f in P.spin: f.rotation_euler = (0, a, 0)
def wisps(y0, n=9, seed=3, side=1):
    """thin cloud streaks passing close, so the still reads as flying"""
    g = np.random.default_rng(seed)
    for i in range(n): o = puff((float(g.uniform(9, 26)) * side * (1 if i % 2 else -1), float(y0 + g.uniform(-22, 30)), float(g.uniform(-13, -5))), 1.6, 90 + i, .3); o.scale = (.7, 3.6, .45); o['soft'] = 1.; o.name = 'wisp'
@shot
def p11(P): P.explode(3.2); spin(P, .5); y = P.off[0]; cam((-6.5, y - 17, 4.2), (0, y + 8, -.3), 46, 4.0, roll=-7, focus=19)
@shot
def p12(P): P.explode(1.6); spin(P, 1.1); P.root.rotation_euler = (math.radians(7), math.radians(-18), 0); cam((-13, -24, -13), (.6, -1.5, -.6), 34, roll=6)
@shot
def p13(P): P.explode(0); spin(P, .15); cam((-7.6, -12.4, -1.0), (-4.85, -3.6, -1.8), 55, 4.0, roll=-5); fill((-7, -9, 1), (-4.85, -4, -1.8), 120)
@shot
def p14(P): P.explode([3, 3, 11, 4, 3, 3, 3]); y = P.off[3]; a = CUTS[3]; cam((-.55, y + a - 6.6, .35), (.02, y + a, -.45), 36, 5.6); fill((-2.5, y + a - 3, 1.6), (0, y + a, -.4), 130)
@shot
def p15(P):
    P.explode([3, 3, 9, 4, 3, 3, 3]); y = P.off[2]; g = np.random.default_rng(8); keep = [b for b in P.bags if b.parent == P.sl[2]]; old = [(b, b.location.copy(), b.rotation_euler.copy()) for b in keep]
    for b in sorted(keep, key=lambda b: b.location.y)[-6:]: b.location.y += float(g.uniform(.5, 1.9)); b.location.z += float(g.uniform(.05, .45)); b.rotation_euler = [float(q) for q in g.uniform(-.7, .7, 3)]
    a = CUTS[3]; cam((-1.9, y + a + 4.3, -.55), (.0, y + a, -1.05), 40, 4.0, roll=-6); fill((-1.5, y + a + 3, .1), (0, y + a, -1.2), 90); return old
@shot
def p16(P): P.explode([6, 3, 3, 3, 3, 3, 3]); P.hinge.rotation_euler = (math.radians(-92), 0, 0); P.radar.rotation_euler = (math.radians(6), 0, math.radians(34)); y = P.off[0]; cam((-2.5, y - 2.9, .25), (.0, y + 1.2, -.15), 42, 4.0, roll=8); fill((-2.5, y - 1.5, 1.4), (0, y + 1, -.2), 80)
@shot
def p17(P): P.explode([3, 9, 3, 3, 3, 3, 3]); y = P.off[1]; z = P.fz; cam((-.12, y + 5.15, z + 1.80), (.0, y + 2.2, z + .74), 33, 5.6); fill((-.9, y + 3.9, z + 1.9), (0, y + 2.3, z + .6), 55)
@shot
def p18(P):
    P.explode([3, 3, 3, 9, 4, 3, 3]); P.root.rotation_euler = (0, math.radians(-8), 0); y = P.off[4]; a = CUTS[4]; cam((-2.6, y + a - 3.4, -2.5), (.0, y + a + 1.6, -1.05), 34, 5.6, roll=-7); fill((-2, y + a - 2, -2.2), (0, y + a + 1.5, -1.1), 110)
    for e in P.ppl:  # window seats left empty here: their heads poke into the bins from this low angle
        for o in e.children: o.hide_render = e.parent == P.sl[4] and abs(e.location.x) > 1.2
@shot
def p19(P): P.explode(1.8); spin(P, .8); P.root.rotation_euler = (0, math.radians(6), 0); cam((-21, 11, 5.5), (-1.5, -2.0, -.6), 45, roll=-9)
@shot
def p20(P): P.explode([3, 3, 3, 3, 3, 3, 9]); spin(P, .35); y = P.off[7]; a = CUTS[7]; z = float(cen(a + .8)); cam((-1.7, y + a - 4.2, z + .7), (.0, y + a + .7, z), 40, 5.6, roll=7); fill((-1.6, y + a - 2.4, z + 1.2), (0, y + a + .6, z), 80)
@shot
def p21(P): P.explode(2.4); spin(P, 1.4); cam((-12, -13, 44), (0, 0, -.5), 45, roll=-24)
@shot
def p22(P): P.explode([3, 3, 9, 4, 3, 3, 3]); P.root.rotation_euler = (0, math.radians(-12), 0); P.slosh(13, 0, .035, 2.4); y = P.off[3]; a = CUTS[3]; cam((1.35, y + a - 2.9, -.55), (-.05, y + a + .5, -1.08), 36, 4.0, roll=-5); fill((1.2, y + a - 1.6, -.4), (0, y + a + .5, -1.1), 70)
MOVING = {f'p{i:02d}' for i in range(11, 23)}
if __name__ == '__main__':
    out, W, smp, job, only = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else ''; j_, n_ = map(int, job.split('/')); 
    if only.startswith('anim'):
        sys.modules['film'] = sys.modules['__main__']; import anim; [SHOTS.__setitem__(f'f{i:04d}', anim.frame(i)) for i in range(anim.N)]; rng = only[5:] or f'0-{anim.N - 1}'; only = ' '.join(f'f{i:04d}' for a_, b_ in (x.split('-') for x in rng.split(',')) for i in range(int(a_), min(int(b_) + 1, anim.N)))
    if only.startswith('sl'):
        sys.modules['film'] = sys.modules['__main__']; import slices; [SHOTS.__setitem__(f'sl{n}', slices.still(n)) for n in range(slices.NS)]
    names = (only.split() or list(SHOTS))[j_::n_]
    names = [n for n in names if not any(os.path.exists(f'{out}/{n}.{e}') for e in ('png', 'jpg'))]          # line B runs the film three times to retry: finished frames are never rendered again
    if not names: sys.exit()
    os.makedirs(out, exist_ok=True); t0 = time.time(); mats(); P = Plane(people=not E('NOP')); print('built', round(time.time() - t0), flush=True); world(); clouds()
    for i, (c, r) in enumerate((((60, 150, -34), 30), ((-85, 210, -30), 40), ((25, 330, -8), 55), ((-190, 420, 10), 70), ((170, 520, 5), 80), ((-60, -190, -36), 34), ((95, -260, -20), 44))): puff(c, r, 40 + i)
    r = S.render; r.engine = 'CYCLES'; r.resolution_x = W; r.resolution_y = W * 16 // 9; cy = S.cycles; cy.samples = smp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = float(E('THR', '.03')); cy.use_denoising = True; cy.max_bounces = 7; cy.transparent_max_bounces = 16; cy.device = 'CPU'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'PNG'; S.cycles_curves.shape = 'RIBBONS'
    for n in names: t1 = time.time(); P.root.rotation_euler = (0, 0, 0); P.root.location = (0, 0, 0); P.slosh(0); P.hinge.rotation_euler = (0, 0, 0); fill((0, 0, 50), (0, 0, 60), 0); spin(P, 0); P.radar.rotation_euler = (0, 0, 0); [D.objects.remove(o) for o in list(D.objects) if o.name.startswith('wisp')]; old = SHOTS[n](P); (n in ('p11', 'p12', 'p13', 'p19', 'p21')) and wisps(S.camera.location.y + 24, seed=int(n[1:])); C.view_layer.update(); r.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True); [(setattr(b, 'location', l), setattr(b, 'rotation_euler', e)) for b, l, e in (old if n == 'p15' else [])]; print(n, round(time.time() - t1), 's', flush=True)
