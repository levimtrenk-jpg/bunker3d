# English version of the flamingo film: the English take laid line by line on the Hebrew pictures (narration.fit), own follow line, own captions
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D) + '/common'); import narration as NR
from times import W, T, SPL, INS
EN_LINES = ['If a flamingo ate only blueberries, would it turn blue?', 'Flamingos are born grey, and only turn pink because of what they eat.', 'In the salt ponds of Eilat, for example, they sift the water for tiny shrimp.', 'The shrimp carry an orange color, the same one in carrots, and the liver sends it to the feathers.', "That's why zoos add color to their food, or they fade almost to white.", "But blueberries won't dye it blue, because their color breaks down in the body and never reaches the feathers.", 'In fact, almost no bird has real blue in its feathers.', "A kingfisher's blue is a trick of light: the feather is built to reflect only blue.", "So a flamingo on a blueberry diet won't be blue.", "It'll be almost white."]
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
