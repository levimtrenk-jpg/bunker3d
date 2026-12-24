# Levi 24.12: down in the sewer things drift by, and for a second there is a boy in a black cap, sitting there with his hands between his knees. nobody mentions him.
# the pipe of shots3 at twice its size (a real person fits in), the channel name sprayed on the wall behind him. boy.blend comes from boy.py (branch manhole-assets: assets/boy.blend)
from shots3 import *; import film as F, graf
class Boy(Pipe):
    T0, K = 30.90, 2.0; WZ = -.365; BX, BY, YAW = .47, 2.62, rad(-54)
    def __init__(s, W, SMP):
        super().__init__(W, SMP); K_ = s.K; cam = L.S.camera; old = [o for o in L.S.collection.objects if o != cam and o.parent is None]; s.root = L.empty('root'); s.root.scale = (K_,) * 3
        old.remove(s.dust); s.mv.remove(s.dust); bpy.data.objects.remove(s.dust); s.dust = street.dust(90, ((-.7, .7), (.8, 5), (-.5, .8)), size=.0011); s.mv.append(s.dust)
        for o in old:
            o.parent = s.root
            if o.type == 'LIGHT': o.data.energy *= K_ * K_ * .23; o.data.type == 'POINT' and setattr(o.data, 'shadow_soft_size', o.data.shadow_soft_size * K_)
        s.boat.scale = (.62,) * 3; [setattr(q[0], 'scale', (1.0,) * 3) for q in s.fl]; s.paint(); L.cyl((0, -2.3, 0), 1.1, .02, L.simple('dark', (.02, .018, .014), .9), (math.pi / 2, 0, 0), 48)
        with bpy.data.libraries.load(street.A + '/boy.blend') as (a, c): c.objects = list(a.objects)
        ob = [o for o in c.objects if o]; [L.S.collection.objects.link(o) for o in ob if o.name not in L.S.collection.objects]; fl = -math.sqrt(1 - s.BX ** 2) + .012; e = L.empty('boyroot')
        for o in ob:
            if o.parent is None: o.parent = e
        e.location = (s.BX, s.BY, fl); e.rotation_euler = (0, 0, s.YAW); s.ey = e; s.crate(e)
        # a small spot straight down on him, as if a cover were open above; the beam shows in the damp air
        l = bpy.data.lights.new('spot', 'SPOT'); l.energy = 210; l.color = (1, .95, .86); l.spot_size = rad(38); l.spot_blend = .35; l.shadow_soft_size = .035; q = bpy.data.objects.new('spot', l); L.S.collection.objects.link(q); q.location = (s.BX - .30, s.BY - .22, .93); L.aim(q, (s.BX - .10, s.BY - .10, -.6)); s.sp = q
        m, n = L.new('beam'); z = n('ShaderNodeSeparateXYZ', i={0: n.obj()}).outputs[2]; lw = n('ShaderNodeLayerWeight', i={'Blend': .5}).outputs['Facing']; k = n.m('MULTIPLY', n.m('MULTIPLY', n.ramp(z, -1.5, -.05), n.m('POWER', n.m('SUBTRACT', 1, lw), 2.2)), n.ramp(n.noise(n.obj(), 3.2, 4), .2, .8, .5, 1)); n.l.new(n('ShaderNodeAddShader', i={0: n('ShaderNodeBsdfTransparent').outputs[0], 1: n('ShaderNodeEmission', i={'Color': (1, .93, .80, 1), 'Strength': n.m('MULTIPLY', k, .16)}).outputs[0]}).outputs[0], n('ShaderNodeOutputMaterial').inputs[0])
        a = np.linspace(0, 2 * np.pi, 96, endpoint=False); b = L.mesh('beam', np.vstack([np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z_], -1) for r, z_ in ((.03, 0), (.51, -1.5))]), L.grid_faces(2, 96, True), m); b.matrix_world = q.matrix_world; b.visible_shadow = b.visible_diffuse = b.visible_glossy = False
        L.area((s.BX - 1.25, s.BY - .55, .25), (s.BX, s.BY, -.1), .5, 3.2, (.62, .76, 1)); L.area((-.05, s.BY - .1, .45), (.85, s.BY + .35, .55), .4, 10.0, (1, .80, .56)); [setattr(o, 'visible_glossy', False) for o in L.S.collection.objects if o.type == 'LIGHT' and o.data.type == 'AREA']; bpy.context.view_layer.update()
    def crate(s, e):
        """an old bottle crate, open sides, to sit on"""
        m = L.simple('crate', (.20, .035, .022), .62, 0, .4, 160, .35); H = .43; k = []; B = lambda c, z: k.append(L.box('cr', c, z, m, .004))
        for sy in (-1, 1): [B((0, .11 + sy * .15, z), (.40, .016, h)) for z, h in ((.03, .06), (.20, .05), (H - .055, .11))]
        for sx in (-1, 1): [B((sx * .20, .11, z), (.016, .31, h)) for z, h in ((.03, .06), (.20, .05), (H - .055, .11))]; [B((sx * .19, .11 + sy * .14, H / 2), (.035, .035, H)) for sy in (-1, 1)]
        for x in (-.13, -.045, .045, .13): B((x, .11, H - .012), (.05, .30, .016))
        for o in k: o.parent = e
    def paint(s):
        """the name on the wall: the mask is wrapped along the pipe, the paint keeps the grain and the damp of the concrete"""
        a = graf.make(); h, w = a.shape; im = bpy.data.images.new('graf', w, h, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.repeat(a[::-1].ravel(), 4).astype(np.float32)); im.update(); im.pack()
        o = bpy.data.objects['pipe']; me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); q = np.repeat(np.linspace(-1.2, 8.2, 900), 200); an = np.tile(np.linspace(0, 2 * np.pi, 200, endpoint=False), 900); an = np.where(an > np.pi, an - 2 * np.pi, an); wd = .93; hh = wd * h / w; u = .5 - (q - (s.BY + .52) / 2) / wd; v = .5 + (an * s.RP - rad(37) * s.RP) / hh          # seen from inside, the text runs against the pipe's own direction
        at = me.attributes.new('guv', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.stack([u, v, 0 * u], -1).astype(np.float32).ravel()); mt = o.data.materials[0]; n = L.NT(mt); b = next(k for k in mt.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket; g = n('ShaderNodeAttribute', attribute_name='guv').outputs['Vector']; t = n('ShaderNodeTexImage', extension='CLIP', i={0: g}); t.image = im; k = n.m('MULTIPLY', t.outputs[0], n.ramp(n.noise(n.obj(), 130, 5, .7), .30, .44, .35, 1.0)); n.l.new(n.mix(n.m('MULTIPLY', k, .96), src, n.mix(n.noise(n.obj(), 9, 3), (.80, .30, .015), (.92, .44, .03))), b.inputs['Base Color'])
    def pose(s, t):
        d = t - s.T0; super().pose(29.6 + .5 + d); q = .72 + .30 * d; c, n = s.line(q); p = c + n * (.10 + .03 * math.sin(1.4 * d)); s.boat.location = (p.x, p.y, float(s.h(q, .1, d)) - .012); s.boat.rotation_euler = (.07 * math.sin(5 * d), .06 * math.sin(4.1 * d + 1), rad(48) + .3 * d); s.fk.location = (p.x - .2, p.y - .25, .10)
        h = V((s.BX - .16, s.BY - .14, -.02)); s.bt = V((p.x, p.y, p.z)) * s.K; k = ss(.40, 1.0, d); f = (s.bt + V((0, 0, s.WZ * s.K))).lerp(h, k); s.cam([(0, (.10, .30, -.12, -.88, 2.3, -.34, 21)), (.50, (-.18, .66, -.05, -.34, 2.7, -.26, 21)), (1.05, (-.62, 1.22, .02, .50, 2.70, -.03, 21)), (2.30, (-.74, 1.62, .06, .52, 2.72, .01, 22))], d, 5.6, f, .003)
    def render(s, t, path, blur=True):
        # the boy brings his own 30 fps action, so this shot is keyed on its real frame numbers
        for o in s.tmp: me = o.data; bpy.data.objects.remove(o); me.users == 0 and bpy.data.meshes.remove(me)
        s.tmp = []; f = 1 + round((t - s.T0) * FPS); sc = L.S
        for g, tt in ((f - 1, t - 1 / FPS), (f + 1, t + 1 / FPS), (f, t)): s.common(tt); s.pose(tt); [(o.keyframe_insert('location', frame=g), o.keyframe_insert('rotation_euler', frame=g)) for o in s.mv]
        sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .26; sc.frame_set(f); s.extra(29.6 + .5 + t - s.T0); L.render(path); [o.animation_data_clear() for o in s.mv]
F.CLS.update(boy=Boy)
