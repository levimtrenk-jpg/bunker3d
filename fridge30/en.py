# English version of the 30 s fridge: the English take laid line by line on the Hebrew pictures (narration.fit), own follow line, own captions
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D) + '/common'); import narration as NR
from times import W, T, SPL, INS
EN_LINES = ['Your friend loves your crispy chicken, but after a day in the heat, it stinks.', "So you put it in a box of ice, so it doesn't go bad.", 'Smart.', 'But bringing new ice every day gets old.', "So you run pipes with a special liquid through the box's walls.", 'When the liquid evaporates, it pulls heat out, and the chicken stays cold.', 'Genius.', "Except now it's turned into gas, and you have to replace it.", 'The fix: a compressor squeezes the gas and pushes it into pipes on the back.', 'There it dumps its heat, turns back into liquid, and goes around again.', 'But heat keeps leaking in from outside.', 'So you fill the walls with foam, and put rubber around the door.', 'But a compressor that never stops burns a lot of power.', "So you add a thermostat that turns it off once it's cold enough.", 'And now your friend is crazy about your crispy chicken.', 'Congratulations, you invented the fridge.']
def slots():
    st = [0]; [st.append(i + 1) for i, (a, b, w) in enumerate(W[:-1]) if w[-1] in '.?!']; assert len(st) == len(EN_LINES), (len(st), len(EN_LINES))
    return [(T(W[a][0]), T(W[b][0]) - .02 if b < len(W) else T(W[-1][1]) + .3, t) for a, b, t in zip(st, st[1:] + [len(W)], EN_LINES)]
_f = None
def fit(cin):
    """the English take runs as one piece from 0 (it ends before the card at 1.0x); every word keeps its own time"""
    global _f
    if _f is None:
        x = NR.load(D + '/en/take.mp3'); w = json.load(open(D + '/en/take.json')); W_ = [[q['start'], q['end'], q['text']] for q in w if q.get('type', 'word') == 'word']
        assert W_[-1][1] < cin, (W_[-1][1], cin); _f = ([(x, 0.0)], W_)
    return _f
