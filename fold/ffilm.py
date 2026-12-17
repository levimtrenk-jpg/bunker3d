# Fold a sheet of paper 42 times and it reaches the Moon (line A, adapted from the viral short, 15.12).
# Desk/room/city shots: 1 unit = 10 cm. Space shots use their own scale. SCN picks the shot, CT (0..1) its time.
#  1 hook: an A4 sheet on a desk folds itself in half, then again        2 the stack at 7 folds next to a notebook
#  3 10 folds next to a coffee mug                                          4 14 folds: as tall as a person (wooden mannequin)
#  5 20 folds: a paper tower beside a 30-storey block                     6 23 folds: taller than the tallest tower in the desert city
#  7 32 folds: passing the space station, an astronaut toy turns his head  8 42 folds: the tip touches the Moon, dust puffs up
#  9 51 folds: past the Sun                                               10 103 folds: longer than the whole visible universe
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Euler, Quaternion, noise
here=os.path.dirname(os.path.abspath(__file__))
_h=open(os.path.join(here,'..','hummus','hfilm.py')).read()
_h=_h.replace("here=os.path.dirname(os.path.abspath(__file__))","here=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hummus')")
exec(_h[:_h.index("\nif SC==1:")])
here=os.path.dirname(os.path.abspath(__file__))
_d=open(os.path.join(here,'..','dig','dfilm.py')).read()
_pl=_d[_d.index("# ============================ the planet"):_d.index("CRUSTCUT=")]
_pl=_pl.replace('os.path.join(here,"assets"','os.path.join(here,"..","dig","assets"')
exec(_pl)
for _n in ("sunmat","corona"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_d,re.S|re.M).group(0))
GLOSS_OK=GLOSS_OK+("star","galaxy","visor","moon","corona","sunsurf","atm","clouds")
T=CT; SC=SCN; C=None; FST=float(os.environ.get("FST","3.0"))

