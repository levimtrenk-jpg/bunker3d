# follow card v12 (Levi 24.12 13:41: "show it fast and gone"): the v11 card, quicker. In .12 s, pressed on the word, gone .35 s after the press
import os, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/common')
import follow_card11 as FC
IO = .12; FC.HOLD = .35; FC.OUT = IO
def draw(fr, t, t_in, t_tap):
    if t_in is None or not FC.visible(t, t_in, t_tap): return
    # v11 fades in over .30 s: run its clock faster while it enters
    a = t - t_in; FC_t = t if a >= .30 else t_in + min(.30, a * .30 / IO + .02); _d(fr, min(FC_t, t_tap - .001) if t < t_tap else t, t_in, t_tap)
_d = FC.draw; FC.draw = draw
TAP = 1.67          # the word 'תעקבו' starts here in follow12.wav
def make(out):
    """the approved line: the silence before the last word is cut, 1.2 times faster, same pitch"""
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', R + '/common/follow3s_v4.mp3', '-af', "aselect='between(t,0.03,1.99)+between(t,2.31,2.87)',asetpts=N/SR/TB,atempo=1.2,afade=t=out:st=2.06:d=0.04", '-ac', '1', '-ar', '48000', out])
if __name__ == '__main__': make(R + '/pen/follow12.wav')
