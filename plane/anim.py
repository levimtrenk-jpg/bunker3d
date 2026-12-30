# motion for the approved shots. times (s) come from words.json: cut2, cut3, end
import os, json, math
from film import *
import film
D_ = os.path.dirname(os.path.abspath(__file__)); TM = json.load(open(D_ + '/times.json')); FPS = 15
T2, T3, END = TM['cut2'], TM['cut3'], TM['end']
def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def mix(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
def clouds_by(y0, t, seed):                       # near cloud streaks rushing past = speed
    before = set(D.objects); wisps(y0, seed=seed)
    for o in set(D.objects) - before: o.location.y -= 34 * t
def a1(P, t):                                     # the whole plane, banking, camera closing in
    u = sm(t / T2); P.explode(0); spin(P, 9 * t)
    P.root.rotation_euler = (math.radians(3 + 3 * u), math.radians(-18 + 12 * u), 0)
    cam(mix((-17, -46, -7), (-10, -30, -1.0), u), mix((.4, -5, 1.2), (.2, -5, .7), u), 40, roll=-10 + 5 * u)
    clouds_by(-22, t, 5)
def a2(P, t):                                     # sliced like bread: one cut after another, nose first
    k = (t - T2) / (T3 - T2); g = [2.5 * sm((k - .06 - .085 * i) / .30) for i in range(7)]
    P.explode(g); spin(P, 9 * t); u = sm(k)
    P.root.rotation_euler = (0, math.radians(-3), 0)
    cam(mix((-20, -42, 17), (-27, -49, 28), u), mix((.6, -2, 0), (1.2, .5, -.5), u), 42, roll=-7 - 3 * u)
    clouds_by(-6, t, 7)
def a3(P, t):                                     # the nose opens and the radar sweeps
    k = t - T3; L = END - T3; o = sm((k - .15) / 1.0); u = sm(k / L)
    P.explode([0] + [3] * 6); P.hinge.rotation_euler = (math.radians(-92 * o), 0, 0)
    P.radar.rotation_euler = (math.radians(6), 0, math.radians(38 * math.sin(max(0, k - .9) * 2.4)))
    y = P.off[0]
    cam(mix((-4.6, y - 6.8, 1.0), (-2.5, y - 2.9, .25), u), mix((.0, y + .6, -.1), (.0, y + 1.1, -.15), u), 40, 4.0, roll=9 - 3 * u)
    fill((-2.5, y - 1.5, 1.4), (0, y + 1, -.2), 80)
def frame(i):
    t = i / FPS
    f = lambda P: (a1 if t < T2 else a2 if t < T3 else a3)(P, t)
    f.__name__ = f'f{i:04d}'; return f
N = int(round(END * FPS))
