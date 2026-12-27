# English version of the jar film: the English take laid line by line on the Hebrew pictures (narration.fit), own follow line, own captions
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D) + '/common'); import narration as NR
from times import W, T, SPL, INS
EN_LINES = ["This jar is sweating.", "And it will save your food.", "You're in the desert.", "Forty degrees Celsius, and no power.", "Your eggplants?", "In three days, they're rotten.", "But the water in the jar stays cool.", "Why?",
 "Because it seeps through the clay, and as it dries, it takes heat with it.", "That's exactly why you freeze when you get out of a pool.", "So you put a pot inside a pot, with wet sand in between.", "And the eggplants?", "They last more than two weeks.",
 "But milk will still go bad.", "It's not cold enough inside.", "So instead of water, you use a liquid that boils even when it's freezing outside.", "It grabs a ton of heat, and everything around it frosts over.", "But a moment later, it turns into gas, and escapes.",
 "So you trap it in a pipe.", "And how do you turn gas back into liquid?", "Squeeze it. Hard.", "It heats up, dumps the heat outside, and turns back into liquid.", "Add walls, shelves, and a door.", "Wait.", "That's a fridge.", "So what's in your kitchen?", "A sweating jar that never runs out of water."]
def slots():
    st = [0]; [st.append(i + 1) for i, (a, b, w) in enumerate(W[:-1]) if w[-1] in '.?!']; assert len(st) == len(EN_LINES), (len(st), len(EN_LINES))
    return [(T(W[a][0]), T(W[b][0]) - .02 if b < len(W) else T(W[-1][1]) + .3, t) for a, b, t in zip(st, st[1:] + [len(W)], EN_LINES)]
_f = None
def fit(cin):
    global _f
    if _f is None: _f = NR.fit(NR.load(D + '/en/take.mp3'), D + '/en/take.json', slots(), late=.45, busy=[cin])
    return _f
