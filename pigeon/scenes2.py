# scenes 7 to 25 (runs inside film.py)
UP, DN = Vector((0, 0, 1)), Vector((0, 0, -1))
FIST = dict(thumb=40, index=74, middle=78, ring=80, pinky=82)
@shot
class s07(Chain):
    """a prankster lights a fire for fun, winks and hushes us; behind him everybody believes it"""
    expo = .1
    def build(s):
        s.ground(((9, .06), (60, .3), (420, 1.6), (900, 6), (5200, 40))); robemats(); pine(s); nature(s.F, (-6, 6, -5, 9), [(0, 0, .95), (.25, 1.15, .6)], s.tr, wedge((0, -4), 90, 36)); c = s.c = V(0, 0, h1(0, 0)); g0 = np.random.default_rng(4)
        for i in range(13): a = i * 2.4; r = .20 + .012 * i; q = c + V(r * math.cos(a), r * math.sin(a), .05 + .012 * i); d = V(-math.sin(a), math.cos(a), g0.normal() * .15) * g0.uniform(.24, .4); log(q - d, q + d, g0.uniform(.026, .045), 700 + i, k=16)
        ring(s.F[0], c, .72, 12, 4); s.f = Fire(c + V(0, 0, .06), 1.7, 'fireA', 120, 2, 0, .15, embers=70); s.lk = licks(c, 6, 5, .30)
        g = s.g = Guy('dold', (.26, 1.12, h1(.26, 1.12)), 8); robe(g, 'wool', seed=4); w = g.w; bpy.context.view_layer.update(); m = Vector(g.pt('head')) + g.d((0, -.115, .035)); h0_ = g.mw @ g.pb['head'].matrix; lf = g.d((1, 0, 0)); fw = g.d((0, -1, 0))
        A0 = {'spine_01': (12, 0, 0), 'spine_02': (10, 0, 0), 'neck_01': (4, 0, 0), 'head': (-6, 0, 0)}; A1 = {'spine_02': (3, 0, 0), 'neck_01': (3, 0, 8), 'head': (4, 0, 14)}; A2 = {'spine_02': (5, 0, 0), 'neck_01': (4, 0, 4), 'head': (4, -7, 8)}
        g.pose([(0, A0, (0, -.06, -.03)), (.35, A0, (0, -.06, -.03)), (.85, A1, (0, 0, 0)), (1.15, A1, (0, 0, 0)), (1.45, A2, (0, 0, 0)), (2.3, A2, (0, 0, 0))]); g.stick('r', [(0, w((-.22, -.46, .92)), Vector(c + V(.05, .1, .25))), (.35, w((-.22, -.46, .92)), Vector(c + V(.05, .1, .25))), (.9, w((-.36, -.28, 1.05)), w((-.52, -.7, 1.62))), (2.3, w((-.37, -.27, 1.05)), w((-.55, -.7, 1.62)))]); g.grip('r', 74, 40); s.T = torch(); g.hold('r', s.T, 0); s.tf = Fire((0, 0, 0), .55, 'fireA', 8, 1, .7, .1, 1, .95)
        g.fingers('l', dict(thumb=35, index=(4, 6, 4), middle=(82, 88, 50), ring=(86, 90, 50), pinky=(88, 90, 50))); bpy.context.view_layer.update(); hb = lambda: g.mw @ g.pb['head'].matrix; ml = h0_.inverted() @ m; fl = h0_.to_3x3().inverted() @ fw; ul = h0_.to_3x3().inverted() @ UP; T_ = (1.05, 1.15, 1.25, 1.35, 1.45, 2.3); LP = []
        for tt in T_: look.S.frame_set(int(1 + tt * 30)); bpy.context.view_layer.update(); h_ = hb(); LP.append((h_ @ ml, (h_.to_3x3() @ fl).normalized(), (h_.to_3x3() @ ul).normalized()))          # the lips move with the head, and the finger with the lips
        off = [Vector((0, 0, 0))] * len(T_)
        for it in range(2):
            g.arm('l', [(0, w((.42, -.16, .98)), DN + fw * .5, -lf, w((.6, .4, 1.0))), (.55, w((.42, -.20, 1.02)), DN + fw * .5, -lf, w((.6, .4, 1.0)))] + [(tt, a + b * .045 + DN * .165 + lf * .012 + o, c - lf * .12, -lf * .8 - b * .55, w((.52, -.12, .92))) for tt, (a, b, c), o in zip(T_, LP, off)])
            if not it: off = [a + b * .030 - c * .034 - lf * .014 - Vector(g.tips('l', tt, ('index',))[0]) for tt, (a, b, c) in zip(T_, LP)]
        g.face([(0, {**{k: 0 for k in hface.SMILE}, 'eyeBlinkRight': 0}), (.8, {**{k: 0 for k in hface.SMILE}, 'eyeBlinkRight': 0}), (1.1, {**hface.SMILE, 'eyeBlinkRight': 0}), (1.62, {'eyeBlinkRight': 0}), (1.70, {'eyeBlinkRight': 1}), (1.86, {'eyeBlinkRight': 1}), (1.96, {'eyeBlinkRight': 0})])
        s.fires((0, 18, 26, 34, 44, 56, 70), (0, 12000, 20000, 60000, 90000, 150000, 260000)); s.fr = s.fr[1:] + [Beacon(x, y, h1(x, y) - .3, hh, pw, i + 20, i * .7) for i, (x, y, hh, pw) in enumerate(((-330, 120, 26, 30000), (-260, 520, 34, 60000), (360, 640, 38, 90000), (-420, 950, 50, 150000), (-560, 1650, 70, 260000)))]; s.k = area(tuple(c + V(.5, -.7, .45)), tuple(c + V(.25, 1.1, 1.45)), .6, 14, (1.0, .64, .38)); area(tuple(c + V(-3, 3.2, 3.0)), tuple(c + V(0, 1.1, 1.3)), 1.2, 60, (.45, .60, 1.0))
    def frame(s, t, d):
        s.set(t); c0 = s.c; p = np.array(s.T[0].matrix_world @ Vector((0, 0, .50))); c = kcam([(0, c0 + V(.55, -2.75, 1.05), c0 + V(-.10, .9, 1.02), 36), (.95, c0 + V(.52, -1.85, 1.42), c0 + V(.02, 1.1, 1.42), 36), (d, c0 + V(.54, -1.70, 1.45), c0 + V(.02, 1.1, 1.44), 36)], t, focus=c0 + V(.24, 1.0, 1.5), fstop=6.3)
        s.f.frame(t, c, 1, .55 + .45 * ease(t / .5)); [q.frame(t, c, .9) for q in s.lk]; s.tf.loc = p; s.tf.o.location = p; s.tf.frame(t, c); [f.frame(t, c, ease((t - q) / .18), ease((t - q) / .4)) for f, q in zip(s.fr, (1.12, 1.30, 1.47, 1.62, 1.75, 1.86, 1.4, 1.36, 1.55, 1.7, 1.84))]
# ---------- the note and the pigeon ----------
class Room(Shot):
    """a table by an open window at golden hour"""
    haze = {}
    def table(s, z=.90, w=1.7, d=.95):
        scan('oak', 'wood_table_worn', 1.1, 'rest', tint=(.95, .80, .62), bump=.8, dist=.004, rough=(.45, .85), haze=False); scan('planks', 'weathered_brown_planks', 1.6, 'rest', tint=(.7, .58, .45), bump=1, dist=.01, haze=False)
        g = np.random.default_rng(3); plain('gap', (.02, .012, .008), .9, haze=False); poly('under', *box((0, 0, z - .06), (w - .02, d - .02, .06)), 'gap')
        for i in range(5): v, f = box((0, 0, 0), (w, d / 5 - .004, .045), None, .006); v = v + g.normal(size=v.shape) * .0005; poly('plank', v + V(0, (i - 2) * d / 5, z - .0225 + g.normal() * .0012), f, 'oak', rest=v + V(i * 3.1, i * .37, 0))
    def wall(s, y=1.5, hole=(-.25, .75, 1.15, 2.05)):
        """stone wall with a deep window that shows the hills"""
        scan('plaster', 'Plaster001', 1.6, 'world', tint=(1.10, .86, .62), sat=.8, bump=.8, dist=.02, dirt=(.20, .13, .08), dk=.55, dsc=1.5, haze=False); ashlar('ash2', .24, (1.05, .84, .60)); x0, x1, z0, z1 = hole; B = Blocks()
        for c, sz in (((x0 - 2, y + .2, 1.5), (4, .4, 3.2)), ((x1 + 2, y + .2, 1.5), (4, .4, 3.2)), (((x0 + x1) / 2, y + .2, z0 / 2 - .05), (x1 - x0, .4, z0 + .1)), (((x0 + x1) / 2, y + .2, z1 + .6), (x1 - x0, .4, 1.2))): B.box(c, sz)
        B.done('ash2')
PINCH = dict(thumb=(22, 26, 18), index=(48, 42, 22), middle=(58, 52, 30), ring=(70, 62, 35), pinky=(76, 66, 38))
def paper(name='paper', txt=None):
    """old parchment: fibres, stains, darker torn edge; the ink image is revealed from right to left by the pen"""
    m, n = look.new(name); uv = n('ShaderNodeTexCoord').outputs['UV']; v = n.attr('rest', True); c = n.mix(n.ramp(n.noise(v, 9, 6, .65), .35, .68), (.62, .46, .27), (.80, .66, .45)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 260, 3, .6), .45, .7), .35), c, (.42, .28, .15)); s = n('ShaderNodeSeparateXYZ'); n.link(uv, s.inputs[0]); e = n.m('MINIMUM', n.m('MINIMUM', s.outputs[0], n.m('SUBTRACT', 1, s.outputs[0])), n.m('MINIMUM', s.outputs[1], n.m('SUBTRACT', 1, s.outputs[1]))); c = n.mix(n.ramp(n.m('ADD', e, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, 30, 4), .5), .05)), .07, .0), c, (.20, .10, .04))
    if txt: t = n('ShaderNodeTexImage', image=txt); n.link(uv, t.inputs[0]); sp = n('ShaderNodeSeparateColor'); n.link(t.outputs[0], sp.inputs[0]); g = n('ShaderNodeValue'); g.name = 'ink'; c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', sp.outputs[0], n.m('LESS_THAN', sp.outputs[1], g.outputs[0])), n.ramp(n.noise(v, 120, 3), .25, .6, .75, 1)), c, (.012, .008, .008))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .85, 'Specular IOR Level': .2, 'Subsurface Weight': .15, 'Subsurface Scale': .004}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .6, 'Distance': .0006}); n.link(n.noise(v, 150, 5, .7), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
EN = bool(os.environ.get('EN')); LAT = D0 + '/../popcorn/rubik-la.ttf'
def inkeng(w, h, lines=('DANGER!', 'RUN!')):
    """the same note in English, written from left to right"""
    from PIL import Image, ImageDraw, ImageFont; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(LAT, 160); G = np.zeros((h, w), np.float32); path = []; n = len(lines); lh = h / n; xx = np.arange(w)
    for i, t in enumerate(lines): bb = d.textbbox((0, 0), t, font=f); tw = bb[2] - bb[0]; x = 60 + 130 * i; y = int(lh * i + (lh - (bb[3] - bb[1])) / 2); d.text((x - bb[0], y - bb[1]), t, font=f, fill=255); G[int(lh * i):int(lh * (i + 1))] = (i + np.clip((xx - x) / tw, 0, 1)) / n; path.append((x + tw, x, y + (bb[3] - bb[1]) / 2))
    a = np.zeros((h, w, 4), np.float32); a[..., 0] = np.asarray(im, np.float32) / 255; a[..., 1] = G; a[..., 3] = 1; q = D.images.new('ink', w, h, float_buffer=True); q.colorspace_settings.name = 'Non-Color'; q.pixels.foreach_set(a[::-1].ravel()); q.update(); return q, path, (w, h)
def inktext(lines=('סכנה', 'תברח'), w=900, h=620):
    """red = ink, green = the moment each spot is written (0..1, right to left, line after line)"""
    if EN: return inkeng(w, h)
    from PIL import Image, ImageDraw, ImageFont; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(D0 + '/../popcorn/rubik-he.ttf', 235); G = np.zeros((h, w), np.float32); path = []
    n = len(lines); lh = h / n
    for i, t in enumerate(lines): bb = d.textbbox((0, 0), t, font=f); tw = bb[2] - bb[0]; x = w - 90 - tw; y = int(lh * i + (lh - (bb[3] - bb[1])) / 2); d.text((x - bb[0], y - bb[1]), t, font=f, fill=255); d.polygon([(x - 78, y - 6), (x - 40, y - 2), (x - 50, y + 105), (x - 68, y + 105)], fill=255); d.ellipse((x - 76, y + 122, x - 42, y + 156), fill=255); x -= 80; tw += 80; xx = np.arange(w); G[int(lh * i):int(lh * (i + 1))] = (i + np.clip((w - 90 - xx) / tw, 0, 1)) / n; path.append((x, x + tw, y + (bb[3] - bb[1]) / 2))
    a = np.zeros((h, w, 4), np.float32); a[..., 0] = np.asarray(im, np.float32) / 255; a[..., 1] = G; a[..., 3] = 1; q = D.images.new('ink', w, h, float_buffer=True); q.colorspace_settings.name = 'Non-Color'; q.pixels.foreach_set(a[::-1].ravel()); q.update(); return q, path, (w, h)
def sheet(name, w, h, mat, amp=.004, seed=1, n=40, m=28, curlx=0.0):
    g = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); x, y = (u - .5) * w, (v - .5) * h; ed = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); x = x + .012 * w * pn(v * 9 + 3, u * 2) * (ed < .001); y = y + .012 * h * pn(u * 9, v * 2 + 8) * (ed < .001); z = amp * (1.1 + np.abs(fb(x * 22 + seed, y * 22, 3))) * .5 + curlx * (np.abs(u - .5) * 2) ** 4; return poly(name, np.stack([x.ravel(), y.ravel(), z.ravel()], -1), grid(n, m), mat, uv=np.stack([u.ravel(), v.ravel()], -1))
def dayroom(s, az=62, el=20): sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=0, light=.45, view=.9, sat=1.1); sun(az, el, 7.0, (1.0, .74, .46), 1.0)
@shot
class s08(Room):
    """a hand writes the warning; the pigeon tilts its head and reads along"""
    def build(s):
        dayroom(s, 145, 24); area((-1.0, .85, 1.75), (0, -.05, .92), .5, 34, (1.0, .76, .48)); area((1.1, -.9, 1.7), (0, 0, .95), .9, 9, (.62, .74, 1.0)); s.table(); s.wall(1.35); z = .90; im, s.path, (s.iw, s.ih) = inktext(); paper('paper', im); plain('reed', (.36, .22, .09), .6, (.20, .11, .04), 60, .5, .001); plain('clay', (.30, .13, .06), .75, (.20, .08, .035), 30, .6, .002); plain('ink', (.006, .006, .008), .15, bump=0, spec=.5)
        s.pw, s.ph_ = .30, .205; s.pc = V(0, -.10, z + .001); s.p = place(sheet('note', s.pw, s.ph_, 'paper', .0035, 3), s.pc, 0)
        t = np.linspace(0, 1, 30); r = np.interp(t, [0, .15, .5, .8, .9, 1], [.026, .034, .040, .026, .020, .024]); v, f = tube(np.stack([t * 0, t * 0, t * .065], -1), r, 40, True); poly('pot', v + V(.215, .035, z), f, 'clay'); v, f = tube(np.stack([t[:4] * 0, t[:4] * 0, np.linspace(.055, .0652, 4)], -1), [.017] * 4, 30); poly('inkw', v + V(.215, .035, z + .0006), f, 'ink')
        s.b = Bird(); s.b.wings(fold=1, tail=0); g = s.g = s.you2((-.02, -.62, 0), 180); w = g.w; s.g = g; sp = {'spine_01': (14, 0, 0), 'spine_02': (12, 0, 0), 'spine_03': (8, 0, 0), 'neck_01': (14, 0, 0), 'head': (16, 0, 0)}; g.pose([(0, sp, (0, 0, -.02))])
        # the pen point follows the letters; the hand is carried along with it
        g.fingers('r', PINCH); d = 1.8; s.keys = []; K_ = []
        off = None; T0 = [0]
        for k in range(28): tt = k / 27 * d; q = s.pen(min(1, .10 + tt / 1.45)); K_.append((tt, q))
        fw = Vector((-.62, .70, -.32)); pm = Vector((-.45, -.55, -.62)); wr0 = Vector(K_[0][1]) + Vector((.075, -.105, .075)); g.arm('r', [(0, wr0, fw, pm, (.60, -.75, 1.0))]); a, b = g.tips('r', 0); mid = Vector((a + b) / 2); corr = Vector(K_[0][1]) + Vector((.016, -.022, .046)) - mid
        g.arm('r', [(tt, Vector(q) + Vector((.075, -.105, .075)) + corr + Vector((0, 0, .004 * abs(math.sin(23 * tt)))), fw, pm, (.60, -.75, 1.0)) for tt, q in K_]); a, b = g.tips('r', 0); mid = (a + b) / 2; tip = K_[0][1]; dr = nrm_(mid - tip); v, f = tube(np.stack([tip + dr * x for x in np.linspace(.0, .20, 24)]), np.interp(np.linspace(0, 1, 24), [0, .06, .12, 1], [.0006, .0030, .0040, .0046]), 16); pen = poly('pen', v, f, 'reed', rest=v); g.fix('r', [pen], 0)
        lf = Vector((-1, 0, 0)); g.arm('l', [(0, (-.235, -.235, z + .040), Vector((.30, .9, -.18)), DN, (-.55, -.7, 1.0))]); g.fingers('l', dict(thumb=(10, 15, 10), index=(12, 20, 14), middle=(12, 22, 16), ring=(14, 24, 16), pinky=(16, 26, 18)), spread=5)
    def you2(s, loc, yaw): g = Guy('dman', loc, yaw); g.recolor('casualsuit', .56, top=(.36, .020, .016)); g.pores(.38); g.realskin(); return g
    def pen(s, u):
        n = len(s.path); i = min(n - 1, int(u * n)); k = u * n - i; x0, x1, y = s.path[i]; x = x1 + (x0 - x1) * k; y = y + 46 * math.sin(k * 26); return s.pc + V((x / s.iw - .5) * s.pw, (.5 - y / s.ih) * s.ph_, .004)
    def frame(s, t, d):
        s.set(t); u = min(1, .10 + t / 1.45); M['paper'].node_tree.nodes['ink'].outputs[0].default_value = u; tl = -14 + 26 * ease((t - .35) / .22) - 20 * ease((t - 1.05) / .25); s.b.body(.92 + .08 * math.sin(5 * t), (-112 + tl * .6, -34 + 8 * math.sin(3 * t)), 'stand'); s.b.put(V(-.13, .155, .90 + .102), (.72, -.70, 0), 0); kcam([(0, V(.10, -.33, 1.40), V(.0, -.035, .92), 33), (d, V(.05, -.31, 1.34), V(-.01, .0, .935), 34)], t, focus=s.pen(u), fstop=7, shake=.002)