# ============================ paper ============================
def paper_mat(name="paper"):
    """office paper: off-white, fine fibres, faint grain, matte"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,8.0,1.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    f=N(nt,"ShaderNodeTexNoise",Scale=420.0,Detail=6.0,Roughness=0.7); L(nt,mp.outputs[0],f.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=30.0,Detail=4.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.3,(0.74,0.74,0.72)),(0.7,(0.84,0.84,0.82))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.8; b.inputs["Subsurface Weight"].default_value=0.15; b.inputs["Subsurface Scale"].default_value=0.002
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.0015); L(nt,f.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
PAPER2=paper_mat()
def edge_mat(name,layers_per_unit):
    """the side of a folded stack: many thin sheets, slightly uneven, with darker gaps"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexWave",Scale=layers_per_unit,Distortion=0.6,Detail=2.0); w.bands_direction='Z'; L(nt,tc.outputs["Object"],w.inputs["Vector"])
    cr=ramp(nt,[(0.0,(0.42,0.41,0.39)),(0.25,(0.80,0.80,0.78)),(1.0,(0.84,0.84,0.82))]); L(nt,w.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.85
    bm=N(nt,"ShaderNodeBump",Strength=0.5,Distance=0.002); L(nt,w.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def stack(base,h,w,d,bands=300.0,name="stack"):
    if h<50: w=max(w,h/16); d=max(d,h/22)      # desk/room scale only: keep the stack readable
    """a folded block of paper: white top with a crease, sheet lines on the sides, soft rounded fold edges"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
    for v in bm.verts: v.co=Vector((v.co.x*w,v.co.y*d,(v.co.z+0.5)*h))
    for f in bm.faces: f.material_index=0 if abs(f.normal.z)>0.5 else 1
    o=from_bm(bm,name,[PAPER2,edge_mat(name+"edge",bands)],False); o.location=base
    bv=o.modifiers.new("bv","BEVEL"); bv.width=min(w,d,h)*0.06; bv.segments=4; bv.limit_method='ANGLE'
    return o
def fold_sheet(W_,H_,a1,a2,r=0.012,loc=(0,0,0),n=60):
    """A4 sheet that folds over itself: first the far half over the near half (crease along x), then the right half over the left"""
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=n,y_segments=int(n*H_/W_),size=0.5)
    def roll(s,a):     # point at arc length s along a sheet bent by angle a with crease radius r: (along, up)
        if s<r*a: return r*math.sin(s/r), r*(1-math.cos(s/r))
        ex,ez=r*math.sin(a),r*(1-math.cos(a)); return ex+math.cos(a)*(s-r*a), ez+math.sin(a)*(s-r*a)
    for v in bm.verts:
        x=v.co.x*W_; y=v.co.y*H_; z=0.0
        if y>0: y,z=roll(y,a1)
        if x>0:
            s_=x; ax,az=roll(s_,a2)
            # bending the already-folded double layer: its height adds to the radius
            x=ax*(1+z/(r*4+1e-6)*0.0); z=az+z*math.cos(min(a2,math.pi))
        v.co=Vector((x,y,z))
    for f in bm.faces: f.smooth=True
    o=from_bm(bm,"sheet",[PAPER2]); o.location=loc
    sd=o.modifiers.new("t","SOLIDIFY"); sd.thickness=0.0012; sd.offset=0
    return o
def desk():
    """a wooden desk with a few everyday things (pencil, eraser, a mug) out of focus"""
    box("desk",(0,0,-0.2),(30,20,0.4),WOOD,0.05)
    box("wall",(0,9.0,8),(30,0.4,16),simple("wallp",(0.55,0.52,0.47),0.85,0.3,40),0.0)
    sweep([Vector((-4.2,2.6,0.04)),Vector((-1.6,3.2,0.04))],0.04,0,8,False,"pencil",(simple("pencilb",(0.80,0.55,0.08),0.5,0.2),None))
    bpy.ops.mesh.primitive_cone_add(radius1=0.04,radius2=0.0,depth=0.14,location=(-1.53,3.22,0.04),rotation=(0,math.pi/2,math.atan2(0.6,2.6))); put(smooth(bpy.context.object),WOOD)
    box("eraser",(3.6,3.4,0.07),(0.55,0.25,0.14),simple("eraser",(0.78,0.36,0.34),0.7,0.3),0.03,rot=(0,0,0.4))
    lathe("lamp",[(0.0,0.0),(0.9,0.0),(0.9,0.08),(0.12,0.12),(0.08,4.0),(0.0,4.0)],simple("lampm",(0.10,0.10,0.11),0.35,0.1,metal=0.8),loc=(5.5,6.0,0.0))
def mug(loc,s=1.0):
    lathe("mug",[(0.0,0.0),(0.42*s,0.0),(0.45*s,0.05*s),(0.45*s,1.0*s),(0.40*s,1.0*s),(0.40*s,0.08*s),(0.0,0.08*s)],CERAM,loc=loc,seg=64)
    sweep([Vector(loc)+Vector((0.44*s,0,0.8*s)),Vector(loc)+Vector((0.75*s,0,0.6*s)),Vector(loc)+Vector((0.44*s,0,0.25*s))],0.05*s,0,10,False,"mugh",(CERAM,None))
def notebook(loc,rz=0.0):
    o=box("nbcover",loc,(2.1,2.97,0.13),simple("nbcov",(0.10,0.22,0.48),0.6,0.4,40),0.01,rot=(0,0,rz))
    box("nbpages",(loc[0],loc[1],loc[2]),(2.05,2.92,0.12),PAPER2,0.0,rot=(0,0,rz))
    for k in range(24):     # spiral binding along the left edge
        a=(k-11.5)*0.12; c=Vector(loc)+Vector((-1.06*math.cos(rz)-a*math.sin(rz),-1.06*math.sin(rz)+a*math.cos(rz),0))
        bm=bmesh.new(); tube_bm(bm,[c+Vector((0,0,-0.08)),c+Vector((-0.06,0,0)),c+Vector((0,0,0.08))],0.008,6); from_bm(bm,"spiral",[simple("spiralm",(0.6,0.6,0.62),0.3,0.1,metal=1.0)])
def mannequin(base,h=17.5,pose=0.0):
    """a wooden artist's mannequin (toy-like person), standing; pose 0..1 turns the head up toward the stack"""
    s=h/17.5; B=Vector(base); WD=wood_mat("mannequin",(0.30,0.17,0.07),(0.58,0.38,0.18),(0.74,0.52,0.28))
    def seg_(a,b,r): sweep([B+Vector(a)*s,B+Vector(b)*s],r*s,0,16,True,"limb",(WD,None))
    def ball(p,r,sc=(1,1,1)): sph(tuple(B+Vector(p)*s),r*s,WD,sc,24)
    for sg in (1,-1):
        seg_((0.9*sg,0,0.5),(0.9*sg,0,4.3),0.42); ball((0.9*sg,0,4.5),0.42); seg_((0.9*sg,0,4.6),(0.9*sg,0,8.4),0.5)    # legs
        ball((0.9*sg,-0.4,0.25),0.4,(1,1.8,0.6)); ball((0.9*sg,0,8.6),0.5)
        seg_((2.0*sg,0,13.3),(2.4*sg,-0.3,10.6),0.33); ball((2.4*sg,-0.3,10.4),0.33); seg_((2.4*sg,-0.3,10.3),(2.5*sg,-0.6,7.9),0.28); ball((2.5*sg,-0.6,7.6),0.32,(1,0.7,1.4))
    ball((0,0,9.4),1.25,(1.2,0.8,0.7)); ball((0,0,12.0),1.5,(1.3,0.85,1.2)); seg_((0,0,10.0),(0,0,11.0),0.7)
    ball((0,0,13.9),0.35); hd=sph(tuple(B+Vector((0,0,15.6))*s),1.25*s,WD,(0.9,0.95,1.25),32); hd.rotation_euler=(math.radians(-25*pose),0,0)

# ============================ space ============================
def moon_mat():
    m,nt,b=NM("moon"); tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=6.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    v2=N(nt,"ShaderNodeTexVoronoi",Scale=22.0); L(nt,tc.outputs["Object"],v2.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.0,Detail=10.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.3,(0.20,0.20,0.20)),(0.55,(0.42,0.41,0.40)),(0.8,(0.58,0.57,0.55))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    rim=ramp(nt,[(0.0,(1,1,1)),(0.25,(0,0,0))]); L(nt,v.outputs["Distance"],rim.inputs["Fac"])
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',v.outputs["Distance"],vb=1.0),math_(nt,'ADD',math_(nt,'MULTIPLY',v2.outputs["Distance"],vb=0.5),math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.4)))
    bm=N(nt,"ShaderNodeBump",Strength=0.9,Distance=0.08); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); b.inputs["Roughness"].default_value=0.95
    return m
def starfield(n=900,R=900,seed=2):
    SP=simple("star",(1,1,1),0.5,0.0,emit=(1,0.97,0.92),es=8.0); rr=random.Random(seed); bm=bmesh.new()
    for k in range(n):
        d=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized(); g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.3,1.2)*R/600)
        for v in g["verts"]: v.co+=d*R
    from_bm(bm,"stars",[SP])
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.002,0.003,0.008,1); W.node_tree.nodes["Background"].inputs[1].default_value=1.0
def galaxy(c,R,seed,tilt):
    """spiral galaxy: a warm yellow bulge, blue-white arms with pink star-forming knots and dark dust lanes, a soft glow disc"""
    rr=random.Random(seed); bms=[bmesh.new() for _ in range(4)]   # 0 warm inner, 1 blue arms, 2 pink knots, 3 dust (not glowing)
    for i in range(6000):
        arm=i%2; t=rr.random()**0.7; th=arm*math.pi+t*4.2; r=R*t
        dust=rr.random()<0.18; ph=th+(0.12 if dust else 0.0)
        p=Vector((r*math.cos(ph)+rr.gauss(0,R*0.05),r*math.sin(ph)+rr.gauss(0,R*0.05),rr.gauss(0,R*0.02)))
        k=3 if dust else (0 if t<0.32 else (2 if rr.random()<0.12 else 1))
        g=bmesh.ops.create_icosphere(bms[k],subdivisions=1,radius=R*rr.uniform(0.002,0.006)*(1.6 if k==3 else 1.0))
        for v in g["verts"]: v.co+=p
    ms=[simple("galaxyw",(1,0.8,0.5),0.5,0.0,emit=(1.0,0.72,0.38),es=1.6),simple("galaxyb",(0.5,0.62,1),0.5,0.0,emit=(0.42,0.58,1.0),es=1.3),
        simple("galaxyp",(1,0.5,0.7),0.5,0.0,emit=(1.0,0.35,0.6),es=2.0),simple("galaxydust",(0.12,0.07,0.04),0.9,0.3)]
    obs=[from_bm(b_,"galaxypart",[m_]) for b_,m_ in zip(bms,ms)]
    core=sph((0,0,0),R*0.12,simple("galaxyc",(1,0.85,0.55),0.5,0.0,emit=(1.0,0.78,0.45),es=4.0),(1,1,0.45),24)
    for m_ in ms[:3]+[core.active_material]:     # glowing parts: dark base so the scene light can't wash them pale, colour comes only from the glow
        bs=m_.node_tree.nodes.get("Principled BSDF")
        if bs: bs.inputs["Base Color"].default_value=(0.01,0.01,0.012,1)
    for o in obs+[core]: o.location=c; o.rotation_euler=tilt
