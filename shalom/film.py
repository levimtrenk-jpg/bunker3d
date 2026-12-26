# "איך אומרים שלום למחשב?": all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]
import sys, os, time, json
from machines import *
from tim import CARD_END, S13D, SPLT, EN, HEAD, INS, WORD, HI, NH, NL, N2, T, at, SHOTS, END, CIN, GAP, S0, TH, TF, S2, ENV; FPS = 30
GREEN, AMBC = (70, 255, 130), (255, 150, 20)
def keys(K, t):
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t <= b[0]: e = ease((t - a[0]) / (b[0] - a[0])); return tuple(np.array(x, float) * (1 - e) + np.array(y, float) * e for x, y in zip(a[1:], b[1:]))
    return K[-1][1:]
def cam(K, t, focus=None, fstop=5.6, shake=.006, roll=0): p, g, l = keys(K, t); h = shake * V(math.sin(1.3 * t) + .5 * math.sin(2.9 * t + 1), math.sin(1.1 * t + 2), math.sin(.9 * t + 4) + .5 * math.sin(2.3 * t)); return look.camera(tuple(p + h), tuple(g + h * .5), float(l), tuple(g if focus is None else focus), fstop, roll)
def hold(o, v): o.hide_render = not v
def pulse(t, a, up=.05, dn=.16): u = t - a; return 0 if u < 0 or u > up + dn else u / up if u < up else 1 - (u - up) / dn          # a quick press
def tex_slab(name, im, w, h, d=.05, r=.03, em=.55, rough=.35):
    """a printed or lit plate: picture on the front, matching body"""
    p = Pic(name + '_p', im.width, im.height); p.set(im); m, n = look.new(name); t = n('ShaderNodeTexImage', image=p.im); n.link(n('ShaderNodeTexCoord').outputs['UV'], t.inputs[0]); v = oc(n); b = bsdf(n, t.outputs[0], rough, n.noise(v, 60, 4), .15, .003); n.link(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = em; out(n, b.outputs[0])
    o = slab(w, h, r, d, name, min(.012, d * .3), 2, n=5); u = o.data.uv_layers.new(name='uv'); o['pic'] = 0
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = (min(.995, max(.005, c.x / w + .5)), min(.995, max(.005, c.y / h + .5)))
    return o
# ---------- pictures on the screens ----------
def pic77(lines, cur=None, glow=True, he_=None):
    im = Image.new('RGB', (1024, 800), (1, 6, 3)); d = ImageDraw.Draw(im); f = F(92, True)
    for i, t in enumerate(lines): d.text((78, 74 + i * 104), t, font=f, fill=GREEN, stroke_width=2, stroke_fill=GREEN)
    if he_: he(d, (512, 400), he_, 560 if he_ == '?' else 270 if EN else 300, GREEN)
    if cur: x = 78 + f.getlength('M') * cur[1]; d.rectangle((x + 4, 84 + cur[0] * 104, x + 54, 84 + cur[0] * 104 + 80), fill=AMBC)
    if glow: g = im.filter(ImageFilter.GaussianBlur(16)); im = Image.fromarray(np.clip(np.asarray(im, float) + np.asarray(g, float) * .9, 0, 255).astype(np.uint8))
    return im
BW, BK = (232, 236, 232), (16, 17, 18)
def dither(w, h): y, x = np.mgrid[0:h, 0:w]; return Image.fromarray(np.where((((x // 4) + (y // 4)) % 2)[..., None], np.array(BW, np.uint8), np.array((120, 124, 122), np.uint8)).astype(np.uint8))
def dialog(d, box, q, s=62, press=0):
    x0, y0, x1, y1 = box; d.rectangle((x0 + 12, y0 + 12, x1 + 12, y1 + 12), fill=BK); d.rectangle(box, fill=BW, outline=BK, width=7); d.rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), outline=BK, width=4); cx = (x0 + x1) / 2; he(d, (cx, y0 + (y1 - y0) * .36), q, s, BK); w = (x1 - x0) * .19; Y_, N_ = ('Yes', 'No') if EN else ('כן', 'לא'); yb = y1 - (y1 - y0) * .25; hb = (y1 - y0) * .14
    for sg, t in ((1, Y_), (-1, N_)): a = (cx + sg * w * 1.15 - w * .8, yb - hb, cx + sg * w * 1.15 + w * .8, yb + hb); inv = press and sg == 1; d.rounded_rectangle(a, 16, fill=BK if inv else BW, outline=BK, width=5); he(d, ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), t, int(s * .82), BW if inv else BK)
def arrow(d, x, y, k=1.0): P = [(0, 0), (0, 74), (18, 57), (31, 86), (45, 80), (32, 52), (56, 52)]; P = [(x + a * k, y + b * k) for a, b in P]; d.polygon(P, fill=AMBC, outline=BK, width=int(5 * k))
def pic84(q=None, ptr=None, press=0, he_=None):
    im = dither(1024, 768); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1024, 56), fill=BW); d.line((0, 57, 1024, 57), fill=BK, width=4)
    for x, t in ((80, 'File'), (200, 'Edit'), (330, 'View')) if EN else ((960, 'קובץ'), (820, 'עריכה'), (660, 'תצוגה')): he(d, (x, 28), t, 34, BK)
    for i, y in enumerate((130, 270)): d.rectangle((900, y, 968, y + 70), fill=BW, outline=BK, width=5); d.rectangle((914, y + 14, 954, y + 40), outline=BK, width=4)
    if he_: d.rectangle((90, 170, 934, 660), fill=BW, outline=BK, width=8); he(d, (512, 415), he_, 400 if he_ == '?' else 285 if EN else 300, BK)
    if q: dialog(d, (150, 210, 850, 600), q, 92, press)
    if ptr: arrow(d, *ptr, 1.25)
    return im
def pic95(load=1.0, letters=True, he_=None, wait=0):
    im = Image.new('RGB', (1280, 960), (186, 184, 176)); d = ImageDraw.Draw(im); L_ = lambda a, b, w=4: (d.line((a[0], a[3], a[0], a[1], a[2], a[1]), fill=(250, 250, 246), width=w), d.line((a[2], a[1], a[2], a[3], a[0], a[3]), fill=(96, 94, 90), width=w))
    d.rectangle((14, 12, 1266, 66), fill=(22, 30, 132)); he(d, (36, 39) if EN else (1180, 39), 'My Home Page' if EN else 'דף הבית שלי', 36, (255, 255, 255), 'lm' if EN else 'rm'); bx = 1032 if EN else 0; [(d.rectangle((bx + 84 + i * 48, 20, bx + 124 + i * 48, 58), fill=(192, 190, 182)), L_((bx + 84 + i * 48, 20, bx + 124 + i * 48, 58), 0, 3)) for i in range(3)]
    for i, t in enumerate(('Back', 'Forward', 'Stop', 'Reload') if EN else ('חזור', 'קדימה', 'עצור', 'רענן')): xb = 20 + i * 160 if EN else 1120 - i * 160; a = (xb, 80, xb + 142, 132); L_(a, 0); he(d, ((a[0] + a[2]) / 2, 106), t, 32, (20, 20, 20))
    d.rectangle((20, 146, 1262, 192), fill=(255, 255, 255)); L_((20, 146, 1262, 192), 0); d.text((36, 169), 'C:/hello.htm' if EN else 'C:/shalom.htm', font=F(32, True), fill=(20, 20, 20), anchor='lm'); d.rectangle((20, 204, 1262, 900), fill=(250, 250, 244)); d.rectangle((20, 908, 1262, 948), fill=(186, 184, 176)); L_((20, 908, 1262, 948), 0); d.rectangle((30, 916, 30 + 400 * load, 940), fill=(24, 40, 170))
    if load > .25: d.rectangle((60, 226, 1222, 316), fill=(255, 214, 40)); he(d, (641, 271), 'WELCOME TO MY WEB PAGE!!' if EN else 'ברוכים הבאים לאתר שלי', 56, (190, 20, 40))
    if load > .8:
        for i, x in enumerate((330, 950)): d.rectangle((x - 150, 800, x + 150, 876), fill=(40, 40, 46)); d.text((x, 838), ('0000142', 'e-mail')[i], font=F(44, True), fill=((60, 255, 90), (120, 190, 255))[i], anchor='mm')
    if he_: he(d, (641, 560), he_, 440 if he_ == '?' else 330, (24, 40, 170))
    return im
HK = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'] if EN else ['קראטוןםפ', 'שדגכעיחלךף', 'זסבהנמצתץ']
def pic07(txt='', hot=None, he_=None):
    im = Image.new('RGB', (720, 1080), (198, 210, 224)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 720, 44), fill=(16, 18, 22)); d.text((360, 22), '9:41', font=F(28), fill=(240, 240, 240), anchor='mm'); d.rectangle((0, 44, 720, 130), fill=(74, 104, 146)); he(d, (360, 87), 'New Message' if EN else 'הודעה חדשה', 42, (255, 255, 255)); pos = {}
    d.rounded_rectangle((24, 540, 696, 624), 40, fill=(255, 255, 255), outline=(120, 134, 152), width=3); he(d, (56, 582) if EN else (664, 582), txt, 56, (20, 22, 26), 'lm' if EN else 'rm'); w = sum(F(56, he=not EN).getlength(c) for c in txt); xc = 64 + w if EN else 640 - w; d.rectangle((xc, 556, xc + 8, 608), fill=AMBC); d.rectangle((0, 648, 720, 1080), fill=(134, 146, 162))
    if he_: d.rounded_rectangle((60, 200, 660, 470), 70, fill=(62, 200, 92)); he(d, (360, 335), he_, 175 if EN and he_ != '?' else 190, (255, 255, 255))
    for j, r in enumerate(HK):
        n = len(r); w = 61; g = 7; x0 = 360 - (n * (w + g) - g) / 2
        for i, c in enumerate(r): x = x0 + i * (w + g); y = 668 + j * 102; on = hot == c; d.rounded_rectangle((x, y + 4, x + w, y + 88), 12, fill=(92, 102, 116)); d.rounded_rectangle((x, y, x + w, y + 83), 12, fill=(255, 176, 60) if on else (250, 251, 253)); he(d, (x + w / 2, y + 42), c.upper(), 44 if EN else 48, (18, 20, 24)); pos[c] = ((x + w / 2) / 720, 1 - (y + 42) / 1080)
    d.rounded_rectangle((180, 980, 540, 1060), 12, fill=(250, 251, 253)); he(d, (360, 1020), 'space' if EN else 'רווח', 36, (60, 64, 70)); return im, pos
