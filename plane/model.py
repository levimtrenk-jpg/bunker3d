"""An airliner cut into slices like bread (generic, no maker's logo). metres; nose towards -Y; every part's local y = distance from the nose."""
import os, sys, math, bpy, numpy as np, importlib.util
from mathutils import Vector, Matrix; from PIL import Image, ImageDraw, ImageFont
FD = os.path.dirname(os.path.abspath(__file__)); RT = os.path.dirname(FD); sys.path[:0] = [RT + '/giraffe', RT + '/humans']
sp = importlib.util.spec_from_file_location('gfilm', RT + '/giraffe/film.py'); GF = importlib.util.module_from_spec(sp); sp.loader.exec_module(GF)
from body import mesh, ss, V3, march, smin, smax, ell, cone; mat, tube, lathe, rbox, sphere, M = GF.mat, GF.tube, GF.lathe, GF.rbox, GF.sphere, GF.M; D = bpy.data; C = bpy.context
LEN, R0, T = 38.0, 1.90, .13; FZ, HZ = -.42, -1.40       # skin radius, wall, cabin floor, hold floor
rad = lambda s: R0 * np.clip(1 - np.clip(1 - np.asarray(s, float) / 6.4, 0, 1) ** 2.15, 0, 1) ** .60 * (1 - .88 * ss(s, 25.5, 41.5) ** .92)
cen = lambda s: -.62 * (1 - ss(s, -.6, 6.0)) + 1.35 * ss(s, 25, 41.5)
def surf(s, th, off=0.): r = rad(s) + off; s = np.asarray(s, float); return np.stack([r * np.sin(th), s + 0 * r, cen(s) + r * np.cos(th) * 1.03], -1)
def grid(a, b, wrap=False): return np.array([(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(b if wrap else b - 1)])
def uvs(o, uv): m = o.data; l = m.uv_layers.new(name='uv'); vi = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', uv[vi].astype(np.float32).ravel())
def img(name, im, cs='sRGB'): p = f'/tmp/plane_{name}.png'; im.save(p); i = D.images.load(p, check_existing=False); i.colorspace_settings.name = cs; return i
def texmat(name, im, rough=.35, coat=.3, emit=0, bump=None): m = mat(name, (.5,) * 3, rough, .4, coat=coat, bump=bump); nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs['Base Color']); (nt.links.new(t.outputs[0], b.inputs['Emission Color']), setattr(b.inputs['Emission Strength'], 'default_value', emit)) if emit else 0; return m
def livery2(): a, b = livery(False), livery(True); o = Image.new('RGB', (a.width, a.height * 2)); o.paste(a, (0, 0)); o.paste(b, (0, a.height)); return o
def livery(mir):
    W, H = 7600, 1024; im = Image.new('RGB', (W, H), (236, 238, 240)); d = ImageDraw.Draw(im); px = W / LEN; g = np.random.default_rng(1)          # v: 0 crown .. 1 keel (angle)
    x = np.arange(W) / px; top = lambda q: (.60 - .015 * np.sin(q * .3) - .30 * ss(q, 24, 37)) * H; pts = [(i, top(x[i])) for i in range(0, W, 8)]
    d.polygon([*pts, (W, H), (0, H)], fill=(16, 52, 116)); d.line([(a, b - 16) for a, b in pts], fill=(242, 146, 34), width=16)
    f = ImageFont.truetype(RT + '/popcorn/rubik-la.ttf', 176); tl = Image.new('L', (1700, 260), 0); ImageDraw.Draw(tl).text((8, 130), 'the.dan.studio', font=f, fill=255, anchor='lm'); tl = tl.transpose(0) if mir else tl; im.paste((16, 52, 116), (int(6.7 * px) - (300 if mir else 0), int(.235 * H) - 130), tl)
    for s in np.arange(3.0, 37, 2.35): d.line([(s * px, 0), (s * px, H)], fill=(150, 156, 164), width=2)
    for v in (.17, .33, .74, .88): d.line([(2 * px, v * H), (37 * px, v * H)], fill=(150, 156, 164), width=2)
    for s, w in ((4.7, .86), (30.2, .80)): d.rounded_rectangle([s * px, .315 * H, (s + w) * px, .625 * H], 26, outline=(70, 78, 92), width=6); d.rectangle([(s + w * .72) * px, .47 * H, (s + w * .86) * px, .485 * H], fill=(70, 78, 92))
    a = np.asarray(im).astype(float); n = g.normal(0, 1, (H // 8, W // 32)); n = np.asarray(Image.fromarray(n.astype(np.float32)).resize((W, H), 3)); a *= (1 + .022 * n)[..., None]; st = np.clip(np.asarray(Image.fromarray(g.normal(0, 1, (H // 32, W // 4)).astype(np.float32)).resize((W, H), 3)) - .9, 0, 1) * np.linspace(0, 1, H)[:, None] * .16; a = a * (1 - st[..., None]); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def screens():
    im = Image.new('RGB', (1024, 360), (6, 7, 9)); d = ImageDraw.Draw(im); g = np.random.default_rng(4)
    for k in range(4):
        x = 30 + k * 250; d.rectangle([x, 40, x + 214, 254], fill=(2, 3, 5))
        if k in (0, 3): d.rectangle([x + 34, 62, x + 180, 148], fill=(34, 116, 214)); d.polygon([(x + 34, 140), (x + 180, 128), (x + 180, 226), (x + 34, 226)], fill=(134, 78, 30)); d.line([(x + 60, 136), (x + 154, 136)], fill=(255, 220, 40), width=6); [d.line([(x + 90, 100 + j * 18), (x + 124, 100 + j * 18)], fill=(255, 255, 255), width=2) for j in range(6)]
        else: d.arc([x + 26, 66, x + 190, 230], 180, 360, fill=(235, 235, 235), width=3); d.line([(x + 108, 214), (x + 96, 150), (x + 128, 90)], fill=(220, 60, 220), width=4); d.polygon([(x + 100, 224), (x + 116, 224), (x + 108, 204)], fill=(255, 255, 255)); [d.ellipse([a, b, a + 20, b + 14], fill=c) for a, b, c in ((x + 120, 92, (40, 200, 60)), (x + 138, 100, (240, 190, 30)), (x + 146, 88, (225, 40, 30)))]
    for i in range(40): x = 20 + i * 25; c = [(60, 230, 90), (255, 180, 40), (90, 160, 255), (230, 230, 230)][g.integers(4)]; d.rectangle([x, 290, x + 12, 298], fill=c); d.rectangle([x, 318, x + 14, 332], fill=(70, 72, 76))
    return im
def rack():
    g = np.random.default_rng(9); im = Image.new('RGB', (1024, 512), (22, 24, 27)); d = ImageDraw.Draw(im)
    for r in range(3):
        x = 12
        while x < 990:
            w = int(g.integers(56, 118)); y = 14 + r * 166; c = [(46, 49, 54), (30, 32, 36), (62, 64, 66)][g.integers(3)]; d.rounded_rectangle([x, y, x + w - 6, y + 150], 6, fill=c, outline=(95, 99, 104), width=2); [d.line([(x + 10, y + 74 + 9 * j), (x + w - 16, y + 74 + 9 * j)], fill=(8, 9, 10), width=4) for j in range(6)]
            for j in range(int(g.integers(2, 6))): cc = [(70, 255, 110), (255, 170, 40), (80, 170, 255), (255, 60, 40)][g.choice(4, p=(.5, .22, .2, .08))]; q = x + 12 + (j % 3) * 15; z = y + 16 + (j // 3) * 18; d.ellipse([q, z, q + 9, z + 9], fill=cc)
            d.rectangle([x + 10, y + 134, x + w - 18, y + 142], fill=(150, 154, 160)); x += w
    return im
def mats():
    GF.mats(); texmat('paint', img('livery', livery2()), .26, .5); texmat('screens', img('screens', screens()), .15, .5, 5.); texmat('rack', img('rack', rack()), .45, 0, 0); r = M['rack']; nt = r.node_tree; b = nt.nodes['Principled BSDF']; t = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]; q = nt.nodes.new('ShaderNodeSeparateColor'); q.mode = 'HSV'; nt.links.new(t.outputs[0], q.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .55; mr.inputs[2].default_value = .75; mr.inputs[4].default_value = 9; k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; nt.links.new(q.outputs[1], mr.inputs[0]); nt.links.new(mr.outputs[0], k.inputs[0]); nt.links.new(q.outputs[2], k.inputs[1]); nt.links.new(t.outputs[0], b.inputs['Emission Color']); nt.links.new(k.outputs[0], b.inputs['Emission Strength'])
    mat('alu', (.62, .64, .66), .34, .5, .85, noise=(6, .14, .10), bump=(120, .15, .002)); mat('primer', (.23, .30, .075), .62, .25, noise=(4, .20, .08), bump=(90, .3, .002)); mat('lining', (.66, .64, .59), .55, .3, noise=(3, .05, .05)); mat('insul', (.70, .50, .16), .85, .2, noise=(22, .25, .05), bump=(60, .8, .01)); mat('carpet', (.045, .075, .16), .95, .1, noise=(60, .3, .02), bump=(400, .6, .003)); mat('panel', (.42, .43, .43), .6, .3, noise=(5, .15, .1), bump=(80, .3, .003)); mat('seat', (.040, .085, .22), .72, .25, noise=(40, .15, .05), bump=(500, .3, .001)); mat('seat2', (.86, .40, .06), .7, .25); mat('plast', (.50, .51, .52), .4, .4); mat('bin', (.74, .73, .69), .38, .4)
    mat('tyre', (.022, .022, .023), .82, .25, noise=(30, .3, .08), bump=(140, .4, .003)); mat('hub', (.70, .70, .70), .35, .5, .7); mat('glassdark', (.012, .018, .026), .06, .6, coat=1); mat('winglow', (1, .85, .6), .3, emit=(1, .80, .52, 2.2)); mat('led', (1, .9, .75), .4, emit=(1, .88, .70, 9)); mat('wing', (.60, .62, .65), .36, .45, .35, noise=(1.2, .06, .06), bump=(40, .06, .003)); mat('white', (.80, .81, .82), .28, .4, coat=.4, noise=(1.5, .04, .04)); mat('blue', (.010, .045, .20), .28, .4, coat=.4); mat('orange', (.80, .26, .02), .35, .4, coat=.3); mat('fan', (.055, .058, .065), .30, .5, .8); mat('hot', (.30, .20, .13), .4, .5, .9, noise=(8, .4, .1)); mat('radar', (.74, .70, .56), .5, .3, bump=(60, .2, .002)); mat('wire', (.55, .05, .03), .5); mat('wire2', (.65, .55, .10), .5)
    for i, c in enumerate(((.33, .02, .03), (.02, .09, .10), (.045, .045, .05), (.50, .22, .02), (.05, .09, .27), (.26, .22, .16), (.10, .24, .08), (.30, .05, .22))): mat(f'bag{i}', c, .42, .4, noise=(8, .1, .1), bump=(180, .25, .001), coat=.15)
    m = D.materials.new('fuel'); m.use_nodes = True; nt = m.node_tree; g = nt.nodes['Principled BSDF']; g.inputs['Base Color'].default_value = (1., .42, .03, 1); g.inputs['Transmission Weight'].default_value = .55; g.inputs['Roughness'].default_value = .05; g.inputs['IOR'].default_value = 1.33; g.inputs['Emission Color'].default_value = (1, .38, .03, 1); g.inputs['Emission Strength'].default_value = .30; M['fuel'] = m
    m = D.materials.new('tank'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.93, .97, 1, 1); g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .04; f = nt.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.12; x = nt.nodes.new('ShaderNodeMixShader'); L = nt.links.new; L(f.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(g.outputs[0], x.inputs[2]); L(x.outputs[0], nt.nodes['Material Output'].inputs[0]); M['tank'] = m
CUTS = [0.0, 1.55, 4.55, 13.0, 19.4, 22.6, 30.6, 33.4, 38.0]; NM = ['nose', 'cockpit', 'front', 'wing', 'gear', 'aft', 'bulk', 'tail']
class Plane:
    def __init__(s, people=True, seed=5):
        s.g = np.random.default_rng(seed); s.sl = []; s.root = D.objects.new('plane', None); C.collection.objects.link(s.root); s.fuel = None; s.spin = []; s.bags = []; s.ppl = []; s.lib()
        if people: s.people()
        for i, n in enumerate(NM):
            e = D.objects.new(n, None); C.collection.objects.link(e); e.parent = s.root; s.sl.append(e); s.cur = e
            if i == 0:
                s.hinge = h = D.objects.new('hinge', None); C.collection.objects.link(h); h.parent = e; z = float(cen(1.55) + rad(1.55)); h.location = (0, 1.55, z); s.cur = h; s.shell(CUTS[0], CUTS[1], 0); [setattr(c, 'location', (0, -1.55, -z)) for c in h.children]; s.cur = e
            else: s.shell(CUTS[i], CUTS[i + 1], i)
            getattr(s, n)(CUTS[i], CUTS[i + 1])
        s.explode(0)
    def add(s, o, loc=None, rot=None, parent=None):
        o.parent = parent or s.cur
        if loc is not None: o.location = loc
        if rot is not None: o.rotation_euler = [math.radians(a) for a in rot]
        return o
    def inst(s, o, loc, rot=(0, 0, 0), sc=1.): q = D.objects.new(o.name, o.data); C.collection.objects.link(q); [q.modifiers.new(m.name, m.type) and [setattr(q.modifiers[-1], a, getattr(m, a)) for a in ('width', 'segments') if hasattr(m, a)] for m in o.modifiers if m.type == 'BEVEL']; q.scale = (sc,) * 3; return s.add(q, loc, rot)
    def explode(s, gap, only=None):
        """gap: metres between slices (number or list per cut)"""
        g = [gap] * 7 if np.isscalar(gap) else gap; off = np.r_[0, np.cumsum(g)]; off = off - off[3]
        for e, o in zip(s.sl, off): e.location = (0, -16.2 + o, 0)
        s.off = off - 16.2
    def rbx(s, size, m, bev, loc, rot=(0, 0, 0)): return s.add(rbox('b', size, m, bev), loc, rot)
    # ---------------------------------------------------- library pieces
    def lib(s):
        far = (0, 900, 0); parts = [((.46, .46, .13), (0, -.02, .44), 0, 'seat'), ((.45, .13, .66), (0, .24, .80), -10, 'seat'), ((.34, .10, .20), (0, .318, 1.18), -10, 'seat2'), ((.045, .40, .05), (.245, .02, .64), 0, 'plast'), ((.045, .40, .05), (-.245, .02, .64), 0, 'plast'), ((.40, .025, .26), (0, .318, .80), -10, 'plast'), ((.05, .30, .36), (.13, .02, .18), 0, 'alu'), ((.05, .30, .36), (-.13, .02, .18), 0, 'alu')]
        dg = C.evaluated_depsgraph_get(); vs, fs, mi, ms, n = [], [], [], [], 0
        for sz, lo, rx, m in parts:
            o = rbox('p', sz, m, .035 if m in ('seat', 'seat2') else .012, lo, (rx, 0, 0)); C.view_layer.update(); e = o.evaluated_get(C.evaluated_depsgraph_get()).to_mesh(); W = np.array(o.matrix_world); v = np.array([x.co[:] for x in e.vertices]) @ W[:3, :3].T + W[:3, 3]; q = [tuple(np.array(p.vertices) + n) for p in e.polygons]; vs.append(v); fs += q; ms.append(m) if m not in ms else 0; mi += [ms.index(m)] * len(q); n += len(v); D.objects.remove(o)
        me = D.meshes.new('seat'); me.from_pydata(np.concatenate(vs).tolist(), [], fs); [me.materials.append(M[m]) for m in ms]; me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', [True] * len(fs)); s.seatm = D.objects.new('seat', me); m = s.seatm
        # suitcase: ribbed shell, handle, wheels
        def suit(k, w, h, d):
            f = lambda p: smax(np.max(np.stack([np.abs(p[..., 0]) - w / 2, np.abs(p[..., 1]) - d / 2, np.abs(p[..., 2]) - h / 2], -1), -1), np.linalg.norm(np.clip(np.stack([np.abs(p[..., 0]) - w / 2 + .05, np.abs(p[..., 1]) - d / 2 + .05, np.abs(p[..., 2]) - h / 2 + .05], -1), 0, None), axis=-1) - .05, .01) + .006 * (np.abs((p[..., 0] / .06) % 1 - .5) > .30) * (np.abs(p[..., 1]) > d / 2 - .03) + .008 * (np.abs(p[..., 1]) < .006)
            v, t = march(f, (-w / 2 - .02, -d / 2 - .02, -h / 2 - .02), (w / 2 + .02, d / 2 + .02, h / 2 + .02), .012); o = mesh('bag', v, t, [M[f'bag{k}']]); C.collection.objects.unlink(o); return o, (w, h, d)
        s.bagm = [suit(k, *z) for k, z in enumerate(((.44, .66, .27), (.40, .58, .24), (.50, .74, .30), (.36, .52, .23), (.46, .68, .28), (.42, .60, .26), (.38, .56, .24), (.48, .72, .29)))]
    def people(s):
        import hload; lib = os.environ.get('HLIB', '/tmp/hlib'); s.pm = {}
        for nm in ('man', 'woman', 'boy', 'girl'):
            r = hload.load_character(nm, lib=lib, location=(0, 0, 0), yaw=0); pb = r.pose.bones; C.view_layer.update()
            def rot(b, ax, a): p = pb[b]; m = p.matrix.copy(); h = m.translation.copy(); p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Translation(-h) @ m; C.view_layer.update()
            for vi, ((uy, ux, lx, lz, ht, hn), (hu, sa, va)) in enumerate(zip(((46, -6, -30, -14, 10, 0), (44, -14, -52, -22, -6, 20), (50, -2, -16, -4, -34, -4)), ((.5, 1., 1.), (.5, .25, 1.4), (.55, .85, .55)))):
                for p in pb: p.matrix_basis = Matrix()
                C.view_layer.update()
                for sd, k in (('l', 1), ('r', -1)): rot('thigh_' + sd, 'X', -84); rot('calf_' + sd, 'X', 80); rot('upperarm_' + sd, 'Y', k * uy); rot('upperarm_' + sd, 'X', ux); rot('lowerarm_' + sd, 'X', lx); rot('lowerarm_' + sd, 'Z', k * lz)
                rot('head', 'Z', ht); rot('head', 'X', hn); dg = C.evaluated_depsgraph_get(); hip = pb['pelvis'].head.z; out = []
                for o in list(D.objects):
                    if o.type not in ('MESH', 'CURVES') or not o.name.startswith(nm + '.') : continue
                    e = o.evaluated_get(dg)
                    if o.type == 'MESH': d = D.meshes.new_from_object(e, depsgraph=dg)
                    else:
                        try: d = e.data.copy()
                        except Exception: continue
                        n = len(d.curves); kp = 6000
                        if n > kp:
                            d.remove_curves(indices=sorted(np.random.default_rng(2).choice(n, n - kp, replace=False).tolist())); ra = d.attributes.get('radius'); f = math.sqrt(n / kp)
                            if ra: v = np.empty(len(ra.data), np.float32); ra.data.foreach_get('value', v); ra.data.foreach_set('value', v * f)
                        print(nm, 'hair', n, '->', len(d.curves), flush=True)
                    if o.type == 'MESH' and any(k_ in o.name for k_ in ('suit', 'sweater', 'pants', 'shirt')) and vi: s.tint(d, hu, sa, va)
                    q = D.objects.new('pp', d); q.matrix_world = o.matrix_world.copy(); out.append(q)
                s.pm[nm + str(vi)] = (out, hip)
            for i in D.images:
                if i.size[0] > 640 and not i.filepath.startswith('/tmp/plane_'): i.scale(512, max(1, int(512 * i.size[1] / i.size[0]))); i.pack() if not i.packed_file else 0
            for o in [o for o in D.objects if o.name.startswith(nm + '.') or o == r]: D.objects.remove(o, do_unlink=True)
    def tint(s, d, hu, sa, va):
        for i, m in enumerate(d.materials):
            m = m.copy(); d.materials[i] = m; nt = m.node_tree
            for n in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
                inp = n.inputs['Base Color']; h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = hu; h.inputs['Saturation'].default_value = sa; h.inputs['Value'].default_value = va
                if inp.is_linked: nt.links.new(inp.links[0].from_socket, h.inputs['Color'])
                else: h.inputs['Color'].default_value = inp.default_value
                nt.links.new(h.outputs[0], inp)
    def sit(s, nm, loc, yaw=0):
        s.nv = getattr(s, 'nv', {}); v = s.nv.get(nm, 0); s.nv[nm] = v + 1; out, hip = s.pm[nm + str(v % 3)]; e = D.objects.new('pax', None); C.collection.objects.link(e); s.add(e, (loc[0], loc[1], loc[2] - hip), (0, 0, yaw))
        for q in out: o = D.objects.new('pp', q.data); C.collection.objects.link(o); o.parent = e; o.matrix_basis = q.matrix_world
        s.ppl.append(e); return e
    # ---------------------------------------------------- shell
    def shell(s, a, b, i):
        n, m = max(8, int((b - a) * 5)), 128; S_ = np.linspace(a, b, n); S_[0] = max(a, .004); th = np.linspace(-np.pi, np.pi, m + 1); A, B_ = np.meshgrid(S_, th, indexing='ij'); v = surf(A, B_); o = s.add(mesh('skin', v.reshape(-1, 3), grid(n, m + 1), [M['paint']])); s.sideuv(o, A, B_)
        if i in (0,): v = surf(A, B_, -.05); s.add(mesh('in', v.reshape(-1, 3), grid(n, m + 1)[:, ::-1], [M['radar']]))
        else:
            v = surf(A, B_, -T); f = grid(n, m + 1)[:, ::-1]; o = s.add(mesh('in', v.reshape(-1, 3), f, [M['lining'], M['primer']])); zc = v.reshape(-1, 3)[f].mean(1)[:, 2]; o.data.polygons.foreach_set('material_index', ((zc < FZ) | (i >= 6)).astype(int)); C.view_layer.update()
        for y, sg in ((S_[0], 1), (b, -1)):
            if (i == 0 and sg > 0) or (i == 7 and sg < 0): continue
            t2 = .05 if i == 0 else T; R = [(0, 'alu'), (.022, 'insul'), (t2 - .02, 'alu'), (t2, None)] if i else [(0, 'radar'), (.05, None)]
            for (u0, mt), (u1, _) in zip(R, R[1:]): v = np.concatenate([surf(np.full(m + 1, y), th, -u0), surf(np.full(m + 1, y), th, -u1)]) + V3(0, -sg * (.004 if mt == 'alu' else 0), 0); s.add(mesh('cut', v, grid(2, m + 1), [M[mt]], smooth=False))
        # ribs you can see on the primer side
        if i >= 1:
            if i in (2, 4, 5): [s.rbx((.04, .5, .02), 'led', .005, (k * .80, a + .5 + j, FZ - .24)) for k in (1, -1) for j in np.arange(0, b - a - .6, 1.6)]
            for y in np.arange(a + .25, b, .5):
                lo = th[np.abs(th) > (1.85 if i < 6 else 0)]; lo = th if i >= 6 else None
                for tt in ([np.linspace(1.86, np.pi * 2 - 1.86, 50)] if lo is None else [th]): v = np.concatenate([surf(np.full(len(tt), y + d), tt, -u) for d, u in ((-.02, T), (-.02, T + .07), (.02, T + .07), (.02, T))]); s.add(mesh('rib', v, grid(4, len(tt)), [M['primer']], smooth=False))
    def sideuv(s, o, A, B_):
        me = o.data; l = me.uv_layers.new(name='uv'); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); a, b = A.ravel()[vi], B_.ravel()[vi]; neg = np.repeat(b.reshape(-1, 4).mean(1) < 0, 4); v = 1 - np.abs(b) / np.pi; l.data.foreach_set('uv', np.stack([a / LEN, np.where(neg, v * .5, .5 + v * .5)], -1).astype(np.float32).ravel())
    def patch(s, s0, s1, t0, t1, m, off=.006, corner=.25, n=14, frame=None):
        """rounded window on the skin between stations s0..s1 and crown angles t0..t1 (radians, + = her left side x>0)"""
        a = np.linspace(0, 2 * np.pi, 48, endpoint=False); p = 2 / corner if corner < 1 else 2; c, q = np.cos(a), np.sin(a); u = np.sign(c) * np.abs(c) ** (2 / p); w = np.sign(q) * np.abs(q) ** (2 / p); rg = [0, .5, 1]; v = [surf((s0 + s1) / 2, (t0 + t1) / 2, off)[None]]
        for k in rg[1:]: v.append(surf((s0 + s1) / 2 + u * k * (s1 - s0) / 2, (t0 + t1) / 2 + w * k * (t1 - t0) / 2, off))
        f = [(0, 1 + j, 1 + (j + 1) % 48) for j in range(48)] + [t for j in range(48) for t in ((1 + j, 49 + j, 49 + (j + 1) % 48), (1 + j, 49 + (j + 1) % 48, 1 + (j + 1) % 48))]; s.add(mesh('win', np.concatenate(v), np.array(f), [M[m]]))
        if frame: s.add(tube('wf', surf((s0 + s1) / 2 + u * (s1 - s0) / 2, (t0 + t1) / 2 + w * (t1 - t0) / 2, off).tolist(), frame, 'alu', closed=True, seg=6))
    def windows(s, a, b):
        for y in np.arange(math.ceil((a + .3) / .52) * .52, b - .2, .52):
            if 4.6 < y < 5.7 or 30.0 < y: continue
            for k in (1, -1): s.patch(y - .115, y + .115, k * (1.335 - .092), k * (1.335 + .092), 'glassdark', corner=.62, frame=.012)
    def deck(s, a, b, cab=True):
        hw = lambda z, y: math.sqrt(max((rad(y) - T) ** 2 - ((z - cen(y)) / 1.03) ** 2, .01)); w = min(hw(FZ, a), hw(FZ, b)) if a > 3 else hw(FZ, (a + b) / 2); s.rbx((2 * w, b - a - .02, .035), 'carpet' if cab else 'panel', .004, (0, (a + b) / 2, FZ - .017)); s.rbx((2 * w, b - a - .02, .05), 'alu', .004, (0, (a + b) / 2, FZ - .062))
        for y in np.arange(a + .25, b, .5): s.rbx((2 * w - .05, .05, .13), 'primer', .006, (0, y, FZ - .15)); [s.add(tube('strut', [(k * .95, y, FZ - .2), (k * 1.02, y, cen(y) - 1.35)], .022, 'primer', seg=6)) for k in (1, -1)]
        return w
    def cabin(s, a, b, seats=True, fill=.8):
        s.deck(a, b); n = 12
        for k in (1, -1):         # overhead bins and side light
            pr = np.array([(1.62, .98), (1.45, .86), (1.10, .86), (.92, .98), (.88, 1.22), (.98, 1.40), (1.12, 1.44)]); v = np.array([(k * x, y, z) for y in (a + .012, b - .012) for x, z in pr]); f = grid(2, 7); o = s.add(mesh('bin', v, f if k < 0 else f[:, ::-1], [M['bin']], smooth=False)); s.add(mesh('binf', v[:7], np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6)]), [M['bin']], smooth=False)); [s.rbx((.012, .012, .50), 'plast', .003, (k * .885, y, 1.11)) for y in np.arange(a + .02, b, .95)]; s.rbx((.03, b - a - .06, .05), 'led', .008, (k * .80, (a + b) / 2, 1.50))
        for y in (a + .02, b - .02):
            r = float(rad(y)) - T - .004; zt = min(1.545, float(cen(y)) + 1.03 * math.sqrt(r * r - .64) - .012); a0 = math.acos((.98 - float(cen(y))) / 1.03 / r); arc = [(r * math.sin(q), float(cen(y)) + r * math.cos(q) * 1.03) for q in np.linspace(a0, -a0, 60)]; P = arc + [(-1.45, .86), (-1.10, .86), (-.92, .98), (-.88, 1.22), (-.80, zt), (.80, zt), (.88, 1.22), (.92, .98), (1.10, .86), (1.45, .86)]; me = D.meshes.new('cap'); me.from_pydata([(x, y, z) for x, z in P], [], [tuple(range(len(P)))]); me.materials.append(M['bin']); o = D.objects.new('cap', me); C.collection.objects.link(o); s.add(o)
        s.rbx((1.62, b - a - .03, .03), 'bin', .008, (0, (a + b) / 2, 1.56)); names = ['man', 'woman', 'man', 'woman', 'boy', 'girl']
        if seats:
            for r, y in enumerate(np.arange(a + .62, b - .35, .84)):
                for x in (-1.40, -.93, -.46, .46, .93, 1.40):
                    s.inst(s.seatm, (x, y, FZ))
                    if s.ppl is not None and hasattr(s, 'pm') and s.g.random() < fill: s.sit((lambda q: {'man': 'boy', 'woman': 'girl'}.get(q, q) if abs(x) > .6 else q)(names[s.g.choice(6, p=(.32, .32, 0, 0, .18, .18))]), (x, y - .04, FZ + .60), s.g.uniform(-6, 6))
    def hold(s, a, b, dens=1.):
        z0 = cen((a + b) / 2) + HZ; s.rbx((1.75, b - a - .03, .04), 'panel', .004, (0, (a + b) / 2, z0)); y = a + .24
        while y < b - .2:
            x = -.78; z = z0 + .02
            for lay in range(2):
                x = -.80 - .06 * lay
                while x < .74:
                    o, (w, h, d) = s.bagm[s.g.integers(8)]; fl = s.g.random() < .5; ww, hh = (h, w) if fl else (w, h)
                    if hh > .52: ww, hh, fl = h, w, True
                    if x + ww > .86: break
                    if s.g.random() < dens: q = s.inst(o, (x + ww / 2, y + s.g.uniform(-.04, .04), z + hh / 2 - .01), (0, 90 if fl else 0, s.g.uniform(-7, 7))); q.rotation_euler[1] += math.radians(s.g.uniform(-3, 3)); s.bags.append(q)
                    x += ww + .015
                z += .43
            y += .36
    # ---------------------------------------------------- slices
    def nose(s, a, b):
        c = float(cen(b)); s.radar = D.objects.new('radar', None); C.collection.objects.link(s.radar); s.add(s.radar, (0, .98, c + .06)); P = lambda o, l, r=(0, 0, 0): s.add(o, l, r, s.radar); P(lathe('dish', [(.001, 0), (.40, 0), (.40, .035), (.385, .045), (.001, .045)], 'radar', 72), (0, 0, 0), (90, 0, 0))
        for i in range(-8, 9):
            h = math.sqrt(max(.37 ** 2 - (i * .042) ** 2, 0)); P(rbox('slot', (.016, .008, 2 * h - .02), 'panel', .002), (i * .042, -.050, 0)); [P(rbox('sl', (.026, .006, .008), 'dark', .001), (i * .042, -.057, z)) for z in np.arange(-h + .05, h - .04, .075)]
        P(lathe('gim', [(.001, 0), (.11, 0), (.11, .16), (.07, .18), (.07, .42), (.001, .42)], 'alu'), (0, .02, 0), (-90, 0, 0)); P(rbox('mot', (.18, .14, .20), 'dark', .02), (.16, .14, -.08)); r = float(rad(b)); s.add(lathe('bh', [(.001, .0), (r - .06, .0), (r - .06, .03), (.001, .03)], 'primer', 72), (0, b - .10, c), (90, 0, 0))
        for k in range(8): q = k * math.pi / 4 + .2; s.add(tube('bs', [(math.cos(q) * .2, b - .14, c + math.sin(q) * .2), (math.cos(q) * (r - .1), b - .14, c + math.sin(q) * (r - .1))], .02, 'primer'))
        for k in range(5): s.add(tube('w', [(.05 * k - .1, b - .15, c - .2), (.09 * k - .2, b - .25, c - .42 - .03 * k), (.13 * k - .3, b - .14, c - r + .16)], .010, 'wire' if k % 2 else 'wire2'))
    def cockpit(s, a, b):
        for k in (1, -1):
            for q in ((1.62, 2.52, .10, .62), (2.02, 2.92, .68, 1.06), (2.98, 3.52, .82, 1.12)): s.patch(q[0], q[1], k * q[2], k * q[3], 'glassdark', corner=.30, off=.010, frame=.018)
        z = float(cen(3.4)) - .16; s.fz = z; s.rbx((2.3, 2.5, .05), 'panel', .01, (0, 3.25, z)); s.rbx((2.3, 2.5, .05), 'alu', .01, (0, 3.25, z - .06)); o = mesh('scr', np.array([(-.98, 2.06, z + .52), (.98, 2.06, z + .52), (.98, 1.98, z + .98), (-.98, 1.98, z + .98)]), np.array([(0, 1, 2, 3)]), [M['screens']], smooth=False); uvs(o, np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)); s.add(o); s.rbx((2.02, .30, .06), 'dark', .02, (0, 1.94, z + 1.02)); s.rbx((2.0, .16, .62), 'dark', .02, (0, 1.90, z + .72)); s.rbx((.42, 1.1, .56), 'dark', .03, (0, 2.62, z + .30))
        for i in range(4): s.rbx((.022, .09, .16), 'plast', .006, (-.09 + i * .06, 2.50, z + .64), (20, 0, 0))
        for k, nm in ((1, 'man'), (-1, 'woman')):
            q = s.inst(s.seatm, (k * .56, 3.0, z), sc=1.05); s.add(tube('yoke', [(k * .56, 2.12, z + .52), (k * .56, 2.32, z + .74)], .02, 'dark')); s.add(tube('yk', [(k * .56 - .15, 2.33, z + .84), (k * .56 - .14, 2.34, z + .74), (k * .56 + .14, 2.34, z + .74), (k * .56 + .15, 2.33, z + .84)], .017, 'dark'))
            if hasattr(s, 'pm'): s.sit(nm, (k * .56, 2.94, z + .62), k * 4)
        for x, y, zz, w in ((-.62, 3.0, -.62, 1.05), (.62, 3.0, -.62, 1.05), (-.62, 4.05, -.62, .9), (.62, 4.05, -.62, .9)):
            zz = z - .60; o = mesh('rk', np.array([(-w / 2, 0, -.44), (w / 2, 0, -.44), (w / 2, 0, .44), (-w / 2, 0, .44)]), np.array([(0, 1, 2, 3)]), [M['rack']], smooth=False); u = s.g.uniform(0, .4); uvs(o, np.array([(u, 0), (u + .6, 0), (u + .6, 1), (u, 1)])); s.add(o, (x * .9, y - .32, zz)); o = D.objects.new('rk', o.data); C.collection.objects.link(o); s.add(o, (x * .9, y + .32, zz), (0, 0, 180)); s.rbx((w, .60, .90), 'dark', .01, (x * .9, y, zz))
        for i in range(7): x = -.75 + i * .25; s.add(tube('w', [(x, 2.66, z - .14), (x + .06, 2.58, z - .5), (x - .03, 2.6, z - .9)], .013, ('wire', 'wire2', 'bag4')[i % 3]))
        w = lathe('nw', TY(.34, .13), 'tyre', 40); s.add(w, (.10, 3.9, z - 1.12), (0, 90, 0)); s.add(D.objects.new('x', None))
    def front(s, a, b): s.cabin(a, b); s.hold(a, b); s.windows(a, b)
    def aft(s, a, b): s.cabin(a, b); s.hold(a, b); s.windows(a, b)
    def wing(s, a, b):
        s.cabin(a, b); s.windows(a, b); x0, x1, y0, y1, z0, z1 = -1.46, 1.46, a + .05, b - .5, -1.56, -.60; c = [(x0, z0 + .32), (x0 + .5, z0), (x1 - .5, z0), (x1, z0 + .32), (x1, z1), (x0, z1)]; v = np.array([(x, y, z) for y in (y0, y1) for x, z in c]); f = [(0, 1, 7, 6), (1, 2, 8, 7), (2, 3, 9, 8), (3, 4, 10, 9), (4, 5, 11, 10), (5, 0, 6, 11), (0, 5, 4, 3), (3, 2, 1, 0), (6, 7, 8, 9), (9, 10, 11, 6)]; s.add(mesh('tank', v, np.array(f), [M['tank']], smooth=False)); s.tb = (c, y0, y1)
        for i in range(6): s.add(tube('te', [(c[i][0], y0, c[i][1]), (c[i][0], y1, c[i][1])], .028, 'alu')); [s.add(tube('tf', [(*(c[i][0], y, c[i][1]),), (c[(i + 1) % 6][0], y, c[(i + 1) % 6][1])], .028, 'alu')) for y in np.linspace(y0, y1, 5)]
        s.fuelo = None; s.slosh(0)
        for k in (1, -1): s.wingside(k)
    def slosh(s, roll=0., pitch=0., amp=.02, ph=0., level=.56):
        """liquid inside the tank: a height field clipped to the tank walls"""
        c, y0, y1 = s.tb; nx, ny = 60, 80; X, Y = np.meshgrid(np.linspace(-1.44, 1.44, nx), np.linspace(y0 + .02, y1 - .02, ny)); bot = -1.545 + np.clip(np.abs(X) - .96, 0, None) * .64; top = -1.56 + level + math.tan(math.radians(roll)) * X + math.tan(math.radians(pitch)) * (Y - (y0 + y1) / 2) * .4 + amp * (np.sin(X * 5 + ph) + .6 * np.sin(Y * 4.1 - ph * 1.3 + X * 2) + .3 * np.sin(X * 13 - Y * 7 + ph * 2)); top = np.clip(top, bot + .004, -.615); n = nx * ny; v = np.concatenate([np.stack([X, Y, top], -1).reshape(-1, 3), np.stack([X, Y, bot], -1).reshape(-1, 3)]); q = np.arange(n).reshape(ny, nx); F = lambda i: np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); f = [F(q), F(q + n)[:, ::-1]]
        for e, r in ((q[0], 1), (q[-1], -1), (q[:, 0], -1), (q[:, -1], 1)): w = np.stack([e[:-1] + n, e[1:] + n, e[1:], e[:-1]], -1); f.append(w if r > 0 else w[:, ::-1])
        if s.fuelo is None: cur = s.cur; s.cur = s.sl[-1]; s.fuelo = s.add(mesh('fuel', v, np.concatenate(f), [M['fuel']])); s.cur = cur
        else: s.fuelo.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.fuelo.data.update()
    def wingside(s, k):
        n = 44; t = np.linspace(0, 1, n); xs = (1 - np.cos(t * np.pi)) / 2; th = lambda c: c * .62 * (.2969 * np.sqrt(xs) - .126 * xs - .3516 * xs ** 2 + .2843 * xs ** 3 - .1036 * xs ** 4) * 1.0; st = np.array([(1.35, 13.4, 6.9, -1.02, 1.05), (3.2, 14.35, 5.3, -.90, 1.0), (5.4, 15.45, 3.95, -.72, .95), (9.5, 17.35, 2.85, -.28, .85), (14, 19.5, 2.0, .28, .78), (16.6, 20.75, 1.45, .66, .72), (17.0, 21.0, 1.2, .80, .7), (17.35, 21.45, .95, 1.25, .65), (17.6, 22.05, .70, 2.3, .6)]); u = np.linspace(0, 8, 70); A = np.stack([np.interp(u, range(9), st[:, j]) for j in range(5)], 1); v = []
        for i, (x, y, c, z, q) in enumerate(A): h = th(c) * q; a = np.concatenate([np.stack([y + xs * c, z + h * 1.1 + .02 * c * np.sin(xs * np.pi)], -1), np.stack([y + xs[::-1] * c, z - h[::-1] * .75 + .02 * c * np.sin(xs[::-1] * np.pi)], -1)]); tl = ss(x, 16.6, 17.5) * 1.25; v.append(np.stack([np.full(len(a), x) - (a[:, 1] - z) * math.sin(tl), a[:, 0], z + (a[:, 1] - z) * math.cos(tl)], -1))
        v = np.concatenate(v); v[:, 0] *= k; f = grid(70, 2 * n, True); o = s.add(mesh('wing', v, f if k > 0 else f[:, ::-1], [M['wing'], M['blue']])); xc = np.abs(v[f].mean(1)[:, 0]); o.data.polygons.foreach_set('material_index', (xc > 16.9).astype(int))
        for u0, u1 in ((.6, 2.9), (3.1, 5.2)):        # flap and aileron gaps, track fairings
            q = np.linspace(u0, u1, 16); P = np.stack([np.interp(q, range(9), st[:, j]) for j in range(5)], 1); s.add(tube('gap', [(k * x, y + c * .74, z + c * .056 * w) for x, y, c, z, w in P], .012, 'dark', seg=5))
        for x in (4.0, 6.8, 9.2): y, c, z = [np.interp(x, st[:, 0], st[:, j]) for j in (1, 2, 3)]; e = sphere('ff', 1, 'wing', 24); e.scale = (.12, 1.15, .15); s.add(e, (k * x, y + c * .82, z - .20))
        # engine
        ex, ey, ez = k * 4.85, 12.5, -1.78; E_ = D.objects.new('eng', None); C.collection.objects.link(E_); s.add(E_, (ex, ey, ez)); P = lambda o, l=(0, 0, 0), r=(-90, 0, 0): s.add(o, l, r, E_)
        P(lathe('nac', [(.80, .55), (.84, .12), (.90, .02), (.95, .0), (1.0, .03), (1.06, .18), (1.12, .7), (1.13, 1.4), (1.08, 2.3), (.94, 3.1), (.88, 3.35), (.85, 3.3), (.85, 2.6)], 'white', 72)); P(lathe('lip', [(.835, .14), (.895, .022), (.95, -.003), (1.004, .028), (1.062, .17)], 'alu', 72)); P(lathe('duct', [(.80, .5), (.80, 1.4)], 'panel', 72)); P(lathe('core', [(.60, 2.2), (.62, 3.0), (.50, 3.9), (.42, 4.25), (.40, 4.2), (.40, 3.4)], 'hot', 60)); P(lathe('plug', [(.30, 3.6), (.27, 4.2), (.02, 4.95)], 'hot', 40)); P(lathe('back', [(.001, 1.0), (.82, 1.0)], 'dark', 40)); fan = D.objects.new('fan', None); C.collection.objects.link(fan); s.add(fan, (0, .60, 0), None, E_); s.spin.append(fan); s.add(lathe('spn', [(.001, -.34), (.05, -.30), (.16, -.12), (.23, .10), (.24, .22), (.001, .22)], 'dark', 40), (0, 0, 0), (-90, 0, 0), fan)
        a = np.linspace(-.22, 1.2, 40); sw = tube('sw', [(.10 * (1.6 - q * .2) * math.cos(q * 3.2) * (.4 + q), -.13 + .13 * q - .03, .10 * (1.6 - q * .2) * math.sin(q * 3.2) * (.4 + q)) for q in np.linspace(0, 1, 30)], .012, 'white'); s.add(sw, None, None, fan); rr = np.linspace(.20, .785, 12); bv = np.array([(c * math.cos(p) * .5, c * math.sin(p) * .5 + .12 * (r / .785) ** 2 - .05, r) for r in rr for c, p in ((w * (.12 + .18 * r), math.radians(28 + 38 * r)) for w in np.linspace(-1, 1, 7))]); bm = mesh('bl', bv, grid(12, 7), [M['fan']]); md = bm.modifiers.new('s', 'SOLIDIFY'); md.thickness = .012
        for i in range(24): q = bm if i == 0 else D.objects.new('bl', bm.data); (C.collection.objects.link(q), setattr(q.modifiers.new('s', 'SOLIDIFY'), 'thickness', .012)) if i else 0; s.add(q, (0, .04, 0), (0, i * 15, 0), fan)
        pv = np.array([(sx * w, y, z) for y, z, w in ((.7, 1.02, .10), (3.6, .86, .12), (4.9, 1.02, .05), (4.9, 1.20, .04), (3.4, 1.32, .13), (1.6, 1.30, .08)) for sx in (-1, 1)]); s.add(mesh('pyl', pv, np.array([(2 * i, 2 * i + 1, 2 * ((i + 1) % 6) + 1, 2 * ((i + 1) % 6)) for i in range(6)] + [(0, 2, 4, 6), (0, 6, 8, 10), (1, 7, 5, 3), (1, 11, 9, 7)]), [M['white']], smooth=False), None, None, E_)
    def gear(s, a, b):
        s.cabin(a, b); s.windows(a, b); s.wh = []
        for k in (1, -1):
            for j in (0, 1): w = lathe('ty', TY(.56, .20), 'tyre', 64); s.add(w, (k * .66, (a + b) / 2 - .25 + .0 * j, -1.18 - .30 * j + .10)); h = lathe('hb', [(.001, -.10), (.10, -.10), (.13, -.05), (.24, -.06), (.31, -.13), (.33, -.13), (.33, .13), (.31, .13), (.24, .06), (.13, .05), (.10, .10), (.001, .10)], 'hub', 48); s.add(h, (k * .66, (a + b) / 2 - .25, -1.08 - .30 * j)); s.wh += [w, h]
            s.add(tube('st', [(k * .66, (a + b) / 2 - .25, -.86), (k * 1.6, (a + b) / 2 - .15, -.80)], .085, 'alu')); s.add(tube('st2', [(k * .85, (a + b) / 2 + .35, -.80), (k * 1.55, (a + b) / 2 + .1, -.86)], .035, 'white')); s.add(tube('hy', [(k * .3, a + .2, -.75), (k * .35, a + 1.2, -.72), (k * .2, b - .2, -.78)], .018, 'orange'))
        for k in range(5): s.add(tube('pp', [(-.2 + k * .1, a + .1, -.66 - .02 * k), (-.2 + k * .1, b - .1, -.66 - .02 * k)], .014, 'alu'))
        s.rbx((.30, .5, .42), 'orange', .05, (0, b - .6, -1.0))
    def bulk(s, a, b):
        s.deck(a, a + 1.25); y = a + 1.25; c = float(cen(y)); r = float(rad(y)) - T - .01; Rr = 2.35; d = Rr - math.sqrt(Rr ** 2 - r ** 2); al = np.linspace(0, math.asin(r / Rr), 26); s.add(lathe('dome', [(max(Rr * math.sin(q), .001), Rr * math.cos(q) - Rr + d) for q in al], 'primer', 96), (0, y, c), (-90, 0, 0)); s.add(lathe('hub', [(.001, d - .03), (.22, d - .035), (.23, d - .05)], 'alu', 48), (0, y, c), (-90, 0, 0))
        for i in range(18): p = i * math.pi / 9; s.add(tube('rs', [(math.cos(p) * Rr * math.sin(q), y + Rr * math.cos(q) - Rr + d - .012, c + math.sin(p) * Rr * math.sin(q) * 1.0) for q in al[3:]], .020, 'alu', seg=6))
        for q in al[[10, 17, 24]]: s.add(tube('rr', [(math.cos(p) * Rr * math.sin(q), y + Rr * math.cos(q) - Rr + d - .012, c + math.sin(p) * Rr * math.sin(q)) for p in np.linspace(0, 2 * np.pi, 90, endpoint=False)], .016, 'alu', closed=True, seg=6))
        for k in (1, -1): s.rbx((.62, .55, 1.75), 'bin', .02, (k * .98, a + .40, FZ + .88)); [s.rbx((.26, .02, .36), 'alu', .012, (k * (.84 + .28 * i), a + .12, FZ + z)) for i in range(2) for z in (.30, .72, 1.2)]
    def tail(s, a, b):
        c = float(cen(35)); s.apu = D.objects.new('apu', None); C.collection.objects.link(s.apu); s.add(s.apu, (0, a + .35, float(cen(a + .8)))); P = lambda o, l=(0, 0, 0), r=(-90, 0, 0): s.add(o, l, r, s.apu)
        P(lathe('in', [(.10, .0), (.30, -.05), (.36, .02), (.36, .30), (.27, .42)], 'alu', 60)); P(lathe('c1', [(.27, .40), (.40, .55), (.42, .95), (.30, 1.10)], 'hot', 60)); P(lathe('c2', [(.30, 1.08), (.34, 1.2), (.34, 1.9), (.24, 2.1), (.22, 4.1), (.19, 4.1)], 'alu', 60)); P(lathe('gn', [(.001, .1), (.14, .1), (.14, .5), (.001, .5)], 'dark', 40), (.44, .1, -.12)); P(lathe('gn2', [(.001, .1), (.11, .1), (.11, .55), (.001, .55)], 'orange', 40), (-.42, .15, -.14)); f = D.objects.new('af', None); C.collection.objects.link(f); s.add(f, (0, .06, 0), None, s.apu); s.spin.append(f); s.add(lathe('sp', [(.001, -.14), (.07, -.04), (.10, .06), (.001, .06)], 'white', 30), None, (-90, 0, 0), f)
        for i in range(16): s.add(rbox('ab', (.055, .015, .21), 'alu', .004), (math.sin(i * math.pi / 8) * .20, 0, math.cos(i * math.pi / 8) * .20), (0, i * 22.5, 28), f)
        for i in range(7): q = i * .9; P(tube('ap', [(math.cos(q) * .40, .5, math.sin(q) * .40), (math.cos(q + .5) * .47, .85, math.sin(q + .5) * .47), (math.cos(q + 1) * .38, 1.35, math.sin(q + 1) * .38)], .016, ('wire', 'alu', 'wire2')[i % 3]), (0, 0, 0), (0, 0, 0))
        [s.add(tube('mt', [(k * .3, a + .9, float(cen(a + .8)) + .3), (k * .85, a + .6, float(cen(a + .6)) + .85)], .028, 'primer')) for k in (1, -1)]
        # fin and tailplane
        n = 40; t = np.linspace(0, 1, n); xs = (1 - np.cos(t * np.pi)) / 2; pf = .6 * (.2969 * np.sqrt(xs) - .126 * xs - .3516 * xs ** 2 + .2843 * xs ** 3 - .1036 * xs ** 4)
        def fin(st, vert, k=1, m=('blue', 'orange')):
            v = np.concatenate([np.concatenate([np.stack([y + xs * c_, h * pf * c_], -1), np.stack([y + xs[::-1] * c_, -h * pf[::-1] * c_], -1)]) for _, y, c_, h in st]); e = np.repeat([q[0] for q in st], 2 * n); V = np.stack([v[:, 1], v[:, 0], e], -1) if vert else np.stack([k * e, v[:, 0], 1.02 + (e - .3) * .12 + v[:, 1]], -1); f = grid(len(st), 2 * n, True); o = s.add(mesh('fin', V, f if (not vert and k > 0) else f[:, ::-1], [M[m[0]], M[m[1]]])); return o, V, f
        H = np.linspace(0, 1, 41); z0 = 1.55; o, V, f = fin([(z0 + h * 6.5, 33.55 + h * 4.2, 4.5 - h * 2.5, .62) for h in H], True); fc = (V[f].mean(1)[:, 2] - z0) / 6.5; o.data.polygons.foreach_set('material_index', ((fc > .62) & (fc < .72) | (fc > .80)).astype(int))
        s.add(lathe('cap', [(.001, 0), (.001, .01)], 'blue', 8))
        for k in (1, -1): fin([(.3 + h * 6.0, 33.4 + h * 3.1, 3.7 - h * 2.3, .55) for h in H], False, k, ('wing', 'wing'))
def TY(r, w): a = np.linspace(-1.25, 1.25, 11); p = [(r * .60, -w * .52), (r * .74, -w * .66)] + [(r - .10 + .10 * math.cos(q) - (.012 if abs(i - 5) in (1, 3) else 0), w * .72 * math.sin(q)) for i, q in enumerate(a)] + [(r * .74, w * .66), (r * .60, w * .52)]; return p