def iss(c,s=1.0,rz=0.0):
    """space station: a long truss, 8 dark-blue solar wings with gold frames, white modules and radiators"""
    E=bpy.data.objects.new("iss",None); link(E); E.location=c; E.rotation_euler=(0,0,rz)
    TR=simple("truss",(0.62,0.62,0.64),0.45,0.3,metal=0.6); MOD=simple("module",(0.78,0.78,0.76),0.55,0.3,60)
    SOL=simple("solar",(0.04,0.07,0.20),0.25,0.2,metal=0.3); GOLD=simple("goldf",(0.75,0.55,0.18),0.3,0.1,metal=1.0)
    parts=[box("truss",(0,0,0),(10*s,0.35*s,0.35*s),TR,0.02)]
    for sg in (1,-1):
        for k in (1,2):
            for up in (1,-1):
                x=sg*(3.0+1.3*k)*s; parts.append(box("wing",(x,0,up*2.4*s),(1.0*s,0.04*s,4.0*s),SOL,0.01)); parts.append(box("wingf",(x,0.03*s,up*2.4*s),(1.06*s,0.02*s,4.06*s),GOLD,0.005))
    for k,(x,y) in enumerate(((0,0.6),(0,1.8),(0,-0.6),(0.9,0.6))):
        o=sweep([Vector((x*s,y*s,0)),Vector((x*s,y*s+1.1*s,0))],0.45*s,0,24,False,"mod%d"%k,(MOD,None)); parts.append(o)
    for sg in (1,-1): parts.append(box("rad",(sg*1.6*s,-1.2*s,0),(0.9*s,1.6*s,0.03*s),MOD,0.01))
    for o in parts: o.parent=E
    return E
def astronaut(c,s=1.0,turn=0.0):
    """a toy astronaut: chunky white suit, backpack, round helmet with a gold visor; turn 0..1 turns the head"""
    E=bpy.data.objects.new("astro",None); link(E); E.location=c
    SUIT=simple("suit",(0.80,0.80,0.78),0.7,0.5,80); VIS=simple("visor",(0.9,0.62,0.18),0.06,0.0,metal=1.0)
    ps=[sph((0,0,0),0.9*s,SUIT,(1.0,0.75,1.1),32),box("pack",(0,0.75*s,0.1*s),(1.3*s,0.6*s,1.6*s),SUIT,0.15*s)]
    for sg in (1,-1):
        ps.append(sweep([Vector((sg*0.9*s,0,0.4*s)),Vector((sg*1.4*s,-0.3*s,-0.3*s)),Vector((sg*1.5*s,-0.4*s,-0.9*s))],0.32*s,0,16,True,"arm",(SUIT,None)))
        ps.append(sweep([Vector((sg*0.4*s,0,-0.8*s)),Vector((sg*0.5*s,-0.2*s,-1.7*s)),Vector((sg*0.5*s,0,-2.4*s))],0.36*s,0,16,True,"leg",(SUIT,None)))
    H=bpy.data.objects.new("head",None); link(H); H.parent=E; H.location=(0,0,1.25*s); H.rotation_euler=(0,0,math.radians(-70*turn)+0.0)
    hs=sph((0,0,0),0.72*s,SUIT,(1,1,1),40); hs.parent=H
    v=sph((0,-0.32*s,0.02*s),0.56*s,VIS,(1.0,0.6,0.75),40); v.parent=H
    for o in ps: o.parent=E
    return E

