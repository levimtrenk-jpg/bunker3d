# Red: "is my red your red?" (line A, reel remake A). SCN = line 1..6, CT = 0..1.
# Our giant table (pine-green set): an apple, a man who names its colour, two kids with thought bubbles, a stop sign.
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Euler, noise
here=os.path.dirname(os.path.abspath(__file__))
_m=open(os.path.join(here,'..','monster','mfilm.py')).read()
_m=_m.replace("here=os.path.dirname(os.path.abspath(__file__))","here=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','monster')")
_pre=_m[:_m.index("# ============================ materials")]
_pre=_pre.replace("xo,yo=xi*(1+0.08*ext),yi+RY*0.90*ext","xo,yo=xi*(1+0.05*ext),yi+RY*0.64*ext")          # Levi 20.12: brim was too long and flat
_pre=_pre.replace("z=0.004*L-v*ext*0.13*L-0.08*L*(u*u)*v*ext","z=0.004*L-v*ext*0.17*L-0.16*L*(u*u)*v*ext")
exec(_pre)
here=os.path.dirname(os.path.abspath(__file__))
GLOSS_OK=GLOSS_OK+("earbud","ring","glow","wave","screen","win","sigp","eyeb")
SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)

GLOSS_OK=GLOSS_OK+("glass","chrome","lamp","sea","paint","brass","gold","stamp")
def rig_of(PE):
    for o in PE.children_recursive:
        if o.type=='ARMATURE': return o
def head_frame(rig):
    bpy.context.view_layer.update(); pb=rig.pose.bones['head']; mw=rig.matrix_world
    h=mw@pb.head; t=mw@pb.tail; up=(t-h).normalized(); L=(t-h).length
    lft=(mw@rig.pose.bones['upperarm_l'].head)-(mw@rig.pose.bones['upperarm_r'].head)
    fw=lft.cross(up).normalized(); fw=(fw-up*fw.dot(up)).normalized(); sd=up.cross(fw).normalized()   # sd = his left
    return h,up,fw,sd,L
def arm_to(rig,side,elbow_l,hand_l,tag):
    """aim an arm straight at rig-local points (metres of this character): empties parented to the rig, full influence"""
    for bn,p in (("upperarm_"+side,elbow_l),("lowerarm_"+side,hand_l)):
        e_=bpy.data.objects.new("%s_%s_%s"%(tag,bn,rig.name),None); link(e_); e_.parent=rig; e_.location=Vector(p)
        con=rig.pose.bones[bn].constraints.new('DAMPED_TRACK'); con.target=e_; con.track_axis='TRACK_Y'
    bpy.context.view_layer.update()
def stage_on():
    exec(open(os.path.join(here,"..","common","stage.py")).read(),globals())
    _l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
    build_stage(W,S,mat,put,light)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.35'))
def cylc(c,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=h,location=tuple(c)); put(bpy.context.object,m); return bpy.context.object
FTOP=-18.0   # floor level of our set (table top is z=0)



SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
def sm(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
e=sm(T)
U=5.0
GLOSS_OK=GLOSS_OK+("apple","bubble","qmark","sign","eye","ray","word","leaf","tomato","ball")
def apple_mat(name,c1,c2,c3):
    """apple skin: blush streaks running pole to pole, small pale lenticel dots, a little bump"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9.0,9.0,1.2)
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.0; nz.inputs['Detail'].default_value=8.0
    rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=0.35; rp.color_ramp.elements[0].color=(*c1,1); rp.color_ramp.elements[1].position=0.65; rp.color_ramp.elements[1].color=(*c2,1)
    vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=140.0
    dt=nt.nodes.new('ShaderNodeMath'); dt.operation='LESS_THAN'; dt.inputs[1].default_value=0.07
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['B'].default_value=(*c3,1)
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.08
    L_=nt.links.new
    L_(tc.outputs['Object'],mp.inputs['Vector']); L_(mp.outputs['Vector'],nz.inputs['Vector']); L_(nz.outputs['Fac'],rp.inputs['Fac'])
    L_(tc.outputs['Object'],vo.inputs['Vector']); L_(vo.outputs['Distance'],dt.inputs[0]); L_(dt.outputs[0],mx.inputs['Factor'])
    L_(rp.outputs['Color'],mx.inputs['A']); L_(mx.outputs['Result'],b.inputs['Base Color']); L_(nz.outputs['Fac'],bp.inputs['Height']); L_(bp.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=0.32
    return m
ARED=apple_mat("applered",(0.42,0.02,0.03),(0.78,0.10,0.04),(0.95,0.75,0.45)); AGRN=apple_mat("applegreen",(0.22,0.50,0.06),(0.55,0.78,0.20),(0.92,0.95,0.70))
STEM=simple("stembrown",(0.25,0.15,0.07),0.7,0.4); LEAF=simple("leafgreen",(0.12,0.42,0.08),0.5,0.3)
WHITE=simple("bubblewhite",(0.96,0.96,0.95),0.45,0.1)
WRD=simple("wordred",(0.85,0.05,0.04),0.4,0.1,emit=(0.9,0.05,0.04),es=0.6)
WRDW=simple("wordwhite",(0.98,0.98,0.96),0.4,0.1)
QM=simple("qmarkyellow",(1.0,0.80,0.10),0.4,0.1,emit=(1.0,0.75,0.10),es=3.0)
AS=0.235      # a real apple: ~9.5 cm wide at 1 m = 5 units
def apple(c,s=1.0,m=None,rz=0.0,name="apple"):
    # Levi 20.12: a real apple shape (as tall as it is wide, broad shoulders, stem well and a dimple underneath), not a flat donut
    c=Vector(c); prof=[(0.0,0.07),(0.16,0.03),(0.40,0.06),(0.66,0.19),(0.87,0.42),(0.98,0.72),(1.0,1.0),(0.96,1.26),(0.84,1.50),(0.64,1.69),(0.42,1.77),(0.24,1.72),(0.11,1.61),(0.0,1.56)]
    o=lathe(name,[(r*s,z*s) for r,z in prof],m or ARED,loc=tuple(c)); o.rotation_euler=(0,0,rz)
    sweep([c+Vector((0,0,1.52*s)),c+Vector((0.03*s,0,1.80*s)),c+Vector((0.10*s,0,1.98*s))],0.040*s,0,8,False,"stem",(STEM,None))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30*s,location=tuple(c+Vector((0.30*s,0,1.86*s))),segments=16,ring_count=8); lf=bpy.context.object; lf.scale=(1.0,0.42,0.06); lf.rotation_euler=(0,math.radians(-22),rz); put(lf,LEAF)
    return o
ENW={"אדום":"RED","עצור":"STOP"}   # EN=1: English version of the video
def word(txt,c,size,m,rot=(math.pi/2,0,0)):
    if os.environ.get("EN") and txt in ENW: return text3d(ENW[txt],Vector(c),size*0.85,m,rot=rot,font="rubik-la.ttf",ext=0.12)
    return text3d(txt[::-1],Vector(c),size,m,rot=rot,font="rubik-he.ttf",ext=0.12)
def bubble(c,r=2.2,toward=None):
    """thought bubble: a flattened white disc of puffs, facing -y, with two small puffs trailing down to `toward`"""
    c=Vector(c)
    for k in range(9):
        a=k*2*math.pi/9; sph(c+Vector((r*0.82*math.cos(a),0.0,r*0.62*math.sin(a))),r*0.42,WHITE,(1,0.35,1),16)
    sph(c,r*0.85,WHITE,(1.05,0.3,0.8),24)
    if toward is not None:
        t=Vector(toward)
        for i,u in enumerate((0.55,0.78)): sph(c.lerp(t,u),r*(0.18-0.06*i),WHITE,(1,0.5,1),12)
def stop_sign(c,col=(0.75,0.04,0.04),h=6.5,s=1.0,name="sign",pole=True):
    c=Vector(c)
    if pole: cylc(c+Vector((0,0.12,h/2)),0.12*s,h,simple("signpole",(0.6,0.6,0.62),0.35,0.1,metal=1.0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=1.5*s,depth=0.12*s,location=tuple(c+Vector((0,0,h+1.2*s))),rotation=(math.pi/2,0,math.pi/8)); sg=bpy.context.object
    sg.rotation_euler=(math.pi/2,math.pi/8,0); put(sg,simple(name+"paint",col,0.4,0.2))
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=1.38*s,depth=0.14*s,location=tuple(c+Vector((0,0.005,h+1.2*s))),rotation=(math.pi/2,math.pi/8,0)); r_=bpy.context.object; put(r_,WRDW); r_.scale=(1,1,1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=1.28*s,depth=0.16*s,location=tuple(c+Vector((0,0.0,h+1.2*s))),rotation=(math.pi/2,math.pi/8,0)); put(bpy.context.object,simple(name+"paint2",col,0.4,0.2))
    word("עצור",c+Vector((0,-0.12*s,h+1.2*s)),0.75*s,WRDW)
def point_at(rig,side,tgt,tag="pt"):
    """aim one arm straight at a world point"""
    bpy.context.view_layer.update()
    mw=rig.matrix_world; sh=mw@rig.pose.bones['upperarm_'+side].head; d=(Vector(tgt)-sh).normalized()
    inv=mw.inverted(); sc=mw.to_scale()[0]
    el=inv@(sh+d*0.30*sc); hd=inv@(sh+d*0.62*sc)
    arm_to(rig,side,tuple(el),tuple(hd),tag)
def person(name,loc,yaw=0,frame=20,outfit=False,suffix=None):
    PE=human(name,loc,yaw=yaw,s=U,frame=frame,suffix=suffix or name,outfit=outfit); return PE,rig_of(PE)
def kid_head(rig):
    h,up,fw,sd,L=head_frame(rig); return h+up*L*0.4
def key_light(tg,d=14,en=3500):
    aim(light('AREA',(tg[0]+6,tg[1]-d,tg[2]+d*0.8),en,(1.0,0.95,0.88),9),tg)
    aim(light('AREA',(tg[0]-10,tg[1]+6,tg[2]+8),en*0.35,(0.80,0.88,1.0),8),tg)

stage_on()
if SC==1:      # hook: a shiny red apple drops onto our table and settles; camera low at table height
    z=max(0.0,0.9*(1-T/0.35)**2) if T<0.35 else 0.07*abs(math.sin((T-0.35)*14))*math.exp(-(T-0.35)*8)
    apple(Vector((0,0,z)),s=AS,rz=T*0.8)
    key_light(Vector((0,0,0.3)),d=3,en=260)
    C=(Vector((-0.62,-2.3,0.26)).lerp(Vector((-0.34,-1.55,0.30)),e),Vector((0,0,0.27)),45); FST=2.8
elif SC==2:    # the colour only happens in your head: the apple's red flickers, light runs into a big eye and lights up the brain
    if T<0.45:
        u=T/0.45; fl=sm((u-0.35)/0.15)*(1-sm((u-0.7)/0.15))
        apple(Vector((0,0,0)),s=AS,m=AGRN if 0.45<u<0.62 else ARED,rz=0.3)
        key_light(Vector((0,0,0.3)),d=2.4,en=220)
        C=(Vector((-0.26,-1.40,0.46)).lerp(Vector((-0.14,-1.00,0.42)),sm(u)),Vector((0,0,0.32)),50); FST=2.6
    else:
        u=(T-0.45)/0.55
        apple(Vector((-9,0,0)),s=0.45,rz=0.3)
        eye=Vector((0,0,4.0))
        sph(eye,2.2,simple("eyewhite",(0.95,0.94,0.92),0.25,0.1),(1,1,1),48)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.95,depth=0.2,location=tuple(eye+Vector((-2.05,0,0))),rotation=(0,math.pi/2,0)); put(bpy.context.object,simple("eyeiris",(0.25,0.45,0.20),0.3,0.1))
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.42,depth=0.22,location=tuple(eye+Vector((-2.12,0,0))),rotation=(0,math.pi/2,0)); put(bpy.context.object,simple("eyepupil",(0.02,0.02,0.02),0.2,0.0))
        k_=sm(u/0.4)
        for i,dz in enumerate((-0.5,0.0,0.5)):
            p0=Vector((-8.6,0,0.42+dz*0.25)); p1=eye+Vector((-2.2,0,dz*0.4))
            sweep([p0,p0.lerp(p1,k_)],0.05,0,8,False,"ray%d"%i,(simple("rayred",(1,0.1,0.05),0.4,0.0,emit=(1,0.12,0.05),es=4.0),None))
        k2=sm((u-0.35)/0.35)
        if k2>0:
            sweep([eye+Vector((2.1,0,0)),eye+Vector((2.1,0,0)).lerp(Vector((4.0,0,7.2)),k2)],0.07,0,8,False,"nerve",(simple("rayred2",(1,0.1,0.05),0.4,0.0,emit=(1,0.12,0.05),es=3.0),None))
        brain=blob(Vector((4.5,0,8.0)),(2.6,2.0,1.8),simple("brainpink",(0.85,0.55,0.55),0.5,0.4,emit=(1.0,0.15,0.1),es=2.5*sm((u-0.65)/0.3)),seed=4,amp=0.32,freq=3.2)
        key_light(Vector((0,0,4)),d=14,en=2500)
        C=(Vector((-11,-20,8)).lerp(Vector((-9,-16,7.5)),sm(u)),Vector((-1.0,0,5.2)),32); FST=6.0
elif SC==3:    # when you were little: a man points at the apple and says its colour is called red; then red things everywhere
    box("stooltop",(0,-2,3.1),(2.4,2.4,0.3),simple("stoolwood",(0.45,0.28,0.14),0.6,0.5),0.08)
    for dx in (-0.9,0.9):
        for dy in (-0.9,0.9): box("stoolleg",(dx,-2+dy,1.5),(0.25,0.25,3.0),simple("stoolwood",(0.45,0.28,0.14),0.6,0.5),0.04)
    apple(Vector((0,-2,3.25)),s=AS*1.15)
    PM,rm=person("man",(4.2,-2.0,0),yaw=-90,frame=20,suffix="man")
    point_at(rm,'l',Vector((0,-2,3.5)),"ptm")
    PB,rb=person("boy",(-3.6,-2.0,0),yaw=90,frame=24,outfit=True,suffix="kid")
    k_=sm((T-0.42)/0.08)
    if k_>0: word("אדום",Vector((0,-2.2,6.4+0.4*k_)),1.6*k_+0.01,WRD)
    if T>0.6:   # every time you see this colour: more red things pop up, each with the word
        for i,(c_,kind) in enumerate(((Vector((-3.5,-6.5,0)),"tomato"),(Vector((3.0,-6.0,0)),"ball"),(Vector((-0.5,-8.5,0)),"sign"))):
            kk=sm((T-0.62-0.08*i)/0.08)
            if kk<=0: continue
            if kind=="tomato": sph(c_+Vector((0,0,0.7*kk)),0.75*kk,simple("tomatored",(0.70,0.06,0.03),0.3,0.3),(1,1,0.85),24)
            elif kind=="ball": sph(c_+Vector((0,0,0.9*kk)),0.9*kk,simple("ballred",(0.80,0.06,0.05),0.4,0.2),(1,1,1),24)
            else: stop_sign(c_,h=0.6,s=0.55*kk+0.01,name="minisign")
            word("אדום",c_+Vector((0,-0.2,2.6)),0.6*kk+0.01,WRD)
    key_light(Vector((0,0,4)),d=16,en=3500)
    if T<0.6: C=(Vector((-3,-22,8)).lerp(Vector((0.5,-14.5,5.8)),sm(T/0.6)),Vector((0.3,-1,4.4)).lerp(Vector((0,-2,4.3)),sm(T/0.6)),32); FST=5.0
    else:     u=(T-0.6)/0.4; C=(Vector((1,-21,7)).lerp(Vector((-1,-22,8)),sm(u)),Vector((0,-4,2.5)),30); FST=6.0
elif SC==4:    # your friend learned the word the same way, but in her head the colour may look like your green
    PB,rb=person("boy",(-3.5,0,0),yaw=20,frame=24,outfit=True,suffix="kid")
    PG,rg=person("girl",(3.5,0,0),yaw=-20,frame=30,suffix="girl")
    hb=kid_head(rb); hg=kid_head(rg)
    cb=hb+Vector((-1.5,-0.5,3.4)); cg=hg+Vector((1.5,-0.5,3.4))
    bubble(cb,2.2,toward=hb); bubble(cg,2.2,toward=hg)
    apple(cb+Vector((0,-0.9,-0.75)),s=0.55); word("אדום",cb+Vector((0,-0.9,1.0)),0.55,WRD)
    apple(cg+Vector((0,-0.9,-0.75)),s=0.55,m=AGRN); word("אדום",cg+Vector((0,-0.9,1.0)),0.55,WRD)
    k_=sm((T-0.45)/0.15)
    if k_>0: text3d("?",(hb+hg)/2+Vector((0,-1.0,2.6+0.2*math.sin(T*12))),2.2*k_+0.01,QM,font='rubik-la.ttf',ext=0.25)
    key_light(Vector((0,0,6)),d=16,en=3500)
    if T<0.55: C=(Vector((0,-22,8)).lerp(Vector((0,-20,8.5)),sm(T/0.55)),Vector((0,0,7.0)),32); FST=7.0
    else:      u=(T-0.55)/0.45; C=(Vector((5,-10,10)).lerp(Vector((4,-8.5,10.5)),sm(u)),cg+Vector((0,0,-0.2)),35); FST=3.0
elif SC==5:    # you can never climb into someone's head: they look at each other, a glass wall between them, camera from above
    PB,rb=person("boy",(-3.0,0,0),yaw=90,frame=24,outfit=True,suffix="kid")
    PG,rg=person("girl",(3.0,0,0),yaw=-90,frame=30,suffix="girl")
    hb=kid_head(rb); hg=kid_head(rg)
    box("glasswall",(0,0,4.5),(0.12,7,9),simple("glasswallm",(0.85,0.92,0.95),0.05,0.0,trans=0.85),0.02)
    cb=hb+Vector((-1.0,0.5,3.2)); cg=hg+Vector((1.0,0.5,3.2))
    bubble(cb,1.8,toward=hb); bubble(cg,1.8,toward=hg)
    apple(cb+Vector((0,-0.8,-0.65)),s=0.45); apple(cg+Vector((0,-0.8,-0.65)),s=0.45,m=AGRN)
    key_light(Vector((0,0,6)),d=16,en=3500)
    a=math.radians(-65+40*e); C=(Vector((20*math.sin(a),-20*math.cos(a),15)),Vector((0,0,6.0)),32); FST=7.0
elif SC==6:    # both point at a stop sign and say red; in their bubbles one sees red, the other green
    PB,rb=person("boy",(-3.5,-1,0),yaw=-10,frame=24,outfit=True,suffix="kid")
    PG,rg=person("girl",(3.5,-1,0),yaw=10,frame=30,suffix="girl")
    stop_sign(Vector((0,6,0)),h=5.5,s=1.2)
    tgt=Vector((0,6,5.5+1.4))
    k_=sm(T/0.15)
    if k_>0.5: point_at(rb,'l',tgt,"ptb"); point_at(rg,'r',tgt,"ptg")
    hb=kid_head(rb); hg=kid_head(rg)
    cb=hb+Vector((-2.2,-0.5,2.6)); cg=hg+Vector((2.2,-0.5,2.6))
    if T>0.3:
        kk=sm((T-0.3)/0.15)
        bubble(cb,2.0*kk+0.01,toward=hb); bubble(cg,2.0*kk+0.01,toward=hg)
        if kk>0.6:
            stop_sign(cb+Vector((0,-0.8,-1.6)),h=0.0,s=0.75,name="bsign",pole=False)
            stop_sign(cg+Vector((0,-0.8,-1.6)),col=(0.20,0.62,0.10),h=0.0,s=0.75,name="gsign",pole=False)
    key_light(Vector((0,2,6)),d=18,en=4000)
    if T<0.55: C=(Vector((0,-20,6)).lerp(Vector((0,-18,7)),sm(T/0.55)),Vector((0,2,6)),30); FST=7.0
    else:      u=(T-0.55)/0.45; C=(Vector((0,-24,12)).lerp(Vector((0,-22,11.5)),sm(u)),Vector((0,0,9.5)),32); FST=6.0
if os.environ.get('CHK'): exec(open(os.environ['CHK']).read())
finish()
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.05; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.05"))
S.cycles.volume_step_rate=float(os.environ.get("VSR","4")); S.cycles.volume_max_steps=64; S.cycles.volume_bounces=0
S.view_settings.exposure=float(os.environ.get("EXP","-0.55"))     # toast sets read too dim at -1.0
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else: bpy.ops.render.render(write_still=True); post()
