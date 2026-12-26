# scenes 5-18 of the QR film
import sys; F = sys.modules.get('__main__') if hasattr(sys.modules.get('__main__'), 'Desk') else None
from base import *
import random
EN = bool(os.environ.get('EN')); L_ = lambda he_, en: en if EN else he_          # every word that stands in the picture, in both languages
P_ = os.path.dirname(os.path.abspath(__file__)) + '/../popcorn/'
def film(): return sys.modules['__main__']
def S(n): return next(s for s in film().SHOTS if s[0] == n)[1]
def at(*a, **k): return film().at(*a, **k)
def shift(dy):
    for o in list(D.objects):
        if o.type == 'MESH' and o.name != 'Sphere' and o.dimensions.x < 400: o.location.y += dy
def pic_mat(name, im, rough=.85, bump=.5, dist=.01, tint=(1, 1, 1), alpha=False, spec=.2, fold=0.0):
    """printed paper from a colour picture: fibres, dents, soft dirt"""
    m, n = new(name); uv = n('ShaderNodeAttribute', attribute_name='uv').outputs['Vector']; t = n('ShaderNodeTexImage', image=im, interpolation='Cubic', extension='EXTEND'); n.link(uv, t.inputs[0]); v = n.attr('rest', True); fb = n.noise(v, 30, 4, .7); bl = n.noise(v, .3, 4, .6); c = n.mix(1.0, t.outputs[0], n.mix(n.ramp(bl, .34, .68), (.80, .74, .62), (1, .98, .95)), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(fb, .45, .72), .16), c, (.50, .43, .32)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': rough, 'Specular IOR Level': spec}); n.link(c, b.inputs[0]); bp = n('ShaderNodeBump', i={'Strength': bump, 'Distance': dist}); n.link(fb, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); sh = b.outputs[0]
    if alpha: x = n('ShaderNodeMixShader'); n.link(t.outputs[1], x.inputs[0]); n.link(n('ShaderNodeBsdfTransparent').outputs[0], x.inputs[1]); n.link(sh, x.inputs[2]); sh = x.outputs[0]
    out(n, sh); return m