# ============================ SCENES (final script 15.12: 14 = a person, 23 = tallest tower, 42 = the Moon, 103 = edge of the universe) ============================
#  1 hook: an A4 sheet hovers over a blue blueprint grid, turns and folds in half   2 14 folds: a figure beside a paper column as tall as he is
#  3 the sheet folds again (other angle)          4 the sheet folds a third time (top angle)   6 23 folds: beside the tallest tower, camera rises
#  7 42 folds: riding up the strip out of the atmosphere   8 the strip touches the Moon from below   9 103 folds: Jupiter and Saturn rush past
# 10 the strip vanishes into a nebula among galaxies
SKYD=[(0.0,(0.85,0.88,0.92)),(0.2,(0.62,0.76,0.95)),(1.0,(0.20,0.40,0.85))]
BLUE=[(0.0,(0.10,0.30,0.70)),(0.3,(0.06,0.20,0.55)),(1.0,(0.02,0.08,0.28))]
def grid_mat(name="gridfloor",cell=2.0):
    """blueprint floor: deep blue, thin light-blue grid lines every `cell` units, a fainter sub-grid, slight gloss"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    def lines(sc,mort):
        br=N(nt,"ShaderNodeTexBrick",Scale=1.0/sc); br.offset=0.0; br.squash=1.0
        br.inputs["Brick Width"].default_value=1.0; br.inputs["Row Height"].default_value=1.0; br.inputs["Mortar Size"].default_value=mort; br.inputs["Mortar Smooth"].default_value=0.3
        br.inputs["Color1"].default_value=(0,0,0,1); br.inputs["Color2"].default_value=(0,0,0,1); br.inputs["Mortar"].default_value=(1,1,1,1)
        L(nt,tc.outputs["Object"],br.inputs["Vector"]); return br.outputs["Color"]
    g1=lines(cell,0.025); g2=lines(cell/5,0.03)
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='LIGHTEN'); mx.inputs[0].default_value=1.0
    sc=math_(nt,'MULTIPLY',N(nt,"ShaderNodeRGBToBW").outputs[0],vb=1.0)
    bw1=N(nt,"ShaderNodeRGBToBW"); L(nt,g1,bw1.inputs[0]); bw2=N(nt,"ShaderNodeRGBToBW"); L(nt,g2,bw2.inputs[0])
    f=math_(nt,'MAXIMUM',bw1.outputs[0],math_(nt,'MULTIPLY',bw2.outputs[0],vb=0.35))
    n=N(nt,"ShaderNodeTexNoise",Scale=0.05,Detail=3.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    base=ramp(nt,[(0.3,(0.025,0.10,0.33)),(0.7,(0.035,0.13,0.40))]); L(nt,n.outputs["Fac"],base.inputs["Fac"])
    mm=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,f,mm.inputs[0]); L(nt,base.outputs["Color"],mm.inputs[6]); mm.inputs[7].default_value=(0.42,0.66,0.95,1)
    L(nt,mm.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.45
    return m
def grid_studio(cell=2.0):
    """endless blue blueprint floor fading into a blue haze; dust specks in the air"""
    sky_grad(BLUE,0.9,900); W.node_tree.nodes["Background"].inputs[0].default_value=(0.06,0.20,0.50,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.6
    bpy.ops.mesh.primitive_plane_add(size=1700,location=(0,0,0)); fl=bpy.context.object; fl.name="gridfloor"; put(fl,grid_mat("gridfloor",cell))
    rr=random.Random(9); bm=bmesh.new()
    for i in range(160):
        g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.006,0.018))
        p=Vector((rr.uniform(-8,8),rr.uniform(-6,14),rr.uniform(0.2,9)))
        for v in g["verts"]: v.co+=p
    from_bm(bm,"dust",[simple("dustspeck",(0.7,0.8,0.9),0.6,0.0)])
def jupiter_mat():
    m,nt,b=NM("jupiter"); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=8.0,Roughness=0.6); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    w=N(nt,"ShaderNodeTexWave",Scale=1.6,Distortion=6.0,Detail=6.0,**{"Detail Scale":2.0}); w.bands_direction='Z'; L(nt,tc.outputs["Object"],w.inputs["Vector"])
    cr=ramp(nt,[(0.0,(0.42,0.22,0.10)),(0.3,(0.80,0.58,0.36)),(0.5,(0.92,0.84,0.70)),(0.7,(0.66,0.40,0.22)),(1.0,(0.86,0.76,0.62))]); L(nt,w.outputs["Fac"],cr.inputs["Fac"])
    L(nt,cr.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.8; return m
def saturn(c,R):
    m,nt,b=NM("saturnb"); tc=N(nt,"ShaderNodeTexCoord"); w=N(nt,"ShaderNodeTexWave",Scale=1.2,Distortion=1.5,Detail=3.0); w.bands_direction='Z'
    L(nt,tc.outputs["Object"],w.inputs["Vector"]); cr=ramp(nt,[(0.0,(0.70,0.58,0.36)),(0.5,(0.88,0.80,0.60)),(1.0,(0.76,0.64,0.42))]); L(nt,w.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    s=sph(c,R,m,(1,1,0.92),96)
    rm,nt2,b2=NM("saturnring"); tc2=N(nt2,"ShaderNodeTexCoord"); gr=N(nt2,"ShaderNodeTexGradient"); gr.gradient_type='SPHERICAL'; L(nt2,tc2.outputs["Object"],gr.inputs["Vector"])
    w2=N(nt2,"ShaderNodeTexWave",Scale=9.0,Distortion=0.5); w2.wave_type='RINGS'; L(nt2,tc2.outputs["Object"],w2.inputs["Vector"])
    cr2=ramp(nt2,[(0.0,(0.35,0.30,0.22)),(0.5,(0.85,0.76,0.58)),(1.0,(0.60,0.52,0.38))]); L(nt2,w2.outputs["Fac"],cr2.inputs["Fac"]); L(nt2,cr2.outputs["Color"],b2.inputs["Base Color"])
    b2.inputs["Roughness"].default_value=0.9
    bm=bmesh.new(); n=180
    for k in range(n):
        a0=2*math.pi*k/n; a1=2*math.pi*(k+1)/n
        vs=[bm.verts.new((R*r_*math.cos(a),R*r_*math.sin(a),0)) for r_,a in ((1.25,a0),(2.3,a0),(2.3,a1),(1.25,a1))]
        bm.faces.new(vs)
    r=from_bm(bm,"saturnring",[rm]); r.location=c; r.rotation_euler=(math.radians(64),math.radians(12),0)
    return s
def nebula(c,R,seed):
    """glowing gas cloud: a few noisy volume blobs, pink and blue"""
    rr=random.Random(seed)
    for k,(col,ec) in enumerate((((1.0,0.35,0.65),(1.0,0.30,0.60)),((0.35,0.55,1.0),(0.30,0.50,1.0)),((1.0,0.55,0.35),(1.0,0.5,0.3)))):
        m,nt,_=NM("galaxyneb%d"%k); out=nt.nodes["Material Output"]
        for nd in list(nt.nodes):
            if nd.type=='BSDF_PRINCIPLED': nt.nodes.remove(nd)
        pv=N(nt,"ShaderNodeVolumePrincipled"); tc=N(nt,"ShaderNodeTexCoord"); no=N(nt,"ShaderNodeTexNoise",Scale=1.6/R*3,Detail=6.0)
        L(nt,tc.outputs["Object"],no.inputs["Vector"]); gr=N(nt,"ShaderNodeTexGradient"); gr.gradient_type='SPHERICAL'
        mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/R,)*3; L(nt,tc.outputs["Object"],mp.inputs["Vector"]); L(nt,mp.outputs[0],gr.inputs["Vector"])
        d=math_(nt,'MULTIPLY',math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',no.outputs["Fac"],vb=0.45),vb=0.0),gr.outputs["Fac"])
        L(nt,math_(nt,'MULTIPLY',d,vb=0.25/R),pv.inputs["Density"]); pv.inputs["Color"].default_value=(*col,1)
        L(nt,math_(nt,'MULTIPLY',d,vb=3.0),pv.inputs["Emission Strength"]); pv.inputs["Emission Color"].default_value=(*ec,1)
        L(nt,pv.outputs[0],out.inputs["Volume"])
        o=sph((c[0]+rr.uniform(-R,R)*0.5,c[1]+rr.uniform(-R,R)*0.3,c[2]+rr.uniform(-R,R)*0.5),R*rr.uniform(0.7,1.0),m,(1.3,1.0,0.8),24)
        o.visible_shadow=False

def milkyway(R=900,seed=5,n=6000,tilt=(0.5,0.2,0.3)):
    """a dense band of tiny stars and soft coloured gas around a great circle, so space never reads as an empty black card"""
    rr=random.Random(seed); bm=bmesh.new(); q=Euler(tilt).to_matrix()
    for k in range(n):
        a=rr.uniform(0,6.283); w=rr.gauss(0,0.10)
        d=q@Vector((math.cos(a),math.sin(a),w)).normalized(); g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.15,0.55)*R/600)
        for v in g["verts"]: v.co+=d*R
    from_bm(bm,"starsband",[simple("starband",(1,1,1),0.5,0.0,emit=(0.95,0.92,1.0),es=4.0)])
    for k in range(14):       # glowing gas patches along the band
        a=rr.uniform(0,6.283); d=q@Vector((math.cos(a),math.sin(a),rr.gauss(0,0.05))).normalized()
        col=[(0.9,0.35,0.6),(0.35,0.5,1.0),(1.0,0.6,0.35),(0.6,0.4,1.0)][k%4]
        m,nt,b=NM("galaxygas%d"%k); out=nt.nodes["Material Output"]
        for nd in list(nt.nodes):
            if nd.type=='BSDF_PRINCIPLED': nt.nodes.remove(nd)
        tc=N(nt,"ShaderNodeTexCoord"); no=N(nt,"ShaderNodeTexNoise",Scale=2.5,Detail=8.0,Roughness=0.65); L(nt,tc.outputs["Generated"],no.inputs["Vector"])
        gr=N(nt,"ShaderNodeTexGradient"); gr.gradient_type='SPHERICAL'; mp=N(nt,"ShaderNodeMapping"); mp.inputs["Location"].default_value=(-1,-1,0); mp.inputs["Scale"].default_value=(2,2,2)
        L(nt,tc.outputs["Generated"],mp.inputs["Vector"]); L(nt,mp.outputs[0],gr.inputs["Vector"])
        al=math_(nt,'MULTIPLY',math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',no.outputs["Fac"],vb=0.42),vb=0.0),gr.outputs["Fac"])
        em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(*col,1); L(nt,math_(nt,'MULTIPLY',al,vb=9.0),em.inputs["Strength"])
        tr=N(nt,"ShaderNodeBsdfTransparent"); ad=N(nt,"ShaderNodeAddShader"); L(nt,tr.outputs[0],ad.inputs[0]); L(nt,em.outputs[0],ad.inputs[1]); L(nt,ad.outputs[0],out.inputs["Surface"])
        bpy.ops.mesh.primitive_plane_add(size=R*rr.uniform(0.35,0.6),location=tuple(d*R*0.97)); o=bpy.context.object; o.data.materials.append(m)
        o.rotation_euler=(-d).to_track_quat('Z','Y').to_euler(); o.visible_shadow=False
def atmosphere(c,R):
    """thin blue rim of air around the Earth"""
    m,nt,b=NM("skyatm"); out=nt.nodes["Material Output"]
    for nd in list(nt.nodes):
        if nd.type=='BSDF_PRINCIPLED': nt.nodes.remove(nd)
    lw=N(nt,"ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.25
    em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(0.35,0.6,1.0,1); L(nt,math_(nt,'MULTIPLY',math_(nt,'POWER',lw.outputs["Facing"],vb=3.0),vb=3.5),em.inputs["Strength"])
    tr=N(nt,"ShaderNodeBsdfTransparent"); ad=N(nt,"ShaderNodeAddShader"); L(nt,tr.outputs[0],ad.inputs[0]); L(nt,em.outputs[0],ad.inputs[1]); L(nt,ad.outputs[0],out.inputs["Surface"])
    o=sph(c,R*1.025,m,(1,1,1),96); o.visible_shadow=False; return o
def column(base,h,w=0.9,d=0.7,bands=6,name="strip"):
    """the folded strip in space: not a clean beam but a long paper block, slightly wavy along its length,
    crumpled faces, torn sheet edges and loose sheets flapping off it here and there"""
    bm=bmesh.new(); n=max(24,int(min(400,h/(w*2)))); rr=random.Random(len(name)+int(h))
    rings=[]
    for k in range(n+1):
        z=h*k/n; wv=Vector((0.25*w*math.sin(z/(w*9)+0.7),0.2*d*math.sin(z/(w*13)),0))
        ring=[]
        for (x,y) in ((-0.5,-0.5),(0.5,-0.5),(0.5,0.5),(-0.5,0.5)):
            j=Vector((rr.uniform(-0.04,0.04)*w,rr.uniform(-0.04,0.04)*d,0))
            ring.append(bm.verts.new(Vector((x*w,y*d,z))+wv+j))
        rings.append(ring)
    for k in range(n):
        for c in range(4):
            f=bm.faces.new((rings[k][c],rings[k][(c+1)%4],rings[k+1][(c+1)%4],rings[k+1][c])); f.material_index=0 if c%2==0 else 1
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    o=from_bm(bm,name,[PAPER2,edge_mat(name+"edge",max(bands,40.0/w))],False); o.location=base
    bv=o.modifiers.new("bv","BEVEL"); bv.width=min(w,d)*0.05; bv.segments=2; bv.limit_method='ANGLE'
    bmL=bmesh.new()
    for i in range(int(min(60,h/(w*8)))):     # loose sheets peeling off the sides, bent in the airflow
        z=rr.uniform(0.05,0.95)*h; sg=rr.choice((-1,1)); L_=w*rr.uniform(0.6,1.4); row=[]
        for j in range(6):
            a=j/5; x=sg*(0.5*w+L_*a); zz=z+L_*0.6*a*a; y0=-0.5*d+0.02
            row.append((bmL.verts.new((x,y0,zz)),bmL.verts.new((x,y0+d*0.96,zz+0.05*w*math.sin(a*3)))))
        for j in range(5): bmL.faces.new((row[j][0],row[j+1][0],row[j+1][1],row[j][1]))
    if len(bmL.verts): ls=from_bm(bmL,name+"loose",[PAPER2],True); ls.location=base
    return o

TABLE_SC=(1,2,3,4,6)
if SC in TABLE_SC:
    exec(open(os.path.join(here,"..","common","stage.py")).read())
def stage_on(sun_dir=None):
    """the channel's signature set: the giant wooden table on the pine-green studio (stage lights toned down, our camera-relative rig on top)"""
    _l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
    build_stage(W,S,mat,put,light)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.35'))