def pic26(txt='', mic=0.0, he_=None, dim=1.0, hint=0):
    y = np.linspace(0, 1, 1560)[:, None, None]; a = np.array((22, 104, 78)) * (1 - y) + np.array((4, 26, 24)) * y; im = Image.fromarray(np.broadcast_to(a * dim, (1560, 720, 3)).clip(0, 255).astype(np.uint8).copy()); d = ImageDraw.Draw(im)
    d.text((92, 78), '9:41', font=F(38), fill=(255, 250, 240), anchor='mm'); d.rounded_rectangle((604, 62, 660, 92), 9, outline=(255, 250, 240), width=4); d.rectangle((610, 68, 646, 86), fill=(255, 250, 240))
    if hint: he(d, (360, 1210), "I'm listening" if EN else 'אני מקשיב', 66 if EN else 72, tuple(int(q * hint + 40 * (1 - hint)) for q in (236, 246, 238)))
    if txt: he(d, (360, 520), txt, 205 if EN else 230, (255, 252, 244))
    if he_: he(d, (360, 700), he_, 520 if he_ == '?' else 210 if EN else 250, (255, 252, 244))
    d.rounded_rectangle((60, 1290, 660, 1440), 75, fill=(8, 14, 14), outline=(60, 130, 104), width=4); d.rounded_rectangle((250, 1520, 470, 1530), 5, fill=(255, 250, 240)); return im
# ---------- the family of machines (first and last picture) ----------
class Family:
    def __init__(s):
        scan('oak3', 'wood_table_001', 3.4, (1.25, 1.35, 1.3), 1.7, .72, .5, .008, (.45, .7), .3, dirt=.6); Z = 4.42
        rb((0, 1.9, Z - .15), (7.3, 3.1, .30), 'oak3', .05, 4); [rb((x, 1.9, Z / 2 - .16), (.34, 2.8, Z - .32), 'oak3', .04, 4) for x in (-3.42, 3.42)]          # a shelf over the table
        s.a = PC77((0, 1.35, 0), 0); s.b = PC84((-1.95, 1.95, Z), 5, kb=False); s.c = PC95((1.42, 1.85, Z), -5); s.p = Phone('07', (-2.08, -2.35, 1.38), (-9, 0, 9)); stand((-2.08, -2.30, 0), 9); s.q = Phone('26', (2.08, -2.45, 1.74), (-9, 0, -8)); stand((2.08, -2.40, 0), -8)
        s.k = null((-1.0, -3.0, .02), (0, 0, 12), .10); c = card(NL, 77, .06, par=s.k); c.location.z = .30; floppy((1.05, -2.75, .01), (0, 0, -24), 'blue'); floppy((1.35, -2.35, .05), (2, 0, 14), 'grey'); disc((-3.35, -3.6, .01), (0, 0, 0)); pencil((3.2, -3.9, .04), (0, 0, 35))
    def show(s, L, w=HI):
        """L = brightness of the five screens"""
        a = L[0]; s.a.frame(pic77([], he_=w.upper()), light=16 * a); val('scr77', 2.6 * a); s.b.frame(pic84(he_=w), light=10 * L[1]); val('scr84', 1.7 * L[1]); s.c.frame(pic95(he_=w), light=16 * L[2]); val('scr95', 1.6 * L[2]); s.p.frame(pic07('', he_=w)[0], light=6 * L[3]); val('scr07', 1.7 * L[3]); s.q.frame(pic26(he_=w), light=8 * L[4]); val('scr26', 1.7 * L[4])
def _light(s, L): [val(k, v * a) for k, v, a in zip(('scr77', 'scr84', 'scr95', 'scr07', 'scr26'), (2.6, 1.7, 1.6, 1.7, 1.7), L)]; [setattr(m.glow.data, 'energy', e * a) for m, e, a in zip((s.a, s.b, s.c, s.p, s.q), (16, 10, 16, 6, 8), L)]
Family.light = _light
def val(m, x): M[m].node_tree.nodes['g'].outputs[0].default_value = x
class Cur:
    """the cursor with its own light"""
    def __init__(s, sc=1.0, power=40, loc=(0, 0, 0)): s.r = null(loc, sc=sc); s.o = bar(par=s.r); s.l = point(loc, .22 * sc, power, AMB); s.p = power; s.sc = sc
    def frame(s, loc, on=1.0, stretch=1.0, squash=1.0, rot=0, sc=1.0): s.r.location = loc; s.r.scale = (s.sc * squash * sc, s.sc * squash * sc, s.sc * stretch * sc); s.r.rotation_euler = (0, 0, rot); s.o.hide_render = on < .03 or sc < .01; s.l.location = (loc[0], loc[1] - .25 * s.sc, loc[2]); s.l.data.energy = s.p * on * sc; setem('cur', 1.0 * on) if 0 < on else None
CURHOME = V(0, -3.55, .60)
HOMECAM = (V(.0, -14.9, 3.1), V(.0, -.6, 3.95), 39)
class Shot:
    def __init__(s): s.build()
class s01(Shot):
    """dark room, only the cursor is on; the machines wait behind it as shapes. It blinks, gathers itself and shoots up"""
    def build(s): s.st = studio((.05, .19, .12), (.10, .75, .42), 1500, 210, 900, 90, .05, keycol=(1.0, .72, .42), wz=3.4); s.f = Family(); s.f.show([.55] * 5, '?'); s.c = Cur(1.7, 150)
    def frame(s, t, d):
        on = 0 if .50 < t < .72 else 1; s.f.light([.55 * (1 - ease((t - 1.16 - i * .03) / .10)) for i in range(5)]); pre = ease((t - 1.02) / .16) * (1 - ease((t - 1.18) / .07)); go = max(0, t - 1.20); z = CURHOME[2] - .10 * pre + 60 * go * go; s.c.frame(CURHOME + V(0, 0, z - CURHOME[2]), on, (1 - .34 * pre) * (1 + min(2.4, 14 * go)), (1 + .22 * pre) * (1 - min(.5, 3 * go)))
        a, b, l = HOMECAM; cam([(0, a, b, l), (1.0, a + V(0, .75, -.10), b + V(0, 0, -.06), l), (1.20, a + V(0, .80, -.10), b + V(0, 0, -.06), l), (d + .05, a + V(0, .5, .15), b + V(0, 0, 3.2), l)], t, CURHOME * (1 - .6) + V(0, 1.0, 1.4) * .6, 6.3)
def cardworld():
    st = studio((.80, .50, .10), (1.0, .60, .11), 3000, 2700, 1700, 300, .10, wz=4, table=False, keyloc=(-9, -9, 14), rimloc=(10, 9, 10)); tabletop(0, 64, -16, 20, 8); w = D.objects['wall']; w.location.y = 11; w.scale.z = 2.4; st['wall'].location.y = 12; return st