# ---- 5, 6: newspapers and cartons
WORDS = ('market road early train river story school light garden winter price bread rain morning people city north later quiet driver open street mayor bridge weather coffee window letter summer teacher ship nobody' if EN else 'השמש זרחה היום מעל העיר ורבים יצאו לרחוב כדי לראות את השוק החדש ליד התחנה הישנה בבוקר קר מחירי הלחם ירדו שוב והנהג אמר שהדרך פתוחה הילדים חזרו מבית הספר מוקדם מהרגיל בגלל הגשם והמורה סיפרה על הטיול לצפון שבו ראו נחל רחב וציפורים').split()
def paper_page(seed, heads, W=1100, H=1500, blank=False):
    from PIL import ImageFont; g = random.Random(seed); im = Image.new('RGB', (W, H), (214, 205, 184)); d = ImageDraw.Draw(im); INK = (38, 35, 33); ui.he(d, heads[0], (W / 2, 92), 122, INK); d.line((50, 176, W - 50, 176), fill=INK, width=6); d.line((50, 190, W - 50, 190), fill=INK, width=2); ui.he(d, '1994', (150, 218), 34, INK); ui.he(d, L_('גיליון הבוקר', 'Morning edition'), (W - 200, 218), 34, INK); d.line((50, 246, W - 50, 246), fill=INK, width=2); y = 300
    def col(x0, x1, y0, y1, sz=21):
        f = ImageFont.truetype(P_ + L_('rubik-he.ttf', 'rubik-la.ttf'), sz, layout_engine=ImageFont.Layout.BASIC); y = y0
        while y < y1:
            x = x1
            while True:
                w = g.choice(WORDS); L = f.getlength(w)
                if x - L < x0: break
                d.text((x0 + x1 - x if EN else x - L, y), w if EN else w[::-1], font=f, fill=INK); x -= L + 7
            y += sz + 8
    ui.he(d, heads[1], (W / 2, y + 28), 84, INK); y += 110
    def photo(x0, y0, x1, y1, k):          # soft coarse dots: hard fine ones shimmer when the camera moves
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float); u, v = (xx - x0) / (x1 - x0), (yy - y0) / (y1 - y0); t = .75 - .25 * v; hill = .55 + .12 * np.sin(u * 7 + k) + .05 * np.sin(u * 19 + k); t = np.where(v > hill, .38 - .2 * (v - hill), t); t = np.where((u - .7) ** 2 + ((v - .25) * (y1 - y0) / (x1 - x0)) ** 2 < .006, .97, t); t = np.where((np.abs(u - .3) < .10) & (v > .42), .16 + .2 * ((np.floor(u * 60) + np.floor(v * 30)) % 3 == 0), t); c = .5 + .5 * np.sin((xx + yy) * .60) * np.sin((xx - yy) * .60); a = (.62 * np.clip((t + (c - .5) * .75 - .5) * 3.2 + .5, 0, 1) + .38 * np.clip(t * 1.05, 0, 1))[..., None]; q = (a * np.array((206, 197, 176)) + (1 - a) * np.array(INK)).astype(np.uint8); im.paste(Image.fromarray(q), (x0, y0)); d.rectangle((x0, y0, x1, y1), outline=INK, width=3)
    (d.rectangle((60, y, 690, y + 430), outline=INK, width=5) if blank else photo(60, y, 690, y + 430, seed)); col(720, W - 56, y, y + 430); y += 460; ui.he(d, heads[2], (W - 300, y + 24), 54, INK); d.line((W // 2 - 10, y, W // 2 - 10, H - 60), fill=INK, width=2); col(W // 2 + 14, W - 56, y + 70, H - 70); ui.he(d, heads[3], (280, y + 24), 48, INK); col(56, W // 2 - 34, y + 70, y + 330); photo(70, y + 350, W // 2 - 40, H - 80, seed + 3); return im
def finder_im(n=512, seed=4):
    y, x = np.mgrid[:n, :n]; m = np.maximum(np.abs(x - n / 2), np.abs(y - n / 2)) / n * 9; a = ((m < 3.5) & ~((m > 1.5) & (m < 2.5))).astype(np.float32); from scipy.ndimage import gaussian_filter as G; a = np.clip((G(a, 2.2) - .5 + .10 * tex.nz(n, 120, seed, 2)) * 6 + .5, 0, 1); a *= np.clip(1.5 - .42 * np.clip(tex.nz(n, 60, seed + 1, 3) * .7 + .35, 0, 1.5), .25, 1); return a
def stamped(b, word, w, z, y):
    """a word stamped in ink on the front of a carton: a thin sheet that lies exactly on the dented face"""
    im = Image.new('L', (900, 300), 0); ui.he(ImageDraw.Draw(im), word, (450, 150), 230 if len(word) < 7 else 180 if len(word) < 9 else 118, 255); a = np.asarray(im, np.float32) / 255; n = tex.nz(900, 70, len(word), 3)[:300]; a = a * np.clip(1.25 - .9 * np.clip(n * .8 + .2, 0, 1), .25, 1); k = 'ink' + word
    pic_mat(k, kit.im_color(k, np.dstack([np.full(a.shape, c, np.float32) for c in (.16, .09, .055)] + [a * .92])), .85, .2, .004, alpha=True); q = Sheet(k, w, k, 60, w / 3)
    bpy.context.view_layer.update(); e = b.evaluated_get(bpy.context.evaluated_depsgraph_get()); hit = []
    for p in q.P: ok, c, *_ = e.ray_cast(Vector((p[0], y - 3, p[1] + z)), Vector((0, 1, 0))); hit.append(c.y if ok else y)
    hit = np.array(hit); q.shape(lambda p, uv: np.stack([p[:, 0], p[:, 1] + z, y - hit + .025], 1)); q.o.matrix_world = b.matrix_basis @ Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
class News:
    H1 = [('MORNING', 'Sun rises once again', 'Bread gets cheaper', 'Cold winter ahead'), ('THE CITY', 'Home team wins 2:1', 'Station opens', 'Rain up north'), ('NEWS', 'New market in town', 'Train runs late', 'Trip postponed')] if EN else [('הבוקר', 'השמש זרחה גם היום', 'מחיר הלחם ירד', 'חורף קר בדרך'), ('העיר', 'הקבוצה ניצחה 2:1', 'התחנה נפתחה', 'גשם בצפון'), ('חדשות', 'שוק חדש במרכז', 'הרכבת איחרה', 'הטיול נדחה')]
    def __init__(s, blank=False):
        world.table(); shift(-10); lights(c=(0, 0, 2), key=.85); s.N = []
        for i, (x, y, r, z) in enumerate(((-7.5, 4, 14, .04), (9, 6, -17, .12), (.4, -4.5, -4, .30))):
            im = kit.im_color(f'np{i}', np.asarray(paper_page(i + 1, s.H1[i], blank=blank and i == 2), np.float32) / 255); pic_mat(f'np{i}', im); sh = Sheet(f'np{i}', 22, f'np{i}', 70, 30); g = i * 1.7
            def fn(p, uv, g=g, i=i): q = p.copy(); q[:, 2] = (.10 if i == 2 else .02) * np.sin(p[:, 0] * .33 + g) * np.sin(p[:, 1] * .21 + g) + (.34 if i == 2 else .03) * np.exp(-(p[:, 1] / .9) ** 2) + .12 + 1.3 * np.clip(uv[:, 0] + (1 - uv[:, 1]) - 1.72, 0, 1) ** 1.5 * (i != 1); return q
            sh.shape(fn); sh.o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z'); s.N.append(sh)
        kraft(); tape(); kraft('inkprint', (.10, .055, .032));
        for x, y, w, d, h, r in ((-11, 20, 15, 11, 10, 14), (6, 23, 18, 12, 8, -9), (4.5, 22.5, 11, 9, 7, 12)): z = 8.1 if h == 7 else 0; b = rbox('bx', (w, d, h), 'kraft', .35, .12); b.location = (x, y, z + h / 2); b.rotation_euler.z = math.radians(r); t = rbox('tp', (3.4, d + .1, .06), 'tape', .02); t.location = (x, y, z + h + .04); t.rotation_euler.z = math.radians(r); stamped(b, (L_('שביר', 'FRAGILE'), L_('למעלה', 'THIS SIDE UP'), L_('זהירות', 'CAREFUL'))[(x > 0) + (h == 7)], 6.2, -.4, -d / 2)
    def lens(s):
        """magnifying glass: brass ring, real glass, turned handle"""
        O = [parts.lathe('ring', parts.bezel([(4.0, -.30), (4.42, -.30), (4.42, .30), (4.0, .30)], 5, .10), 'brass', 120)]; z = np.linspace(0, 4.05, 24); pr = [(r, .20 * (1 - (r / 4.05) ** 2) + .05) for r in z] + [(r, -.20 * (1 - (r / 4.05) ** 2) - .05) for r in z[::-1]]; m, n = new('glass'); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .0, 'Transmission Weight': 1.0, 'IOR': 1.52, 'Base Color': (.97, .99, .98)}); out(n, b.outputs[0]); g = parts.lathe('gl', pr, 'glass', 96, ang=80); O.append(g); g.visible_shadow = False; import bmesh; q = bmesh.new(); q.from_mesh(g.data); bmesh.ops.remove_doubles(q, verts=q.verts[:], dist=1e-4); bmesh.ops.recalc_face_normals(q, faces=q.faces[:]); q.to_mesh(g.data); q.free()
        h = parts.lathe('hd', parts.bezel([(0, 0), (.34, 0), (.34, 1.0), (.62, 1.3), (.72, 3.5), (.58, 6.5), (.74, 8.6), (.55, 9.4), (0, 9.4)], 5, .15), 'red', 60); h.matrix_world = Matrix.Translation((4.35, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Y'); O.append(h); return empty('lens', O)
class s05(News):
    """the inventor's desk: a magnifying glass runs over the papers"""
    def __init__(s): super().__init__(); s.l = s.lens(); s.h = Pinch(dict(index=(34, 44, 26), thumb=(14, 20, 24)))
    def frame(s, t, d):
        k = at('וקרטונים') - S('s05'); p, r = keys([(-.2, V(-5.5, -9.5, 4.2), -48), (.7, V(-4.0, -2.5, 4.4), -52), (k, V(-1.0, -5.5, 4.4), -46), (k + .45, V(-1.8, 12.0, 7.6), -52), (d + .3, V(2.6, 12.6, 6.6), -46)], t); up = ease((t - k) / .45); s.l.matrix_world = Matrix.Translation(tuple(p)) @ Matrix.Rotation(math.radians(float(r)), 4, 'Z') @ Matrix.Rotation(math.radians(8 + 62 * up), 4, 'X'); q = s.l.matrix_world @ Vector((10.6, .0, .15)); s.h.pose(q, (-.80, .52, -.30), (.35, -.35, .87))
        cam([(0, V(-5, -31, 27), V(-1, -3, 1), 46), (k, V(2, -29, 25), V(1.5, 1, 2), 48), (d, V(3, -31, 22), V(3, 9, 6.0), 48)], t, focus=V(*p) - V(0, 0, 2.6 * (1 - up)), fstop=8, sh=.02)
class s06(News):
    """a wooden stamp leaves the rare shape on the paper: the bars light up 1-1-3-1-1"""
    W = 8.1
    def __init__(s):
        super().__init__(True); paints(); a = finder_im(); im = kit.im_color('fnd', np.dstack([np.full(a.shape, .035)] * 3 + [a * .96])); pic_mat('fnd', im, .7, .2, .004, alpha=True); s.f = Sheet('fnd', s.W, 'fnd', 30); s.c = V(-3.0, -1.9, .80)
        h = parts.lathe('sth', parts.bezel([(0, 0), (1.5, 0), (1.35, .8), (.72, 1.6), (.62, 3.0), (1.05, 4.2), (1.55, 5.3), (1.45, 6.5), (.8, 7.2), (0, 7.3)], 6, .3), 'red', 80); h.location.z = 2.0; b = rbox('stb', (8.4, 8.4, 1.4), 'woodp', .18); b.location.z = 1.3; rb = rbox('str', (8.1, 8.1, .6), 'blk', .05); rb.location.z = .3; s.st = empty('st', [h, b, rb]); s.br = []; x = -3.5
        for w, m in ((1, 'yel'), (1, 'wht'), (3, 'yel'), (1, 'wht'), (1, 'yel')): u = s.W / 9; o = rbox('bar', (w * u - .07, .55, .5), m, .06); s.br.append((o, (x + w / 2) * u, w)); x += w
        s.h = Point((-.25, .35, -.90), (.55, -.55, .62), (0, 0, -1), 'r', dict(index=(30, 36, 20), middle=(36, 40, 24), ring=(42, 46, 28), pinky=(48, 52, 32), thumb=(14, 22, 22)))
    def frame(s, t, d):
        k = at('צורה') - S('s06') + .02; q = at('שכמעט') - S('s06') - .05; R = Matrix.Rotation(math.radians(-4), 4, 'Z'); z = float(np.interp(t, [0, k - .28, k, k + .16, k + .50, 9], [7, 7.6, 0, 0, 12, 24])) ; off = 7 * ease((t - k - .18) / .5); s.f.o.matrix_world = Matrix.Translation(tuple(s.c)) @ R; s.f.o.hide_render = t < k
        s.f.shape(lambda p, uv: p + np.stack([0 * p[:, 0], 0 * p[:, 0], .02 + .0 * p[:, 0]], 1)); s.st.matrix_world = Matrix.Translation(tuple(s.c + V(off, off * .6, z + .02))) @ R @ Matrix.Rotation(math.radians(-1.6 * off), 4, 'X'); s.h.put(s.st.matrix_world @ Vector((-.2, -.3, 9.3)))
        for i, (o, x, w) in enumerate(s.br): e = ease((t - q - .13 * i) / .22); o.hide_render = e <= 0; o.matrix_world = Matrix.Translation(tuple(s.c)) @ R @ Matrix.Translation((x, 0, -.1 + 1.35 * e + .10 * math.sin(3 * t + i))) @ Matrix.Rotation((1 - e) * 1.2, 4, 'X')
        look.val('yel', .25 * ease((t - q) / .3)); cam([(0, V(-9, -27, 19), V(-2.6, -.6, 3), 48), (k, V(-9.5, -23, 17), V(-2.8, -1.6, 2.2), 48), (q, V(-7, -21.5, 19), V(-3, -2.0, 1.2), 50), (d, V(-.5, -20.5, 20), V(-3, -2.2, 1.2), 52)], t, focus=s.c, fstop=5, sh=.012)
# ---- 7, 8: the empty corner
def mk(cls):
    B = film().Board; return type(cls.__name__, (cls, B), {})
def static(s, k, ):
    U = s.U; i = fin(*k)
    if i < 0: return dict(z=s.z0 + film().FL * U - .02)
    m = max(abs(k[0] - (3 if i < 2 else 21)), abs(k[1] - (21 if i == 1 else 3))); return dict(z=s.z0 - 2.82 * U + 1.85 + (.35 if m < 2 else 0))
class _s07:
    """a fourth square wants to land in the empty corner. no"""
    def __init__(s):
        film().Board.__init__(s); q = np.zeros((7, 7), bool); q[0] = q[-1] = True; q[:, 0] = q[:, -1] = True; q[2:5, 2:5] = True; s.G = Blocks(np.pad(q, ((9, 9), (9, 9))), 'yel', s.U, h=1.7); s.all(lambda k: static(s, k))
    def frame(s, t, d):
        k = at('שלושה', 1) - S('s07'); z = float(np.interp(t, [0, k - .05, k + .1, k + .34, d + .2], [9, 3.4, 3.1, 4.2, 15])); wob = math.sin(34 * (t - k)) * .16 * math.exp(-5 * max(0, t - k)) * (t > k); x = 9 * s.U + 26 * ease((t - k - .30) / .6) ** 1.4; s.G.root = Matrix.Translation((x, -9 * s.U, s.z0 + z)) @ Matrix.Rotation(wob, 4, 'Z') @ Matrix.Rotation(-.9 * ease((t - k - .3) / .5) + .08 * math.sin(5 * t), 4, 'Y')
        for q in s.G.ob: s.G.set(q)
        cam([(0, V(-15, -39, 30), V(-.4, .2, 1), 43), (k, V(4, -38, 26), V(2.2, -3.6, 1.4), 43), (d, V(8, -36, 25), V(2.6, -4.2, 1.2), 43)], t, focus=V(4, -7, 1), fstop=4, sh=.015)
class _s08:
    """turned upside down the empty corner still tells which way is up"""
    def __init__(s):
        film().Board.__init__(s); s.all(lambda k: static(s, k)); s.base = {k: s.B.ob[k].matrix_world.copy() for k in s.K}; s.c0 = s.c.matrix_world.copy(); v = [(-1.15, -4.2, 0), (1.15, -4.2, 0), (1.15, 1.2, 0), (2.9, 1.2, 0), (0, 4.9, 0), (-2.9, 1.2, 0), (-1.15, 1.2, 0)]; n = len(v); vv = v + [(x, y, 1.0) for x, y, z in v]; s.ar = mesh('arrow', np.array(vv, float), [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'yel', .16); s.bq = bracket(0, s.U)
    def frame(s, t, d):
        a = at('הריקה') - S('s08'); up = at('למעלה') - S('s08'); dn = at('למטה') - S('s08'); g = math.radians(-205 * ease((t - .05) / (a + .1)) - 16 * min(1, max(0, (t - a) / max(.3, up - a))) * (1 - ease((t - up + .42) / .62)) + 205 * ease((t - up + .42) / .62) + 3.5 * math.sin(1.7 * (t - up)) * ease((t - up - .3) / .6)); R = Matrix.Rotation(g, 4, 'Z'); s.c.matrix_world = R @ s.c0
        for k in s.K: s.B.ob[k].matrix_world = R @ s.base[k]
        q = eout((t - a + .28) / .20); pl = 1 + .10 * math.sin(9 * t) * math.exp(-1.2 * max(0, t - a)); s.bq.matrix_world = R @ Matrix.Translation((9 * s.U, -9 * s.U, s.z0 + 1.05 + 6 * (1 - q) + .30 * abs(math.sin(4.5 * t)))) @ Matrix.Rotation(.8 * (1 - q), 4, 'Z') @ Matrix.Scale((1 + .8 * (1 - q)) * pl * s.U, 4); [setattr(o, 'hide_render', q <= 0) for o in s.bq.children]
        e = ease((t - up + .10) / .30); f = ease((t - dn + .05) / .34); b = .25 * abs(math.sin((t - up) * 6)) * math.exp(-2 * max(0, t - up)); s.ar.hide_render = e <= 0; s.ar.matrix_world = Matrix.Translation((0, .5 - 1.0 * f, s.z0 + 2.4 + 6 * (1 - e) + b)) @ Matrix.Rotation(math.pi * f, 4, 'Z') @ Matrix.Rotation(math.radians(-14 + 28 * f), 4, 'X') @ Matrix.Scale(.4 + .75 * e, 4); look.val('yel', .22)
        cam([(0, V(4, -33, 38), V(.2, -.8, .6), 45), (d, V(-2, -31, 41), V(0, -.6, .6), 45)], t, focus=V(0, -3, 1), fstop=4, sh=.015)
class _s09:
    """black turns over to 1, white turns over to 0"""
    ROW = 21
    def __init__(s):
        world.table(); shift(-13); paints(); s.c = board(30); s.c.location.z = .30; s.z0 = .55; lights(c=(0, 0, 1)); look.area((-5, -9, 9), (0, -1, 1), 2, 420, WARM); full = np.zeros((25, 25), bool); full[7:18, 5:20] = True; s.B = Blocks(full, lambda r, c: 'blk' if qcode.QM[r, c] else 'wht', 1.0); s.K = list(s.B.ob); s.dg = {}
        for k in s.K: one = qcode.QM[k]; o = text_mesh('dg', '1' if one else '0', .92, 'dig' if one else 'digk', P_ + 'rubik-la.ttf', .02); s.dg[k] = o
    def put(s, k, z, rx):
        s.B.set(k, z=z, rx=rx); s.dg[k].matrix_world = s.B.ob[k].matrix_world @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Translation((0, 0, .462))
    def frame(s, t, d):
        a, b = at('אחת') - S('s09') - .10, at('אפס') - S('s09') - .10; c = V(0, 0, 0)
        for k in s.K:
            one = qcode.QM[k]; r = float(np.hypot(k[0] - 12, k[1] - 12)); u = t - (a if one else b) - .045 * r; e = ease(u / .34); s.put(k, s.z0 + 1.25 * math.sin(math.pi * min(1, max(0, u / .34))) + .035 * math.sin(3 * t + r), math.pi * (1 - e) + math.pi) if False else s.put(k, s.z0 + 1.25 * math.sin(math.pi * min(1, max(0, u / .34))) + .04 * math.sin(3 * t + r), math.pi * e)
        cam([(0, V(-3, -18, 19), V(0, -.4, .6), 46), (a, V(-2, -11.5, 12.5), V(-.2, -.6, .8), 48), (d, V(2.2, -10.5, 12), V(.1, -.4, .8), 48)], t, focus=V(0, -1, 1.4), fstop=4, sh=.012)
class _s10(_s09):
    """together they write: the letters of the real message stand up out of the numbers"""
    def __init__(s):
        super().__init__(); s.L = []; x = 0
        for i, ch in enumerate(L_('נתפסת!', '!ahctoG')): o = text_mesh('L', ch, 4.3, 'yel', P_ + ('rubik-he.ttf' if ch != '!' and not EN else 'rubik-la.ttf'), .45, .05); s.L.append(o)
        w = [o.dimensions.x + .32 for o in s.L]; tot = sum(w); x = tot / 2; s.x = []
        for q in w: s.x.append(x - q / 2); x -= q
        s.sc = min(1, 6.9 / tot)
    def frame(s, t, d):
        a = at('הודעה') - S('s10')
        for k in s.K: r = float(np.hypot(k[0] - 12, k[1] - 12)); w = max(0, math.sin(5 * (t - .1) - r * .7)) * .9 * (1 - ease((t - a) / .3)); s.put(k, s.z0 + w - .5 * ease((t - a + .2) / .3), math.pi)
        for i, o in enumerate(s.L): u = t - a + .34 - .085 * i; e = ease(u / .28); o.hide_render = e <= 0; o.matrix_world = Matrix.Translation((s.x[i] * s.sc, .6, s.z0 + .9 + (1.75 * e + .25 * math.sin(math.pi * min(1, max(0, (u - .2) / .3)))) * s.sc)) @ Matrix.Rotation(math.radians(90 * e - 14), 4, 'X') @ Matrix.Scale(s.sc, 4)
        look.val('yel', .20 * ease((t - a) / .3)); cam([(0, V(2.2, -10.5, 12), V(.1, -.4, .8), 48), (a, V(0, -18, 11), V(0, .2, 2.0), 46), (d, V(-1.4, -18.5, 9.5), V(0, .3, 2.2), 46)], t, focus=V(0, 0, 2.2), fstop=5, sh=.012)
TORN = None
def torn():
    global TORN
    if TORN is None: y, x = np.mgrid[:25, :25]; w = -(x + .5) * tex.D[1] + (y + .5) * tex.D[0]; TORN = ((x + .5) * tex.D[0] + (y + .5) * tex.D[1] - tex.OFF * 25 + .42 * np.sin(w * .55 + .6) + .26 * np.sin(w * 1.31 + 2)) > 0
    return TORN
def flush(s, k, up=0): return dict(z=s.z0 + film().FL * s.U + .30 + up)
class _s11:
    """the torn part breaks off and falls; a hole is left"""
    def __init__(s): film().Board.__init__(s, sel=np.ones((25, 25), bool), mat=lambda r, c: 'blk' if qcode.QM[r, c] else 'wht'); s.T = torn(); s.qm = text_mesh('qm', '?', 9.5, 'yel', P_ + 'rubik-la.ttf', .55, .06); s.rg = {k: np.random.default_rng(k[0] * 31 + k[1]).normal(0, 1, 6) for k in s.K}
    def tall_fix(s, k): return s.z0 - 2.82 * s.U + .75 if fin(*k) >= 0 else s.z0 + film().FL * s.U + .64
    def frame(s, t, d):
        a = at('תלשנו') - S('s11'); w = at('איך') - S('s11'); e = ease((t - w + .12) / .32); b_ = .7 * abs(math.sin((t - w - .18) * 7)) * math.exp(-3.2 * max(0, t - w - .18)) * (t > w + .18); s.qm.hide_render = e <= 0; s.qm.matrix_world = Matrix.Translation((6.9, -7.6, s.z0 + 3.5 + 11 * (1 - e) + b_)) @ Matrix.Rotation(.32 + .10 * math.sin(3.2 * t), 4, 'Z') @ Matrix.Rotation(math.radians(74), 4, 'X') @ Matrix.Rotation(1.8 * (1 - e), 4, 'Y'); look.val('yel', .2)
        for k in s.K:
            z = s.tall_fix(k)
            if not s.T[k]: s.B.set(k, z=z + .03 * math.sin(3 * t + k[0] * .5)); continue
            g = s.rg[k]; e = (k[0] + k[1] - 30) * .014; u = max(0, t - a - .10 + .012 * abs(g[0]) - e * .4); x = u * 26 * (1 + .10 * g[1]); s.B.set(k, z=z + 9 * u - 30 * u * u * (u < 9) + .4 * u, d=(x * .8 + g[2] * u * 2, -x * .75 + g[3] * u * 2), rx=g[4] * 4 * u, ry=g[5] * 4 * u, sc=1 if x < 40 else 0)
        cam([(0, V(-8, -38, 34), V(0, 0, .5), 43), (a, V(-4, -37, 32), V(.4, -.6, .5), 43), (a + 1.3, V(8, -30, 21), V(3.6, -4.2, .4), 46), (d, V(10, -27, 19), V(4.2, -4.8, .4), 47)], t, focus=V(4, -5, .8), fstop=4, sh=.015)
def wrapper(W=1500, H=640):
    """chocolate bar label with the torn letter. alpha = the hole"""
    im = Image.new('RGB', (W, H), (92, 16, 30)); d = ImageDraw.Draw(im)
    for i in range(-10, 40): d.line((i * 60, 0, i * 60 + 260, H), fill=(100, 20, 34), width=20)
    d.rectangle((26, 26, W - 26, H - 26), outline=(214, 164, 84), width=8); d.rectangle((44, 44, W - 44, H - 44), outline=(214, 164, 84), width=3); from PIL import ImageFont; WD_, SZ_, HI = ('ETALOCOHC', 214, 4) if EN else ('שוקולד', 330, 3); f = ImageFont.truetype(P_ + L_('rubik-he.ttf', 'rubik-la.ttf'), SZ_, layout_engine=ImageFont.Layout.BASIC); w = [f.getlength(c) for c in WD_]; Y_ = 128 if not EN else 176; x = W / 2 + sum(w) / 2; X = []
    for c, q in zip(WD_, w): x -= q; d.text((x + 6, Y_ + 6), c, font=f, fill=(40, 6, 12)); d.text((x, Y_), c, font=f, fill=(246, 226, 186)); X.append((x, x + q))
    ui.he(d, L_('חלב', 'MILK'), (W / 2, 555), 84, (214, 164, 84)); a = np.ones((H, W), np.float32); yy, xx = np.mgrid[:H, :W].astype(np.float32); c = (X[HI][0] + X[HI][1]) / 2; g = np.random.default_rng(5); th = np.arctan2((yy - 300) / 1.55, xx - c); r = np.hypot((yy - 300) / 1.55, xx - c); R = 104 + sum(g.normal(0, 11 / (k ** .6)) * np.sin(k * th + g.uniform(0, 6)) for k in range(2, 22)); e = r - R; q = np.asarray(im, np.float32) / 255; rim = np.clip(1 - np.abs(e - 5 - 3 * np.sin(th * 7)) / 6, 0, 1)[..., None]; q = q * (1 - rim) + rim * np.array((.86, .82, .75)); return np.dstack([q, np.clip(e / 3, 0, 1)]), (c - W / 2) / W, X
class s12:
    """a chocolate bar with a torn letter: you read it anyway"""
    def __init__(s):
        world.table(); shift(-8); lights(c=(0, 0, 3), key=.95); A, s.cx, X = wrapper(); im = kit.im_color('wrap', A); pic_mat('wrap', im, .46, .25, .008, alpha=True, spec=.4); s.w = Sheet('wrap', 21, 'wrap', 90, 9.0); P = look.plastic; P('choc', (.105, .040, .016), (.055, .018, .007), (.22, .10, .05), .50, 24, .9, False, 1.5, .4, .3, var=.4); m, n = new('foil'); v = n.attr('rest', True); vo = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 2.2, 'Randomness': 1}); n.link(n('ShaderNodeVectorMath', operation='ADD', i={0: v, 1: n.sc(n('ShaderNodeTexNoise', i={'Scale': 2.0, 'Vector': v}).outputs['Color'], (.6, .6, .6))}).outputs[0], vo.inputs['Vector']); b = n('ShaderNodeBsdfPrincipled', i={'Metallic': 1.0, 'Base Color': (.70, .66, .60), 'Roughness': .30}); bp = n('ShaderNodeBump', i={'Strength': 1.0, 'Distance': .12}); n.link(vo.outputs['Distance'], bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
        s.f = Sheet('foil', 23.5, 'foil', 80, 8.6); rg = np.random.default_rng(3); wr = kit.rnd(80, 14, 8).ravel(); s.f.shape(lambda p, u: p + np.stack([0 * wr, 0 * wr, -.42 + .05 * wr - 1.1 * np.clip(np.abs(p[:, 1]) - 4.0, 0, 9) ** 2 + .22 * np.sin(p[:, 1] * 9) * np.clip(np.abs(p[:, 0]) - 10.4, 0, 1)], 1)); wv = kit.rnd(90, 6, 12).ravel(); s.w.shape(lambda p, u: p + np.stack([0 * wv, 0 * wv, .06 + .05 * wv - 1.0 * np.clip(np.abs(p[:, 1]) - 4.1, 0, 9) ** 2], 1))
        b = rbox('body', (21.5, 8.3, .8), 'choc', .15); b.location.z = -.62; s.words = ('wrap', 'body'); s.O = empty('bar', [s.w.o, s.f.o, b]); s.O.matrix_world = Matrix.Translation((0, 1.0, 7.0)) @ Matrix.Rotation(math.radians(66), 4, 'X') @ Matrix.Rotation(math.radians(90), 4, 'Z') if False else Matrix.Translation((0, 1.4, 5.0)) @ Matrix.Rotation(math.radians(66), 4, 'X') @ Matrix.Scale(.68, 4)
        for i in range(5): q = rbox('sq', (3.3, 2.4, .95), 'choc', .22); q.location = ((-6.5, -3.4, 4.4, 7.6, 1.2)[i], (-6.4, -8.0, -7.0, -5.6, -9.4)[i], .48 + .02 * i); q.rotation_euler.z = (.3, -.5, .2, 1.0, .75)[i]; t = rbox('sq2', (2.5, 1.6, .16), 'choc', .06); t.location = q.location + Vector((0, 0, .50)); t.rotation_euler = q.rotation_euler
        st = rbox('st', (10, 4.0, 1.9), 'woodp', .16); st.location = (0, .2, .95); paints(); s.v = text_mesh('vav', L_('ו', 'O'), 4.62, 'yel', P_ + L_('rubik-he.ttf', 'rubik-la.ttf'), .16, .035); s.vk = (2.25 if EN else 3.35) / s.v.dimensions.y; s.lt = look.area((0, -10, 14), (0, 0, 6), 3, 300, WARM)
    def frame(s, t, d):
        k = at('השלמתם') - S('s12') + .10; e = ease((t - k) / .30); b = .22 * math.sin(math.pi * min(1, max(0, (t - k - .24) / .26))); M_ = s.O.matrix_world; s.v.hide_render = e <= 0; s.v.matrix_world = M_ @ Matrix.Translation((s.cx * 21, .36, .20 + 7 * (1 - e) + b)) @ Matrix.Rotation(2.2 * (1 - e), 4, 'Y') @ Matrix.Scale(s.vk, 4); look.val('yel', .35 * ease((t - k - .2) / .2)); sw = 1.6 * math.sin(1.7 * t); cam([(0, V(-6 + sw * .2, -37, 15.5), V(-.2, 0, 4.6), 43), (k, V(-1.5, -34, 14.5), V(.1, 0, 4.8), 44), (d, V(3, -32, 14), V(.2, 0, 4.9), 44)], t, focus=V(0, 0, 6.4), fstop=5.6, sh=.02)
class _s13(_s11):
    """the phone fills the hole: yellow cubes drop in, square by square"""
    def __init__(s):
        super().__init__(); s.qm.hide_render = True; s.Y = Blocks(s.T & qcode.QM, 'hin', s.U); s.W = Blocks(s.T & ~qcode.QM, 'wht', s.U)
        for k in s.K: s.B.set(k, z=s.tall_fix(k), sc=0 if s.T[k] else 1)
    def frame(s, t, d):
        a = at('הטלפון', 1) - S('s13') - .25
        for G_ in (s.Y, s.W):
            for k in G_.ob: r = (50 - k[0] - k[1]) if False else (k[0] + k[1] - 32); u = t - a - .036 * r; e = ease(u / .30); G_.set(k, z=s.z0 + film().FL * s.U + .64 + 8 * (1 - e) + .3 * math.sin(math.pi * min(1, max(0, (u - .26) / .2))), rx=1.6 * (1 - e), sc=min(1, max(0, u / .10)) if u > 0 else 0)
        look.val('hin', .16); cam([(0, V(10, -29, 21), V(3.8, -4.4, .6), 46), (d, V(5, -33, 27), V(1.8, -2.4, .6), 45)], t, focus=V(4, -5, .8), fstop=4, sh=.015)
class _s14:
    """a third is the message (black), the rest turns yellow: hints. then a strip is ripped and nothing is lost"""
    def __init__(s):
        film().Board.__init__(s, sel=(qcode.KIND >= 2), mat=lambda r, c: 'hin' if qcode.KIND[r, c] == 3 else 'blk' if qcode.QM[r, c] else 'wht'); A_ = np.zeros((25, 25), bool); A_[16:21, 16:21] = True; s.F = Blocks(A_ | (qcode.QM & (qcode.KIND < 2)), lambda r, c: 'blk' if qcode.QM[r, c] else 'wht', s.U); s.H = Blocks(qcode.KIND == 3, lambda r, c: 'blk' if qcode.QM[r, c] else 'wht', s.U); s.rg = {k: np.random.default_rng(k[0] * 31 + k[1]).normal(0, 1, 6) for k in s.K}
    def frame(s, t, d):
        a, b, c = at('שליש') - S('s14') - .05, at('השאר', 1) - S('s14') - .10, at('ייקרע') - S('s14') - .12; f0 = s.z0 + film().FL * s.U + .3
        for k in s.K:
            m = qcode.KIND[k] == 2; g = s.rg[k]
            if m: e = ease((t - a - .012 * (48 - k[0] - k[1])) / .30); T_ = torn()[k]; u = max(0, t - c - .02 * abs(g[0])) if T_ else 0; s.B.set(k, z=f0 + 1.9 * e + 7 * u - 26 * u * u, d=(20 * u + g[2] * u, -18 * u + g[3] * u), rx=g[4] * 4 * u, ry=g[5] * 4 * u)
            else: r = 24 - k[0] + k[1] * .3; u = t - b - .018 * r; e = ease(u / .26); s.B.set(k, z=f0 + .75 * math.sin(math.pi * min(1, max(0, u / .4))) + .10, rx=math.pi * (1 - e), sc=1 if u > 0 else 0); s.H.set(k, z=f0, sc=0 if u > .02 else 1)
        for k in s.F.ob: al = k[0] > 15 and k[1] > 15; e = ease((t - a - .2) / .3) if al else 0; T_ = al and torn()[k]; u = max(0, t - c) if T_ else 0; s.F.set(k, z=f0 - .3 + .3 * al + 1.9 * e + 7 * u - 26 * u * u, d=(20 * u, -18 * u), rx=3 * u)
        look.val('hin', .10 + .22 * pulse(t, c, c + .2, c + .8, c + 1.2)); cam([(0, V(6, -35, 30), V(2.0, -2.4, .6), 44), (b, V(-3, -37, 34), V(0, -.3, .6), 43), (d, V(-9, -35, 33), V(0, -.2, .6), 43)], t, focus=V(0, -3, .8), fstop=4, sh=.015)
# ---- 15-18: the sticker
class _s15:
    """the parcel again: the phone still reads the torn code; now a hand brings a sticker with another code"""
    def __init__(s): film().Desk.__init__(s); s.k = Label(12.6, 'fake', False, (.80, .79, .77), 90); s.h = Pinch()
    def frame(s, t, d):
        a = at('מדבקה') - S('s15'); b = at('עובדת') - S('s15'); n = at('לתלוש') - S('s15'); g0 = 2.6 * ease((t - n + .02) / .85) ** 1.5; s.L.rip(30, film().torn_pull(.10 + g0, 5 * math.sin(10 * t) * (g0 > .1)), curl=.5); s.L.b.o.hide_render = g0 > 2.5; w0 = at('לא', 3) - S('s15'); u0 = min(1, max(0, (t - w0) / .45)); s.ph.matrix_world = Matrix.Translation((0, 0, .5 * math.sin(math.pi * u0))) @ s.pm @ Matrix.Rotation(math.radians(8 * math.sin(2 * math.pi * u0)), 4, 'X'); s.sweep(t, .05, w0); u = ease((t - a + .45) / .75); v = ease((t - b + .02) / .26); LM = s.L.root.matrix_world; g = V(9.5, -3, 9.5) * (1 - u) + V(1.2, -.4, 4.4) * u * (1 - v) + V(0, .2, 0) * v; bend = (1 - v)
        def fn(p, uv): q = p.copy(); w = np.clip((p[:, 0] + p[:, 1] * .3 + 7) / 14, 0, 1); q[:, 2] = .20 + .34 * np.exp(-((uv[:, 0] + 1 - uv[:, 1] - 1.42) / .16) ** 2) * (1 - bend) + .9 * bend * (np.sin(uv[:, 0] * 2.2) * .8 + (1 - w) ** 2 * 1.2) + np.abs(s.k.wr) * .5; return q
        s.k.a.shape(fn); s.k.root.matrix_world = LM @ Matrix.Translation(tuple(g)) @ Euler((math.radians(-10 * bend), math.radians(22 * bend), math.radians(8 * bend - 3))).to_matrix().to_4x4(); s.k.root.hide_render = s.k.a.o.hide_render = u <= 0; out_ = ease((t - b - .35) / .5); p = s.k.root.matrix_world @ Vector((5.9 + 9 * out_, -4.6 - 3 * out_, .7 + 7 * out_)); s.h.pose(p, (-.6, .3, .74), (.7, .7, .2)); [setattr(o, 'hide_render', True) for o in s.h.kids if t < a - .45]
        film().phone_ui(film().code_pic(g0 > .45) if v < .5 else film().code_pic(False, key='fake'), t, t - w0 if v < .5 else t - b - .22, word=L_('נתפסת!', 'Gotcha!') if v < .5 else L_('לתשלום', 'Pay now')); cam([(0, V(-2.0, -45, 22), V(0, -2, 7.4), 47), (d, V(2.4, -42.5, 21), V(.3, -2, 7.6), 47)], t, focus=V(0, -2, 12), sh=.02)
class Sign:
    """a parking pay sign: enamelled steel plate on a pole, screws, rust, the code of the town"""
    def __init__(s, torn_=False):
        world.table(); lights(c=(0, -2, 13)); P = look.plastic; P('enam', (.022, .115, .42), (.010, .055, .23), (.30, .40, .55), .46, 14, 1.0, False, 4, .4, .5, var=.5); P('white', (.70, .69, .65), (.52, .49, .43), (.42, .25, .12), .5, 14, 1.0, False, 4, .35, .4, var=.4); W, H = 19, 25; b = rbox('pl', (W, .5, H), 'enam', .22); b.location = (0, .3, 14.2); w = rbox('pw', (17.4, .12, 17.6), 'white', .10); w.location = (0, 0, 11.6); s.O = [b, w, world.cyl('pole', (0, 1.5, 0), (0, 1.5, 27), 1.0, 'rod'), world.box('ft', (0, 1.5, .5), (9, 6, 1.0), 'iron', .15)]
        P('enamt', (.022, .115, .42), (.018, .10, .36), (.05, .16, .46), .5, 14, 1.0, False, 4, .4, .3, var=.2); P('whitet', (.74, .73, .69), (.66, .64, .59), (.62, .58, .50), .5, 14, 1.0, False, 4, .35, .3, var=.2)
        for x in (-8.5, 8.5):
            for z in (2.6, 25.8): s.O.append(world.cyl('sc', (x, .06, z), (x, -.12, z), .38, 'rod', .06, 20))
        t = text_mesh('tt', 'PAY PARKING' if EN else heb('חניה בתשלום'), 2.0 if EN else 2.7, 'whitet', P_ + 'rubik-la.ttf' if EN else None, .02); t.matrix_world = Matrix.Translation((-1.4, -.02, 23.1)) @ Matrix.Rotation(math.radians(90), 4, 'X'); c = world.cyl('pc', (7.1, .0, 23.1), (7.1, -.10, 23.1), 1.65, 'whitet', .03, 64); q = text_mesh('pp', 'P', 2.7, 'enamt', P_ + 'rubik-la.ttf', .02); q.matrix_world = Matrix.Translation((7.1, -.13, 23.1)) @ Matrix.Rotation(math.radians(90), 4, 'X'); s.L = Label(13.6, 'main', True); s.L.b.o.hide_render = True; s.L.a.shape(lambda p, u: p + np.array([0, 0, .03])); s.L.front(-99); M['lab_main_a'].node_tree.nodes['front'].outputs[0].default_value = -99
        t2 = text_mesh('t2', 'SCAN TO PAY' if EN else heb('סרקו ושלמו'), 1.45 if EN else 1.55, 'enamt', P_ + 'rubik-la.ttf' if EN else None, .01); t2.matrix_world = Matrix.Translation((0, -.075, 3.9)) @ Matrix.Rotation(math.radians(90), 4, 'X'); t3 = text_mesh('t3', 'the.dan.studio', .92, 'whitet', P_ + 'rubik-la.ttf', .01); t3.matrix_world = Matrix.Translation((0, .03, 2.12)) @ Matrix.Rotation(math.radians(90), 4, 'X'); label_mat('lab_plain', D.images['lab_main'], -1, (.78, .75, .68), False); s.L.a.o.data.materials[0] = M['lab_plain']; face(s.L.root, (0, -.08, 12.6)); s.k = Label(13.2, 'fake', False, (.83, .82, .80), 120)
class s16(Sign):
    """the crook's sticker goes over the real code; the phone sees nothing wrong"""
    def __init__(s): super().__init__(); s.h = Point((-.62, .40, .62), (.35, -.80, .50), (0, 1, 0), 'r', dict(middle=(16, 22, 12), ring=(22, 28, 16), pinky=(28, 34, 20))); s.ph = phone(); s.gl = P_
    def frame(s, t, d):
        a = at('מדביקים') - S('s16'); b = at('מעל') - S('s16'); LM = s.L.root.matrix_world; e = ease((t - a + .30) / .45); f = ease((t - a - .05) / (b - a + .35)); X = -7 + 15 * f; lift = 1 - e
        def fn(p, uv): q = p.copy(); w = np.clip((p[:, 0] - X) / 7, 0, 2); q[:, 2] = .10 + w ** 2 * 1.7 + 5 * lift + np.abs(s.k.wr) * .4; q[:, 0] -= w ** 2 * .35; return q
        s.k.a.shape(fn); s.k.root.matrix_world = LM @ Matrix.Translation((.25 + 5 * lift, .15, .0)) @ Matrix.Rotation(math.radians(-2.2 + 8 * lift), 4, 'Z'); g = ease((t - b - .5) / .6); s.h.put(LM @ Vector((min(X + .4, 6.0) + 12 * lift + 16 * g, 2.2 * math.sin(5 * t) * (1 - g) - .6 - 9 * g, .22 + 6 * lift + 6 * g))); k = at('והטלפון', 1) - S('s16'); r = ease((t - k + .35) / .45); s.ph.matrix_world = Matrix.Translation((.2 + 22 * (1 - r), -10.5 - 3 * (1 - r), 8.7 + .12 * math.sin(2.6 * t))) @ Matrix.Rotation(math.radians(-12), 4, 'X') @ Matrix.Rotation(math.radians(2 * math.sin(1.9 * t)), 4, 'Y'); film().phone_ui(film().code_pic(False, key='fake'), t, t - k - .55, word=L_('לתשלום', 'Pay now'))
        cam([(0, V(-9, -33, 18), V(-.4, 0, 13.6), 48), (b, V(-5.5, -31, 17), V(0, 0, 13.4), 48), (k, V(-1.5, -47, 20), V(0, -2, 10.4), 47), (d, V(1.0, -46, 19.5), V(0, -2, 10.4), 47)], t, focus=V(0, -2, 13), sh=.02)
class _s17:
    """torn code: fine. the phone nods"""
    def __init__(s): film().Desk.__init__(s); s.L.b.o.hide_render = True
    def frame(s, t, d):
        s.L.rip(30, film().torn_pull(1)); k = at('בסדר') - S('s17'); s.sweep(t, .02, k); u = min(1, max(0, (t - k) / .5)); s.ph.matrix_world = Matrix.Translation((0, 0, .55 * math.sin(math.pi * u))) @ s.pm @ Matrix.Rotation(math.radians(10 * math.sin(2 * math.pi * u) * (1 - .5 * u)), 4, 'X'); film().phone_ui(film().code_pic(True), t, t - k + .05, word=L_('בסדר גמור', 'All good')); cam([(0, V(7, -29, 17), V(1.8, 0, 12.4), 47), (k, V(3, -42, 20.5), V(.3, -2, 7.7), 47), (d, V(1.5, -43, 21), V(.1, -2, 7.5), 47)], t, focus=V(1, -1, 12), sh=.02)
class s18(Sign):
    """a corner is lifted and the sticker peels off: the real code was under it all along"""
    def __init__(s): super().__init__(); s.h = Pinch()
    def when(s): return at('קודם') - S('s18') - .10
    def frame(s, t, d):
        a = s.when(); LM = s.L.root.matrix_world; lift = .10 + ease((t - .15) / .7) * .10 + .80 * ease((t - a) / 1.0); s.k.root.matrix_world = LM @ Matrix.Translation((.25, .15, 0)) @ Matrix.Rotation(math.radians(-2.2), 4, 'Z'); n_ = V(.7071, -.7071); R = 2.3
        def bend(p):
            """roll the paper over a cylinder that travels from the lower right corner to the upper left"""
            s_ = p[:, 0] * n_[0] + p[:, 1] * n_[1]; X = 9.6 - 21.5 * lift; u = s_ - X; th = np.clip(u / R, 0, 2.6); far = np.clip(u - 2.6 * R, 0, None); ns = X + R * np.sin(th) + far * math.cos(2.6); z = R * (1 - np.cos(th)) + far * math.sin(2.6); ds = np.where(u > 0, ns - s_, 0); q = p.copy(); q[:, 0] += ds * n_[0]; q[:, 1] += ds * n_[1]; q[:, 2] = .12 + np.where(u > 0, z, 0); return q
        s.k.a.shape(lambda p, uv: bend(p)); c = bend(np.array([[5.9, -5.9, 0.0]]))[0]; p = s.k.root.matrix_world @ Vector(tuple(c)); e_ = ease((lift - .28) / .34); m_ = lambda a_, b_: tuple(x * (1 - e_) + y * e_ for x, y in zip(a_, b_)); s.h.pose(p, m_((-.5, .3, .8), (-.95, .30, -.12)), m_((.7, .7, .2), (.1, .85, .5)))
        cam([(0, V(7, -29, 14), V(1.8, 0, 11.4), 50), (a, V(5.5, -29, 14.5), V(1.4, 0, 11.8), 49), (d, V(-1.5, -37, 17.5), V(0, 0, 12.8), 48)], t, focus=V(1, -1, 12), sh=.02)
class s00(s18):
    """opening of the trial version: this code steals, the real one is under it"""
    def when(s): return film().TR[4][0]
def __getattr__(n):
    q = globals().get('_' + n)
    if q is None: raise AttributeError(n)
    B = film(); base = {'s07': B.Board, 's08': B.Board, 's11': B.Board, 's13': B.Board, 's14': B.Board, 's15': B.Desk, 's17': B.Desk}.get(n); c = type(n, (q, base), {}) if base else q; globals()[n] = c; return c