def nrm_(a): a = np.asarray(a, float); return a / np.linalg.norm(a)

@shot
class s09(Room):
    """macro: two hands pull the red thread tight around the rolled note on the pigeon's leg"""
    def build(s):
        dayroom(s, 145, 24); area((-.50, -.34, 1.28), (0, -.04, .94), .16, 5.5, (1.0, .84, .66)); area((.30, -.42, 1.02), (0, -.03, .94), .25, 2.4, (.88, .92, 1.0)); area((1.0, .9, 1.5), (0, 0, .97), .7, 16, (.60, .74, 1.0)); s.table(); s.wall(1.55); z = s.z = .90; paper('paper'); plain('thread', (.42, .012, .012), .9, sc=600, bump=1, dist=.0004); s.b = Bird(); s.b.wings(fold=1, tail=0)
        t = np.linspace(0, 1, 60); a = t * 2 * np.pi * 2.6; r = .0022 + .0022 * t; s.lg = V(.0012, -.021, -.076); v, f = tube(np.stack([np.linspace(0, 0, 12), np.zeros(12), np.linspace(-.015, .015, 12)], -1), .0046, 20); roll = poly('roll', v, f, 'paper', uv=np.full((len(v), 2), .5)); L = [roll]
        for e in (-.0151, .0151): L.append(poly('spiral', *tube(np.stack([r * np.cos(a), r * np.sin(a), np.full(60, e)], -1), .0004, 6), 'ink' if 'ink' in M else 'thread'))
        s.roll = L; s.you_ = g = Guy('dman', (0, -.62, 0), 180); g.recolor('casualsuit', .56, top=(.36, .020, .016)); g.pose([(0, {'spine_01': (12, 0, 0), 'spine_02': (12, 0, 0), 'spine_03': (6, 0, 0), 'neck_01': (14, 0, 0), 'head': (14, 0, 0)}, (0, 0, -.02))]); s.c = V(0, 0, z + .102); k = s.c + V(0, -.024, -.070); s.kn = k
        g.pores(.38); g.realskin()
        for sd, sx in (('r', 1), ('l', -1)):          # the hands come from our side, one on each side of the leg: nothing passes through the bird
            g.fingers(sd, PINCH); f = Vector((-sx * .66, .74, -.12)); n = Vector((-sx * .42, -.22, -.88)); wr = Vector(k) + Vector((sx * .125, -.135, .030)); el = (sx * .52, -.62, 1.0); g.arm(sd, [(0, wr, f, n, el)]); a_, b_ = g.tips(sd, 0); corr = Vector(k) + Vector((sx * .036, -.036, -.003)) - Vector((a_ + b_) / 2); g.arm(sd, [(tt, wr + corr + Vector((sx * x, 0, x * .25)), f, n, el) for tt, x in ((0, -.006), (.25, -.008), (.55, .010), (.72, .007), (.95, .012), (1.2, .012))])
        s.th = []
    def frame(s, t, d):
        s.set(t); s.b.body(1.0, (-60 + 10 * math.sin(4 * t), -48 + 6 * math.sin(7 * t)), 'stand'); s.b.put(s.c, (.92, -.38, 0)); s.b.root.rotation_mode = 'QUATERNION'; R = np.array(s.b.root.rotation_quaternion.to_matrix()); q = s.c + R @ s.lg
        for o in s.roll: o.location = q + R @ V(0, -.0082, 0); o.rotation_euler = (0, math.radians(4), 0)
        [D.objects.remove(o) for o in s.th]; pl = {k: sum(np.array(s.you_.pt(f'{n}_03_{k}', True)) for n in ('thumb', 'index')) / 2 for k in 'lr'}; u = ease((t - .22) / .4); r = .0082 + .004 * (1 - u); c = q + R @ V(0, -.0048, 0); a = np.linspace(0, 2 * np.pi * 3, 90); s.th = [poly('loop', *tube(np.stack([c[0] + r * .72 * np.cos(a), c[1] + r * np.sin(a), c[2] + (a / 19 - .5) * .006], -1), .0007, 6, False), 'thread')]
        kn = c + V(0, -r, 0); s.th.append(poly('knot', *(lambda v, f: (v * .0022 + kn, f))(*sphere(12, 8)), 'thread'))
        for k, sx in (('r', 1), ('l', -1)): e = pl[k]; sg = .010 * (1 - u); s.th.append(poly('str', *tube(sdf_cat([kn, (kn + e) / 2 + V(0, 0, -sg), e, e + V(sx * .012, -.004, -.018), e + V(sx * .010, -.002, -.045)], 40), .0007, 6), 'thread'))
        kcam([(0, V(-.05, -.36, 1.05), V(.0, -.02, .948), 46), (d, V(.04, -.32, 1.02), V(.004, -.02, .942), 48)], t, focus=kn, fstop=6.3, shake=.002)
def sdf_cat(P, n): from sdf import catmull; return catmull([tuple(map(float, p)) for p in P], n)
DAYL = dict(sun=(-.6, .8, .3), far=5200, near=120, warm=(.86, .66, .44), cool=(.42, .50, .62), max=.85)
class Day(Shot):
    """the same hills in clear morning light"""
    haze = DAYL; saz, sel = 205, 34
    def day(s, view=1.45, light=.58): W_.CLOUDS[0] = True; sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=0, light=light, view=view, sat=1.0, tint=(.98, 1.10, 1.02), sun_az=s.saz, src_az=-34, lift=1.75, gold=1.0); sun(s.saz, s.sel * .62, 5.4, (1.0, .76, .50), .8); landmat(); W_.CLOUDS[0] = False; s.F = flora(); s.tr = trees('ab')
    def friend(s, loc, yaw, **k): g = Guy('dafm', loc, yaw, **k); return g
@shot
class s10(Day):
    """the pigeon shoots past the friend who waves at it: it does not know him"""
    saz, sel = 318, 36
    def build(s):
        s.day(); terrain((0, -4), ((12, .07), (46, .25), (260, 1.4), (900, 6), (5200, 40))); city((-150, 40, 46), 150); sea(); keep = lambda x, y: (np.hypot(x + 150, y - 40) > 58); nature(s.F, (-9, 3, -26, 14), [(0, 0, .5)], None, far=False, dens=.55); scatter(s.F[2], 2600, (-190, 10, -90, 110), 51, (.8, 2.6), [(0, 0, 3)], .05, clump=14, keep=keep); scatter(s.F[0], 900, (-90, 6, -50, 50), 52, (.15, 1.0), [(0, 0, 2)], .3, tilt=.4, power=3, keep=keep); scatter(s.tr, 900, (-420, -14, -320, 360), 53, (.9, 1.8), [], .1, tilt=.05, clump=50, keep=keep); s.b = Bird(); g = s.g = s.friend((-.35, 0, h1(-.35, 0)), 10); w = g.w; lf = g.d((1, 0, 0)); fw = g.d((0, -1, 0)); K1, K2 = [], []
        T0 = 1.28
        for i in range(16):
            tt = i * .115; q = math.sin(tt * 13); up = 1 - ease((tt - 1.45) / .35)
            if tt < 1.5: K1.append((tt, w((.42 + .16 * q, -.10, 2.02 - .05 * abs(q))), UP + lf * (.15 + .5 * q), fw, w((.75, .15, 1.4)))); K2.append((tt, w((-.42 + .16 * q, -.10, 2.02 - .05 * abs(q))), UP + lf * (-.15 + .5 * q), fw, w((-.75, .15, 1.4))))
        for K__, sx, sd in ((K1, 1, 'l'), (K2, -1, 'r')): K__ += [(1.95, w((sx * .40, -.28, 1.20)), fw + lf * sx * .6, UP, w((sx * .7, .3, 1.0))), (2.6, w((sx * .42, -.26, 1.17)), fw + lf * sx * .7, UP, w((sx * .7, .3, 1.0)))]; g.arm(sd, K__); g.grip(sd, 10, 6, 0, 6)
        g.pose([(0, {'neck_01': (-8, 0, 0), 'head': (-12, 0, 0)}), (1.05, {'spine_03': (-6, 0, 0), 'neck_01': (-14, 0, 0), 'head': (-20, 0, 0)}), (1.65, {'spine_02': (0, 0, 22), 'spine_03': (0, 0, 26), 'neck_01': (-4, 0, 24), 'head': (-8, 0, 36)}), (2.6, {'spine_02': (0, 0, 26), 'spine_03': (0, 0, 28), 'neck_01': (0, 0, 24), 'head': (-4, 0, 36)})]); g.step('l', [(1.25, 0, 0, 0), (1.45, .03, .02, .05), (1.65, .05, .08, 0)]); g.face([(0, hface.SMILE), (1.3, hface.SMILE), (1.7, {**{k: 0 for k in hface.SMILE}, 'browInnerUp': 1, 'mouthFrownLeft': .7, 'mouthFrownRight': .7})])
    def frame(s, t, d):
        s.set(t); z0 = h1(-.35, 0); u = (t - 1.28); y = 9.5 * u + 1.2 * u * abs(u); dz = s.b.fly(t, 4.3); p = V(.42, y, z0 + 2.12 + .10 * math.sin(2 * t) + dz); s.b.put(p, (.03, 1, .03 * math.cos(2 * t)), 5 * math.sin(2.2 * t)); e = ease((t - 1.05) / .85); c = kcam([(0, V(0, 0, 0), V(0, 0, 0), 35), (d, V(0, 0, 0), V(0, 0, 0), 35)], t, focus=p, fstop=9) if 0 else None; q = p + V(1.55, .55 - 1.5 * e, .02 - .25 * e); a = p * (1 - .55 * e) + V(-.35, .2, z0 + 1.55) * .55 * e; fr = V(-.35, 0, z0 + 1.45); q = (p + V(1.42, .28, .05)) * (1 - e) + (fr + V(2.5, -.9, .05)) * e; a = (p + V(-.1, .14, -.05)) * (1 - e) + fr * e; cam(q + hand(t, .01), a, 32, focus=p * (1 - e) + V(-.3, 0, z0 + 1.6) * e, fstop=8)
@shot
class s00(s10):
    """opening of the trial version: we chase the pigeon low over the bushes toward the waving friend; it flies right past his face"""
    PASS = 1.62
    def frame(s, t, d):
        s.set(min(2.55, max(0, t * 1.28 / s.PASS) if t < s.PASS else 1.28 + (t - s.PASS))); z0 = h1(-.35, 0); u = t - s.PASS; y = 8.6 * u; dz = s.b.fly(t, 4.4); lo = ease((u + 1.5) / 1.2); p = V(.40 + .45 * (1 - lo) * math.sin(2.4 * t), y, max(z0 + 1.72 + .28 * lo, h1(.40, y) + 1.0) + .07 * math.sin(3 * t) + dz); s.b.put(p, (.05 - .5 * (1 - lo) * math.cos(2.4 * t) * .3, 1, .06), 7 * math.sin(2.4 * t)); e = ease((u - .02) / .85); fr = V(-.35, 0, z0 + 1.47)
        bk = p + V(-.20 + .1 * math.sin(1.3 * t), -1.05, .20); bk[2] = max(bk[2], h1(bk[0], bk[1]) + .55); q = bk * (1 - e) + (fr + V(1.15, -2.25, .02)) * e + V(.95, -.75, 0) * math.sin(math.pi * e); a = (p + V(-.12, 1.2, -.02)) * (1 - e) + (fr + V(.05, 0, -.02)) * e; cam(q + hand(t, .014), a, 27 + 7 * e, focus=p * (1 - e) + fr * e, fstop=9)
@shot
class s11(Day):
    """home: it brakes, lands on the ledge of the wooden loft, its mates look out"""
    saz, sel = 247, 32
    def build(s):
        s.day(); terrain((0, -4), ((12, .10), (46, .3), (260, 1.6), (900, 6), (5200, 40))); sea(); scan('loftw', 'weathered_brown_planks', 1.0, 'rest', tint=(1.25, .92, .62), val=1.25, bump=1, dist=.006); plain('hay', (.52, .36, .13), .9, (.36, .23, .07), 90, 1, .002); z = s.z = h1(0, 0) + 1.55; g = np.random.default_rng(6); B = lambda c, sz, R=None, off=0: poly('lw', (lambda q: q[0])(box(c, sz, R, .004)), box(c, sz, R, .004)[1], 'loftw', rest=box((off * 1.7, off * .61, off), sz, None, .004)[0])
        s.W_ = .34; n = 0
        for i in range(3):
            for j in range(3):
                x, y0, zz = (i - 1) * .37, 0, z + (j - 1) * .37; n += 1
                B((x, .20, zz - .185), (.37, .42, .022), None, n); B((x - .185, .20, zz), (.022, .42, .37), None, n + 20); B((x, .41, zz), (.37, .02, .37), None, n + 40); B((x, -.045, zz - .176), (.35, .10, .018), None, n + 60)
                for k in range(70): a = g.uniform(0, 6.28); r = g.uniform(.03, .13); c = V(x + r * math.cos(a), .18 + r * math.sin(a), zz - .168 + g.uniform(0, .022)); dd = V(-math.sin(a), math.cos(a), g.normal() * .2) * g.uniform(.03, .07); s.hy = getattr(s, 'hy', []) + [tube(np.linspace(c - dd, c + dd, 4), .0011, 4)]
        v, f = merge(s.hy); poly('hay', v, f, 'hay'); B((0, .20, z + .57), (1.16, .46, .022), None, 90); B((.555, .20, z), (.022, .42, 1.12), None, 91)
        for sx in (-1, 1): B((0 + sx * .32, .0, z + .74), (.72, .66, .03), rot(0, sx * 28, 0), 92 + sx)
        for sx in (-.5, .5): B((sx, .25, z - 1.2), (.09, .09, 1.35), None, 95 + sx)
        B((0, -.03, z + .640), (.46, .020, .085), None, 99); brand(.062, (0, -.0412, z + .640), (90, 0, 0), (.74, .64, .46), .30); s.mates = []
        for i, j, yw in ((0, 2, -20), (2, 1, 200), (0, 0, 10), (2, 2, 170)): b = Bird(dens=.6); b.body(.9, (0, -5), 'stand'); b.wings(fold=1, tail=0); s.mates.append((b, V((i - 1) * .37, .12, z + (j - 1) * .37 - .176 + .102), yw))
        s.b = Bird(); s.end = V(0, -.185, z - .176 + .110); B((0, -.165, z - .176), (1.10, .34, .018), None, 96); [B((x_, -.155, z - .235), (.022, .30, .10), None, 97) for x_ in (-.5, .5)]; nature(s.F, (-7, 7, .8, 9), [], None, far=False, dens=.6); scatter(s.tr, 700, (-300, 300, 20, 420), 54, (.9, 1.8), [], .1, tilt=.05, clump=50)
    def frame(s, t, d):
        s.set(t); u = min(1, t / .82); e = 1 - (1 - u) ** 2.2; a = s.end + V(.95, -1.75, .62); p = a * (1 - e) + s.end * e + V(0, 0, .16 * math.sin(math.pi * u) * (1 - u)); fl = ease((t - .25) / .3) * (1 - ease((t - .82) / .1))
        if t < .98: s.b.fly(t, 5.2, neck=.35 + .6 * ease((t - .5) / .4), look_=(0, 0), legs='grab' if t > .3 and t < .8 else 'stand' if t >= .8 else 'tuck', amp=1.15); kf = ease((t - .82) / .15); s.b.wings(**dict(up=(46 * math.cos(2 * math.pi * 5.2 * t) + 16) * (1 - kf) + 62 * kf, spread=1 - .9 * kf, sweep=1.1 * kf, wrist=-14 * math.sin(2 * math.pi * 5.2 * t), tail=.35 + .65 * fl, tz=-.35 * fl))
        else: s.b.body(1.0, (30 * math.sin(6 * (t - .98)), 0), 'stand'); s.b.wings(fold=1, tail=0)
        pit = .85 * fl; s.b.put(p, V(-.30 * (1 - ease((t - .7) / .3)) - .10, .9, pit), 0)
        for i, (b, q, yw) in enumerate(s.mates): b.body(.9, (24 * math.sin(3.1 * t + i * 2), -8 + 8 * math.sin(5 * t + i)), 'stand'); a_ = math.radians(yw - 90); b.put(q, (math.cos(a_), math.sin(a_), 0))
        kcam([(0, s.end + V(.75, -1.75, .10), s.end + V(.10, .05, .16), 34), (d, s.end + V(.42, -1.25, .10), s.end + V(.04, .1, .06), 36)], t, focus=s.end + V(0, -.1, 0), fstop=7)

