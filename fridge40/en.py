# English version of the 30 s fridge: the English take laid line by line on the Hebrew pictures (narration.fit), own follow line, own captions
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D) + '/common'); import narration as NR
from times import W, T, SPL, INS
EN_LINES = ["Your friend loves your crispy chicken.", "But after a day in the heat, it stinks.", "So you put it in a box with ice.", "But the ice melts.", "So you run a pipe through the walls, with a liquid at thirteen below zero.", "The liquid is so cold, it sucks the heat out of the chicken.", "But the heat makes it bubble and turn into gas, and the liquid runs out.", "So a pump squeezes the gas into a pipe at the back.", "There the heat escapes, and the gas turns back into liquid.", "A very thin pipe cools it down again.", "But heat from outside gets in and warms everything back up.", "So you spray foam into the walls, and now you have insulation.", "But the pump doesn't know when to stop.", "So you add a sensor that turns it off when it's cold enough.", "And now the chicken stays cold.", "Congrats, you invented the fridge."]
def slots():
    st = [0]; [st.append(i + 1) for i, (a, b, w) in enumerate(W[:-1]) if w[-1] in '.?!']; assert len(st) == len(EN_LINES), (len(st), len(EN_LINES))
    return [(T(W[a][0]), T(W[b][0]) - .02 if b < len(W) else T(W[-1][1]) + .3, t) for a, b, t in zip(st, st[1:] + [len(W)], EN_LINES)]
_f = None
def fit(cin):
    """the English take runs as one piece from 0 (it ends before the card at 1.0x); every word keeps its own time"""
    global _f
    if _f is None:
        x = NR.load(D + '/en/take.mp3'); w = json.load(open(D + '/en/take.json')); W_ = [[q['start'], q['end'], q['text']] for q in w if q.get('type', 'word') == 'word']
        assert W_[-1][1] < cin, (W_[-1][1], cin); 
        c = [(0.0, 0.0), (W_[[i for i, q in enumerate(W_) if q[0] > 35.2][0]][0] - .05, .55), (W_[[i for i, q in enumerate(W_) if q[0] > 36.9][0]][0] - .05, .72)]          # the last two lines wait for their pictures (longer pause only, no cut inside a line)
        P = [(x[int(a * NR.SR):(int(c[i + 1][0] * NR.SR) if i + 1 < len(c) else len(x))], a + d) for i, (a, d) in enumerate(c)]
        W_ = [[q[0] + max(d for a, d in c if q[0] >= a), q[1] + max(d for a, d in c if q[0] >= a), q[2]] for q in W_]; assert W_[-1][1] < cin, W_[-1]; _f = (P, W_)
    return _f
