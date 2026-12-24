# the skin of an atom baked once on a sphere (same noises as before, 4x cheaper to render): R = big blotches, G = fine grain, B = height
import numpy as np, bpy
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
W, H = 2048, 1024
def sphere(): u = (np.arange(W) + .5) / W * 2 * np.pi - np.pi; v = (np.arange(H) + .5) / H * np.pi - np.pi / 2; u, v = np.meshgrid(u, v); return np.stack([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)], -1)
def noise(P, sc, det, rough, seed, st=(1, 1, 1)):
    r = np.random.default_rng(seed); o = 0; a = 1; t = 0; g = r.random((48, 48, 48))
    for k in range(det): q = (P * np.array(st) * sc * 2 ** k + 17.3 * (k + 1) + 5.1 * seed) % 48; o = o + a * map_coordinates(g, [q[..., i] for i in range(3)], order=1 if k > 2 else 3, mode='grid-wrap'); t += a; a *= rough
    x = o / t; return np.clip((x - x.mean()) / x.std() * .125 + .5, 0, 1)          # same spread as Blender's fractal noise
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def image(name, R, G, B):
    im = bpy.data.images.new(name, W, H, alpha=False, float_buffer=True, is_data=True); px = np.ones((H, W, 4), np.float32); px[..., 0], px[..., 1], px[..., 2] = R, G, B; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
_K = {}
def metal():
    if 'm' not in _K: P = sphere(); big, fine = noise(P, 1.6, 5, .62, 1), noise(P, 22, 4, .7, 2); d = cKDTree(np.random.default_rng(3).normal(size=(2400, 3)) @ np.eye(3)); q = np.random.default_rng(3).normal(size=(2600, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; pit = cKDTree(q).query(P.reshape(-1, 3))[0].reshape(H, W) * 15; c, s = np.cos(.7), np.sin(.7); scr = noise(np.stack([P[..., 0] * c - P[..., 2] * s, P[..., 1], P[..., 0] * s + P[..., 2] * c], -1), 1.0, 4, .7, 4, (3, 46, 5)); _K['m'] = (big, fine, .5 * fine + .35 * ss(pit, 0, .35) + .55 * scr)
    return bpy.data.images.get('skinM') or image('skinM', *_K['m'])
def xenon():
    if 'x' not in _K: P = sphere(); w = np.stack([noise(P, 1.1, 2, .5, s) for s in (7, 8, 9)], -1) - .5; sw, fi = noise(P + 1.2 * w, 1.1, 6, .55, 5), noise(P, 26, 4, .7, 6); _K['x'] = (sw, fi, .4 * fi + sw)
    return bpy.data.images.get('skinX') or image('skinX', *_K['x'])