def cage(s, root=None):
    """wicker travel cage: willow hoops, uprights and a woven base, carried by a rope loop; origin at the handle"""
    plain('willow', (.36, .22, .10), .75, (.20, .11, .045), 70, .9, .0015); plain('willow2', (.24, .14, .06), .8, (.13, .07, .03), 70, .9, .0015); L = []; L2 = []; R, H_ = .155, .34; z0 = -.60
    for k in range(22): a = k / 22 * 2 * np.pi; t = np.linspace(0, 1, 16); r = R * np.where(t < .62, 1, np.sqrt(np.clip(1 - ((t - .62) / .38) ** 2, 0, 1))); L.append(tube(np.stack([r * np.cos(a), r * np.sin(a), z0 + H_ * t], -1), .0034, 7))
    for z in (0, .055, .12, .21): a = np.linspace(0, 2 * np.pi, 60); L2.append(tube(np.stack([(R + .003) * np.cos(a), (R + .003) * np.sin(a), z0 + z + .002 * np.sin(11 * a)], -1), .0052, 8, False))
    for j in range(9): a = np.linspace(0, 2 * np.pi, 180); L2.append(tube(np.stack([(R + .0045 * np.sin(11 * a + j * np.pi)) * np.cos(a), (R + .0045 * np.sin(11 * a + j * np.pi)) * np.sin(a), np.full(180, z0 + .004 + j * .0062)], -1), .0034, 6, False))
    fl = np.linspace(-R, R, 21); [L.append(tube(np.array([(x, -math.sqrt(max(1e-6, R * R - x * x)), z0 + .004), (x, math.sqrt(max(1e-6, R * R - x * x)), z0 + .004)]), .004, 6)) for x in fl[1:-1]]
    t = np.linspace(0, np.pi, 40); L2.append(tube(np.stack([.05 * np.cos(t), 0 * t, z0 + H_ - .012 + (.26) * np.sin(t) ** .8], -1), .007, 9, twist=30)); O = [poly('cg', *merge(L), 'willow'), poly('cg2', *merge(L2), 'willow2')]
    return O, V(0, 0, z0 + .010 + .102)
def walkmo(g, d, f0=12, speed=1.0):
    import hmotion; n0 = f0; hmotion.apply_bvh(g.rig, D0 + '/../humans/mocap/16_15.bvh', frame_start=1, fps=30, src_start=n0, src_end=n0 + int(120 * (d + .3)), in_place=True, yaw=0); hmotion.relax_fingers(g.rig, 1, int(d * 30) + 9)
@shot
class s12(Day):
    """the friend walks the ridge path with the pigeon in a wicker cage; hills roll past behind him"""
    saz, sel = 222, 30
    def build(s):
        s.day(); terrain((0, 1), ((11, .06), (46, .25), (260, 1.4), (900, 6), (5200, 40))); sea(); city((70, 175, 46), 150); nature(s.F, (-5, 5, -3, 10), [(0, k * .8, .55) for k in range(-3, 12)], None, far=False, dens=.8); kp = lambda x, y: (np.hypot(x - 70, y - 175) > 58) & (np.abs(x) > 2.0); scatter(s.F[2], 2200, (-90, 90, 6, 180), 61, (.8, 2.6), [], .05, clump=14, keep=kp); scatter(s.F[0], 900, (-70, 70, 4, 120), 62, (.15, 1.0), [], .3, tilt=.4, power=3, keep=kp); scatter(s.tr, 1000, (-420, 420, 30, 600), 63, (.9, 1.8), [], .1, tilt=.05, clump=50, keep=kp)
        g = s.g = Guy('dafm', (0, 0, 0), 0); [q.constraints.remove(c) for q in g.pb for c in list(q.constraints)]; walkmo(g, 3.3); wrists(g, 110, 'l'); s.cg, s.fl = cage(s); s.b = Bird(); s.b.wings(fold=1, tail=0); act_ = Arm(g.rig, 'r', 'c'); s.a_ = act_; s.root = link(D.objects.new('walk', None)); act_.t.parent = act_.p.parent = s.root; g.arms['r'] = act_; lf = Vector((1, 0, 0))
        for i in range(0, 110, 6): tt = i / 30; q = Vector((-.30, -.05 + .05 * math.sin(tt * 5.6), .84 + .015 * math.sin(tt * 11))); act_.key(1 + i, q, (0, -.12, -1), (1, 0, 0), Vector((-.55, .45, 1.1)))
        g.fingers('r', dict(thumb=35, index=62, middle=66, ring=70, pinky=72)); g.rig.parent = s.root
    def frame(s, t, d):
        s.set(t); v = 1.32; y = 7.2 - v * t; z = float(np.mean([h1(0, y + k) for k in (-.5, -.2, .1, .4)])); s.root.location = (0, y, z); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); q = s.g.rig.evaluated_get(dg); hm = q.matrix_world @ q.pose.bones['middle_01_r'].head; sw = .10 * math.sin(5.6 * t + .8); hp = V(*hm) + V(.040, 0, .036); R = Euler((.05 * math.sin(2.8 * t), sw, 1.45)).to_matrix(); [setattr(o, 'location', hp) or setattr(o, 'rotation_euler', R.to_euler()) for o in s.cg]
        s.b.body(.85, (40 * math.sin(2.3 * t), -5), 'stand'); p = hp + np.array(R @ Vector(s.fl)); f = Vector((-.52, -.85, .05 * math.sin(3 * t))); s.b.put(p, tuple(f), 0, tuple(R @ Vector((0, 0, 1)))); c = V(-.75, y - 3.0, z + 1.02) + V(.25 * t * .5, 0, 0); kcam([(0, V(-1.0, 7.2 - 2.55, 0) + V(0, 0, h1(0, 7.2) + .95), V(-.12, 7.2, h1(0, 7.2) + 1.10), 32), (d, V(-.55, 7.2 - v * d - 2.75, h1(0, 7.2 - v * d) + 1.12), V(-.05, 7.2 - v * d, h1(0, 7.2 - v * d) + 1.12), 32)], t, focus=V(-.2, y - .1, z + .9), fstop=7, shake=.012)
@shot
class s13(Day):
    """four days on foot: the sun races over four times while he crosses the ridge"""
    haze = dict(DAYL, far=2600)
    def build(s): s.day(); terrain((0, 0), ((16, .10), (60, .35), (300, 1.6), (900, 6), (5200, 40))); sea(); nature(s.F, (-8, 8, -8, 5), [], None, far=False, dens=.5); scatter(s.tr, 1000, (-420, 420, 20, 600), 63, (.9, 1.8), [], .1, tilt=.05, clump=50); g = s.g = Guy('dafm', (0, 0, 0), 0); [q.constraints.remove(c) for q in g.pb for c in list(q.constraints)]; walkmo(g, 1.7); wrists(g, 60); s.cg, s.fl = cage(s); s.b = Bird(dens=.5); s.b.wings(fold=1, tail=0); s.root = link(D.objects.new('walk', None)); g.rig.parent = s.root; s.root.rotation_euler = (0, 0, math.radians(90)); s.S = [o for o in D.objects if o.type == 'LIGHT' and o.data.type == 'SUN'][0]
    def frame(s, t, d):
        s.set(t); x = -1.35 + 2.0 * t; y = 0; z = float(np.mean([h1(x + k, y) for k in (-.4, 0, .4)])); s.root.location = (x, y, z); bpy.context.view_layer.update(); q = s.g.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); hp = V(*(q.matrix_world @ q.pose.bones['middle_01_r'].head)) + V(0, .040, .036); [setattr(o, 'location', hp) for o in s.cg]; s.b.body(.85, (0, 0), 'stand'); s.b.put(hp + s.fl, (.55, -.83, 0)); u = (t / d * 4) % 1.0; a = math.pi * (u * 1.24 - .12); el = math.sin(a); dr = Vector((-math.cos(a), -.35, max(.03, el))); s.S.rotation_euler = dr.to_track_quat('Z', 'Y').to_euler(); k = .16 + .84 * ss(el, -.05, .30); s.S.data.energy = 5.5 * k; nt = 1 - float(ss(el, -.05, .22)); s.S.data.color = tuple(np.array((1, .55 + .33 * float(ss(el, 0, .5)), .25 + .5 * float(ss(el, 0, .5)))) * (1 - nt) + np.array((.42, .60, 1.0)) * nt); w = look.S.world.node_tree.nodes; bg = [n for n in w if n.type == 'BACKGROUND']; bg[0].inputs[1].default_value = .06 + .56 * k; bg[1].inputs[1].default_value = .05 + .80 * k; [setattr(m.node_tree.nodes['hz'].inputs[1], 'default_value', .05 + .95 * k) for m in D.materials if m.node_tree and 'hz' in m.node_tree.nodes]
        kcam([(0, V(-.2, -4.6, 0) + V(0, 0, h1(-.2, -4.6) + .75), V(0, 0, h1(0, 0) + 1.35), 32), (d, V(.3, -4.3, h1(.3, -4.3) + .75), V(.25, 0, h1(0, 0) + 1.35), 32)], t, focus=V(x, 0, z + 1), fstop=8)
@shot
class s14(Day):
    """the hawk folds, drops on the pigeon from above; feathers burst, the note falls away"""
    saz, sel = 240, 38
    def build(s):
        s.day(); terrain((0, 0), ((60, .5), (300, 1.8), (900, 6), (5200, 40))); sea(); scatter(s.F[2], 1800, (-90, 90, 6, 180), 61, (.8, 2.6), [], .05, clump=14); scatter(s.tr, 1200, (-420, 420, 20, 700), 63, (.9, 1.8), [], .1, tilt=.05, clump=50); s.b = Bird(); s.h = Bird('hawk', scale=.80); g = np.random.default_rng(3); s.fe = []; N = 46; q = feathers_(np.zeros((1, 3)), [(1, 0, 0)], [(0, 0, 1)]); 
        for i in range(N): o = s.b.fobj(q if i % 3 else feathers_(np.zeros((1, 3)), [(1, 0, 0)], [(0, 0, 1)], .085, .016, (.13, .14, .16)), soft=0, name='loose'); s.fe.append((o, nrm_(g.normal(size=3) * (1, 1, .8)) * g.uniform(.5, 2.6), g.uniform(-9, 9, 3), g.uniform(0, 6, 3), g.uniform(.6, 1.25)))
        paper('paper'); v, f = tube(np.stack([np.zeros(12), np.zeros(12), np.linspace(-.015, .015, 12)], -1), .0046, 20); s.roll = poly('roll', v, f, 'paper', uv=np.full((len(v), 2), .5)); s.o = V(0, -3, h1(0, 0) + 9)
    TH = .92
    def frame(s, t, d):
        s.set(t); o = s.o; T = s.TH; P = lambda x: o + V(-3.4 + 3.7 * x, 0, .05 * math.sin(3 * x)); pb = P(min(t, T)) ; k = max(0, t - T); hit = P(T)
        if k: pb = hit + V(1.1 * k, .05 * k, -.75 * k - .55 * k * k)
        dz = s.b.fly(t if not k else T + k * 1.6, 4.6 if not k else 6, legs='tuck'); s.b.put(pb + V(0, 0, dz), (1, 0, .05 - 1.2 * min(1, 2 * k)), 0 if not k else 160 * ease(k / .5)); u = min(1, t / T); st = hit + V(-1.5, .35, 2.7); ph = st * (1 - u ** 1.7) + (hit + V(-.02, 0, .15)) * u ** 1.7
        if k: ph = pb + V(-.02, 0, .15); 
        if u < .72: s.h.body(.1, (0, -10), 'tuck'); s.h.wings(up=24, spread=.55, sweep=.95, wrist=-10, tail=.05)
        else: fl = ease((u - .72) / .2); s.h.body(.2, (0, -30), 'grab'); s.h.wings(up=24 + 34 * fl + (20 * math.sin(22 * k) if k else 0), spread=.55 + .45 * fl, sweep=.95 * (1 - fl) + .1, wrist=-10 + 22 * fl, tail=.05 + .85 * fl, tz=-.3 * fl)
        vd = nrm_(hit - st); fw = vd if u < .72 else nrm_(vd * (1 - ease((u - .72) / .28)) + V(.9, 0, .25) * ease((u - .72) / .28)); s.h.put(ph + V(0, 0, .03), fw)
        for ob, v, w, r, sz in s.fe: ob.hide_render = k <= 0; dr = (1 - math.exp(-5 * k)) / 5; ob.location = hit + v * dr * 1.6 + V(.9 * dr, 0, -.32 * k * k) + .04 * V(math.sin(5 * k + r[0]), math.cos(4 * k + r[1]), 0) * min(1, k * 3); ob.rotation_euler = r + w * (.3 * k + dr); ob.scale = (sz * 1.5,) * 3
        s.roll.location = hit + V(.9 * k, -.25 * k, -.6 * k - 2.2 * k * k) if k else pb + V(0, 0, -.05); s.roll.rotation_euler = (9 * k, 7 * k, 0); s.roll.scale = (1.6,) * 3
        c = kcam([(0, P(0) + V(.9, -2.2, -.10), P(0) + V(.10, 0, .30), 33), (T, hit + V(.45, -1.9, -.20), hit + V(-.05, 0, .28), 33), (d, hit + V(.95, -2.0, -.60), hit + V(.55, 0, -.32), 33)], t, focus=pb, fstop=8, shake=.012 + .03 * math.exp(-7 * k) * (k > 0), blur=False)
def feathers_(P, D_, N_, L=.046, W__=.012, c=(.42, .45, .50)): from bird import feathers; return feathers(P, D_, N_, L, W__, V(*c), .22, .16, 8, 5, 1.3)

