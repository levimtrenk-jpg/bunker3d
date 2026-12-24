# load a dandruff character with its own groomed hair
import os, sys, math; here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, here + "/../crust", here + "/../humans"]
import bpy, hload, humanscene as HS, groom as G, skin as S
from mathutils import Vector
LIB = os.path.join(here, "people")
SKIN = {"dafw": (0.95, 0.92, 0.90), "dafm": (0.95, 0.92, 0.90), "dold": (0.84, 0.70, 0.62), "dred": (0.92, 0.84, 0.80)}
HAIR = {"dman": dict(top=0.055, side=0.016, melanin=0.95), "dbath": dict(top=0.060, side=0.020, melanin=0.97, wet=1.0, clump=60, clumpk=0.9, mess=0.45, lift=0.25),
        "dold": dict(count=38000, top=0.040, side=0.022, melanin=0.06, redness=0.0, recede=1.0, thin=0.35, grey=0.15, mess=0.45), "dafw": dict(count=60000, top=0.075, side=0.07, melanin=1.0, curl=0.0030, clump=10, clumpk=0.3, lift=2.2, mess=0.9, rad=(0.00006, 0.00004), steps=26, low=-0.012),
        "dafm": dict(count=60000, top=0.007, side=0.004, melanin=1.0, curl=0.0006, clump=8, clumpk=0.4, lift=1.4)}
def load(name, loc=(0, 0, 0), yaw=0.0, vals=None, hold=True, suffix=None, seed=1, **kw):
    rig = hload.load_character(name, lib=LIB, location=loc, yaw=yaw, suffix=suffix)
    if hold: hload.hold(rig, os.path.join(here, "../humans/mocap/82_08.bvh"), 30)
    bpy.context.scene.frame_set(1)
    if vals: HS.keys(rig, vals)
    bpy.context.view_layer.update()
    rig["eyes_green"] = 1; HS.darken(rig, SKIN.get(name, (0.86, 0.835, 0.83))); W = None; sk = None
    S.brows(rig, {'dold': (0.30, 0.27, 0.24), 'dred': (0.11, 0.040, 0.016)}.get(name, (0.016, 0.010, 0.007)), 300 if name in ('dafw', 'dred') else 460); S.detail(rig, 0.9 if name in ("dafw", "dafm") else (0.62 if name == "dbath" else 0.85))
    if name == "dred":
        card = [o for o in rig.children_recursive if "long01" in o.name][0]; hz = rig.data.bones[S.hhair.HEAD(rig)].head_local.z; S.cut_card(card, hz - 0.115); bpy.context.view_layer.update(); [setattr(o, "hide_render", True) for o in rig.children_recursive if o.name.endswith("long01.strands")]; S.longhair(rig, card, "dred_long", zcut=-0.135); G_ = S.hhair.darken_card(card, (0.055, 0.020, 0.008))
    def trees(nt): return [nt] + [t for n in nt.nodes if n.type == 'GROUP' and n.node_tree for t in trees(n.node_tree)]
    for o in rig.children_recursive:          # full-size pictures: less red light bleeding through thin skin (eyelids, ear rims) and calmer skin colour
        if o.type != 'MESH' or not o.name.endswith('.body'): continue
        for m_ in o.data.materials:
            for nt in trees(m_.node_tree):
                for n in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED' and not nt.get('calm')]:
                    n.inputs['Subsurface Scale'].default_value *= 0.35; bc = n.inputs['Base Color']; l = bc.links[0] if bc.links else None
                    if l: h_ = nt.nodes.new('ShaderNodeHueSaturation'); h_.inputs['Saturation'].default_value = 0.86; h_.inputs['Value'].default_value = 1.03; nt.links.new(l.from_socket, h_.inputs['Color']); nt.links.new(h_.outputs[0], bc)
                nt['calm'] = 1
    if name in HAIR:
        body = HS.part(rig, ".body"); card = [o for o in rig.children_recursive if any(k in o.name for k in ("short02", "afro01"))][0]
        sk = G.Skull(rig, body, card); h = dict(HAIR[name]); h.update(kw); ob, W = G.grow(sk, (suffix or name) + "_hair", seed=seed, **h)
        G.tint_scalp(sk, body, rgb=(0.32, 0.26, 0.22) if name == "dold" else (0.03, 0.02, 0.014), strength=0.4 if name == "dold" else 0.85, recede=h.get("recede", 0)); card.hide_render = True; card.hide_viewport = True
    return rig, sk, W