def table_props(rr):
    mug((-16,9,0),3.2); 
    for k in range(3):   # a few loose sheets of paper on the table
        box("loosesheet",(rr.uniform(10,22),rr.uniform(4,12),0.02+0.01*k),(6.3,8.9,0.02),PAPER2,0.0,rot=(0,0,rr.uniform(-0.6,0.6)))
    sweep([Vector((-8,-6,0.35)),Vector((-1,-9,0.35))],0.35,0,8,False,"pencil2",(simple("pencilr",(0.75,0.12,0.08),0.4,0.2),None))

if SC in (1,3,4):    # the A4 sheet (x3 scale: 1 unit = 3.3 cm) turns and folds in the air above the table
    stage_on(); counter_light(); rr=random.Random(2); table_props(rr)
    sp=sm(T); Z0=9.0
    if SC==1:   # hook: the far half folds over
        a1=math.pi*sm((T-0.15)/0.7); a2=0.0; rz=0.6-1.0*sp; C=(Vector((0.0,-27.0,17.0)).lerp(Vector((2.5,-21.0,14.0)),sp),Vector((0,0,Z0)),40)
    elif SC==3: # second fold: right half over
        a1=math.pi; a2=math.pi*sm((T-0.1)/0.7); rz=-0.4+0.8*sp; C=(Vector((-12.0,-15.0,8.0+3*sp)),Vector((0,0,Z0)),42)
    else:       # third fold, seen from above
        a1=math.pi; a2=math.pi*sm((T-0.05)/0.6); rz=1.2-0.9*sp; C=(Vector((4.0,-9.0,26.0-4*sp)),Vector((0,0,Z0)),38)
    sh=fold_sheet(6.3,8.91,a1,a2,0.036,(0,0,0)); sh.scale=(1,1,1); sh.location=(0,0,Z0+0.4*math.sin(T*3.0)); sh.rotation_euler=(math.radians(18),math.radians(-8),rz)
    sh.modifiers["t"].thickness=0.0035
    FST=5.6