@shot
class s15(Day):
    """telegraph poles march over the hills; the pulse races along the wire, two pigeons are out of work"""
    saz, sel = 200, 30
    def build(s):
        s.day(); terrain((0, 40), ((30, .16), (90, .5), (320, 1.7), (900, 6), (5200, 40))); sea(); plain('pole', (.20, .135, .085), .92, (.10, .065, .04), 14, 1, .012, dirt=(.30, .28, .24), dk=.5, dsc=3); plain('porc', (.72, .76, .72), .25, (.60, .66, .62), 30, .1, .001, spec=.6, coat=.6); plain('iron', (.10, .095, .09), .55, (.20, .10, .05), 60, .6, .002, metal=.7); plain('wire', (.24, .18, .13), .4, metal=.8); emit('pulse', (1.0, .33, .015), 5); sc = s.F
        X = lambda y: 1.9 + 5.0 * math.sin(y / 95) + .02 * y; s.PO = [(X(y), y) for y in range(-14, 420, 24)]; tops = []; g = np.random.default_rng(2)
        for i, (x, y) in enumerate(s.PO):
            z = h1(x, y); H_ = 6.4; ln = V(g.normal() * .06, g.normal() * .06, 0); n = 40; t = np.linspace(0, 1, n); c = np.stack([x + ln[0] * t + .02 * pn(t * 3 + i, t * 0), y + ln[1] * t, z - .5 + (H_ + .5) * t], -1); poly('pole', *tube(c, (.135 - .045 * t)[:, None] * (1 + .05 * pn(np.linspace(0, 6, 18)[None], t[:, None] * 9 + i)), 18), 'pole', rest=np.vstack([c.repeat(18, 0), c[:1], c[-1:]]))
            for k, (w_, zz) in enumerate(((1.5, -.35), (1.1, -.85))):
                v, f = box((x, y - .11, z + H_ + zz), (w_, .09, .11), None, .008); poly('arm', v, f, 'pole'); 
                for sx in (-1, 1):
                    q = V(x + sx * (w_ / 2 - .10), y - .11, z + H_ + zz + .055); r = np.array([.018, .018, .045, .050, .034, .044, .046, .030, .036, .020]); poly('ins', *tube(np.stack([np.full(10, q[0]), np.full(10, q[1]), q[2] + np.linspace(0, .15, 10)], -1), r, 20), 'porc')
                    if k == 0: tops.append(q + V(0, 0, .13)) if sx < 0 else tops.append(q + V(0, 0, .13))
                    else: tops.append(q + V(0, 0, .13))
        s.top = np.array(tops).reshape(len(s.PO), 4, 3); W_ = []
        for i in range(len(s.PO) - 1):
            for k in range(4):
                if k or i > 1: W_.append(tube(s.span(i, k, np.linspace(0, 1, 26)), .0085 if i < 5 else .014 if i < 9 else .024, 6, False))
        poly('wires', *merge(W_), 'wire'); scatter(s.F[1], 5200, (-18, 26, -8, 34), 71, (.8, 1.9), [], tilt=.15, clump=2.4); scatter(s.F[0], 900, (-30, 40, -6, 90), 72, (.1, .8), [(p[0], p[1], .8) for p in s.PO], .3, tilt=.4, power=3); scatter(s.F[2], 2600, (-90, 110, 0, 260), 73, (.7, 2.4), [(p[0], p[1], 1.2) for p in s.PO], .05, clump=14); scatter(s.tr, 1000, (-420, 420, 60, 900), 63, (.9, 1.8), [], .1, tilt=.05, clump=50)
        s.b = [Bird(), Bird()]; [b.wings(fold=1, tail=0) for b in s.b]; s.gl = point((0, 0, 0), .05, 0, (1, .60, .22)); s.pu = s.tw = None
    sag = .55
    def span(s, i, k, u): a, b = s.top[i, k], s.top[i + 1, k]; u = np.asarray(u, float); p = a + (b - a) * u[..., None]; p[..., 2] -= (s.sag if i < 2 and k == 0 else .55) * 4 * u * (1 - u); return p
    def frame(s, t, d):
        s.set(t)
        if s.pu: D.objects.remove(s.pu); s.pu = None
        if s.tw: D.objects.remove(s.tw)
        x = max(0, t - .62); s.sag = .55 + 1.15 * math.exp(-7.5 * x) * math.cos(15 * x) if t > .62 else 1.70          # the slack wire is pulled tight and the birds ride it
        s.tw = poly('taut', *merge([tube(s.span(i, 0, np.linspace(0, 1, 60)), .0105, 8, False) for i in (0, 1)]), 'wire'); L = []
        for t0 in (1.42, 1.80, 2.12, 2.40):
            q = (t - t0) * 3.0 + .02
            if 0 <= q < 11: i = int(q); u = q - i; uu = np.clip(np.linspace(u - .05, u, 14), 0, 1); P = s.span(i, 0, uu); L.append(tube(P, .042 * np.sin(np.pi * np.linspace(.04, .96, 14)) * (1 + .5 * i), 8)); s.gl.location = P[-1] + V(.1, -.1, .1); s.gl.data.energy = 26 if i < 1 else 60
        if L: s.pu = poly('pu', *merge(L), 'pulse')
        jump = max([0] + [math.exp(-((t - t0 - .05) / .07) ** 2) for t0 in (1.42, 1.80, 2.12, 2.40)])
        for j, (b, u) in enumerate(zip(s.b, (.112, .131))): p = s.span(0, 0, np.array([u]))[0]; b.body(.90 - .28 * ease((t - .60) / .12) * (1 - ease((t - .95) / .3)) - .2 * jump, ((-38 if j else 34) + 40 * math.sin(2.2 * t + j * 2) - 40 * ease((t - 1.35) / .15), -8), 'stand'); b.put(p + V(0, 0, .104 + .05 * jump), (.80, -.62 + .25 * j, 0))
        q0 = s.span(0, 0, np.array([.122]))[0] * (1, 1, 0) + V(0, 0, s.top[0, 0][2] - .32); kcam([(0, q0 + V(.86, -.98, -.20), q0 + V(-.14, .20, -.24), 33), (1.40, q0 + V(.80, -1.00, .06), q0 + V(-.13, .24, -.02), 33), (1.95, q0 + V(.72, -1.75, .34), q0 + V(-.12, 2.6, -.22), 33), (d, q0 + V(.66, -1.95, .44), q0 + V(-.12, 3.6, -.42), 34)], t, focus=q0, fstop=10)
# ---------- telegraph desk ----------
def brassm(): plain('brass', (.62, .40, .13), .30, (.42, .25, .08), 40, .25, .0004, metal=1.0, haze=False, dirt=(.10, .055, .02), dk=.55, dsc=7); plain('steel', (.46, .46, .47), .32, (.30, .30, .31), 60, .3, .0003, metal=1.0, haze=False); plain('ebony', (.014, .012, .011), .38, (.03, .025, .02), 60, .3, .0003, spec=.5, haze=False); plain('cop', (.62, .24, .10), .35, (.45, .15, .06), 160, .5, .0004, metal=1.0, haze=False); plain('felt', (.05, .10, .07), .95, sc=500, bump=1, dist=.0006, haze=False); emit('sparkm', (.45, .70, 1.0), 40); emit('bulb', (1.0, .62, .20), 0)
def cyl(c, r, h, mat, k=36, ax=2, rr=None, bev=.12):
    """turned part: profile with rounded edges"""
    t = np.array([0, bev * .3, bev, .5, 1 - bev, 1 - bev * .3, 1]); q = np.array([.86, .96, 1, 1, 1, .96, .86]) * r; P = np.zeros((7, 3)); P[:, ax] = t * h; v, f = tube(P + np.asarray(c, float), q, k); return poly('cyl', v, f, mat)
