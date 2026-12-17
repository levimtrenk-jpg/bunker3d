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