elif SC==2:     # 14 folds = 1.64 m: as tall as a man, both standing on the table (1 m = 8 units)
    stage_on(); counter_light(); rr=random.Random(4); table_props(rr)
    HL=os.path.join(here,'..','humans','lib')
    if os.path.exists(os.path.join(HL,'man.blend')):      # the real man from the humans library, looking at the column, surprised
        import sys; sys.path.insert(0,os.path.join(here,'..','humans')); import hload, hmotion
        rig=hload.load_character("man",lib=HL,location=(0,0,0),yaw=float(os.environ.get("MYAW","55")),scale=1.0)
        hmotion.apply_bvh(rig,os.path.join(here,'..','humans','mocap','79_73.bvh'),frame_start=1,src_start=250,src_end=250+4*120,in_place=True)
        S.frame_set(1+int(T*(3.0*30)))
        PE=bpy.data.objects.new("manroot",None); link(PE); PE.location=(-3.0,-2.0,0); PE.scale=(8,8,8)
        for o in list(rig.users_collection[0].objects):
            if o.parent is None: o.parent=PE
    else: mannequin((-3.2,-2.0,0),14.0,sm((T-0.25)/0.5))
    column((2.0,-2.0,0),13.1,0.9,0.65,48,"stack14")
    e=sm(T); C=(Vector((1.0+1.5*e,-36+5*e,8.0)),Vector((0,-2.0,7.0)),30); FST=9.0

