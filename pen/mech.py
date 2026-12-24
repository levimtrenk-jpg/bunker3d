# The click mechanism, solved from contact, after US patent 3,137,276 (Weisser, figs 2-12). Units: cm and degrees, z up (button on top).
# sleeve: 4 deep channels at 0/90/180/270, 4 shallow ones between them, slanted teeth at the bottom. wheel: 4 wings. button: 8 V teeth, cannot turn.
# Nothing here is animated by hand: the wheel turns only when a slope lets the spring lift it, so parts can never pass through each other.
import numpy as np
S = .0065                    # rise per degree of every slope (45 deg at the wing radius)
LW, CW = 10.0, 11.0          # half width of a wing / of a channel (degrees)
N = np.linspace(-LW, LW, 41)
REST = .84                   # wheel height when the pen is closed: the button's collar sits against the cap
DOWN = -.20                  # lowest wheel height at the bottom of a press
def ring(a):
    """underside of the sleeve seen by a wing, at wheel angle a (degrees): two slopes, a wall between them, then an open channel"""
    q = np.mod(a - CW, 90.0); r = np.where(q <= 45, S * q, S * (q - 45)); return np.where(q >= 90 - 2 * CW, 9.0, r)
def crown(a): q = np.mod(a, 45.0); return S * np.minimum(q, 45 - q)          # V teeth of the button, tips over the channels
wing = lambda a: S * a       # slanted top of a wing
_g = np.arange(0, 90.0001, .05); RG = np.array([np.min(ring(N + f) - wing(N)) for f in _g]); BG = np.array([np.min(crown(N + f) - wing(N)) for f in _g])
def walls(f):                # inside a channel the side walls hold the wing
    q = (f + 45) % 90 - 45; return abs(q) <= CW - LW
def at(tab, f): return float(np.interp(f % 90, _g, tab))
def solve(finger, dt, rate=900.0, lift=14.0, f0=0.0, z0=None):
    """finger: height the finger allows the button (array, inf = no finger). returns angle, wheel z, button z for every step"""
    f = float(f0); z = z0 if z0 is not None else (REST if round(f0 / 45) % 2 == 0 else at(RG, f)); out = []
    def top(f, z): return min(REST, 9.0 if walls(f) else at(RG, f))
    for F in finger:
        def lim(q): return min(top(q, z), F + at(BG, q))
        inside = walls(f) and z > 0; step = .05; n = int(rate * dt / step) + 1
        if not inside:
            for _ in range(n):
                q = f + step
                if lim(q) >= min(lim(f), z + 1e-6) - 1e-9 and (not walls(q) or True): f = q
                else: break
                if walls(f) and abs((f + 45) % 90 - 45) < step * .6 and lim(f) > .3: f = round(f / 90) * 90.0; break
        t = lim(f); z = t if t < z else min(t, z + lift * dt); out.append((f, z, min(F, z - at(BG, f))))
    return np.array(out)
def press(T, t0, dn=.10, hold=.06, up=.12, zt=REST, zb=DOWN, free=9.0):
    """finger curve of one press that starts at t0: comes down, holds, goes up"""
    sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); T = np.asarray(T, float); hi = zt + .10
    d = hi + (zb - hi) * sm((T - t0) / dn); u = zb + (hi - zb) * sm((T - t0 - dn - hold) / up); return np.where(T < t0, free, np.where(T < t0 + dn + hold, d, np.where(T < t0 + dn + hold + up, u, free)))
if __name__ == '__main__':
    dt = 1 / 480; T = np.arange(0, 2.4, dt); F = np.minimum.reduce([press(T, t) for t in (.1, .7, 1.3, 1.9)]); o = solve(F, dt)
    for t in (0, .05, .2, .25, .3, .35, .45, .6, .8, .9, 1.0, 1.2, 1.5, 1.8, 2.3): i = int(t / dt); print(t, 'finger %.2f' % min(F[i], 9), 'angle %.1f wheel %.3f button %.3f' % tuple(o[i]))