def beammat():
    """light standing up out of a hole: strongest at the card, gone at the top"""
    m, n = look.new('beam'); z = n('ShaderNodeSeparateXYZ', i={0: n('ShaderNodeTexCoord').outputs['Object']}).outputs[2]; a = n.m('POWER', n.m('SUBTRACT', 1.0, n.m('DIVIDE', z, 4.6), clamp=True), 1.7); g = n('ShaderNodeValue'); g.name = 'g'; g.outputs[0].default_value = 1.5; e = n('ShaderNodeEmission', i={0: (1.0, .30, .015, 1), 1: n.m('MULTIPLY', a, g.outputs[0])}); s = n('ShaderNodeAddShader'); n.link(e.outputs[0], s.inputs[0]); n.link(n('ShaderNodeBsdfTransparent').outputs[0], s.inputs[1]); out(n, s.outputs[0])
class s00(Shot):
    """trial opening: riding low along the card while glowing bars slam the word through it, letter after letter; on the last word all the holes light up"""
    def build(s):
        s.st = cardworld(); s.st['key'].data.energy = 620; s.st['fill'].data.energy = 110; s.st['wall'].data.energy = 1500; s.st['key'].location = (-13, 5, 7); s.st['key'].rotation_euler = (Vector((0, 0, .4)) - s.st['key'].location).to_track_quat('-Z', 'Y').to_euler(); s.C = [card(k, k) for k in range(NL + 1)]; [setattr(c, 'location', (0, 0, .42)) for c in s.C]; emit('lamp', (1.0, .22, .004), 1.3); rb((0, 0, .12), (9, 7.6, .04), 'lamp', .005, 1)
        s.B = [slab(.128, .31, .04, 1.9, 'cur', .012, 2) for _ in range(2 * NL)]; s.ch = chads(15 * NL, 5); [setattr(c[0], 'scale', (1.2, 1.2, .9)) for c in s.ch]; s.L = [point((0, 0, -9), .15, 0, AMB) for _ in range(2)]; beammat(); s.R = [slab(.132, .315, .03, 4.6, 'beam', .002, 1) for _ in range(2 * NL)]; [setattr(o, a, False) for o in s.R for a in ('visible_shadow', 'visible_diffuse', 'visible_glossy')]
    def frame(s, t, d):
        k = sum(t >= h for h in TH); [hold(c, i == k) for i, c in enumerate(s.C)]
        for i in range(2 * NL): h = TH[i // 2]; x, y = HOLES[i // 2][i % 2]; u = t - h; z = .10 + 15 * (-u / .40) ** 1.35 if u < 0 else .10 - 24 * u; s.B[i].location = (x, y, min(16, z)); hold(s.B[i], z < 9 and z > -2.1)
        for i, o in enumerate(s.R): u = t - TH[i // 2] - .05; e = outc(u / .28); hold(o, u > 0); o.location = (*HOLES[i // 2][i % 2], .43); o.scale = (1, 1, max(.01, e * (1 + .25 * max(0, 1 - abs(t - TF) / .12))))
        q = max(0, k - 1); f = max([0] + [1 - (t - h) / .3 for h in TH if 0 <= t - h < .3]); [(setattr(l, 'location', (*HOLES[q][i], .9)), setattr(l.data, 'energy', 60 * f)) for i, l in enumerate(s.L)]; fly_chads(s.ch, t, [(h, *HOLES[i][1]) for i, h in enumerate(TH)], .40); fl = ease((t - TF + .05) / .10); val('beam', 1.5 * (1 - .75 * ease((t - TF - .06) / .35))); setem('lamp', 1.3 + 1.7 * fl * (.55 + .45 * math.exp(-5 * max(0, t - TF))))
        X = [HOLES[i][0][0] for i in range(NL)]; cx = (X[0] + X[-1]) / 2; b_ = sum(.06 * math.exp(-9 * (t - h)) * math.cos(40 * (t - h)) for h in TH + [TF] if t >= h); K = [(0, V(X[0] - 1.0, -4.3, 1.75), V(X[0] + .20, .1, 1.05), 27)] + [(h, V(X[i] - 1.0 + .20 * i, -4.3 - .10 * i, 1.75 + .20 * i), V(X[i] + .15 - .10 * i, .1, 1.05 - .08 * i), 27) for i, h in enumerate(TH[:-1]) if i] + [(TH[-1] - .02, V(cx + .8, -5.4, 4.3), V(cx + .2, .20, .6), 31), (TF, V(cx + .2, -4.4, 8.2), V(cx, 1.15, .4), 40), (d, V(cx - .1, -4.0, 8.5), V(cx, 1.25, .4), 41.5)]
        cam(K, t, None, 7, shake=.008 + abs(b_))
class s02(Shot):
    """1956: the bar drops into the press and becomes a punch; three letters are punched on the word"""
    def build(s):
        s.st = cardworld(); s.C = [card(k, k) for k in range(N2 + 1)]; [setattr(c, 'location', (0, 0, .16)) for c in s.C]; s.p = Punch(); s.ch = chads(66); s.y = digits('1956', 2.65, 'brass', (-.10, 1.75, 4.70), 90, s.p.root, depth=.75); s.c = Cur(2.4, 160)
        for k in range(3): c = card(NL, 9 + k, .15, par=None); c.location = (-3.5 + k * 2.6, 12.0 + k * .5, .15 + .06 * k); c.rotation_euler.z = rad(-14 + 17 * k)          # a few finished cards lying behind
    def frame(s, t, d):
        t0 = SHOTS[1][1]; H = [at('מנקבים') + .05 - t0] + ([] if EN else [at('לו') + .06 - t0]) + [at('בכרטיס') + .12 - t0]; k = sum(t >= h for h in H); [hold(c, i == k) for i, c in enumerate(s.C)]
        xs = [colx(C0 + i * CS) for i in range(4)]; x = xs[0]
        for i, h in enumerate(H[:-1]): x += (xs[i + 1] - xs[i]) * ease((t - h - .16) / .20)
        dn = max([pulse(t, h - .05, .05, .20) for h in H]); j = min(len(H) - 1, sum(t >= h + .17 for h in H)); rows = [ROW[q] for q in CODE[WORD[j]]]; fall = min(1, max(0, (t - .10) / .34)); lit = t > .44; s.p.frame(x, rows, dn, 1.0 if lit else 0)
        s.p.root.location.z = -.05 * max(0, 1 - abs(t - .47) / .08); popup(s.y, t, .62, .10, .46); z = 14 - 9.0 * fall ** 2; s.c.frame((x, -1.2 + 0 * z, z), 0 if lit else 1, 1.35, .9); fly_chads(s.ch, t, [(h, *HOLES[i][1]) for i, h in enumerate(H)], .13)
        cam([(0, V(11.0, -11.5, 7.6), V(.2, -.2, 5.8), 40), (.30, V(11.0, -11.5, 7.4), V(.2, -.2, 5.6), 40), (1.15, V(8.8, -11.0, 5.2), V(-.5, -.4, 4.1), 40), (H[0] - .10, V(6.6, -10.6, 3.9), V(-.7, .3, 3.0), 40), (H[-1] + .15, V(5.4, -9.9, 3.8), V(-.5, .5, 2.8), 41), (d, V(3.6, -6.0, 8.4), V(0, .1, .6), 42)], t, None, 7.0, shake=.010 + .05 * dn)
class s03(Shot):
    """from above: the rest of the word drops hole after hole; light shines through; dive into the last hole"""
    def build(s):
        s.st = cardworld(); s.st['key'].data.energy = 1500; s.st['key'].location = (-13, 5, 7); s.st['key'].rotation_euler = (Vector((0, 0, .4)) - s.st['key'].location).to_track_quat('-Z', 'Y').to_euler(); s.C = [card(k, k) for k in range(N2, NL + 1)]; [setattr(c, 'location', (0, 0, .42)) for c in s.C]; emit('lamp', (1.0, .22, .004), 1.3); rb((0, 0, .12), (7, 7.6, .04), 'lamp', .005, 1); s.B = [slab(.128, .31, .04, 1.9, 'cur', .012, 2) for _ in range(6)]; s.ch = chads(66, 5); [setattr(c[0], 'scale', (1.2, 1.2, .9)) for c in s.ch]; s.L = [point((0, 0, -9), .15, 0, AMB) for _ in range(2)]
        s.p = Punch(-9.5); s.p.frame(-9.5, [], 0, 0)
    def frame(s, t, d):
        t0 = SHOTS[2][1]; H = [at('חור', i) + .10 - t0 for i in range(3)]; k = sum(t >= h for h in H); [hold(c, i == k) for i, c in enumerate(s.C)]
        for i in range(6): h = H[i // 2]; x, y = HOLES[N2 + i // 2][i % 2]; u = (t - h) / .22; z = .10 - 11 * min(0, u) * -1 * -1 if u < 0 else .10 - 26 * (t - h); z = .10 + 40 * max(0, -u) ** 1.4 if u < 0 else .10 - 26 * (t - h); s.B[i].location = (x, y, min(16, z)); hold(s.B[i], z < 11 and z > -2.1)
        q = max(0, min(2, k - 1)) if k else 0; f = max([0] + [1 - (t - h) / .3 for h in H if 0 <= t - h < .3]); [(setattr(l, 'location', (*HOLES[N2 + q][i], .9)), setattr(l.data, 'energy', 60 * f)) for i, l in enumerate(s.L)]; fly_chads(s.ch, t, [(h, *HOLES[N2 + i][1]) for i, h in enumerate(H)], .40)
        cx = (HOLES[0][0][0] + HOLES[-1][0][0]) / 2; hx, hy = HOLES[-1][1]; b = sum(.05 * math.exp(-9 * (t - h)) * math.cos(40 * (t - h)) for h in H if t >= h)
        cam([(0, V(cx + 1.6, -7.2, 7.4), V(cx + .1, .5, .4), 42), (.75, V(cx + 1.1, -5.6, 9.2), V(cx, .35, .4), 45), (max(d - .42, H[2] + .03), V(cx - .9, -4.3, 9.6), V(cx, .45, .4), 46), (d, V(hx, hy - .10, 1.05), V(hx, hy, .30), 40)], t, None, 9, shake=.008 + abs(b))
class s04(Shot):
    """1977: keys go down one by one and the letters light up on the phosphor"""
    def build(s):
        s.st = studio((.030, .19, .115), (.12, .80, .42), 560, 470, 640, 60); s.m = PC77(); s.y = digits('1977', .98, 'phos', (0, .32, 4.05), 0) if flat('phos', (.46, .62, .50), .35, .2, 10, .1, Emission_Color=(.16, 1.0, .42), Emission_Strength=.62) else 0; s.c = Cur(.55, 10); s.ring = None; [tapes(s)]
    def frame(s, t, d):
        t0 = SHOTS[3][1]; K = [at('הקלדתם') - S2['typ'][0] - t0 + i * .112 for i in range(NL)]; n = sum(t >= k for k in K); down = {c: max(pulse(t, k - .04, .04, .13) for q, k in zip(WORD, K) if q == c) for c in WORD}; bl = (t * 2.2) % 1 < .6; s.m.frame(pic77(['*** BASIC ***', '7167 BYTES FREE', '', 'READY.', WORD[:n]], (4, n) if bl or n else None), down, 10)
        popup(s.y, t, .10, .07, .42); s.r_(t, K, n)
        cam([(0, V(.6, -10.5, 6.9), V(0, 0, 3.0), 44), (.80, V(2.4, -8.6, 4.6), V(.10, -.1, 2.35), 46), (1.18, V(1.9, -8.1, 4.5), V(.12, -.45, 2.35), 46), (d, V(1.35, -7.6, 4.3), V(.12, -.45, 2.35), 46)], t, None, 6.3)
    def r_(s, t, K, n):
        """the cursor jumps from key to key as a small lit bar"""
        P = [s.m.keys[c].matrix_world.translation.copy() for c in WORD]; bpy.context.view_layer.update(); P = [s.m.keys[c].matrix_world.translation.copy() for c in WORD]
        if t < K[0] - .25 or t > K[-1] + .30: s.c.frame((0, 0, -9), 0, sc=0); return
        if n == 0: p = P[0] + Vector((0, 0, .25 + 2.2 * (1 - ease((t - K[0] + .25) / .25))))
        else: i = min(NL - 1, n - 1); j = min(NL - 1, i + 1); u = min(1, (t - K[i]) / .112) if j > i else 0; p = P[i].lerp(P[j], u) + Vector((0, 0, .25 + .34 * 4 * u * (1 - u))); p += Vector((0, 0, max(0, t - K[-1] - .08) * 14)) if n == NL else Vector()
        s.c.frame(tuple(p), 1, 1, 1)
def tapes(s):
    """cassettes and a floppy lying around: the desk of 1977"""
    plastic('cas', (.028, .028, .032), .5, .1, 160, .4); plastic('lab', (.62, .58, .48), .7, .4, 60, .4); flat('orange', (.62, .19, .03), .6, .3, 20, .2)
    for x, y, r, m in ((-3.1, -2.35, 24, 'lab'), (-3.35, -1.05, -12, 'orange'), (3.0, -2.6, -18, 'lab')):
        q = null((x, y, .07), (0, 0, r)); rb((0, 0, 0), (1.02, .64, .11), 'cas', .02, 3, par=q); rb((0, .05, .055), (.86, .38, .012), m, .004, 1, par=q); [cyl((a * .22, .02, .062), .055, .012, 'cas', par=q, w=.003, k=20) for a in (-1, 1)]; rb((0, .19, .064), (.62, .03, .004), 'cas', .001, 1, par=q)
class s05(Shot):
    """the machine does not get it: SYNTAX ERROR jumps on, the letters lose hope and fall on the keys"""
    def build(s):
        s.st = studio((.045, .27, .15), (.22, 1.0, .48), 620, 230, 430, 30); s.m = PC77(); m = flat('glow77', (.05, .5, .2), .4, .1, 10, .1, Emission_Color=(.10, 1.0, .32), Emission_Strength=1.35); s.L = [text(c, .20, 'glow77', (0, 0, 0), (0, 0, 0), .035, .005) for c in WORD]; s.c = Cur(.5, 0); s.c.frame((0, 0, -9), 0, sc=0); tapes(s); [o.data.materials.__setitem__(0, M['glow77']) for o in s.L]; s.g = area((0, -2.4, 2.6), (0, -1.2, .8), .8, 0, (.25, 1.0, .5), 'er', 160)
    def frame(s, t, d):
        t0 = SHOTS[4][1]; e = at('לא') - .02 - t0; fall = e + .40; L = ['READY.', '' if t > fall - .02 else WORD]; ret = .22
        if t > ret: L += ['']
        if t > e: L += ['?SYNTAX ERROR']
        if t > e + .30: L += ['READY.']
        bl = (t * 2.2) % 1 < .6; s.m.frame(pic77(L, (len(L), 0) if (bl and t > ret) else ((1, NL) if t <= ret else None)), {}, 12 + 26 * max(0, 1 - (t - e) / .35) * (t > e)); val('scr77', 2.6 * (1 + 1.1 * max(0, 1 - (t - e) / .25) * (t > e)))
        bpy.context.view_layer.update(); mw = s.m.face.matrix_world; g = np.random.default_rng(3)
        for i, o in enumerate(s.L):
            u0 = fall + i * .045; hold(o, t >= fall - .02); a = mw @ Vector((-.841 + i * .1147, .283, .075)); vx, sp, tw = g.uniform(-.35, .35), g.uniform(-5, 5), g.uniform(-3, 3); u = max(0, t - u0); fz = .95 + .10 * (i % 2); p0 = Vector((a.x, a.y - .06, a.z)); vy, vz = -1.65 + .12 * i, 1.1; z = p0.z + vz * u - 7.5 * u * u; hit = (vz + math.sqrt(vz * vz + 30 * (p0.z - fz))) / 15; w = 1.35 + 1.9 * ease(u / .30)
            if u > hit: v = u - hit; b = max(0, .9 * v - 7.5 * v * v) if v < .12 else 0; z = fz + b; uu = hit + min(v, .12) * .5
            else: uu = u
            tx = -.86 + .38 * i + .05 * vx; o.location = (p0.x + (tx - p0.x) * ease(min(1, uu / hit)), p0.y + vy * uu, z); r = min(uu, hit); o.scale = (w * .72,) * 3; q = 1 if u > hit else u / hit; o.rotation_euler = (rad(80) * (1 - q) + rad(56) * q - 2 * math.pi * ease(q), .05 * sp * q, .08 * tw * q)
        k = max(0, 1 - (t - e) / .30) * (t > e); cam([(0, V(.45, -6.9, 3.7), V(.0, -.4, 2.62), 56), (e - .05, V(.22, -6.5, 3.35), V(.0, -.4, 2.66), 57), (e + .10, V(.10, -6.05, 3.2), V(.0, -.4, 2.68), 57), (fall + .02, V(.20, -6.3, 3.3), V(.0, -.5, 2.45), 55), (d, V(.7, -6.9, 3.9), V(.0, -.8, 1.95), 49)], t, None, 6.3, shake=.004 + .05 * k)
class s06(Shot):
    """1984: click. And click. And click: every yes brings one more window, until they pour out of the glass"""
    Q = ['Say hello?', 'Sure?', 'Really sure?', 'Really, REALLY sure?'] if EN else ['להגיד שלום?', 'בטוח?', 'בטוח בטוח?', 'בטוח בטוח בטוח?']
    def build(s):
        s.st = studio((.50, .13, .23), (1.0, .36, .50), 900, 470, 430, 70); s.m = PC84((-.25, .9, 0), -4); s.y = digits('1984', .92, 'dig84' if plastic('dig84', (.62, .55, .43), .5, .15, 150, .5) else 0, (-.25, .9, 3.50), -4); s.P = []
        floppy((2.55, -3.3, .01), (0, 0, 28), 'black'); floppy((-2.65, -.55, .01), (0, 0, -14), 'blue'); floppy((-2.5, -.35, .05), (3, 0, 22), 'grey'); pencil((1.9, -4.0, .04), (0, 0, 12))
        g = np.random.default_rng(8); ims = []
        for i in range(4): im = Image.new('RGB', (700, 400), BW); d = ImageDraw.Draw(im); dialog(d, (6, 6, 680, 380), s.Q[i], ((92, 110, 92, 54) if EN else (92, 110, 100, 74))[i]); ims.append(im)
        for i in range(4): s.P.append(tex_slab(f'dlg{i}', ims[i], 1.36, .78, .05, .02, .42))
        s.W = []
        for k in range(34): o = D.objects.new('w', s.P[1 + k % 3].data); link(o); s.W.append((o, k // 12, k % 12, g.uniform(-1, 1, 3)))
        s.c = Cur(.5, 0); s.c.frame((0, 0, -9), 0, sc=0)
    def frame(s, t, d):
        t0 = SHOTS[5][1]; C = [at('לחצתם') + .16 - t0, at('ולחצתם') + .16 - t0, at('ולחצתם', 1) + .16 - t0]; n = sum(t >= c for c in C); a0 = .72; pr = max(pulse(t, c - .05, .05, .12) for c in C)
        k = ease((t - a0) / .45); px = 800 - 215 * k + 6 * math.sin(3 * t); py = 700 - 228 * k + 5 * math.sin(2.3 * t); q = s.Q[0] if n == 0 else s.Q[1]; s.m.frame(pic84(q if t > .38 else None, (px, py), pr > .3), pr, 8); popup(s.y, t, .10, .07, .42); s.m.mouse.location = (2.05 - .10 * k, -2.15 + .20 * k, 0)
        bpy.context.view_layer.update(); mw = s.m.face.matrix_world
        for i, o in enumerate(s.P):          # the second and third question come right out of the glass
            hold(o, False)
        for i, c in ((2, C[1]), (3, C[2])):
            o = s.P[i]; u = t - c
            if u < 0: continue
            e = back(u / .40, 1.4); hold(o, True); tg = (V(.55, -1.75, 2.75) if i == 2 else V(-.55, -2.35, 1.95)); a = np.array(mw @ Vector((0, 0, .02))); p = a * (1 - e) + tg * e; o.location = p; r = np.array([rad(86), rad(0), rad((-7, 8)[i - 2])]); o.rotation_euler = r; o.scale = (max(.05, (.55 + .60 * e) * (1.0 if i == 2 else 1.08)),) * 3
        for o, a, j, r in s.W:          # trails: rows of windows arching out behind each other
            u = t - C[2] - .10 - j * .055; hold(o, u > 0)
            if u <= 0: continue
            e = outc(u / .62); f = (j + 1) / 12; sd = (-1, 1, 0)[a]; p = np.array(mw @ Vector((0, 0, .05))) * (1 - e) + e * (V(0, 0, .05 * math.sin(1.7 * t + j)) + V(sd * (.5 + 2.0 * f), -1.0 - 3.6 * f, 2.6 + 2.5 * math.sin(math.pi * f * .9) - 1.6 * f) if a < 2 else V(.15 + .5 * r[0], -1.2 - 3.0 * f, 3.4 + 1.9 * f)); o.location = p; o.rotation_euler = (rad(84 + 18 * f), rad(sd * 16 * f + 4 * r[1]), rad(-sd * 22 * f)); o.scale = (.35 + .45 * e,) * 3
        cam([(0, V(1.2, -11.2, 5.6), V(-.1, 0, 2.75), 46), (.70, V(2.0, -10.0, 4.4), V(.05, -.4, 2.35), 48), (C[0] - .15, V(1.6, -7.6, 3.1), V(.35, -.9, 1.75), 48), (C[0] + .35, V(1.1, -7.2, 3.1), V(.10, -.6, 2.05), 48), (C[1] + .30, V(.5, -8.0, 3.2), V(.0, -.8, 2.2), 47), (C[2] + .10, V(.2, -8.6, 3.2), V(-.05, -.9, 2.3), 46), (SPLT - t0 + (.35 if EN else .1), V(-.2, -11.0, 3.3), V(-.05, -.8, 2.5), 44)] + ([] if CARD_END else [(d, V(1.6, -11.4, 3.7), V(-.05, -.8, 2.5), 44)]), t, None, 8, shake=.006 + .02 * pr)
class s07(Shot):
    """1996: the page loads line by line, and the word comes out backwards"""
    def build(s):
        s.st = studio((.17, .10, .37), (.50, .34, 1.0), 950, 430, 430, 70); s.m = PC95((0, .6, 0), 5); s.y = digits('1996', .92, 'bg95', (0, .6, 3.86), 5); disc((-1.55, -1.9, .01), (0, 0, 0)); disc((-1.05, -2.35, .03), (2, 1, 0)); floppy((1.75, -1.75, .01), (0, 0, -20), 'black'); floppy((1.95, -1.45, .05), (2, 0, 9), 'red'); pencil((.35, -2.75, .04), (0, 0, -9)); flat('ink95', (.018, .035, .42), .35, .2, 10, .1, Emission_Color=(.05, .10, 1.0), Emission_Strength=.12); s.L = [text(c, 1.06 if EN else .98, 'ink95', (0, 0, 0), (0, 0, 0), .20, .022) for c in HI]; s.r = null(par=s.m.face); [setattr(o, 'parent', s.r) for o in s.L]; bpy.context.view_layer.update(); s.w = [o.dimensions.x for o in s.L]; s.c = Cur(.62, 14)
    def frame(s, t, d):
        if EN: return s.en(t, d)
        t0 = SHOTS[6][1]; a = at('בעברית') - t0; h = at('הפוך') - .44 - t0; w0 = at('השלום') - t0; popup(s.y, t, .12, .07, .42); ld = min(1, max(0, (t - .55) / 1.1)); s.m.frame(pic95(ld), 15); g = .07; tot = sum(s.w) + 3 * g; x = tot / 2; X0 = []
        for w in s.w: X0.append(x - w / 2); x -= w + g
        x = -tot / 2; X1 = []
        for w in s.w: X1.append(x + w / 2); x += w + g
        for i, o in enumerate(s.L):
            u = (t - w0 + .30 - i * .08) / .36; e = back(u, 1.6) if u > 0 else 0; f = ease((t - h - i * .04) / .34); hop = math.sin(math.pi * f); o.scale = (max(1e-3, e),) * 3; o.location = (X0[i] * (1 - f) + X1[i] * f, -.40 + (1 if i % 2 else -1) * .34 * hop, .06 + (.42 + .26 * i) * hop); o.rotation_euler = (0, 2 * math.pi * f * (1 if i % 2 else -1), 0)
        th = t * 5; bpy.context.view_layer.update(); p = s.m.face.matrix_world @ Vector((.95 - .3 * ease((t - 1.6) / .5), .05, .34)); on = t < w0 - .15; s.c.frame(tuple(p), 1 if on else 0, 1, 1, sc=1 if on else 0); s.c.r.rotation_euler = (0, th if on else 0, 0)
        k = max(0, 1 - (t - h - .44) / .3) * (t > h + .44); cam([(0, V(-1.5, -12.0, 5.2), V(0, 0, 3.0), 46), (.9, V(-2.1, -10.2, 3.6), V(0, 0, 2.6), 47), (a, V(-1.4, -8.6, 2.9), V(0, -.3, 2.35), 47), (h - .1, V(.6, -8.0, 2.8), V(.05, -.4, 2.30), 48), (h + .45, V(1.1, -8.4, 2.7), V(.05, -.4, 2.30), 47), (d, V(1.3, -8.2, 2.7), V(.05, -.4, 2.30), 47)], t, None, 6.3, shake=.006 + .03 * k)
    def en(s, t, d):
        """English: no right-to-left joke, the wait is the joke: one letter at a time, the bar turning where the next one should be"""
        t0 = SHOTS[6][1]; K = [at('השלום') - t0 + x for x in (0, .56)] + [at('האות') - t0 + .04, at('האות') - t0 + .58, at('האות', 1) - t0 + .05]; popup(s.y, t, .12, .07, .42); n = sum(t >= k for k in K); s.m.frame(pic95(min(1, .16 + .84 * min(1, max(0, (t - .55) / (K[-1] - .55))) ** 1.0) if t > .55 else 0), 15); g = .07; tot = sum(s.w) + (NL - 1) * g; x = -tot / 2; X = []
        for w in s.w: X.append(x + w / 2); x += w + g
        for i, o in enumerate(s.L): u = (t - K[i] + .06) / .30; e = back(u, 1.9) if u > 0 else 0; o.scale = (max(1e-3, e),) * 3; o.location = (X[i], -.40, .06 + .30 * (1 - e) * (u > 0))
        bpy.context.view_layer.update(); on = n < NL; q = V(X[min(n, NL - 1)], -.05, .34); p = s.m.face.matrix_world @ Vector(q); s.c.frame(tuple(p), 1 if on else 0, 1, 1, sc=1 if on else 0); s.c.r.rotation_euler = (0, t * 5 if on else 0, 0); k = max([0] + [1 - (t - h) / .25 for h in K if 0 <= t - h < .25])
        cam([(0, V(-1.5, -12.0, 5.2), V(0, 0, 3.0), 46), (.9, V(-2.1, -10.2, 3.6), V(0, 0, 2.6), 47), (K[0], V(-1.2, -8.7, 2.9), V(0, -.3, 2.35), 47), (K[-1], V(.9, -7.9, 2.7), V(.05, -.4, 2.30), 48), (d, V(1.2, -8.4, 2.7), V(.05, -.4, 2.30), 47)], t, None, 6.3, shake=.006 + .02 * k)
class s08(Shot):
    """2007: four touches on glass and a bubble jumps out"""
    def build(s):
        s.st = studio((.04, .17, .38), (.22, .58, 1.0), 950, 430, 430, 80); s.m = Phone('07', (0, -.3, 2.05), (-14, 0, -4), 1.62); stand((0, -.18, 0), -4); s.y = digits('2007', .74, 'chrome', (0, .14, 3.88), -4); s.g = [null() for _ in range(3)]; s.R = [ring([(1, 1, .5, 0), (1, 1, .5, .02), (.84, .84, .42, .02), (.84, .84, .42, 0)], 'cur', n=16) for _ in range(NH)]; flat('bub', (.05, .55, .16), .30, .15, 8, .08, Subsurface_Weight=.2, Subsurface_Scale=.05); s.b = null(); q = slab(2.15, 1.02, .44, .30, 'bub', .12, 6, par=s.b, n=14); tl = hexa([(-.05, -.75, .06), (.18, -.75, .06), (.42, -.40, .06), (.02, -.40, .06), (-.05, -.75, .22), (.18, -.75, .22), (.42, -.40, .22), (.02, -.40, .22)], 'bub', .05, 4, par=s.b); flat('wht', (.80, .80, .78), .4, .1, 10, .1); text(HI, .72, 'wht', (0, -.23, .32), (0, 0, 0), .08, .014, par=s.b); s.f = cursor_finger(); flat('wire', (.72, .72, .70), .45, .1, 10, .1); tube([(-2.6, -1.1, .05), (-1.9, -1.9, .05), (-.8, -1.75, .05), (.2, -2.3, .05), (1.3, -1.9, .05), (1.5, -1.2, .05), (2.1, -1.0, .05), (2.6, -1.6, .05)], .028, 'wire')
    def frame(s, t, d):
        t0 = SHOTS[7][1]; TB, ST, WT = S2['tch']; h = at('נגעתם') - TB - t0; K = [h + i * ST for i in range(NH)]; n = sum(t >= k for k in K); popup(s.y, t, .08, .07, .40); hot = HI[n - 1] if n and t - K[n - 1] < min(.11, ST - .01) else None; im, pos = pic07(HI[:n], hot); b0 = K[-1] + WT; s.m.frame(im if t < b0 else pic07('', None)[0], 6); bpy.context.view_layer.update(); mw = s.m.face.matrix_world; P = [s.m.at(*pos[c], .02) for c in HI]
        for i, r in enumerate(s.R): u = (t - K[i]) / .34; hold(r, 0 < u < 1); r.matrix_world = mw @ Matrix.Translation(P[i]) @ Matrix.Diagonal((.10 + .34 * outc(u),) * 2 + (max(.02, 1 - u), 1)) if 0 < u < 1 else Matrix.Translation((0, 0, -9))
        if t < K[0]: p = P[0] + Vector((-.25, .1, .9)) * (1 - ease((t - K[0] + .45) / .42)) + Vector((0, 0, .10))
        else: i = n - 1; j = min(NH - 1, n); u = min(1, (t - K[i]) / ST); p = P[i].lerp(P[j], u) + Vector((0, 0, .06 + (.30 * 4 * u * (1 - u) if j > i else 1.4 * max(0, t - K[-1] - .08))))
        hold(s.f[0], t < K[-1] + .35); s.f[0].matrix_world = mw @ Matrix.Translation(p); s.f[1].matrix_world = mw @ Matrix.Translation(p + Vector((0, 0, .2))); s.f[1].data.energy = 7 if t < K[-1] + .35 else 0
        u = (t - b0) / .42; e = back(u, 1.9) if u > 0 else 0; q = mw @ Vector((.02, .42, .22 + .30 * min(1, max(0, e)))); s.b.matrix_world = Matrix.Translation(q) @ mw.to_3x3().normalized().to_4x4() @ Matrix.Diagonal((max(1e-3, e * .92),) * 3 + (1,)) if u > 0 else Matrix.Translation((0, 0, -9))
        cam([(0, V(-1.6, -11.2, 4.6), V(0, 0, 2.7), 50), (.62, V(-1.5, -9.4, 3.7), V(0, -.2, 2.5), 52), (h - .02, V(-.9, -7.6, 3.1), V(0, -.35, 1.98), 54), (K[-1] + .1, V(-.3, -7.2, 3.1), V(0, -.35, 1.95), 54), (d, V(.5, -8.2, 3.1), V(0, -.35, 2.35), 52)], t, None, 6.3)
def cursor_finger():
    """the cursor as a glowing touch point"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=16, radius=.062); o = fin(bm, 'dot', 'cur'); l = point((0, 0, -9), .10, 0, AMB); return o, l
class s09(Shot):
    """seventy years in one move past the row; the colour of the room follows"""
    COL = [((.45, .28, .06), (1.0, .60, .11)), ((.05, .28, .15), (.22, 1.0, .48)), ((.50, .13, .23), (1.0, .36, .50)), ((.17, .10, .37), (.50, .34, 1.0)), ((.04, .17, .38), (.22, .58, 1.0))]
    def build(s):
        s.st = studio((.62, .62, .62), (1, 1, 1), 0, 0, 0, 40, .10, table=False); tabletop(0, 60); X = s.X = [-10.4, -5.1, 0, 5.2, 10.0]
        s.k = null((X[0] + .3, -.2, .02), (0, 0, -78), .40); c = card(NL, 88, .10, par=s.k); c.location.z = .16; s.pp = Punch(par=s.k); s.pp.frame(colx(C0 + 9), [0, 4], .2, 1.0); [setattr(l.data, 'energy', 0) for l in s.pp.gl]; s.a = PC77((X[1], .6, 0), 4); s.b = PC84((X[2], .8, 0), 0); s.c = PC95((X[3], .6, 0), -4); s.p = Phone('07', (X[4], -.2, 1.95), (-10, 0, -6), 1.5); stand((X[4], -.12, 0), -6)
        s.wl = [area((x, 3.6, -4.2), (x, 8.5, 2.4), 3.6, 620, (1, 1, 1), 'wl', 130) for x in X]; s.wt = D.materials['wall']; [area((x - 3.6, -4.8, 6.2), (x, 0, 1.2), 1.8, 300, (1.0, .82, .62), 'k', 110) for x in X]; [area((x + 3.0, 4.4, 5.0), (x, 0, 1.2), 1.6, 260, c[1], 'r', 110) for x, c in zip(X, s.COL)]
        s.Y = [digits(y, .8, m, (x, z[0], z[1]), 0) for y, m, x, z in zip(('1956', '1977', '1984', '1996', '2007'), ('brass', 'phos', 'dig84' if plastic('dig84', (.62, .55, .43), .5, .15, 150, .5) else 0, 'bg95', 'chrome'), X, ((-.35, 1.98), (.92, 4.05), (.8, 3.50), (.6, 3.86), (1.4, 2.6)))] if flat('phos', (.46, .62, .50), .35, .2, 10, .1, Emission_Color=(.16, 1.0, .42), Emission_Strength=.62) else 0
        s.a.frame(pic77([WORD, '?SYNTAX ERROR', 'READY.']), light=10); s.b.frame(pic84('Really sure?' if EN else 'בטוח בטוח?', (560, 480)), light=8); im = pic95(); d = ImageDraw.Draw(im); he(d, (641, 560), 'hello' if EN else 'םולש', 330 if EN else 300, (24, 40, 170)); s.c.frame(im, 14); s.p.frame(pic07(HI)[0], 6)
    def frame(s, t, d):
        u = t / d; e = .35 * u + .65 * ease(u); x = -11.6 + 22.8 * e; q = min(3.999, max(0, (x + 10.4) / 5.1)); i = int(q); k = ease(min(1, max(0, (q - i - .25) / .5))); mx = lambda j: tuple(np.array(s.COL[i][j]) * (1 - k) + np.array(s.COL[i + 1][j]) * k); [setattr(l.data, 'color', mx(1)) for l in s.wl]; s.wt.node_tree.nodes['tint'].inputs[7].default_value = (*mx(0), 1); cam([(0, V(x - 1.5, -10.4, 3.0), V(x, 0, 2.05), 42)], t, (x, -.6, 1.8), 7)
class s10(Shot):
    """we learned its language: four posts turn through the languages of the machines, one letter each"""
    def build(s):
        s.st = studio((.05, .19, .12), (.20, .80, .45), 700, 500, 430, 80); s.B = []; W = .80 if EN else .98; X = [-1.70, -.85, 0, .85, 1.70] if EN else [1.56, .52, -.52, -1.56]; plastic('blk77', (.020, .020, .022), .46, .1, 160, .3); plastic('beige', (.56, .485, .365), .52, .45, 150, .75); metal('chrome', (.72, .72, .74), .14, wear=.25)
        for i, (c, x) in enumerate(zip(WORD if EN else HI, X)):
            r = null((x, -1.2, 1.72)); rb((0, 0, 0), (W, W, 2.72), ('gray2', 'blk77', 'beige', 'chrome', 'blk77')[i] if i else 'oak2', .05, 5, par=r) if (scan('oak2', 'wood_table_001', 2.2, (1.25, 1.35, 1.3), 1.9, .72, .5, .006, (.45, .7), .3, dirt=.6) or 1) else 0
            for k in range(4): im = glyph(c, k); o = tex_slab(f'g{i}{k}', im, W * .86, 2.52, .03, .03, (.10, .9, .35, .55)[k], (.75, .3, .35, .15)[k]); o.parent = r; a = rad(90 * k); o.rotation_euler = (rad(90), 0, a); o.location = (math.sin(a) * W / 2, -math.cos(a) * W / 2, 0)
            cyl((x, -1.2, .16), .34, .32, 'dsteel', w=.03); s.B.append(r)
        s.c = Cur(.9, 30); k = null((-1.25, -4.0, .02), (0, 0, 14), .11); c = card(NL, 77, .06, par=k); c.location.z = .30; floppy((1.55, -3.75, .01), (0, 0, -24), 'blue'); floppy((1.80, -3.35, .05), (2, 0, 14), 'grey'); disc((.55, -4.35, .01), (0, 0, 0)); pencil((2.9, -4.5, .04), (0, 0, 35))
    def frame(s, t, d):
        t0 = SHOTS[9][1]; H = [at(w) - t0 for w in ('ובכל', 'אנחנו', 'השפה')]; H[0] = max(.12, H[0])
        for i, r in enumerate(s.B):          # all turn together, the last turn stops each on its own language
            n = [i, 1, 1, 0][:1]; a = sum(back((t - h - i * .06) / .46, 1.3) if t > h + i * .06 else 0 for h in H[:2]); u = (t - H[2] - i * .07) / .5; a += (i - 2) % 4 * (back(u, 1.0) if u > 0 else 0) if (i - 2) % 4 else 0; r.rotation_euler = (0, 0, -rad(90) * a)
        x = 2.55 - 5.1 * ease((t - .1) / (d - .35)); s.c.frame((x, -2.45, .42 + .10 * abs(math.sin(7 * t))), 1); cam([(0, V(2.6, -11.6, 3.2), V(.1, -1, 1.60), 42), (d, V(-1.4, -11.0, 2.9), V(0, -1, 1.60), 42)], t, (0, -1.7, 1.4), 6.3)
def glyph(c, k):
    """one letter in the four languages: punched holes, phosphor, black and white dialog, touch key"""
    W, H = 274 if EN else 336, 1006; m = Image.new('L', (W, H), 0); he(ImageDraw.Draw(m), (W / 2, H / 2), c, 380, 255); bb = m.getbbox(); q = m.crop(bb); k_ = 262 / 230; w_ = int(min(212 if EN else 270, (bb[2] - bb[0]) * 1.25)); q = q.resize((w_, 690 if c != 'ל' else 770), Image.LANCZOS); m = Image.new('L', (W, H), 0); m.paste(q, ((W - w_) // 2, (H - q.height) // 2 + (0 if c != 'ל' else -30)))
    if k == 0:
        im = Image.new('RGB', (W, H), (232, 210, 160)); d = ImageDraw.Draw(im); a = np.asarray(m); f = F(22, True)
        for j, y in enumerate(range(16, H, 26)):
            for x in range(14, W, 22):
                if a[min(H - 1, y), min(W - 1, x)] > 120: d.rectangle((x - 9, y - 12, x + 9, y + 12), fill=(10, 5, 2))
                else: d.text((x, y), str(j % 10), font=f, fill=(196, 172, 122), anchor='mm')
    elif k == 1:
        q = np.asarray(m.resize((W // 24, H // 24), Image.BOX)) > 110; im = Image.new('RGB', (W, H), (2, 8, 4)); d = ImageDraw.Draw(im); [d.rectangle((x * 24 + 2, y * 24 + 2, x * 24 + 21, y * 24 + 20), fill=GREEN) for y, x in zip(*np.nonzero(q))]
    elif k == 2: im = dither(W, H); d = ImageDraw.Draw(im); d.rectangle((14, 14, W - 14, H - 14), fill=BW, outline=BK, width=7); d.rectangle((14, 14, W - 14, 54), fill=BK); im.paste(Image.new('RGB', (W, H), BK), (0, 22), m)
    else: im = Image.new('RGB', (W, H), (30, 120, 235)); d = ImageDraw.Draw(im); d.rounded_rectangle((18, 18, W - 18, H - 18), 60, fill=(250, 251, 253)); im.paste(Image.new('RGB', (W, H), (18, 40, 90)), (0, 0), m)
    return im
def glasswin(): return softbox((.34, -.75, 3.3), (0, -math.cos(rad(9)), math.sin(rad(9))), (-.7, -8.4, 2.5), 2.2, 9.0, 2.2)
class s11(Shot):
    """dark again. Then it learned ours: the sun comes up behind the phone of today"""
    def build(s): s.st = studio((.70, .36, .16), (1.0, .47, .12), 0, 0, 0, 0, .012, wz=1.2); s.m = Phone('26', (0, -.2, 2.25), (-9, 0, 0), 1.35); stand((0, -.12, 0)); s.sb = glasswin(); s.c = Cur(1, 50); emit('sun', (1.0, .24, .018), 0); bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=2.6); s.sun = fin(bm, 'sun', 'sun', (0, 7.9, -3), (90, 0, 0), False); s.sun.visible_diffuse = False
    def frame(s, t, d):
        t0 = SHOTS[10][1]; h = at('הוא') - .12 - t0; e = ease((t - h) / .95); bl = 0 if .55 < t < .78 else 1; s.st['wall'].data.energy = 60 + 1440 * e; s.st['key'].data.energy = 380 * e; s.st['rim'].data.energy = 170 + 330 * e; s.st['rim'].data.color = (.55 + .45 * e, .78 - .16 * e, 1.0 - .7 * e); s.st['fill'].data.energy = 80 * e; setem('sun', .95 * e); s.sun.location.z = -3.0 + 6.1 * ease((t - h) / 1.25); look.S.world.node_tree.nodes['Background'].inputs[1].default_value = .012 + .09 * e
        setem('sbx', 2.2 * (.12 + .88 * e)); s.m.frame(pic26(dim=e, hint=ease((t - h - .75) / .2)), 6 * e); val('scr26', 1.5 * e); bpy.context.view_layer.update(); g = ease((t - h - .25) / .6); p = s.m.face.matrix_world @ Vector((.0, -1.10, .16)); q = CURHOME * V(1, 1, 1); q = q * (1 - g) + np.array(p) * g + V(0, 0, .9 * math.sin(math.pi * g)); s.c.frame(tuple(q), bl, 1 - .30 * g, 1 - .30 * g)
        a, b, l = V(0, -8.4, 1.5), V(0, -2.0, 1.75), 38; cam([(0, a, b, l), (h, a + V(0, .3, 0), b, l), (d, V(.0, -9.4, 2.7), V(0, -.2, 2.15), 45)], t, tuple(q), 4.5)
class s12(Shot):
    """now you just say it: the cursor becomes a voice"""
    def build(s): s.st = studio((.70, .36, .16), (1.0, .47, .12), 1500, 380, 500, 80, .10, rimcol=(1.0, .62, .30), wz=1.2); s.m = Phone('26', (0, -.2, 2.25), (-9, 0, 0), 1.35); stand((0, -.12, 0)); s.sb = glasswin(); emit('sun', (1.0, .24, .018), .95); bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=2.6); s.sun = fin(bm, 'sun', 'sun', (0, 7.9, 3.1), (90, 0, 0), False); s.sun.visible_diffuse = False; s.B = [bar(.085, .42, .07) for _ in range(11)]; s.l = point((0, -1.4, 1.0), .3, 20, AMB); s.V = np.load(ENV)
    def lvl(s, t):
        if s.V is None: return .5 + .5 * math.sin(20 * t)
        i = int(max(0, t) * 100); return float(s.V[min(len(s.V) - 1, i)])
    def frame(s, t, d):
        t0 = SHOTS[11][1]; tv = t + t0 - HEAD - INS; w = at('שלום', 2) - t0; g = back((t - .10) / .40, 1.2) if t > .10 else 0; n = 0 if t < w - .05 else min(NH, 1 + int((t - w + .05) / .08)); s.m.frame(pic26(HI[:n], hint=1 if n == 0 else 0), 7); val('scr26', 1.5); bpy.context.view_layer.update(); mw = s.m.face.matrix_world; R = mw.to_3x3().normalized()
        for i, o in enumerate(s.B): k = i - 5; a = s.lvl(tv - abs(k) * .028) * (1 - abs(k) / 7.5) * (.75 + .25 * math.sin(i * 2.1 + 17 * t)); h = .20 + 2.3 * a ** 1.4 if g > 0 else .60; p = mw @ Vector((k * .086 * g, -1.085, .14)); o.matrix_world = Matrix.Translation(p) @ R.to_4x4() @ Matrix.Rotation(rad(-90), 4, 'X') @ Matrix.Diagonal((1, 1, h * 1.5, 1))
        s.l.data.energy = 14 + 40 * s.lvl(tv); K = [(0, V(0, -9.4, 2.7), V(0, -.2, 2.15), 45), (.5, V(-.9, -8.0, 2.5), V(0, -.2, 2.0), 46), (d, V(-1.5, -7.2, 2.7), V(0, -.2, 2.30), 46)]; p = keys(K, t)[0]; s.sun.location.x = p[0] + (0 - p[0]) * (7.9 - p[1]) / (-.2 - p[1]); cam(K, t, None, 6.3)
class s13(Shot):
    """and this time it answers: every machine lights up with the word, then the room goes dark and the first picture is back"""
    def build(s): s.st = studio((.42, .26, .15), (1.0, .50, .16), 950, 420, 460, 70, .10, rimcol=(1.0, .66, .36), wz=3.4); s.f = Family(); s.c = Cur(1.7, 150)
    def frame(s, t, d):
        t0 = SHOTS[12][1]; D_, d = d, min(d, S13D); w = at('שלום', 3) - t0; H = [w - .42, w - .32, w - .22, w - .10, w]; o0 = d - .72; O = lambda i: 1 - ease((t - o0 - i * .035) / .10); fl = lambda u: 0 if u < 0 else (1.0 if u > .16 else (.9 if int(u * 60) % 3 else .15)); L = [fl(t - h) * O(i) * (1 + .7 * max(0, 1 - (t - w) / .35) * (t > w)) for i, h in enumerate(H)]; s.f.show(L) if t < d - .36 else s.f.show([.55 * ease((t - d + .36 - i * .03) / .10) for i in range(5)], '?'); e = 1 - ease((t - o0) / .34); dk = e
        s.st['wall'].data.energy = 1500 - 550 * dk; s.st['wall'].data.color = tuple(np.array((.10, .75, .42)) * (1 - dk) + np.array((1.0, .50, .16)) * dk); s.st['key'].data.energy = 210 + 210 * dk; s.st['fill'].data.energy = 90 - 20 * dk; s.st['rim'].data.energy = 900 - 440 * dk; s.st['key'].data.color = tuple(np.array((1.0, .72, .42)) * (1 - dk) + np.array((1.0, .80, .58)) * dk); s.st['rim'].data.color = tuple(np.array((.55, .78, 1.0)) * (1 - dk) + np.array((1.0, .66, .36)) * dk); look.S.world.node_tree.nodes['Background'].inputs[1].default_value = .05 + .05 * dk
        on = 0 if d - .40 < t < d - .16 else 1 if t <= d else (1 if (t - d) % 1.06 < .62 else 0); b = .20 * pulse(t, w, .08, .25); s.c.frame(CURHOME + V(0, 0, .10 * b * 5), on, 1 + b, 1); a, g, l = HOMECAM; cam([(0, V(-1.3, -10.2, 3.3), V(-.2, 0, 2.9), 40), (w, V(.35, -14.2, 4.5), V(0, .4, 4.05), 40), (d - .75, V(.25, -13.8, 4.3), V(0, .4, 3.95), 40), (d, a, g, l)], t, None if t < d - .5 else tuple(CURHOME * .4 + V(0, 1.0, 1.4) * .6), 6.3)
# ---------- render ----------
def begin(sh, w, smp): look.reset(); look.settings(w, w * 16 // 9, smp, float(os.environ.get('THR', .05))); look.S.render.threads_mode = 'AUTO'; look.S.cycles.use_light_tree = False; c = look.S.cycles; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'; c.seed = 7; c.use_animated_seed = False; look.S.frame_set(1); return globals()[sh]()
def shot(n): return next(s for s in SHOTS + [S0] if s[0] == n)
def state(): bpy.context.view_layer.update(); return {o: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in look.S.objects if o.type != 'CAMERA' or o == look.S.camera}
def blurframe(SH, t, d, dt=1 / 60):
    """real motion blur: everything that moves (camera too) is keyed a hair before and after the frame"""
    SH.frame(max(0, t - dt), d); a = state(); SH.frame(min(d, t + dt), d); b = state(); SH.frame(t, d); mv = [o for o in a if o in b and max((a[o][0] - b[o][0]).length, max(abs(x - y) for x, y in zip(a[o][1], b[o][1])), (a[o][2] - b[o][2]).length) > 1e-4 and not o.hide_render]
    for o in mv:
        if a[o][0].z < -8 or b[o][0].z < -8 or (a[o][0] - b[o][0]).length > 3: continue
        for f, q in ((0, a[o]), (2, b[o])): o.location, o.rotation_euler, o.scale = q; [o.keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler', 'scale')]
        for fc in curves(o): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    look.S.render.use_motion_blur = bool(mv); look.S.render.motion_blur_shutter = 1.0; look.S.frame_set(1); return mv
def curves(o):
    A = o.animation_data.action
    try: return list(A.fcurves)
    except AttributeError: return [fc for l in A.layers for st in l.strips for b in st.channelbags for fc in b.fcurves]
def post(p):
    """glow around whatever shines, gentle vignette"""
    from scipy.ndimage import gaussian_filter as G
    a = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255; h, w = a.shape[:2]; lum = a.max(-1); sat = (a.max(-1) - a.min(-1)); k = np.clip((lum - .80) / .2, 0, 1) * (.35 + .9 * np.clip(sat * 1.6, 0, 1)); s = a ** 1.6 * k[..., None]; g = sum(np.stack([G(s[..., c], w / q) for c in range(3)], -1) * m for q, m in ((110, .55), (32, .50), (11, .42))); o = 1 - (1 - a) * (1 - np.clip(g, 0, 1)); y, x = np.mgrid[0:h, 0:w]; r = ((x / w - .5) ** 2 * 1.1 + (y / h - .5) ** 2 * .9); o *= (1 - .42 * r)[..., None]; Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)).save(p)
if __name__ == '__main__':
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or [s[0] for s in SHOTS]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *a = nm.split('@'); s = shot(nm); f0, f1 = round(s[1] * FPS), round(min(s[2], LIM) * FPS)
        if still: u = float(a[0]) if a else s[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + a[0] if a else ""}.png'))
        else: todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0]
    if still: todo = todo[k::n]
    else:          # equal work for every machine: seconds per frame differ from shot to shot
        CO = dict(s00=46, s01=42, s02=45, s03=44, s04=52, s05=40, s06=48, s07=45, s08=40, s09=50, s10=42, s11=26, s12=30, s13=60); w = np.cumsum([CO.get(x[0], 45) for x in todo]) if todo else np.zeros(0); todo = [x for x, q in zip(todo, w) if min(n - 1, int((q - 1e-6) / w[-1] * n)) == k]
    cur = None
    for nm, f, fn in todo:
        if nm != cur: SH = begin(nm, WD, SMP); cur = nm
        s = shot(nm); t0 = time.time(); mv = []
        if os.environ.get('NOBLUR'): SH.frame(f / FPS - s[1], s[2] - s[1])
        else: mv = blurframe(SH, f / FPS - s[1], s[2] - s[1])
        look.render(f'{O}/{fn}'); [o.animation_data_clear() for o in mv]; post(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
