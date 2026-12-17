# Face expressions and blinking with the faceunits01 (ARKit, CC0) shape keys that hbuild loads.
# keys live on the body and are copied to eyebrows, eyelashes, teeth, tongue and hair cards.
import random

SURPRISE = {"eyeWideLeft": 1, "eyeWideRight": 1, "browInnerUp": 1, "browOuterUpLeft": 1,
            "browOuterUpRight": 1, "jawOpen": 0.45, "mouthFunnel": 0.3}
SMILE = {"mouthSmileLeft": 1, "mouthSmileRight": 1, "cheekSquintLeft": 0.6, "cheekSquintRight": 0.6,
         "eyeSquintLeft": 0.35, "eyeSquintRight": 0.35}
SCARED = {"eyeWideLeft": 0.9, "eyeWideRight": 0.9, "browInnerUp": 1, "mouthStretchLeft": 0.6,
          "mouthStretchRight": 0.6, "jawOpen": 0.2}
FOCUS = {"browDownLeft": 0.35, "browDownRight": 0.35, "eyeSquintLeft": 0.3, "eyeSquintRight": 0.3,
         "mouthPressLeft": 0.3, "mouthPressRight": 0.3}
BLINK = {"eyeBlinkLeft": 1, "eyeBlinkRight": 1}


def meshes(rig):
    """Every mesh of this character that carries face keys."""
    out = []
    for o in rig.children_recursive:
        if o.type == 'MESH' and o.data.shape_keys and "eyeBlinkLeft" in o.data.shape_keys.key_blocks:
            out.append(o)
    return out


def ensure_targets(rig):
    """Load the face keys if the .blend was built without them (needs faceunits01 installed)."""
    if meshes(rig):
        return
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    from bl_ext.user_default.mpfb.services import FaceService, ObjectService
    bm = [o for o in rig.children_recursive if ObjectService.get_object_type(o) == "Basemesh"][0]
    FaceService.load_targets(bm, load_microsoft_visemes=False, load_meta_visemes=True, load_arkit_faceunits=True)
    FaceService.interpolate_targets(bm)


def key(rig, frame, values):
    """Key each named face unit to its value at frame, on all face meshes."""
    for o in meshes(rig):
        kb = o.data.shape_keys.key_blocks
        for k, v in values.items():
            if k in kb:
                kb[k].value = v
                kb[k].keyframe_insert("value", frame=frame)


def zero(d):
    return {k: 0.0 for k in d}


def expression(rig, expr, f_in, f_full, f_hold, f_out):
    """Ease into an expression, hold it, and let it go."""
    key(rig, f_in, zero(expr))
    key(rig, f_full, expr)
    key(rig, f_hold, expr)
    key(rig, f_out, zero(expr))


def blinks(rig, start, end, fps=30, seed=1, skip=()):
    """Natural blinks every 2.5-5 s (closing 2 frames, opening 4), avoiding frame ranges in skip."""
    rnd = random.Random(seed)
    f = start + rnd.randint(10, 40)
    key(rig, start, zero(BLINK))
    while f + 6 < end:
        if not any(a - 6 <= f <= b for a, b in skip):
            key(rig, f, zero(BLINK))
            key(rig, f + 2, BLINK)
            key(rig, f + 3, BLINK)
            key(rig, f + 7, zero(BLINK))
        f += int(fps * rnd.uniform(2.5, 5.0))


def talk(rig, start, end, seed=2):
    """Simple speech mouth: jaw and a few visemes changing every 3-5 frames, no audio sync."""
    rnd = random.Random(seed)
    vis = ["viseme_aa", "viseme_E", "viseme_O", "viseme_U", "viseme_PP", "viseme_FF", "viseme_SS"]
    allz = {v: 0.0 for v in vis}; allz["jawOpen"] = 0.0
    key(rig, start, allz)
    f = start + 2
    while f < end - 4:
        d = dict(allz)
        v = rnd.choice(vis); d[v] = rnd.uniform(0.5, 0.9)
        d["jawOpen"] = 0.0 if v in ("viseme_PP", "viseme_FF") else rnd.uniform(0.05, 0.25)
        key(rig, f, d)
        f += rnd.randint(3, 5)
    key(rig, end, allz)


# ---- lip sync from the lines' words.json ([{"w": word, "s": start_sec, "e": end_sec}, ...]) ----
VIS = ["viseme_sil", "viseme_PP", "viseme_FF", "viseme_TH", "viseme_DD", "viseme_kk", "viseme_CH", "viseme_SS",
       "viseme_nn", "viseme_RR", "viseme_aa", "viseme_E", "viseme_I", "viseme_O", "viseme_U"]
