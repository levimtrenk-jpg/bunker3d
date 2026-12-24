# close-up dressing for a car seen from the kerb: a real tyre (tread blocks, sidewall rings, raised size marking) and a clean wheel arch
import math, os, numpy as np, bpy, lib as L
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mathutils import Vector, Matrix
import cast
_S = None
def side():
    """unrolled sidewall: x = angle, y = radius (.205 at the bottom, .300 at the top); value = relief 0..1"""
    global _S
    if _S is None:
        W, H = 6144, 296; im = Image.new('L', (W, H), 96); d = ImageDraw.Draw(im); Y = lambda r: H - (r - .205) / .095 * H
        d.rectangle((0, Y(.2165), W, Y(.2105)), fill=215); d.rectangle((0, Y(.2235), W, Y(.2222)), fill=165); d.rectangle((0, Y(.2790), W, Y(.2772)), fill=180); d.rectangle((0, Y(.2925), W, Y(.2905)), fill=190)
        for i in range(0, W, 14): d.line((i, Y(.2895), i + 5, Y(.2800)), fill=150, width=5)                                          # fine serration band
        f = ImageFont.truetype(cast.FTL, 92); f2 = ImageFont.truetype(cast.FTL, 46)
        for k, t in enumerate(('205/55 R16', 'THE DAN STUDIO', '205/55 R16', 'THE DAN STUDIO')): d.text((W * (k + .5) / 4, Y(.2530)), t, font=f, fill=205, anchor='mm')
        for k, t in enumerate(('91V', 'TUBELESS', 'RADIAL', '91V')): d.text((W * (k + 1) / 4 % W + (90 if k == 3 else 0), Y(.2300)), t, font=f2, fill=180, anchor='mm')
        _S = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4)), float) / 255
    return _S
def rubber():
    m = bpy.data.materials.get('tyreR')
    if m: return m
    m, n = L.new('tyreR'); o = n.obj(); h = n('ShaderNodeAttribute', attribute_name='rel').outputs['Fac']; g = n.noise(o, 60, 6, .65); f = n.noise(o, 900, 3, .6); du = n.m('MULTIPLY', n.ramp(n.m('SUBTRACT', n.m('MULTIPLY', g, 1.0), n.m('MULTIPLY', h, .55)), .20, .46), .20)
    c = n.mix(n.ramp(h, .35, .85), (.0062, .0060, .0058), (.0150, .0146, .0140)); c = n.mix(du, c, (.052, .043, .033))
    L.bsdf(n, col=c, rough=n.m('ADD', .60, n.m('MULTIPLY', g, .26)), spec=.38, n=n.bump(f, .22, .0006)); return m
def tyre(R=.316, na=1536, sy=-1):
    """outer face toward sy*y, axle along y through the origin, y measured from the wheel's own plane (outer bulge at .080)"""
    nr = 74; r = np.linspace(.203, .300, nr); bul = np.interp(r, [.203, .212, .235, .262, .285, .300], [.060, .070, .0775, .080, .076, .066]); a = np.linspace(0, 2 * np.pi, na, endpoint=False); S = side(); H, W = S.shape
    yy = np.clip((1 - (r - .205) / .095) * (H - 1), 0, H - 1).astype(int); xx = ((1 - a / (2 * np.pi)) * (W - 1) if sy < 0 else a / (2 * np.pi) * (W - 1)).astype(int); rel = S[yy][:, xx]; P = [np.stack([np.repeat(r[:, None], na, 1), bul[:, None] + (rel - .38) * .0032], -1)]; E = [rel]
    u = np.linspace(0, 1, 74); w = .066 - .128 * u                                                                                      # shoulder, tread and the other shoulder
    crown = .3005 + .0155 * (1 - np.clip((abs(u - .5) * 2 - .80) / .20, 0, 1) ** 2); N = 72; ph = a * N / (2 * np.pi); deep = np.zeros((74, na))
    for c in (.24, .41, .59, .76): deep = np.maximum(deep, (abs(u - c) < .022)[:, None] * 1.0)
    lat = (((ph[None] + 1.6 * abs(u - .5)[:, None]) % 1) < .16) & ((abs(u - .5) > .10)[:, None]); deep = np.maximum(deep, lat * .8)
    sip = (((ph[None] * 3 + .9 * u[:, None]) % 1) < .10); deep = np.maximum(deep, sip * .28); P.append(np.stack([crown[:, None] - deep * .0068, np.repeat(w[:, None], na, 1)], -1)); E.append(1 - deep * .9)
    ri = np.linspace(.300, .203, 10); P.append(np.stack([np.repeat(ri[:, None], na, 1), np.repeat(np.interp(ri, [.203, .262, .300], [-.056, -.076, -.062])[:, None], na, 1)], -1)); E.append(np.full((10, na), .4))
    P = np.concatenate(P); E = np.concatenate(E); V = np.stack([P[..., 0] * np.cos(a), sy * P[..., 1], P[..., 0] * np.sin(a)], -1).reshape(-1, 3); F = L.grid_faces(len(P), na, True); return L.mesh('tyreR', V, F if sy > 0 else F[:, ::-1], rubber(), dict(rel=E))