elif SC==6:     # 23 folds = 839 m: a model desert city on the table, the paper strip beside the 828 m tower (1 unit = 40 m)
    rr=random.Random(3); K=1/40.0; built=[]
    def tower(x,y,w,d,h,col):
        m_,nt,b_=NM("bld%d"%rr.randrange(99999)); tc=N(nt,"ShaderNodeTexCoord"); br=N(nt,"ShaderNodeTexBrick",Scale=0.32)
        br.inputs["Color1"].default_value=(*col,1); br.inputs["Color2"].default_value=(*(c*0.9 for c in col),1); br.inputs["Mortar"].default_value=(0.04,0.06,0.09,1)
        br.inputs["Mortar Size"].default_value=0.12; br.inputs["Brick Width"].default_value=1.0; br.inputs["Row Height"].default_value=0.6; br.offset=0.0
        L(nt,tc.outputs["Object"],br.inputs["Vector"]); L(nt,br.outputs["Color"],b_.inputs["Base Color"]); b_.inputs["Roughness"].default_value=0.6
        return box("bld",(x,y,h/2),(w,d,h),m_,0.3)
    bm=bmesh.new()
    for k in range(9):      # stepped Y-shaped tower: three wings that shrink with height, then a spire
        h0=k*80.0; r_=34*(1-k/9)**0.8+4
        for wa in (0,120,240):
            g=bmesh.ops.create_cube(bm,size=1.0)
            for v in g["verts"]:
                v.co=Vector((v.co.x*r_*1.4,v.co.y*r_*0.42,(v.co.z+0.5)*80))
                v.co.rotate(Euler((0,0,math.radians(wa)))); v.co+=Vector((math.cos(math.radians(wa))*r_*0.5,math.sin(math.radians(wa))*r_*0.5,h0))
    g=bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=4,radius2=0.3,depth=110)
    for v in g["verts"]: v.co+=Vector((0,0,9*80+55))
    gm,nt,gb=NM("towerglass"); tc=N(nt,"ShaderNodeTexCoord"); br=N(nt,"ShaderNodeTexBrick",Scale=0.25); br.offset=0.0
    br.inputs["Color1"].default_value=(0.30,0.42,0.52,1); br.inputs["Color2"].default_value=(0.24,0.34,0.44,1); br.inputs["Mortar"].default_value=(0.70,0.72,0.74,1); br.inputs["Mortar Size"].default_value=0.06
    br.inputs["Brick Width"].default_value=0.5; br.inputs["Row Height"].default_value=1.0
    L(nt,tc.outputs["Object"],br.inputs["Vector"]); L(nt,br.outputs["Color"],gb.inputs["Base Color"]); gb.inputs["Metallic"].default_value=0.5; gb.inputs["Roughness"].default_value=0.18
    sp_=from_bm(bm,"spire",[gm]); sp_.location=(-70,40,0)
    for i in range(140):
        x,y=rr.uniform(-640,640),rr.uniform(-380,380)
        if (Vector((x,y))-Vector((-70,40))).length<120 or (Vector((x,y))-Vector((60,10))).length<50: continue
        tower(x,y,rr.uniform(18,45),rr.uniform(18,45),rr.uniform(20,220),(rr.uniform(0.62,0.78),rr.uniform(0.56,0.68),rr.uniform(0.44,0.54)))
    for i in range(30):     # palm-dotted streets: small green blobs
        sph((rr.uniform(-600,600),rr.uniform(-360,360),6),rr.uniform(6,10),simple("cityplant",(0.10,0.28,0.06),0.7,0.3),(1,1,0.8),10)
    stk=column((60,10,0),839,14,10,0.05,"stack23")
    base=box("citybase",(0,0,-10),(1360,880,20),SOILD,2.0)
    sand=box("citysand",(0,0,0.5),(1340,860,1.0),simple("sandc",(0.66,0.50,0.30),0.85,0.4,30),1.0)
    for x_ in range(-640,641,160): box("road",(x_,0,1.1),(14,860,0.3),simple("asph",(0.12,0.12,0.13),0.8,0.3),0.0)
    for y_ in range(-360,361,180): box("road",(0,y_,1.1),(1340,14,0.3),simple("asph",(0.12,0.12,0.13),0.8,0.3),0.0)
    root=bpy.data.objects.new("cityroot",None); link(root); root.scale=(K,K,K); root.location=(4,0,0.6)
    for o in list(bpy.data.objects):
        if o.parent is None and o is not root and o.type=='MESH': o.parent=root
    stage_on(); counter_light(warm=1.2)
    if "cloud" not in globals(): exec(re.search(r"^def cloud\(.*?(?=^\S)",_d,re.S|re.M).group(0),globals())
    for i in range(5): cloud((rr.uniform(-14,18),rr.uniform(-4,10),rr.uniform(22,27)),rr.uniform(2.2,3.2),i)
    e=sm(T); C=(Vector((26,-40,6+18*e)),Vector((2,0,5+16*e)),30); FST=40.0

