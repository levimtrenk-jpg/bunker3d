# a bonfire seen from far away: log pile, a cluster of flames that is wide at the base, a smoke column that drifts, glow in the air and on the hill
import numpy as np, math
from kit import *
def smoke_card(h, seed, wind=.26):
    """tall soft card: the plume widens, bends with the wind and rolls upward; orange underneath where the fire lights it"""
    m, n = look.new(f'plume{seed}'); uv = n('ShaderNodeTexCoord').outputs['UV']; s = n('ShaderNodeSeparateXYZ'); n.link(uv, s.inputs[0]); y = s.outputs[1]; T = n('ShaderNodeValue'); T.name = 'T'
    cx = n.m('ADD', .30, n.m('MULTIPLY', n.m('POWER', y, 1.35), wind)); cb = n('ShaderNodeCombineXYZ'); n.link(n.m('MULTIPLY', s.outputs[0], 1.0), cb.inputs[0]); n.link(n.m('SUBTRACT', n.m('MULTIPLY', y, 2.1), n.m('MULTIPLY', T.outputs[0], .20)), cb.inputs[1]); cb.inputs[2].default_value = seed * 3.1
    big = n.noise(cb.outputs[0], 3.6, 3, .55, .5); fine = n.noise(cb.outputs[0], 9.5, 6, .62, .9); x = n.m('ADD', n.m('SUBTRACT', s.outputs[0], cx), n.m('MULTIPLY', n.m('SUBTRACT', big, .5), n.m('ADD', .05, n.m('MULTIPLY', y, .42)))); w = n.m('ADD', .055, n.m('MULTIPLY', y, .17)); r = n.m('DIVIDE', n.m('ABSOLUTE', x), w)
    d = n.m('MULTIPLY', n.ramp(r, 1.0, .15), n.ramp(n.m('ADD', fine, n.m('MULTIPLY', n.m('SUBTRACT', 1.0, r), .28)), .40, .72)); d = n.m('MULTIPLY', d, n.m('MULTIPLY', n.ramp(y, .055, .15), n.ramp(y, 1.0, .45))); K_ = n('ShaderNodeValue'); K_.name = 'K'; d = n.m('MULTIPLY', d, n.m('MULTIPLY', K_.outputs[0], .74))
    c = n.mix(n.ramp(y, .10, .42), (.34, .085, .025), n.mix(n.ramp(fine, .35, .7), (.060, .045, .055), (.21, .135, .13))); e = n('ShaderNodeEmission'); n.link(c, e.inputs[0]); q = n('ShaderNodeMixShader'); n.link(d, q.inputs[0]); n.link(n('ShaderNodeBsdfTransparent').outputs[0], q.inputs[1]); n.link(e.outputs[0], q.inputs[2]); out(n, q.outputs[0], False)
    H, W = h * 3.4, h * 2.2; o = poly('plume', [(-W * .30, 0, 0), (W * .70, 0, 0), (W * .70, 0, H), (-W * .30, 0, H)], np.array([[0, 1, 2, 3]]), m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); return o, T, K_
def halo_card(h, k=.20):
    m, n = look.new(f'halo{h}'); uv = n('ShaderNodeTexCoord').outputs['UV']; v = n('ShaderNodeVectorMath', operation='DISTANCE', i={1: (.5, .5, 0)}); n.link(uv, v.inputs[0]); g = n.m('POWER', n.ramp(v.outputs['Value'], .5, 0), 2.6); K_ = n('ShaderNodeValue'); K_.name = 'K'; e = n('ShaderNodeEmission', i={'Color': (1.0, .30, .055, 1)}); n.link(n.m('MULTIPLY', n.m('MULTIPLY', g, k), K_.outputs[0]), e.inputs[1]); a = n('ShaderNodeAddShader'); n.link(e.outputs[0], a.inputs[0]); n.link(n('ShaderNodeBsdfTransparent').outputs[0], a.inputs[1]); out(n, a.outputs[0], False)
    R = h * 2.3; o = poly('halo', [(-R, 0, -R), (R, 0, -R), (R, 0, R), (-R, 0, R)], np.array([[0, 1, 2, 3]]), m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); return o, K_
class Beacon:
    def __init__(s, x, y, z, h, power, seed=0, phase=0, smoke=True):
        from world import log
        if h <= .05: h, power, smoke = .05, 0, False          # a hill whose fire is not part of this shot
        g = np.random.default_rng(seed + 70); s.c = V(x, y, z); s.h = h; P = []
        for i in range(17): a = i * 2 * math.pi / 17 + g.normal() * .12; r = h * g.uniform(.17, .27); P.append(log((x + r * math.cos(a), y + r * math.sin(a), z - .04 * h), (x - .05 * h * math.cos(a), y - .05 * h * math.sin(a), z + h * g.uniform(.22, .32)), h * g.uniform(.016, .027), seed * 20 + i, k=8))
        s.f = [Fire(s.c + V(0, 0, .02 * h), h, 'fireA', 0, seed, phase, .15, 0, .82)]
        for i in range(9): a = i * 2.4 + g.normal() * .2; r = h * (.10 + .15 * (i % 3) / 2); s.f.append(Fire(s.c + V(r * math.cos(a), r * math.sin(a), h * g.uniform(-.02, .05)), h * g.uniform(.42, .60) * (1.25 - .9 * r / h), 'fireA', 0, seed + i, phase + g.uniform(0, 5), 0, 0, .56))
        s.L = [point(tuple(s.c + V(math.cos(a) * h * .55, math.sin(a) * h * .55, h * .62)), .22 * h, power / 3, (1.0, .40, .11)) for a in (3.9, 5.5, 1.6)]; s.pw = power / 3; s.ph = phase; s.hl, s.hk = halo_card(h); s.sm = smoke_card(h, seed) if smoke else None
    def frame(s, t, cam, level=1.0, grow=1.0):
        up = min(1.0, level); [f.frame(t * .8, cam, up, max(.02, level * grow)) for f in s.f]; fl = .86 + .10 * math.sin(9.3 * t + s.ph * 5) + .06 * math.sin(21 * t + s.ph)
        for l in s.L: l.data.energy = s.pw * level * fl
        d = np.array(cam, float) - s.c; yaw = math.atan2(d[1], d[0]) + math.pi / 2; u = V(d[0], d[1], 0) / np.hypot(d[0], d[1]); s.hl.location = s.c + V(0, 0, s.h * .42) - u * s.h * .5; s.hl.rotation_euler = (0, 0, yaw); s.hk.outputs[0].default_value = level * fl
        for o in (s.hl,) + ((s.sm[0],) if s.sm else ()): o.visible_diffuse = o.visible_shadow = o.visible_glossy = False
        if s.sm: o, T, K_ = s.sm; o.location = s.c - u * s.h * .3 + V(0, 0, .15 * s.h); o.rotation_euler = (0, 0, yaw); T.outputs[0].default_value = t + s.ph * 3 + 5; K_.outputs[0].default_value = min(1, max(0, level) ** 2)