def dress(e, out, ax, sy=-1):
    """swap the tyres on one side and trim the arches: a moulded lip that follows the body and a dark liner behind it"""
    bpy.context.view_layer.update(); body = next(o for o in out if o.name.startswith('carbody')); inv = body.matrix_world.inverted(); w = e.matrix_world; dg = bpy.context.evaluated_depsgraph_get(); bv = body.evaluated_get(dg)
    tr = L.simple('archtrim', (.011, .011, .0115), .62, 0, .55, 260, .3); ln = L.simple('archliner', (.0042, .0041, .0040), .92, 0, .8, 60, .4); add = []
    for q in list(out):
        if q.name.startswith('seam') and (w.inverted() @ (q.matrix_world @ Vector(q.bound_box[0]))).x > 1.6: q.hide_render = True
        if q.name.split('.')[0] in ('tyre', 'Torus') and q.data.materials and q.data.materials[0].name.split('.')[0] in ('tyrerub', 'groove'):
            c = sum((q.matrix_world @ Vector(b) for b in q.bound_box), Vector()) / 8
            if (w.inverted() @ c).y * sy > .5: q.hide_render = True
    for k in ax:
        if k.location.y * sy < 0: continue
        o = tyre(sy=sy); o.parent = k; o.location = (0, sy * -.004, -.004); cx, cz = k.location.x, .327; add.append(o); L_, T_ = [], []; A = np.radians(np.linspace(-13, 193, 153)); Y = []
        for t in A:
            y = None
            for rr in (.366, .372, .378, .384, .390):
                p = w @ Vector((cx + rr * math.cos(t), sy * 3, cz + rr * math.sin(t))); h = bv.ray_cast(inv @ p, (inv.to_3x3() @ (w.to_3x3() @ Vector((0, -sy, 0)))).normalized())
                if h[0]: y = max(y or 0, abs((w.inverted() @ (body.matrix_world @ h[1])).y))
            Y.append(y if y and y > .60 else np.nan)
        Y = np.array(Y); ok = ~np.isnan(Y); Y = np.interp(np.arange(len(Y)), np.flatnonzero(ok), Y[ok]); Yp = np.pad(Y, 6, 'edge'); Y = np.convolve(Yp, np.hanning(13) / np.hanning(13).sum(), 'valid')
        prof = [(.346, -.070), (.3465, -.010), (.348, .0040), (.352, .0085), (.366, .0095), (.378, .0085), (.3845, .0050), (.3865, -.006), (.3865, -.030)]
        V = [(cx + r * math.cos(t), sy * (y + dy), cz + r * math.sin(t)) for r, dy in prof for t, y in zip(A, Y)]; add.append(L.mesh('archtrim', V, L.grid_faces(len(prof), len(A)), tr))
        pl = [(.352, .87), (.352, .66), (.352, .44), (.15, .43), (.01, .43)]; B = np.radians(np.linspace(-13, 193, 90)); V = [(cx + r * math.cos(t), sy * min(y, 9), cz + r * math.sin(t)) for r, y in pl for t in B]; add.append(L.mesh('archliner', V, L.grid_faces(len(pl), len(B)), ln))
        for q in add[-2:]: q.parent = e
    return add