elif SC in (7,8,9,10):   # space
    starfield(); milkyway()
    if SC==7:   # 42 folds: riding up the strip; the Earth falls away below, the blue rim of the atmosphere, the space station drifts by
        sun=light('SUN',(0,0,10),5.0,(1.0,0.96,0.90)); sun.rotation_euler=(math.radians(40),0,math.radians(300)); sun.data.angle=math.radians(1)
        E=globe(face_quat(25,40),{},False,True); E.scale=(30,30,30); E.location=(0,0,-30*RG-10-40*sm(T)); atmosphere(tuple(E.location),30*RG)
        iss((-9,8,6+2*T),1.0,0.4)
        column((2.0,-1.0,-60),140,0.9,0.7,6,"stack42")
        C=(Vector((-7.0,-13.0,4.0+10.0*sm(T))),Vector((1.5,-1.0,-6.0+6*sm(T))),28); FST=8.0
    elif SC==8:   # the strip comes up from below and touches the Moon; a puff of dust; an astronaut on the rim looks down at it
        sun=light('SUN',(0,0,10),5.0,(1.0,0.96,0.90)); sun.rotation_euler=(math.radians(115),0,math.radians(300)); sun.data.angle=math.radians(1)
        mo=sph((0,0,0),60,moon_mat(),(1,1,1),180); mo.location=(0,0,60)
        E=globe(face_quat(10,30),{},False,True); E.scale=(6,6,6); E.location=(-160,420,-110); atmosphere(tuple(E.location),6*RG)
        top=-6+6*sm(T/0.55)
        column((0,0,top-400),400,1.2,0.9,2,"stack42")
        a_=astronaut((7,-9,-5),1.0,sm((T-0.35)/0.4)); a_.rotation_euler=(0.3,0.2,0.5)
        if T>0.5:
            rr=random.Random(4); bm=bmesh.new(); k_=sm((T-0.5)/0.5)
            for i in range(140):
                a=rr.uniform(0,6.28); r_=0.8+7*k_*rr.uniform(0.3,1.0); g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.06,0.2))
                for v in g["verts"]: v.co+=Vector((r_*math.cos(a),r_*math.sin(a),-2.5*math.sin(math.pi*min(1,k_*1.3))*rr.random()+0.2))
            from_bm(bm,"dust",[simple("dustm",(0.45,0.44,0.42),0.9,0.3)])
        C=(Vector((85,-150,-70)),Vector((0,0,20)),30); FST=60.0
    elif SC==9:   # 103 folds: flying up the strip, Jupiter then Saturn rush past
        sun=light('SUN',(0,0,10),5.0,(1.0,0.95,0.88)); sun.rotation_euler=(math.radians(80),0,math.radians(60)); sun.data.angle=math.radians(1)
        sph((70,90,260),70,jupiter_mat(),(1,1,0.94),128)
        sph((14,36,262),13,simple("redspot",(0.62,0.22,0.10),0.8,0.3),(1.5,0.4,0.8),32)
        for k,(x,y,z,r) in enumerate(((160,40,300,6),(-10,60,330,4.5),(190,160,200,5),(120,-10,390,3.5))): sph((x,y,z),r,simple("moonlet%d"%k,(0.55+0.1*k,0.5,0.42),0.8,0.4,40),(1,1,1),32)
        saturn((-80,110,820),55)
        column((0,0,-200),2000,2.0,1.5,1,"stack103")
        z=-20+980*T; C=(Vector((-8,-26,z)),Vector((1,4,z+60)),26); FST=40.0
    else:         # the strip runs on into a nebula among galaxies
        rr=random.Random(7)
        for k in range(14): galaxy((rr.uniform(-320,320),rr.uniform(220,800),rr.uniform(-220,280)),rr.uniform(30,80),k,(rr.uniform(0,3),rr.uniform(0,3),0))
        galaxy((70,260,70),120,99,(1.0,0.3,0))
        aim(light('AREA',(300,-100,100),3e6,(0.8,0.85,1.0),80),(0,250,0))
        column((0,0,-2000),2060,6,4.5,0.002,"stack103")
        e=sm(T); C=(Vector((40-10*e,-140+60*e,-40+40*e)),Vector((0,120,50)),30); FST=200.0

# ============================ camera, render ============================
finish()
if RIG: studio_rig(C[0],C[1],*RIG)
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.01 if SC in (1,2,3,4,6,11) else 0.05; S.camera.data.clip_end=100000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.03"))
import time as _t; _T0=_t.time()
S.view_settings.exposure=float(os.environ.get("EXP","0.0"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