def brand(size, loc, rot_=(0, 0, 0), col=(.05, .022, .012), wear=.35):
    """the channel name painted by hand on a surface: thin, worn paint, no floating letters"""
    if 'brand' + str(col) not in M:
        m, n = look.new('brand' + str(col)); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (*col, 1), 'Roughness': .8, 'Specular IOR Level': .2}); tr = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); tc = n('ShaderNodeTexCoord'); n.link(n.ramp(n.noise(tc.outputs['Generated'], 26, 5, .7), wear - .06, wear + .06, .25, 1.0), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(b.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
    c = D.curves.new('brand', 'FONT'); c.body = 'the.dan.studio'; c.size = size; c.align_x = c.align_y = 'CENTER'; c.font = D.fonts.load(LAT); q = link(D.objects.new('brand', c)); q.data.materials.append(M['brand' + str(col)]); q.location = loc; q.rotation_euler = [math.radians(a) for a in rot_]; q.visible_shadow = False; return q
def turned(c, prof, mat, k=40):
    """lathe: list of (radius, height)"""
    p = np.array(prof, float)
    for _ in range(3): p = np.concatenate([p[:1], np.stack([p[:-1] * .78 + p[1:] * .22, p[:-1] * .22 + p[1:] * .78], 1).reshape(-1, 2), p[-1:]])     # rounded turned edges, no facets
    v, f = tube(np.stack([np.full(len(p), c[0]), np.full(len(p), c[1]), c[2] + p[:, 1]], -1), p[:, 0], k); return poly('lathe', v, f, mat)
class Desk(Room):
    def key(s, o):
        """a real straight key: brass lever on trunnions, knob, spring, contact, two binding posts on a walnut base"""
        brassm(); o = V(*o); s.ko = o; v, f = box(o + V(0, 0, .011), (.108, .205, .022), None, .004); poly('base', v, f, 'oak', rest=v * 1.0 + 5); v, f = box(o + V(0, 0, .0245), (.066, .150, .005), None, .0015); poly('plate', v, f, 'brass'); brand(.0115, o + V(0, -.0885, .0223), (0, 0, 0), (.62, .42, .16), .30)
        for sx in (-1, 1): v, f = box(o + V(sx * .024, .020, .040), (.007, .018, .030), None, .002); poly('trun', v, f, 'brass'); [setattr(q, 'rotation_euler', (0, 0, 0)) for q in (cyl(o + V(sx * .028 + (-.010 if sx < 0 else 0), .020, .046), .0052, .010, 'steel', ax=0),)]
        cyl(o + V(0, -.048, .0268), .0060, .0062, 'steel'); cyl(o + V(0, .066, .0268), .0050, .009, 'steel'); a = np.linspace(0, 2 * np.pi * 5, 90); poly('spring', *tube(np.stack([.0052 * np.cos(a), -.018 + .0052 * np.sin(a) + 0, .027 + .015 * a / a.max()], -1) + o, .0008, 7), 'steel')
        for sx, y in ((-1, .078), (1, .078)): turned(o + V(sx * .040, y, .022), [(.007, 0), (.007, .004), (.004, .006), (.004, .010), (.0085, .012), (.0092, .016), (.0085, .020), (.005, .022)], 'brass')
        L = []; v, f = box((0, -.018, 0), (.011, .165, .0072), None, .0018); L.append(poly('lever', v, f, 'brass')); L.append(cyl((0, -.068, -.0150), .0032, .012, 'steel')); L.append(cyl((-.026, 0, 0), .0044, .052, 'steel', ax=0)); L.append(turned((0, -.092, .0030), [(.0038, 0), (.0038, .006), (.0150, .0068), (.0165, .0085), (.0150, .0105), (.0085, .013), (.0080, .016), (.0125, .0205), (.0130, .0245), (.0100, .028), (.002, .0290)], 'ebony', 48)); L.append(cyl((0, .046, .0030), .0062, .007, 'brass')); L.append(cyl((0, .046, -.013), .0030, .012, 'steel'))
        s.lev = link(D.objects.new('lev', None)); s.lev.location = o + V(0, .020, .046)
        for q in L: q.parent = s.lev
        return o
    def press(s, u): s.lev.rotation_euler = (math.radians(1.05 - 2.7 * u), 0, 0)
    def desk(s): dayroom(s, 150, 22); area((-.55, -.35, 1.45), (0, 0, .95), .30, 11, (1.0, .74, .44)); area((.7, .75, 1.5), (0, 0, .95), .6, 13, (.55, .70, 1.0)); s.table(); s.wall(1.4)
CODE = [(35 + a - 33.52 + .0 - 1.0, b) for a, b in ()]
@shot
class s16(Desk):
    """current, no current: a finger works the key, the contact sparks and the lamp follows it"""
    def build(s):
        s.desk(); o = s.key((0, 0, .90)); s.pp = o + V(.105, .055, 0); turned(s.pp, [(.030, 0), (.031, .004), (.028, .008), (.012, .011), (.011, .022), (.015, .025), (.015, .034), (.010, .036)], 'brass', 48); m, n = look.new('bglass'); b = n('ShaderNodeBsdfGlass', i={'Roughness': .02, 'IOR': 1.18, 'Color': (1, .97, .92, 1)}); out(n, b.outputs[0], False); turned(s.pp + V(0, 0, .034), [(.009, 0), (.012, .006), (.021, .020), (.025, .034), (.023, .048), (.014, .058), (.004, .0625), (.0008, .063)], 'bglass', 48).visible_shadow = False; a = np.linspace(0, 1, 90); poly('fil', *tube(np.stack([s.pp[0] + .010 * np.sin(a * 2 * np.pi * 1.0) * np.sin(np.pi * a), s.pp[1] + .006 * np.sin(a * 60), s.pp[2] + .042 + .026 * np.sin(np.pi * a)], -1), .0007, 6), 'bulb'); s.bl = point(tuple(s.pp + V(0, 0, .066)), .012, 0, (1.0, .60, .22))
        for A, B_, C in ((o + V(.040, .078, .036), o + V(.075, .115, .012), s.pp + V(-.02, .02, .006)), (o + V(-.040, .078, .036), o + V(-.09, .16, .012), o + V(-.30, .22, .004)), (s.pp + V(.02, .01, .006), s.pp + V(.07, .05, .010), s.pp + V(.25, .20, .004))): poly('cable', *tube(sdf_cat([A, A * .5 + B_ * .5 + V(0, .012, .014), B_, C], 60), .0022, 9, twist=60), 'cop')
        g = s.g = Guy('dman', (.10, -.70, 0), 180); g.recolor('casualsuit', .56, top=(.36, .020, .016)); g.pores(.38); g.realskin(); g.pose([(0, {'spine_01': (12, 0, 0), 'spine_02': (10, 0, 0), 'neck_01': (14, 0, 0), 'head': (14, 0, 0)}, (0, 0, -.02))]); g.fingers('r', dict(thumb=(18, 22, 14), index=(26, 34, 18), middle=(26, 34, 18), ring=(48, 50, 30), pinky=(56, 54, 30))); kn = Vector(o + V(0, -.072, .078)); f = Vector((-.30, .92, -.22)); n = Vector((-.12, -.24, -.96)); w0 = kn + Vector((.05, -.13, .06)); el = (.55, -.75, 1.0); g.arm('r', [(0, w0, f, n, el)]); a_, b_ = g.tips('r', 0, ('index', 'middle')); w0 = w0 + kn - Vector((a_ + b_) / 2) + Vector((0, 0, .004)); s.kk = [(.35, .85), (1.10, 1.28), (1.95, 2.2)]
        ks = []; 
        for i in range(37): tt = i * .0667; ks.append((tt, w0 + Vector((0, 0, .0042 - .0075 * s.dn(tt))), f + Vector((0, 0, -.02 * s.dn(tt))), n, el))
        g.arm('r', ks); g.arm('l', [(0, (-.30, -.34, .945), Vector((.25, .9, -.12)), DN, (-.5, -.7, 1.0))]); g.grip('l', 18, 14, 0, 5); s.sp = None
    kk = ()
    def dn(s, t): return max([0] + [ease((t - a + .06) / .06) * (1 - ease((t - b) / .06)) for a, b in s.kk])
    def frame(s, t, d):
        s.set(t); u = s.dn(t); s.press(u); on = float(u > .85); M['bulb'].node_tree.nodes['e'].inputs[1].default_value = 90 * on + .3; s.bl.data.energy = 3.2 * on; s.sp and D.objects.remove(s.sp); s.sp = None; k = min([9] + [abs(t - a) for a, _ in s.kk] + [abs(t - b) for _, b in s.kk])
        if k < .05: g = np.random.default_rng(int(t * 90)); c = s.ko + V(0, -.048, .0335); s.sp = poly('spark', *merge([tube(np.array([c, c + q * .4 + g.normal(size=3) * .001, c + q]), [.0004, .0003, .0001], 5) for q in g.normal(size=(14, 3)) * V(.006, .006, .0035)]), 'sparkm')
        o = s.ko; kcam([(0, o + V(-.26, -.27, .135), o + V(.022, -.018, .040), 45), (d, o + V(-.20, -.27, .120), o + V(.030, -.010, .042), 46)], t, focus=o + V(0, -.05, .045), fstop=9, shake=.0012)
@shot
class s17(Desk):
    """the paper tape prints it: short, long, short"""
    def build(s):
        s.desk(); brassm(); o = s.o = V(0, 0, .90); plain('tape', (.80, .72, .55), .9, (.66, .55, .37), 900, .55, .00016, haze=False, dirt=(.46, .33, .17), dk=.35, dsc=140); plain('inkb', (.012, .010, .012), .35, bump=0, haze=False); v, f = box(o + V(0, .03, .012), (.20, .13, .024), None, .004); poly('base', v, f, 'oak', rest=v + 7)
        for y in (-.012, .072): v, f = box(o + V(0, y, .060), (.150, .005, .074), None, .003); poly('pl', v, f, 'brass')
        s.whe = []
        for x, z, r in ((-.040, .062, .024), (.030, .070, .018), (.030, .044, .008)): s.whe.append((cyl(V(0, 0, 0), r, .010, 'cop' if r > .01 else 'steel', 48, 1), V(x, -.0265, z), r)); w = s.whe[-1][0]; g_ = []; 
        for (w, c, r) in s.whe:
            for j in range(6 if r > .01 else 0): a = j * math.pi / 3; q = cyl((0, -.0012, 0), r * .17, .0085, 'ebony', 20, 1); q.parent = w; q.location = (r * .62 * math.cos(a), 0, r * .62 * math.sin(a))
            w.location = o + c
        s.pen = [cyl((0, 0, 0), .0028, .010, 'steel', 18)]; v, f = box((.030, 0, .006), (.075, .005, .006), None, .001); s.pen.append(poly('armp', v, f, 'brass')); coil = np.linspace(0, 2 * np.pi * 16, 500)
        for y in (.018, .044): poly('coil', *tube(np.stack([.060 + .0105 * np.cos(coil), y + .0105 * np.sin(coil), .032 + .040 * coil / coil.max()], -1) + o, .0014, 6), 'cop'); cyl(o + V(.060, y, .027), .0068, .052, 'steel')
        s.L = 1.6; s.v_ = .062; s.tp = None; s.marks = [(.87, .99), (1.44, 1.78), (1.90, 2.02)]
    def path(s, u):
        """the tape: from the reel, flat under the pen, then curling down to the desk"""
        u = np.asarray(u, float); o = s.o; x = np.where(u < .0, -u, 0); X = -u; Z = np.full(u.shape, .0555); c = np.clip(u - .085, 0, None); R = .034; a = np.clip(c / R, 0, 1.30); X = np.where(u > .085, -.085 - R * np.sin(a) - np.clip(c - 1.30 * R, 0, None) * math.cos(1.30), X); Z = np.where(u > .085, .0555 - R * (1 - np.cos(a)) - np.clip(c - 1.30 * R, 0, None) * math.sin(1.30), Z); lo = .0012; m = Z < lo + .0; X = np.where(m, X - (lo - Z) * .9, X); Z = np.maximum(Z, lo); return X, Z
    def frame(s, t, d):
        s.set(t); o = s.o; [D.objects.remove(q) for q in (s.tp or [])]; w = .0075; adv = s.v_ * t; end = .10 + adv; u = np.linspace(-.075, end, 160); X, Z = s.path(u); wob = .0006 * np.sin(u * 90); v = np.concatenate([np.stack([X, np.full(160, -.040 + y), Z + wob], -1) for y in (-w, w)]) + o; i = np.arange(159); f = np.stack([i, i + 1, i + 161, i + 160], -1); rs = np.concatenate([np.stack([u - adv, np.full(160, y), np.zeros(160)], -1) for y in (-w, w)]); q = poly('tape', v, f, 'tape', rest=rs);          # the paper's grain travels with the paper
        q.modifiers.new('s', 'SOLIDIFY').thickness = .0003; s.tp = [q]; dn = 0
        for a, b in s.marks:
            if t > a:
                e = min(t, b); u1 = s.v_ * (t - a) + .002; u0 = s.v_ * (t - e) - .002; dn = max(dn, float(a < t < b)); a0 = max(0, u0); hl = max(.0019, (u1 - a0) / 2); xx = hl * np.sin(np.linspace(-1, 1, 40) * np.pi / 2); uu = (a0 + u1) / 2 + xx; X, Z = s.path(uu); th = .0018 * np.sqrt(np.clip(1 - np.clip((np.abs(xx) - (hl - .0018)) / .0018, 0, 1) ** 2, 0, 1)); v = np.concatenate([np.stack([X, -.040 + sg * th, Z + .0006 + .0006 * np.sin(uu * 90)], -1) for sg in (-1, 1)]) + o; i = np.arange(39); s.tp.append(poly('mark', v, np.stack([i, i + 1, i + 41, i + 40], -1), 'inkb'))
        for q in s.pen: q.location = o + V(0, -.040, .0572 + .0035 * (1 - dn))
        for w_, c, r in s.whe: w_.rotation_euler = (0, -adv / r, 0)
        kcam([(0, o + V(.060, -.185, .215), o + V(-.012, -.036, .050), 50), (2.4, o + V(.005, -.150, .205), o + V(-.030, -.040, .052), 50), (d, o + V(-.03, -.150, .20), o + V(-.045, -.038, .054), 52)], t, focus=o + V(-.03, -.04, .055), fstop=11, shake=.001)

class Den(Room):
    """an old living room: patterned wallpaper, plank floor, window light"""
    def den(s, night=False, paper_=(.42, .30, .17)):
        m, n = look.new('wallp'); v = coord(n, 'world'); sx = n('ShaderNodeSeparateXYZ'); n.link(v, sx.inputs[0]); cx, cz = n.m('FRACT', n.m('MULTIPLY', n.m('ADD', sx.outputs[0], sx.outputs[1]), 5.2)), n.m('FRACT', n.m('MULTIPLY', sx.outputs[2], 3.6)); cb = n('ShaderNodeCombineXYZ'); n.link(n.m('SUBTRACT', cx, .5), cb.inputs[0]); n.link(n.m('MULTIPLY', n.m('SUBTRACT', cz, .5), 1.4), cb.inputs[1]); r = n('ShaderNodeVectorMath', operation='LENGTH'); n.link(cb.outputs[0], r.inputs[0]); an = n.m('ARCTAN2', cb.inputs[1].links[0].from_socket, cb.inputs[0].links[0].from_socket); pet = n.m('ADD', .24, n.m('MULTIPLY', n.m('COSINE', n.m('MULTIPLY', an, 6)), .10)); f1 = n.ramp(n.m('SUBTRACT', r.outputs['Value'], pet), .02, -.01); st = n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', cx, .5)), .47, .485); c = n.mix(f1, paper_, tuple(x * 1.75 for x in paper_)); c = n.mix(st, c, tuple(x * .55 for x in paper_)); c = n.mix(1.0, c, hsv(n, tx(n, v, 'Plaster001_diff', 1.3), .5, .2, 1.35), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 1.6, 6, .7), .5, .72), .45), c, (.10, .065, .035)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .9, 'Specular IOR Level': .15}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .4, 'Distance': .004}); n.link(n.m('ADD', n.m('MULTIPLY', f1, .5), tx(n, v, 'Plaster001_disp', 1.3, True)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
        scan('floor', 'WoodFloor051', 1.9, 'world', tint=(.80, .62, .46), bump=.7, dist=.004, rough=(.4, .8), haze=False); scan('trim', 'wood_table_001', .8, 'rest', tint=(.62, .45, .32), bump=.6, dist=.002, haze=False); poly('floor', [(-4, -5, 0), (4, -5, 0), (4, 1.6, 0), (-4, 1.6, 0)], np.array([[0, 1, 2, 3]]), 'floor', False); poly('wallb', [(-4, 1.6, 0), (4, 1.6, 0), (4, 1.6, 3), (-4, 1.6, 3)], np.array([[0, 1, 2, 3]]), 'wallp', False); poly('walll', [(-2.1, -5, 0), (-2.1, 1.6, 0), (-2.1, 1.6, 3), (-2.1, -5, 3)], np.array([[0, 1, 2, 3]]), 'wallp', False); poly('wallf', [(-4, -5, 0), (4, -5, 0), (4, -5, 3), (-4, -5, 3)], np.array([[3, 2, 1, 0]]), 'wallp', False); poly('ceil', [(-4, -5, 2.9), (4, -5, 2.9), (4, 1.6, 2.9), (-4, 1.6, 2.9)], np.array([[3, 2, 1, 0]]), 'wallp', False)
        for z, h_, dd in ((.07, .14, .03), (.92, .06, .035)): poly('sk', *box((0, 1.6 - dd / 2, z), (8, dd, h_), None, .008), 'trim'); poly('sk', *box((-2.1 + dd / 2, -1.7, z), (dd, 6.6, h_), None, .008), 'trim')
def bake(name='bake', c=(.012, .011, .011)): plain(name, c, .22, tuple(x * 1.8 for x in c), 40, .12, .0004, spec=.55, haze=False, coat=.4, dirt=(.16, .13, .10), dk=.35, dsc=9)
def rotary(o, yaw=0):
    """black bakelite desk phone with a brass finger wheel; returns (body parts, handset parts)"""
    import sdf; bake(); brassm(); Rz = rot(0, 0, yaw)
    def body(p):
        p = p.astype(np.float32); z = p[:, 2]; w = .092 - .034 * sdf.sstep(0, .085, z); d_ = .098 - .052 * sdf.sstep(0, .095, z); y0 = .018 * sdf.sstep(0, .09, z); q = np.stack([np.abs(p[:, 0]) - w, np.abs(p[:, 1] - y0) - d_], -1); a = np.linalg.norm(np.maximum(q + .022, 0), axis=1) + np.minimum(np.maximum(q[:, 0], q[:, 1]) + .022, 0) - .022; a = sdf.smax(a * .9, z - .098, .014); a = sdf.smax(a, -z, .004)
        for sx in (-1, 1): a = sdf.smin(a, sdf.cap(p, (sx * .040, .032, .09), (sx * .060, .032, .117), .012, .009), .012); a = sdf.smin(a, sdf.cap(p, (sx * .060, .012, .120), (sx * .060, .052, .120), .0075, .0075), .008); a = sdf.smin(a, sdf.cap(p, (sx * .060, .010, .120), (sx * .060, .010, .133), .0065, .006), .006); a = sdf.smin(a, sdf.cap(p, (sx * .060, .054, .120), (sx * .060, .054, .133), .0065, .006), .006)
        return a
    v, f = sdf.march(body, (-.12, -.12, -.01), (.12, .14, .145), .0022); P = [poly('phone', v @ Rz.T + o, f[:, ::-1], 'bake', rest=v)]
    # dial: tilted plate, brass wheel with ten real holes, numbers under them
    N_ = nrm_(V(0, -.80, .58)); U = V(1, 0, 0); W__ = np.cross(N_, U); C = V(0, -.066, .058); pt = lambda a, r, h: (C + U * (r * math.cos(a)) + W__ * (r * math.sin(a)) + N_ * h) @ Rz.T + o
    def ringm(r0, r1, h0, h1_, mat, n=72): a = np.linspace(0, 2 * np.pi, n, endpoint=False); L = np.array([[pt(x, r, h) for x in a] for r, h in ((r0, h0), (r0, h1_), (r1, h1_), (r1, h0))]); i = np.arange(4 * n).reshape(4, n); f = np.concatenate([np.stack([i[j], np.roll(i[j], -1), np.roll(i[(j + 1) % 4], -1), i[(j + 1) % 4]], -1) for j in range(4)]); return poly('ring', L.reshape(-1, 3), f, mat, False)
    plain('enam', (.72, .68, .58), .4, (.60, .54, .42), 30, .1, .0003, haze=False, dirt=(.25, .18, .10), dk=.4, dsc=14); P += [ringm(.0001, .044, -.012, .002, 'enam'), ringm(.0405, .0465, .0, .008, 'brass'), ringm(.0001, .0150, .006, .0105, 'brass')]
    from scipy.spatial import Delaunay; H_ = [math.radians(62 + 28.5 * k) for k in range(10)]; pts = [(0, 0)]; 
    for r in (.0155, .020, .0385, .0412): pts += [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 72, endpoint=False)]
    for a in H_: pts += [(.0300 * math.cos(a) + .0066 * math.cos(b), .0300 * math.sin(a) + .0066 * math.sin(b)) for b in np.linspace(0, 2 * np.pi, 24, endpoint=False)]
    pts = np.array(pts); T_ = Delaunay(pts).simplices; ce = pts[T_].mean(1); ok = np.all([np.hypot(ce[:, 0] - .0300 * math.cos(a), ce[:, 1] - .0300 * math.sin(a)) > .0064 for a in H_], axis=0); T_ = T_[ok]; vv = np.array([pt(math.atan2(y, x), math.hypot(x, y), .0072) for x, y in pts]); q = poly('wheel', vv, T_, 'brass', False); q.modifiers.new('s', 'SOLIDIFY').thickness = .0016; P.append(q)
    for k, a in enumerate(H_):
        tc = D.curves.new('n', 'FONT'); tc.body = str((k + 1) % 10); tc.size = .0085; tc.align_x = tc.align_y = 'CENTER'; tc.extrude = .0001; q = link(D.objects.new('n', tc)); q.data.materials.append(M['ebony']); q.location = pt(a, .0300, .0024); q.rotation_euler = (Matrix(np.stack([Rz @ U, Rz @ W__, Rz @ N_], 1).tolist())).to_euler(); P.append(q)
    def hand_(p):
        p = p.astype(np.float32); t = np.linspace(-1, 1, 15); bar = sdf.tube(p, [(x * .082, 0, .020 * (1 - x * x)) for x in t], [.0098 + .003 * abs(x) ** 2 for x in t])
        for sx in (-1, 1): bar = sdf.smin(bar, sdf.cap(p, (sx * .086, 0, .0), (sx * .090, 0, -.024), .015, .018), .012); bar = sdf.smin(bar, sdf.ell(p, (sx * .092, 0, -.034), (.029, .029, .013)), .008)
        return bar
    v, f = sdf.march(hand_, (-.13, -.04, -.055), (.13, .04, .04), .002); hs = poly('handset', v, f[:, ::-1], 'bake', rest=v + 3); hs.location = V(0, .032, .137) @ Rz.T + o; hs.rotation_euler = (0, 0, math.radians(yaw)); hs['p0'] = list(map(float, hs.location)); a = np.linspace(0, 1, 900); w = a * 2 * np.pi * 46; c = sdf_cat([V(-.092, .032, .104), V(-.125, .045, .075), V(-.150, .03, .030), V(-.155, -.02, .008), V(-.125, .055, .006), V(-.075, .115, .012)], 900); poly('cord', *tube((c + np.stack([.0042 * np.cos(w), .0042 * np.sin(w) * .4, .0042 * np.sin(w)], -1)) @ Rz.T + o, .0016, 6), 'bake'); return P, hs
@shot
class s18(Den):
    """he talks into the old candlestick telephone and his voice runs down the wire"""
    def build(s):
        dayroom(s, 200, 25); s.den(); brassm(); bake(); area((-1.15, -.6, 2.0), (0, .3, 1.45), .55, 34, (1.0, .78, .52)); area((1.6, .9, 2.2), (0, .3, 1.4), .9, 30, (.50, .66, 1.0)); area((.3, -2.2, 1.2), (0, .3, 1.4), 1.0, 5, (1.0, .85, .7)); g = s.g = Guy('dman', (0, .42, 0), 14); g.realskin(); g.recolor('casualsuit', .56, top=(.36, .020, .016)); w = g.w
        g.pose([(0, {'spine_03': (4, 0, 0), 'neck_01': (4, 0, 0), 'head': (2, 0, 0)}), (.6, {'spine_03': (6, 0, 3), 'neck_01': (5, 0, 3), 'head': (6, 3, 4)}), (1.2, {'spine_03': (4, 0, -2), 'neck_01': (4, 0, -2), 'head': (0, -2, -4)}), (1.8, {'spine_03': (6, 0, 0), 'neck_01': (5, 0, 2), 'head': (5, 0, 2)})])
        mo = Vector(g.pt('head')) + g.d((0, -.115, .030)); s.o = o = V(*(mo + g.d((.005, -.125, -.330)))); turned(o, [(.062, 0), (.064, .006), (.060, .014), (.030, .026), (.016, .040), (.0125, .06), (.0118, .20), (.0125, .235), (.019, .245), (.021, .262), (.014, .275), (.004, .280)], 'brass', 60); R3 = np.array(g.mw.to_3x3()); fw = R3 @ V(0, 1, .06); c0 = o + V(0, 0, .262); t = np.linspace(0, 1, 9); r = np.array([.013, .020, .020, .012, .014, .020, .029, .034, .0335]); poly('mouthp', *tube(c0 + nrm_(fw) * (t * .062 - .012)[:, None], r, 44, cap=False), 'bake').modifiers.new('s', 'SOLIDIFY').thickness = .002
        g.fingers('l', dict(thumb=(22, 26, 16), index=(38, 46, 26), middle=(42, 50, 28), ring=(46, 52, 30), pinky=(50, 54, 32))); lf = g.d((1, 0, 0)); fd = g.d((0, -1, 0)); g.arm('l', [(0, Vector(o + V(0, 0, .125)) + lf * .075 - fd * .040, fd * .75 - lf * .62, -lf * .70 - fd * .65, w((.72, .12, 1.16)))])
        ea = Vector(g.pt('head')) + g.d((-.080, .012, .040)); L = [turned((0, 0, 0), [(.0268, 0), (.0275, .004), (.0225, .012), (.0125, .020), (.0110, .032), (.0135, .070), (.0145, .100), (.0120, .112), (.004, .116)], 'bake', 44), turned((0, 0, 0), [(.0278, .001), (.0282, .003), (.0278, .005)], 'brass', 44)]; s.rc = L; g.fingers('r', dict(thumb=(20, 24, 14), index=(40, 44, 24), middle=(44, 48, 26), ring=(48, 50, 28), pinky=(52, 54, 30))); ax = g.d((-1, -.18, -.42)).normalized(); g.arm('r', [(0, ea + ax * .085 + g.d((-.015, .035, -.085)), g.d((.15, -.45, .88)), g.d((.72, -.62, -.2)), w((-.60, .10, 1.10)))]); q = ax.to_track_quat('Z', 'Y')
        look.S.frame_set(1); hd = np.array(g.pt('head')); s.ea = [(x, q) for x in L]; [setattr(x, 'location', ea) or setattr(x, 'rotation_mode', 'QUATERNION') or setattr(x, 'rotation_quaternion', q) for x in L]; bpy.context.view_layer.update()
        for x in L: m_ = x.matrix_world.copy(); x.parent = g.rig; x.parent_type = 'BONE'; x.parent_bone = 'head'; x.matrix_world = m_
        s.end = ea + ax * .112; k = 0; ks = []
        for i in range(0, 20): v_ = .12 + .55 * abs(math.sin(i * 1.7)) * (.6 + .4 * math.sin(i * .9)); ks.append((i * .1, {'jawOpen': v_ * .62, 'mouthFunnel': .45 * abs(math.sin(i * 2.3)), 'browInnerUp': .3 + .4 * abs(math.sin(i * .6)), 'mouthSmileLeft': .15, 'mouthSmileRight': .15}))
        g.face(ks); emit('vox', (1.0, .32, .025), 2.4); s.cd = [None]; plain('cloth', (.12, .055, .03), .9, (.20, .10, .05), 300, 1, .0006, haze=False)
    def frame(s, t, d):
        s.set(t); [D.objects.remove(q) for q in s.cd if q]; g = s.g; e = np.array(s.rc[0].matrix_world @ Vector((0, 0, .114))); b = s.o + V(.045, 0, .010); P = sdf_cat([e, e + V(.0, -.02, -.10), (e + b) / 2 + V(-.04, -.05, -.20), b + V(-.05, -.02, .02), b], 200); u = np.linspace(0, 1, 200); L2 = sdf_cat([s.o + V(.058, 0, .008), s.o + V(.14, -.03, -.10), s.o + V(.26, -.10, -.32), s.o + V(.36, -.2, -.8)], 200); amp = .010 * np.exp(-(((u - (t * .9) % 1.25) / .16) ** 2)); sp = V(.6, .1, .8); Lw = L2 + (amp * np.sin(u * 130 - 30 * t))[:, None] * nrm_(sp); s.cd = [poly('c1', *tube(P, .0034, 8), 'cloth'), poly('c2', *tube(Lw, .0036, 8), 'cloth')]; m = amp > .0015
        if m.sum() > 4: s.cd.append(poly('c3', *tube(Lw[m], .0052 * np.sqrt(amp[m] / .010) + .001, 8), 'vox'))
        fc = V(*g.pt('head')) + V(0, -.05, .04); kcam([(0, fc + V(.50, -1.30, -.06), fc + V(.05, 0, -.13), 42), (d, fc + V(.24, -1.10, -.05), fc + V(.05, 0, -.12), 43)], t, focus=fc + V(0, -.06, 0), fstop=9, shake=.003)
@shot
class s19(Den):
    """nobody home: the telephone jumps and rings at the wall"""
    def build(s):
        dayroom(s, 128, 24); s.den(paper_=(.20, .27, .22)); area((-1.5, -1.4, 2.2), (0, 1.0, .8), .6, 55, (1.0, .74, .44)); area((1.9, -.6, 2.3), (.2, 1.1, .8), 1.2, 26, (.50, .66, 1.0)); t = asset('table')[0]; tint(t, (.75, .62, .50), .9, .9, False); t.location = (-.12, 1.20, 0); t.rotation_euler = (0, 0, math.radians(2)); s.o = V(-.12, 1.17, .802); s.P, s.hs = rotary(s.o, -18); c = asset('chair')[0]; tint(c, (1.0, .80, .60), 1.0, 1.0, False); c.location = (.98, .98, 0); c.rotation_euler = (0, 0, math.radians(-28)); plain('frame', (.20, .11, .05), .5, haze=False); plain('coat', (.09, .11, .15), .95, (.06, .07, .10), 200, 1, .002, haze=False)
        for x, z, w_, h_ in ((-.42, 1.62, .30, .38), (.10, 1.72, .22, .28)):
            for cx, cz, a, b in ((0, h_ / 2, w_ + .04, .035), (0, -h_ / 2, w_ + .04, .035), (w_ / 2, 0, .035, h_), (-w_ / 2, 0, .035, h_)): poly('fr', *box((x + cx, 1.585, z + cz), (a, .028, b), None, .006), 'frame')
            poly('pic', [(x - w_ / 2, 1.592, z - h_ / 2), (x + w_ / 2, 1.592, z - h_ / 2), (x + w_ / 2, 1.592, z + h_ / 2), (x - w_ / 2, 1.592, z + h_ / 2)], np.array([[0, 1, 2, 3]]), s.photo(int(x * 100)), False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        turned(V(.30, 1.28, .802), [(.030, 0), (.036, .01), (.040, .05), (.040, .085), (.038, .088), (.036, .086), (.036, .02), (.001, .018)], 'enam', 40); g = np.random.default_rng(1); s.mo = [(V(*g.uniform((-.9, .2, .5), (.9, 1.4, 2.2))), g.uniform(0, 6, 3)) for _ in range(160)]; emit('mote', (1.0, .80, .52), 1.1); v, f = sphere(6, 4); s.mt = [place(poly('mo', v * .0012, f, 'mote'), p) for p, _ in s.mo]; emit('ringw', (1.0, .80, .40), 1.6)
    def photo(s, k):
        """a small framed photo of the hills"""
        m, n = look.new(f'pic{k}'); uv = n('ShaderNodeTexCoord').outputs['UV']; sx = n('ShaderNodeSeparateXYZ'); n.link(uv, sx.inputs[0]); h_ = n.m('ADD', .42, n.m('MULTIPLY', n.noise(uv, 2.3 + (k % 7) * .2, 4), .35)); c = n.mix(n.ramp(n.m('SUBTRACT', sx.outputs[1], h_), -.01, .01), (.16, .12, .075), (.52, .44, .32)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .3}); n.link(c, b.inputs['Base Color']); out(n, b.outputs[0], False); return m
    def frame(s, t, d):
        s.set(t); on = 1.0 if (t % 1.35) < .98 else 0.0; k = on * math.exp(-.5 * (t % 1.35)); p = V(*s.hs['p0']); s.hs.location = p + V(.0015 * math.sin(150 * t), 0, .004 * abs(math.sin(75 * t))) * k + V(0, 0, .012 * math.exp(-(((t % 1.35) - .06) / .05) ** 2)); s.hs.rotation_euler = (.05 * k * math.sin(140 * t), .045 * k * math.sin(118 * t), math.radians(-18)); [setattr(m, 'location', q + .05 * V(math.sin(.7 * t + a[0]), math.cos(.6 * t + a[1]), math.sin(.5 * t + a[2]))) for m, (q, a) in zip(s.mt, s.mo)]
        for q in s.P: q.delta_location = V(.0009 * math.sin(131 * t), 0, .0007 * abs(math.sin(97 * t))) * k
        o = s.o; kcam([(0, o + V(-.16, -.62, .24), o + V(.02, 0, .07), 40), (1.05, o + V(-.12, -.72, .27), o + V(.03, 0, .08), 39), (d, o + V(.18, -2.55, .62), o + V(.28, 0, .20), 33)], t, focus=o + V(0, -.05, .08), fstop=5.6, shake=.004)

# ---------- today ----------
def chat(t_type, sent=0.0, seen=0, typing=True, who='החבר', w=620, h=1340, theme=0, mine=True):
    """a generic chat screen drawn by hand: contact bar, bubbles, input line, keyboard. sent = 0..1 bubble flying up, seen = 0 one tick, 1 two ticks, 2 blue"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter; F_ = lambda z: ImageFont.truetype(LAT if EN else D0 + '/../popcorn/rubik-he.ttf', z); who = {'החבר': 'My friend', 'אתם': 'You'}.get(who, who) if EN else who; im = Image.new('RGB', (w, h), (232, 226, 214)); d = ImageDraw.Draw(im); rg = np.random.default_rng(2)
    for _ in range(90): x, y = rg.integers(0, w), rg.integers(120, h); r = rg.integers(5, 16); d.arc((x, y, x + r * 2, y + r * 2), rg.integers(0, 360), rg.integers(0, 360) + 200, fill=(220, 212, 198), width=3)
    d.rectangle((0, 0, w, 132), fill=(22, 92, 92)); d.ellipse((w - 118, 44, w - 44, 118), fill=(230, 190, 140)); d.ellipse((w - 95, 58, w - 67, 86), fill=(120, 80, 50)); d.pieslice((w - 108, 84, w - 54, 138), 180, 360, fill=(120, 80, 50)); d.text((w - 140, 81), who, font=F_(44), fill=(255, 255, 255), anchor='rm'); d.text((92, 44), '18:40', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default(24), fill=(235, 245, 245), anchor='lm'); pass
    def bub(y, tx, me=True, al=1.0, tick=None, x_=0):
        f = F_(58); bb = d.textbbox((0, 0), tx, font=f); bw = bb[2] - bb[0] + 60; c = (206, 240, 196) if me else (255, 255, 255); x1 = w - 26 if me else 26 + bw; x0 = x1 - bw - (90 if tick is not None else 0); d.rounded_rectangle((x0, y, x1, y + 104), 26, fill=c, outline=(190, 200, 180), width=2); d.text((x1 - 30, y + 52), tx, font=f, fill=(24, 28, 26), anchor='rm')
        if tick is not None:
            col = (52, 150, 235) if tick == 2 else (120, 130, 125)
            for k in range(1 if tick == 0 else 2): a = x0 + 24 + 16 * k; d.line([(a, y + 72), (a + 10, y + 84), (a + 32, y + 54)], fill=col, width=6, joint='curve')
    ky = int(h * .60) if typing else h; msg = 'Danger! Run!' if EN else 'סכנה תברח'
    bub(164, "What's up" if EN else 'מה נשמע', not mine, tick=None if mine else 2); bub(296, 'All good' if EN else 'הכול בסדר', mine, tick=2 if mine else None)
    if sent > 0: bub(int(ky - 260 + (1 - sent) * 130), msg, mine, tick=seen if mine else None)          # on the friend's phone the warning comes in: white bubble, no ticks
    d.rounded_rectangle((20, ky - 104, w - 128, ky - 18), 42, fill=(255, 255, 255)); d.ellipse((w - 112, ky - 106, w - 20, ky - 14), fill=(24, 150, 110)); d.polygon([(w - 88, ky - 84), (w - 88, ky - 36), (w - 34, ky - 60)] if EN else [(w - 40, ky - 84), (w - 40, ky - 36), (w - 96, ky - 60)], fill=(255, 255, 255))
    if sent <= 0 and t_type > 0: n = int(round(t_type * len(msg))); d.text((56 if EN else w - 160, ky - 60), msg[:n], font=F_(48), fill=(30, 30, 30), anchor='lm' if EN else 'rm')
    if typing:
        d.rectangle((0, ky, w, h), fill=(206, 210, 216)); rows = ('QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM') if EN else ("קראטוןםפ", "שדגכעיחלךף", "זסבהנמצתץ"); f = F_(40); 
        for r, row in enumerate(rows):
            n = len(row); kw = (w - 20) / 10; x0 = (w - n * kw) / 2
            for i, ch in enumerate(row): x = x0 + i * kw; y = ky + 24 + r * 108; d.rounded_rectangle((x + 4, y, x + kw - 4, y + 92), 10, fill=(250, 250, 252)); d.text((x + kw / 2, y + 46), ch, font=f, fill=(30, 30, 34), anchor='mm')
        d.rounded_rectangle((150, ky + 352, w - 150, ky + 440), 12, fill=(250, 250, 252))
    return im
class Phone:
    """modern handset: rounded slab, glass front with the live screen, side buttons, camera block"""
    W_, H_, T_ = .072, .152, .0082
    def __init__(s, name='ph'):
        import sdf; plain('phb', (.030, .034, .042), .42, (.022, .024, .030), 90, .1, .0002, spec=.5, haze=False); W2, H2, T2 = s.W_ / 2, s.H_ / 2, s.T_ / 2; r = .010
        n = 10; a = np.linspace(0, np.pi / 2, n); co = np.concatenate([np.stack([sx * (W2 - r) + r * np.cos(a + k), sy * (H2 - r) + r * np.sin(a + k)], -1) for (sx, sy, k) in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi))]); K_ = len(co); L = []
        for z, k in ((-T2, .0016), (-T2 + .0006, .0006), (-T2 + .0018, 0), (T2 - .0018, 0), (T2 - .0006, .0006), (T2, .0016)): L.append(np.concatenate([co * (1 - k / W2), np.full((K_, 1), z)], 1))
        v = np.vstack(L); i = np.arange(6 * K_).reshape(6, K_); F_ = [tuple(x) for x in np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4).tolist()] + [tuple(i[0][::-1].tolist()), tuple(i[-1].tolist())]; s.root = link(D.objects.new(name, None)); O = [poly('case', v, F_, 'phb')]
        cs = co * (1 - .0022 / W2); s.im = D.images.new(f'scr{name}', 620, 1340); m, n_ = look.new(f'scr{name}'); t = n_('ShaderNodeTexImage', image=s.im); n_.link(n_('ShaderNodeTexCoord').outputs['UV'], t.inputs[0]); e = n_('ShaderNodeEmission', i={'Strength': 1.0}); e.name = 'e'; n_.link(t.outputs[0], e.inputs[0]); g = n_('ShaderNodeBsdfGlossy', i={'Roughness': .10, 'Color': (.05, .05, .055, 1)}); ad = n_('ShaderNodeAddShader'); n_.link(e.outputs[0], ad.inputs[0]); n_.link(g.outputs[0], ad.inputs[1]); out(n_, ad.outputs[0], False); s.mat = m
        O.append(poly('scr', np.concatenate([cs, np.full((K_, 1), T2 + .0002)], 1), [tuple(range(K_))], m, False, uv=np.stack([cs[:, 0] / (2 * (W2 - .0022)) + .5, cs[:, 1] / (2 * (H2 - .0022)) + .5], -1)))
        for y, l in ((.030, .012), (.006, .022)): O.append(poly('bt', *box((W2 + .0003, y, 0), (.0012, l, .0026), None, .0004), 'phb'))
        O.append(poly('cm', *box((-W2 + .016, H2 - .018, -T2 - .0006), (.024, .026, .0016), None, .0006), 'phb'))
        for o in O: o.parent = s.root
        s.O = O
    def show(s, im): a = np.ones((im.size[1], im.size[0], 4), np.float32); a[..., :3] = np.asarray(im, np.float32)[::-1] / 255; s.im.pixels.foreach_set(a.ravel()); s.im.update(); s.im.update_tag()
    def put(s, c, up, n): z = nrm_(n); y = nrm_(np.asarray(up, float) - z * (np.asarray(up, float) @ z)); x = np.cross(y, z); m = Matrix(np.stack([x, y, z], 1).tolist()).to_4x4(); m.translation = Vector(np.asarray(c, float)); s.root.matrix_world = m; s.m = np.stack([x, y, z], 1); s.c = np.asarray(c, float)
    def at(s, u, v, h=0.0): return s.c + s.m @ V((u - .5) * s.W_, (v - .5) * s.H_, s.T_ / 2 + h)
@shot
class s20(Hill):
    """on the same hill, a phone in his hand: types the warning and presses send"""
    def build(s):
        s.ground(((14, .10), (60, .35), (300, 1.4), (900, 6), (5200, 40)), light=1.0); pine(s); town(); nature(s.F, (-6, 6, 1, 9), [], s.tr, wedge((0, -1), 90, 36)); z = h1(0, 0); g = s.g = s.you((0, -.02), 180); g.pores(.38); g.realskin(); s.p = Phone(); c = s.c = V(.0, .36, z + 1.30); s.p.put(c, (0, .52, .86), (0, -.86, .52)); g.pose([(0, {'spine_03': (4, 0, 0), 'neck_01': (14, 0, 0), 'head': (18, 0, 0)}, (0, 0, 0))]); w = g.w; X, Y, Z = s.p.m.T
        g.fingers('l', dict(thumb=(4, 12, 10), index=(2, 8, 6), middle=(12, 26, 16), ring=(16, 30, 18), pinky=(20, 32, 20))); wr = c - X * .070 - Y * .100 - Z * .052; g.arm('l', [(0, Vector(wr), Vector(Y * .86 + X * .42 - Z * .10), Vector(X * .52 + Z * .80 - Y * .1), w((.42, .10, 1.02)))])
        # the right hand types with the index finger, then goes for the send button
        g.fingers('r', dict(thumb=(24, 30, 18), index=(14, 22, 12), middle=(58, 66, 36), ring=(66, 72, 40), pinky=(70, 74, 42))); f = Vector(-X * .74 + Y * .46 - Z * .50); n_ = Vector(-Y * .45 - Z * .84 - X * .30); el = w((-.62, .02, 1.08)); w0 = Vector(s.p.at(.5, .22)) + Vector(X * .13 - Y * .08 + Z * .08); g.arm('r', [(0, w0, f, n_, el)]); tip = Vector(g.tips('r', 0, ('index',))[0]); off = w0 - tip; rg = np.random.default_rng(5); ks = []; s.snd = 1.62
        T_ = [(.02 + i * .155, rg.uniform(.52, .90), rg.uniform(.12, .32)) for i in range(9)]
        for tt, u, v_ in T_: ks += [(max(0, tt - .045), Vector(s.p.at(u, v_, .010)) + off, f, n_, el), (tt, Vector(s.p.at(u, v_, .0015)) + off, f, n_, el), (tt + .045, Vector(s.p.at(u, v_, .010)) + off, f, n_, el)]
        su, sv = 1 - 66 / 620, 1 - (.60 * 1340 - 60) / 1340; ks += [(s.snd - .10, Vector(s.p.at(su, sv, .022)) + off, f, n_, el), (s.snd, Vector(s.p.at(su, sv, .0012)) + off, f, n_, el), (s.snd + .08, Vector(s.p.at(su, sv, .0012)) + off, f, n_, el), (s.snd + .28, Vector(s.p.at(su + .3, sv - .1, .055)) + off, f, n_, el), (2.6, Vector(s.p.at(su + .35, sv - .15, .06)) + off, f, n_, el)]; g.arm('r', ks); s.pl = area(tuple(c + Z * .008), tuple(c + Z), .07, .035, (.95, .97, 1.0)); area(tuple(c + V(-.7, -.5, .6)), tuple(c), .5, 5, (1.0, .66, .38)); area(tuple(c + V(.9, .3, .5)), tuple(c), .5, 6, (.5, .62, 1.0))
    def frame(s, t, d):
        s.set(t); s.p.show(chat(min(1, t / 1.35), ease((t - s.snd) / .22), 0 if t < s.snd + .45 else 1)); s.p.mat.node_tree.nodes['e'].inputs[1].default_value = .95; c, m = s.c, s.p.m; e = ease((t - s.snd - .15) / .5); kcam([(0, c + m @ V(.05, .015, .275), c + V(0, .0, -.004), 36), (1.5, c + m @ V(.04, .010, .255), c + V(0, 0, .0), 37), (d, c + m @ V(.03, -.01, .235), c + m @ V(.0, .012, 0), 40)], t, focus=s.p.at(.5, .5), fstop=7, shake=.0025)
def glassfib(name, col=(.75, .90, 1.0), ior=1.2): m, n = look.new(name); b = n('ShaderNodeBsdfGlass', i={'Roughness': .03, 'IOR': ior, 'Color': (*col, 1)}); t = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader', i={0: .55}); n.link(t.outputs[0], x.inputs[1]); n.link(b.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
def clearglass(name, tint, fr=.3):
    """a clear glass thread seen close: what is inside stays whole, only the rim and the reflections show the glass"""
    m, n = look.new(name); lw = n('ShaderNodeLayerWeight', i={'Blend': fr}); t = n('ShaderNodeBsdfTransparent', i={'Color': (*tint, 1)}); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .07, 'Color': (.85, .93, 1.0, 1)}); x = n('ShaderNodeMixShader'); n.link(n.ramp(lw.outputs['Facing'], .25, 1.0, .07, .80), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(g.outputs[0], x.inputs[2]); e = n('ShaderNodeEmission', i={'Color': (.16, .42, 1.0, 1)}); n.link(n.m('MULTIPLY', n.ramp(lw.outputs['Facing'], .45, 1.0), fr * 1.5), e.inputs[1]); ad = n('ShaderNodeAddShader'); n.link(x.outputs[0], ad.inputs[0]); n.link(e.outputs[0], ad.inputs[1]); out(n, ad.outputs[0], False)
def endmat(name, core, mid, rim, s_, jit=0.):
    """the polished end of a glass thread: a hot core, a dimmer ring of cladding, a thin bright rim (strength stays on node 'e')"""
    m = emit(name, core, s_); n = NT(m); e = n.t.nodes['e'] if hasattr(n, 't') else m.node_tree.nodes['e']; f = n('ShaderNodeLayerWeight', i={'Blend': .5}).outputs['Facing']; c = n.mix(n.ramp(f, .04, .20), core, mid); c = n.mix(n.ramp(f, .20, .62), c, tuple(x * .16 for x in mid)); c = n.mix(n.ramp(f, .66, .86), c, rim)
    if jit: r = n('ShaderNodeNewGeometry').outputs['Random Per Island']; c = n.mix(n.ramp(r, 0, 1, 0, jit), c, (0, 0, 0))
    n.link(c, e.inputs[0]); return m
def cubemat(name):
    """little lamps: each cube has its own brightness, its faces catch the light of the room"""
    m, n = look.new(name); r = n('ShaderNodeNewGeometry').outputs['Random Per Island']; f = n('ShaderNodeLayerWeight', i={'Blend': .5}).outputs['Facing']; b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (1.0, .30, .05, 1), 'Roughness': .38, 'Specular IOR Level': .5}); n.link(n.mix(r, (1.0, .22, .016), (1.0, .42, .07)), b.inputs['Emission Color']); n.link(n.m('MULTIPLY', n.ramp(f, .15, .9, 1.25, .28), n.ramp(r, 0, 1, .55, 1.35)), b.inputs['Emission Strength']); out(n, b.outputs[0], False)
def pulsemat(name):
    """a flash of light: white-hot heart, orange towards the edge, fading out"""
    m, n = look.new(name); f = n('ShaderNodeLayerWeight', i={'Blend': .5}).outputs['Facing']; c = n.mix(n.ramp(f, .05, .75), (1.0, .50, .13), (1.0, .20, .014)); e = n('ShaderNodeEmission'); n.link(c, e.inputs[0]); n.link(n.ramp(f, .0, .95, 4.6, .9), e.inputs[1]); t = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(n.ramp(f, .72, 1.0), x.inputs[0]); n.link(e.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
class Dark(Shot):
    haze = {}
    def dark(s, c0=(.004, .010, .022), c1=(.0008, .0015, .004)):
        w = D.worlds.new('dk'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); tc = n('ShaderNodeTexCoord'); sx = n('ShaderNodeSeparateXYZ'); n.link(tc.outputs['Window'], sx.inputs[0]); r = n.m('SQRT', n.m('ADD', n.m('POWER', n.m('SUBTRACT', sx.outputs[0], .5), 2), n.m('POWER', n.m('SUBTRACT', sx.outputs[1], .55), 2))); b = n('ShaderNodeBackground', i={'Strength': 1}); n.link(n.mix(n.ramp(r, 0, .62), c0, c1), b.inputs[0]); o = n('ShaderNodeOutputWorld'); n.link(b.outputs[0], o.inputs[0])
@shot
class s21(Dark):
    """the letters break into on and off, and the flashes shoot into a thread of glass"""
    def build(s):
        s.dark((.010, .022, .050), (.0010, .0022, .0060)); clearglass('clad', (.80, .90, 1.0), .34); clearglass('core', (.93, .97, 1.0), .12); pulsemat('flp'); cubemat('fl'); emit('fl2', (1.0, .46, .10), 30); plain('coatg', (.02, .20, .26), .5, (.012, .12, .17), 50, .5, .004, spec=.4, haze=False, sss=.2, ssc=.01); t = np.linspace(0, 1, 400); s.P = sdf_cat([(0, 0, 0), (0, 2.2, .02), (.10, 5, .20), (.6, 9, .8), (2.2, 15, 1.6), (6, 24, 1.8)], 900); s.ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]); at = lambda a: np.stack([np.interp(a, s.ln, s.P[:, k]) for k in range(3)], -1); s.at = at; u = np.linspace(0, s.ln[-1], 500); poly('clad', *tube(at(u), .115, 48), 'clad'); poly('core', *tube(at(u + .0), .042, 24), 'core'); cu = np.linspace(15.5, s.ln[-1], 420); r = .21 + .004 * np.sin(cu * 9); r[:7] = np.interp(np.arange(7), [0, 6], [.125, .21]); poly('coat', *tube(at(cu), r, 48), 'coatg')
        area((-1.6, -.8, 1.8), (0, 1.5, 0), 1.0, 70, (.42, .70, 1.0)); area((1.9, .8, 1.0), (0, 1.5, 0), .8, 46, (1.0, .62, .34)); area((0, 4, -2.0), (0, 2, 0), 1.6, 30, (.3, .5, 1.0)); s.gl = [point((0, 0, 0), .05, 0, (1.0, .46, .12)) for _ in range(3)]; g = np.random.default_rng(3); bits = '1011001011010011010110010110101001101011'; s.b = [i for i, c in enumerate(bits) if c == '1']; s.bits = bits
        # the message as cubes of light: every filled pixel is a flash waiting for its turn
        from PIL import Image, ImageDraw, ImageFont; im = Image.new('L', (220, 60), 0); dd = ImageDraw.Draw(im); dd.text((110, 30), 'RUN!' if EN else 'סכנה', font=ImageFont.truetype(LAT if EN else D0 + '/../popcorn/rubik-he.ttf', 58), fill=255, anchor='mm'); a = np.asarray(im.resize((74, 20), Image.BOX)) > 110; yy, xx = np.nonzero(a); o_ = np.argsort((xx if EN else -xx) + yy * .2); s.px = np.stack([(xx[o_] - 37) * .0165, np.full(len(xx), -.55), .36 - (yy[o_] - 10) * .0165], -1); s.o = None; s.bx = box((0, 0, 0), (.0135,) * 3, None, .002)
    def frame(s, t, d):
        s.set(t); [D.objects.remove(q) for q in (s.o or [])]; s.o = []; L = []; Lp = []; N = len(s.px); T0 = .35 + 1.15 * np.arange(N) / N; v0, f0 = s.bx
        for p, t0 in zip(s.px, T0):
            u = (t - t0) / .42
            if u >= 1: continue
            e = max(0, u); e = e * e; q = p * (1 - e) + V(0, .02, 0) * e + V(0, -.25 * math.sin(math.pi * e), .05 * math.sin(math.pi * e)); a = 5 * e; R = rot(200 * e, 130 * e, 90 * e); L.append((v0 @ R.T * (1 - .35 * e) + q + V(0, 0, .0022 * math.sin(7 * t + p[0] * 40)), f0))
        v_ = 5.2; sp = .19; head = v_ * (t - .72); G = []
        for i in range(120):
            if s.bits[i % len(s.bits)] == '0': continue
            a = head - i * sp
            if a < .0 or a > 22 or i * sp / v_ > 2.7 and 0: continue
            uu = np.linspace(max(0, a - .125), a, 13); Lp.append(tube(s.at(uu), .038 * np.sqrt(np.clip(1 - np.linspace(-1, 1, 13) ** 4, .02, 1)) * (1 + a * .05), 20)); G.append(a)
        for Q, m_ in ((L, 'fl'), (Lp, 'flp')):
            if Q: s.o.append(poly('flash', *merge([(v, f) for v, f in Q]), m_))
        for l, a in zip(s.gl, [x for x in G if x < 3][:3] + [0] * 3): l.location = s.at(np.array([a]))[0] + V(0, 0, .0); l.data.energy = 2.4 if G else 0
        k = [(0, V(.0, -2.35, .42), V(0, 0, .20), 36), (.75, V(.05, -2.15, .40), V(0, 0, .16), 36), (1.9, V(.62, -.75, .34), V(.02, .55, .0), 34), (2.9, V(.50, 1.2, .30), V(.02, 3.2, .06), 32), (d, V(.42, 3.9, .52), V(.30, 7.6, .55), 32)]; kcam(k, t, focus=(0, -.2, .1) if t < 1.2 else K(k, t)[1], fstop=8, shake=.004)

@shot
class s22(Dark):
    """the sea floor: the cable cut open, steel, copper and the glass threads that flash"""
    haze = dict(sun=(0, 0, 1), far=5.2, near=1.2, warm=(.012, .115, .155), cool=(.004, .050, .085), max=.97); expo = .35
    def build(s):
        s.dark((.010, .105, .145), (.002, .026, .045)); g = np.random.default_rng(4); scan('sand', 'coast_sand_rocks_02', 1.5, 'world', tint=(.95, .92, .80), sat=.7, bump=1.0, dist=.02); scan('stone', 'coast_sand_rocks_02', .9, 'obj', tint=(.80, .85, .80), sat=.6, bump=.9, dist=.03, dirt=(.05, .09, .05), dk=.6); a = np.linspace(-7, 7, 520); X, Y = np.meshgrid(a, np.linspace(-2.5, 11, 500)); s.zf = lambda x, y: .10 * fb(x / 1.7, y / 1.7 + 9, 4) + .012 * np.sin(y * 21 + 3 * fb(x / .9, y / .9, 2)) * (.6 + .4 * pn(x, y)) + .010 * fb(x / .15, y / .15, 3); Z = s.zf(X, Y); cx = s.cx(Y); Z = Z + .055 * np.exp(-((np.abs(X - cx) - .20) / .09) ** 2) - .05 * np.exp(-((X - cx) / .13) ** 2); poly('floor', np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1), grid(520, 500), 'sand')
        R = [poly(f'rk{i}', *rock(i + 20), 'stone') for i in range(5)]; [o.__setattr__('hide_render', True) for o in R]
        for _ in range(260): x, y = g.uniform(-3.5, 3.5), g.uniform(-1, 9); sc = .02 + .22 * g.random() ** 5; o = inst(R[g.integers(5)], (x, y, float(s.zf(np.array(x), np.array(y))) + sc * .1), tuple(g.uniform(0, 6, 3)), sc); o.hide_render = bool(abs(x - s.cx(y)) < .16 + sc)
        plain('grass', (.03, .09, .035), .8, (.06, .12, .03), 30, .4, .002, sss=.2); L = []
        for _ in range(90):
            x, y = g.uniform(-2.6, 2.6), g.uniform(.6, 8)
            if abs(x - s.cx(y)) < .3: continue
            for k in range(9): h_ = g.uniform(.12, .42); b = V(x + g.normal() * .05, y + g.normal() * .05, float(s.zf(np.array(x), np.array(y)))); t = np.linspace(0, 1, 9)[:, None]; L.append(tube(b + V(0, 0, h_) * t + V(g.normal() * .10, g.normal() * .05, 0) * t ** 2 + V(.02, 0, 0) * np.sin(6 * t + k), np.linspace(.006, .0015, 9), 5))
        poly('weed', *merge(L), 'grass')
        # the cable: tarred jute, two rings of steel wires, copper tube, gel, coloured glass threads; layers stripped back step by step
        plain('jute', (.030, .028, .026), .95, (.055, .048, .040), 60, 1, .004); plain('gal', (.42, .45, .47), .38, (.24, .26, .28), 40, .4, .0008, metal=1.0); plain('cu', (.72, .28, .11), .30, (.55, .18, .07), 30, .3, .0006, metal=1.0); plain('gelw', (.55, .60, .62), .3, spec=.5, sss=.5, ssc=.01); r0 = .105; cut = -.52
        ys = np.concatenate([np.linspace(cut, .4, 60), np.linspace(.42, 11, 240)]); C = np.stack([s.cx(ys), ys, s.cz(ys)], -1); s.C = C; k = 72; a = np.linspace(0, 2 * np.pi, k, endpoint=False); tw = ys[:, None] * 16 + a[None] * 1; rr = r0 * (1 + .030 * np.abs(np.sin(tw * 9)) + .015 * pn(tw * 3, ys[:, None] * 20)); o = np.searchsorted(ys, .02); poly('jute', *tube(C[o:], rr[o:], k), 'jute')
        def wires(n, rad, w, y1, pitch, mat): 
            i1 = np.searchsorted(ys, y1); P0 = C[i1:i1 + 95]; yy = ys[i1:i1 + 95]; T_ = nrm(np.gradient(P0, axis=0)); U = nrm(np.cross(T_, (0, 0, 1))); W_ = np.cross(U, T_); L = []
            for j in range(n): b = j * 2 * np.pi / n + yy * pitch; L.append(tube(P0 + (np.cos(b)[:, None] * U + np.sin(b)[:, None] * W_) * rad, w, 10))
            poly('wires', *merge(L), mat)
        from bird import nrm; wires(22, .088, .0118, -.10, 5.0, 'gal'); wires(18, .064, .0108, -.20, -6.0, 'gal'); q = np.searchsorted(ys, -.30); poly('cu', *tube(C[q:q + 70], .0500, 40, False), 'cu').modifiers.new('s', 'SOLIDIFY').thickness = .004; q = np.searchsorted(ys, -.36); poly('pe', *tube(C[q:q + 70], .040, 40), 'gelw')
        cols = [(.9, .12, .06), (.08, .45, .9), (.95, .60, .05), (.10, .65, .25), (.85, .85, .82), (.60, .12, .65), (.95, .32, .05), (.05, .62, .66)]; s.fi = []; q = np.searchsorted(ys, -.34)
        for j in range(8):
            plain(f'fc{j}', cols[j], .3, bump=0, spec=.5, sss=.3, ssc=.004); b = j * 2 * np.pi / 8 + .2; base = C[q] + .024 * (math.cos(b) * V(1, 0, 0) + math.sin(b) * V(0, 0, 1)); e = C[0] + V(math.cos(b) * .085 + .01 * g.normal(), -.05 - .05 * g.random(), .015 + math.sin(b) * .075); P = sdf_cat([base + V(0, .06, 0), base, base * .5 + e * .5 + V(0, .02, .01 * math.sin(b)), e], 60); poly('fib', *tube(P, .0052, 12), f'fc{j}'); emit(f'ft{j}', tuple(.35 + .65 * x for x in cols[j]), 0); v, f = sphere(14, 10); poly('tip', v * .0066 + P[-1] + V(0, -.003, 0), f, f'ft{j}'); s.fi.append((P[-1], point(tuple(P[-1] + V(0, -.03, .01)), .01, 0, tuple(.35 + .65 * x for x in cols[j]))))
        area((-1.2, -1.4, 2.6), (0, .2, 0), .9, 150, (.72, .92, 1.0)); area((2.4, 1.6, 2.6), (.2, .6, 0), 1.4, 170, (.25, .70, .90)); area((.5, -2.0, .5), (0, -.3, .05), .5, 7, (1.0, .80, .55)); s.fsh = [s.fish(g, i) for i in range(16)]; s.g = g
    def cx(s, y): return .16 * np.sin(np.asarray(y) * .55) + .05 * np.asarray(y) * .6
    def cz(s, y): y = np.asarray(y, float); return .075 + .20 * np.clip((.35 - y) / .9, 0, 1) ** 1.7 + .08 * fb(s.cx(y) / 1.7, y / 1.7 + 9, 4)
    def fish(s, g, i):
        if 'fsk' not in M: plain('fsk', (.34, .42, .44), .35, (.10, .20, .26), 40, .3, .0005, spec=.6, metal=.35); plain('fdk', (.01, .01, .012), .2, bump=0)
        t = np.linspace(0, 1, 24); r = .5 * np.interp(t, [0, .06, .25, .5, .8, .92, 1], [.01, .10, .23, .22, .07, .045, .05]); a = np.linspace(0, 2 * np.pi, 20, endpoint=False); v = np.stack([np.repeat(.5 - t, 20), np.tile(np.cos(a) * .45, 24) * r.repeat(20), np.tile(np.sin(a), 24) * r.repeat(20)], -1); ii = np.arange(480).reshape(24, 20); f = np.stack([ii[:-1], np.roll(ii, -1, 1)[:-1], np.roll(ii, -1, 1)[1:], ii[1:]], -1).reshape(-1, 4); q = [(v, f)]
        for P in (((-.46, 0, .02), (-.66, 0, .17), (-.60, 0, .0), (-.46, 0, -.02)), ((-.46, 0, .02), (-.60, 0, .0), (-.66, 0, -.17), (-.46, 0, -.02)), ((.12, 0, .10), (-.05, 0, .21), (-.22, 0, .15), (-.20, 0, .06)), ((.05, 0, -.10), (-.08, 0, -.17), (-.16, 0, -.12), (-.12, 0, -.08))): q.append((np.array(P), np.array([[0, 1, 2, 3]])))
        v, f = merge(q); o = poly('fish', v, f, 'fsk'); e = [poly('eye', sphere(10, 8)[0] * .022 + V(.40, sy * .05, .035), sphere(10, 8)[1], 'fdk') for sy in (1, -1)]; [setattr(x, 'parent', o) for x in e]; return o, v, V(g.uniform(-1.6, 1.0), g.uniform(1.2, 4.0), g.uniform(.45, 1.35)), g.uniform(.10, .19), g.uniform(0, 6)
    def frame(s, t, d):
        s.set(t)
        for j, (p, l) in enumerate(s.fi): on = float((math.sin(41 * t * (1 + .13 * j) + j * 2.1) + .6 * math.sin(67 * t + j)) > -.1); M[f'ft{j}'].node_tree.nodes['e'].inputs[1].default_value = .6 + 4.5 * on; l.data.energy = .55 * on
        for o, v, p, sc, ph in s.fsh: w = v.copy(); w[:, 1] += .10 * np.clip(.25 - v[:, 0], 0, 1) ** 1.5 * math.sin(11 * t + ph) * 1.6; o.data.vertices.foreach_set('co', w.astype(np.float32).ravel()); o.data.update(); o.location = p + V(.42 * t, -.05 * t, .03 * math.sin(2 * t + ph)); o.rotation_euler = (0, 0, -.10 + .06 * math.sin(2 * t + ph)); o.scale = (sc,) * 3
        e = s.C[0]; kcam([(0, V(-.55, -1.75, .85), V(.10, 1.0, .12), 33), (1.4, e + V(-.16, -.62, .16), e + V(.0, .15, -.005), 38), (d, e + V(.10, -.46, .09), e + V(.0, .10, -.005), 40)], t, focus=e + V(0, -.02, 0) if t > .7 else V(0, .2, .1), fstop=9, shake=.004)
@shot
class s23(Dark):
    """in the dark one glass thread blinks: a light that goes on far away"""
    def build(s):
        s.dark((.008, .012, .026), (.0008, .0012, .0035)); glassfib('clad', (.62, .82, 1.0), 1.16); endmat('fl', (1.0, .62, .22), (1.0, .28, .03), (1.0, .20, .015), 9); g = np.random.default_rng(2); s.tp = V(0, 0, 0); P = sdf_cat([(0, 0, 0), (.0, .6, -.10), (.1, 1.6, -.45), (.4, 3.2, -1.2)], 80); poly('clad', *tube(P, .032, 32), 'clad'); s.dot = poly('dot', *(lambda v, f: (v * V(.028, .028, .028) + V(0, .008, 0), f))(*sphere(48, 24)), 'fl'); endmat('dim', (.55, .85, 1.0), (.08, .22, .55), (.05, .13, .30), .55, .75); plain('coat23', (.03, .07, .12), .55, (.02, .04, .08), 30, .5, .002, haze=False); q_ = np.random.default_rng(6); TB, DT = [], []
        for ring_ in range(1, 6):
            for k in range(6 * ring_): an = 2 * math.pi * k / (6 * ring_) + q_.normal() * .05; rr = .098 * ring_ + q_.normal() * .008; b = V(rr * math.cos(an), q_.normal() * .05 + .03, rr * math.sin(an)); e_ = b * (1.5 + .3 * ring_) + V(q_.normal() * .1, 3.0, -.5 + q_.normal() * .1); TB.append(tube(sdf_cat([b, b + V(0, .5, -.02), (b + e_) / 2, e_], 40), .040, 32)); DT.append((lambda v, f: (v * V(.029, .029, .029) + b + V(0, .012, 0), f))(*sphere(32, 16)))
        poly('others', *merge(TB), 'coat23'); poly('dims', *merge(DT), 'dim'); s.l = point((0, -.10, .02), .02, 0, (1, .46, .12)); area((-.9, -.4, .9), (0, .3, 0), .5, 16, (.45, .70, 1.0)); area((.9, .4, .6), (0, .3, 0), .5, 14, (.3, .5, 1.0))
    def frame(s, t, d): s.set(t); on = 1.0 if t > 1.35 else float(math.sin(24 * t) > -.2); M['fl'].node_tree.nodes['e'].inputs[1].default_value = .2 + 5.5 * on; M['dim'].node_tree.nodes['e'].inputs[1].default_value = .5 * (1 - ease((t - 1.0) / .7)) * (.8 + .2 * math.sin(9 * t)); s.l.data.energy = 1.1 * on; kcam([(0, V(.28, -.75, .16), V(0, .0, .0), 45), (1.2, V(0, -1.9, .0), V(0, 0, .0), 45), (d, V(0, -2.4, 0), V(0, 0, 0), 45)], t, focus=(0, 0, 0), fstop=5.6, shake=.001)
@shot
class s24(Chain):
    """the same dot is the beacon on the far hill; the camera falls back past the torch bearer's hill"""
    def build(s): s.ground(((14, .10), (60, .35), (300, 1.4), (900, 6), (5200, 40)), light=.75, view=.36); s.tr = trees('ab'); nature(s.F, (-6, 6, -9, 6), [], s.tr, wedge((0, -8), 90, 36)); s.fires((0, 13, 17, 24, 32, 44, 56), (0, 14000, 24000, 60000, 90000, 150000, 260000)); s.fr = s.fr[1:]; L, c = pyre(); s.sun
    sun = .5
    def frame(s, t, d): s.set(t); x, y, *_ = HILLS[1]; p = V(x, y, h1(x, y) + 5); c = kcam([(0, p + V(14, -230, 16), p + V(0, 0, 2), 64), (.35, p + V(12, -215, 15), p + V(0, 0, 2), 60), (d, V(-.4, -9.2, 3.0), V(-9, 120, -2.0), 35)], t, fstop=0, shake=.03); [f.frame(t, c, ease((t - q) / .18), ease((t - q) / .3)) for f, q in zip(s.fr, (-9, .25, .45, .62, .78, .92))]

@shot
class s25(Den):
    """the friend on his sofa: two ticks turn blue, he smirks and puts the phone away"""
    def build(s):
        dayroom(s, 128, 24); look.S.world.node_tree.nodes; s.den(paper_=(.10, .17, .22)); [setattr(o.data, 'energy', .15) for o in D.objects if o.type == 'LIGHT']; [n for n in look.S.world.node_tree.nodes if n.type == 'BACKGROUND'][0].inputs[1].default_value = .10
        so = asset('sofa'); [tint(o, (1.0, .72, .52), 1.0, 1.0, False) or setattr(o, 'location', (o.location.x, o.location.y + .62, 0)) for o in so]; g = s.g = Guy('dafm', (.10, .02, 0), 6); g.realskin(); w = g.w; pz = (g.mw @ g.pb['pelvis'].head).z; dz = .56 - pz
        S0 = {'pelvis': (-10, 0, 0), 'spine_01': (-2, 0, 0), 'spine_02': (6, 0, 0), 'spine_03': (6, 0, 0), 'neck_01': (12, 0, 0), 'head': (12, 0, 0)}; S1 = {'pelvis': (-16, 0, 0), 'spine_01': (-6, 0, 0), 'spine_02': (0, 0, 0), 'spine_03': (0, 0, 4), 'neck_01': (8, 0, 10), 'head': (12, 0, 12)}
        g.pose([(0, S0, (0, .50, dz)), (2.25, S0, (0, .50, dz)), (2.85, S1, (0, .52, dz)), (3.5, S1, (0, .52, dz))]); g.step('l', [(0, .06, -.02, 0)]); g.step('r', [(0, -.06, .03, 0)])
        s.p = Phone(); c = s.c = V(*w((-.10, -.02, 1.02))); s.p.put(c, g.d((0, .30, .95)), g.d((0, .93, .36))); X, Y, Z = s.p.m.T; g.fingers('r', dict(thumb=(4, 12, 10), index=(2, 8, 6), middle=(12, 26, 16), ring=(16, 30, 18), pinky=(20, 32, 20))); wr = c + X * .070 - Y * .100 - Z * .052; f = Vector(Y * .86 - X * .42 - Z * .10); n_ = Vector(-X * .52 + Z * .80 - Y * .1); el = w((-.42, .18, .72)); e2 = Vector(w((-.52, .16, .62))); g.arm('r', [(0, wr, f, n_, el), (2.2, wr, f, n_, el), (2.55, Vector(wr) + g.d((-.16, -.02, -.12)), (f + g.d((-.6, 0, -.3))).normalized(), n_, w((-.5, .22, .7))), (2.95, e2, g.d((-.25, -.95, -.12)), DN, w((-.55, .45, .85))), (3.5, e2, g.d((-.25, -.95, -.12)), DN, w((-.55, .45, .85)))]); s.p.root.parent = g.rig; s.p.root.parent_type = 'BONE'; s.p.root.parent_bone = 'hand_r'; look.S.frame_set(1); bpy.context.view_layer.update(); m = Matrix(s.p.m.tolist()).to_4x4(); m.translation = Vector(c); s.p.root.matrix_world = m
        g.arm('l', [(0, w((.20, .12, .665)), g.d((-.20, -.95, -.16)), DN, w((.5, .35, .8)))]); g.grip('l', 22, 14, 0, 4); Z0 = {k: 0 for k in {**hface.SMILE, 'browInnerUp': 0, 'browOuterUpLeft': 0, 'browOuterUpRight': 0, 'eyeBlinkLeft': 0, 'eyeBlinkRight': 0}}; g.face([(0, Z0), (1.0, Z0), (1.3, {'browInnerUp': .8, 'browOuterUpLeft': .9, 'browOuterUpRight': .9}), (2.0, {'browInnerUp': .3, 'browOuterUpLeft': .2, 'browOuterUpRight': .2, **{k: 0 for k in hface.SMILE}}), (2.4, {k: v * .8 for k, v in hface.SMILE.items()}), (2.1, {'eyeBlinkLeft': 0, 'eyeBlinkRight': 0}), (2.17, hface.BLINK), (2.27, {'eyeBlinkLeft': 0, 'eyeBlinkRight': 0})])
        area(tuple(c + Z * .03), tuple(c + Z), .08, .55, (.80, .92, 1.0)); point((-1.05, .95, 1.42), .10, 26, (1.0, .62, .30)); area((1.8, -1.8, 1.9), (0, .4, .9), 1.2, 60, (.50, .64, 1.0)); area((-1.2, -1.2, 1.7), (.05, .4, 1.15), .7, 26, (1.0, .70, .42)); s.tv = area((.4, -2.6, 1.0), (0, .4, .9), 1.1, 14, (.45, .62, 1.0)); plain('shade', (.80, .66, .46), .9, emi=(1.0, .58, .26), es=1.5, haze=False); brassm(); turned(V(-1.05, .95, 0), [(.15, 0), (.155, .012), (.03, .03), (.012, .05), (.011, 1.30), (.02, 1.32), (.004, 1.34)], 'brass', 40); t_ = np.linspace(0, 1, 8); q = poly('shd', *tube(np.stack([t_ * 0 - 1.05, t_ * 0 + .95, 1.27 + .30 * t_], -1), .21 - .09 * t_, 48, False), 'shade'); q.modifiers.new('s', 'SOLIDIFY').thickness = .003; q.visible_shadow = False
        scan('cush', 'Fabric085', .22, 'rest', tint=(.75, .95, 1.1), sat=.3, bump=1, dist=.004, haze=False); v, f = sphere(48, 28); v = np.sign(v) * np.abs(v) ** V(.55, 1.0, .55) * V(.21, .085, .21); v = v @ rot(-18, 0, 8).T; poly('cush', v + V(.66, .72, .62), f, 'cush', rest=v)
        for x, z, w_, h_ in ((-.30, 1.75, .42, .30), (.52, 1.85, .26, .34)):
            for cx, cz, a, b in ((0, h_ / 2, w_ + .04, .03), (0, -h_ / 2, w_ + .04, .03), (w_ / 2, 0, .03, h_), (-w_ / 2, 0, .03, h_)): poly('fr', *box((x + cx, 1.585, z + cz), (a, .028, b), None, .006), 'trim')
            poly('pic', [(x - w_ / 2, 1.592, z - h_ / 2), (x + w_ / 2, 1.592, z - h_ / 2), (x + w_ / 2, 1.592, z + h_ / 2), (x - w_ / 2, 1.592, z + h_ / 2)], np.array([[0, 1, 2, 3]]), s19.photo(s, int(x * 100) + 70), False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    def frame(s, t, d):
        s.set(t); s.p.show(chat(1, 1.0, 1 if t < 1.05 else 2, False, 'אתם', mine=False)); s.p.mat.node_tree.nodes['e'].inputs[1].default_value = .9; s.tv.data.energy = 13 + 3 * math.sin(5 * t) + 4 * math.sin(13 * t); c, m = s.c, s.p.m; fc = V(*s.g.pt('head')); kcam([(0, c + m @ V(.02, .03, .27), c + m @ V(0, .012, 0), 38), (1.25, c + m @ V(.015, .025, .235), c + m @ V(0, .010, 0), 38), (2.05, V(.75, -1.75, 1.25), V(.08, .42, .98), 40), (d, V(.60, -1.62, 1.22), V(.04, .42, .98), 40)], t, focus=c if t < 1.5 else fc, fstop=5.6 if t < 1.6 else 4.5, shake=.003, blur=1.25 < t < 2.05)
@shot
class s26(s01):
    """back on the hill: he looks at us, shrugs, and leans in with the torch: the last frame is the first frame of the film"""
    PRE = 1.45
    def you(s, loc, yaw, **k):
        g = super().you(loc, yaw, **k); w = g.w; lf = g.d((1, 0, 0)); fw = g.d((0, -1, 0)); L0 = {'spine_03': (0, 0, 14), 'neck_01': (0, 0, 16), 'head': (0, 0, 26), 'clavicle_l': (0, 0, 0)}; g.pose([(0, L0, (0, 0, 0)), (.75, {**L0, 'head': (3, 0, 24)}, (0, 0, .012))]); g.stick('r', [(0, w((-.34, -.30, 1.15)), w((-.42, -.7, 1.85))), (.75, w((-.34, -.30, 1.18)), w((-.46, -.7, 1.85)))]); g.arm('l', [(0, w((.40, -.24, 1.10)), fw + lf * .6, UP, w((.6, .35, 1.0))), (.45, w((.44, -.24, 1.22)), fw + lf * .8, UP, w((.62, .30, 1.0))), (.80, w((.42, -.22, 1.14)), fw + lf * .7, UP, w((.6, .35, 1.0)))]); g.face([(0, {k: v * .5 for k, v in hface.SMILE.items()}), (.9, {k: 0 for k in hface.SMILE})]); g.t0 = s.PRE; return g
    def frame(s, t, d):
        s.set(t); p = np.array(s.T[0].matrix_world @ Vector((0, 0, .50))); c = kcam([(0, V(.30, -2.15, 1.45), V(1.12, .38, 1.36), 35), (.62, V(.28, -2.10, 1.42), V(1.10, .36, 1.32), 35), (s.PRE, V(.02, -1.95, .62), V(.62, .10, .80), 33)], t, focus=(1.2, .3, 1.3) if t < .9 else (.6, .1, 1.0), fstop=6.3, shake=.004); s.tf.loc = p; s.tf.o.location = p; s.tf.frame(t - s.PRE + 9, c); s.f.frame(0, c, 0, .02); s.k.data.energy = 26; [q.frame(0, c, 0, .02) for q in s.lk]
