# Follow card v12 (Levi 24.12: "a bit faster, show it quickly and gone"): the v11 card, same look, words and sounds, about 2.1 s on screen instead of 3.9.
# use: import follow_card12 as FC ; FC.draw(frame_rgba, t, t_in, t_tap) ; FC.visible ; FC.HOLD ; FC.sfx(t_in, t_tap) ; FC.english()
# Hebrew line: common/follow3s_v12.mp3 (follow3s_v4, pause before the last word cut to 0.1 s, 1.22x, same pitch): it starts with the card, t_tap = t_in + TAP. The story goes on 2.2 s after t_in.
import os
from PIL import Image
import follow_card11 as _C
from follow_card11 import english, X0, Y0
IN, OUT, HOLD, TAP, LEN = .12, .12, .35, 1.75, 2.2
VOICE = os.path.join(_C.R, 'common', 'follow3s_v12.mp3')
def visible(t, t_in, t_tap): return t_in <= t < t_tap + HOLD
def draw(fr, t, t_in, t_tap):
    if t_in is None or not visible(t, t_in, t_tap): return
    k_in = _C._ease((t - t_in + 1 / 30) / IN); k_out = _C._ease((t - (t_tap + HOLD - OUT)) / OUT); a = k_in * (1 - k_out)
    if a <= .01: return
    fr.alpha_composite(Image.new('RGBA', fr.size, (0, 0, 0, int(55 * a)))); im, P = _C._panel(0 if t < t_tap else 1 if t < t_tap + .10 else 2)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda p: int(p * a)))
    fr.alpha_composite(im, (X0 - P, Y0 - P + int(40 * (1 - k_in) + 30 * k_out)))
def sfx(t_in, t_tap): return _C.sfx(t_in, t_tap)