_HE = {"מ": "PP", "ם": "PP", "ב": "PP", "פ": "PP", "ף": "FF", "ו": "O", "ש": "SS", "ס": "SS", "ז": "SS", "צ": "SS",
       "ץ": "SS", "ח": "kk", "כ": "kk", "ך": "kk", "ק": "kk", "ג": "kk", "ת": "DD", "ט": "DD", "ד": "DD", "נ": "nn",
       "ן": "nn", "ל": "nn", "ר": "RR", "י": "I", "א": "aa", "ה": "aa", "ע": "aa"}
_EN = {"m": "PP", "b": "PP", "p": "PP", "f": "FF", "v": "FF", "s": "SS", "z": "SS", "c": "kk", "k": "kk", "g": "kk",
       "q": "kk", "x": "kk", "t": "DD", "d": "DD", "n": "nn", "l": "nn", "r": "RR", "j": "CH", "a": "aa", "e": "E",
       "i": "I", "y": "I", "o": "O", "u": "U", "w": "U", "h": "aa"}
VOWEL = {"aa": 0.32, "E": 0.24, "I": 0.14, "O": 0.28, "U": 0.14}
CONS_JAW = {"PP": 0.0, "FF": 0.04, "TH": 0.08, "DD": 0.1, "kk": 0.12, "CH": 0.08, "SS": 0.05, "nn": 0.1, "RR": 0.12}


def word_visemes(word):
    """Phoneme-like viseme list for a Hebrew (unvoweled) or English word; Hebrew gets an 'a'/'e' vowel
    between consonants since niqqud is missing. ו and י act as vowels inside a word."""
    w = "".join(ch for ch in word.lower() if ch.isalpha())
    out = []; alt = 0
    he = any("\u0590" <= ch <= "\u05ff" for ch in w)
    for i, ch in enumerate(w):
        v = (_HE if he else _EN).get(ch)
        if v is None:
            continue
        if he:
            if ch == "ו" and i == 0: v = "FF"
            if ch == "ו" and i > 0: v = "O" if alt % 2 else "U"
            if ch in "פ" and i > 0: v = "FF"
            if ch == "ב" and i > 0 and w[i - 1] not in "מש": v = "FF"
            if ch in "אהע" and 0 < i < len(w) - 1: continue        # silent carrier mid-word
            if out and out[-1] not in VOWEL and v not in VOWEL:
                out.append("aa" if alt % 2 == 0 else "E"); alt += 1
        out.append(v)
    if he and out and out[-1] not in VOWEL and len(out) > 1 and w[-1] not in "םןךץף":
        pass
    return out or ["aa"]


def lipsync(rig, words, fps=30, offset_frames=0, strength=1.0, t0=0.0, t1=None):
    """Key mouth visemes + jaw from word timings. words: list or path to words.json. Times t0..t1 (sec) of the
    audio are placed from frame offset_frames. Returns the last keyed frame."""
    import json
    if isinstance(words, str):
        words = json.load(open(words))
    ws = [w for w in words if w["e"] > t0 and (t1 is None or w["s"] < t1)]
    fr = lambda t: offset_frames + (t - t0) * fps
    allz = {"viseme_" + k: 0.0 for k in ["sil", "PP", "FF", "TH", "DD", "kk", "CH", "SS", "nn", "RR", "aa", "E", "I", "O", "U"]}
    allz["jawOpen"] = 0.0
    key(rig, fr(ws[0]["s"]) - 3 if ws else offset_frames, allz)
    last_e = None; last = offset_frames
    for w in ws:
        s, e = max(w["s"], t0), w["e"] if t1 is None else min(w["e"], t1)
        if last_e is not None and s - last_e > 0.12:          # pause: close the mouth
            key(rig, fr(last_e) + 2, allz); key(rig, fr(s) - 2, allz)
        ph = word_visemes(w["w"])
        wt = [2.0 if p in VOWEL else 1.0 for p in ph]; tot = sum(wt); acc = 0.0
        dur = max(e - s, 0.08)
        for p, k in zip(ph, wt):
            t = s + dur * (acc + k / 2) / tot; acc += k
            d = dict(allz)
            d["viseme_" + p] = min(1.0, (0.85 if p in VOWEL else 0.7) * strength)
            d["jawOpen"] = (VOWEL.get(p, CONS_JAW.get(p, 0.08))) * strength
            key(rig, round(fr(t), 2), d)
            last = fr(t)
        last_e = e
    key(rig, last + 4, allz)
    return int(last + 4)
