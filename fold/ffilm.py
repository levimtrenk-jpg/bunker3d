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
    """spiral galaxy: thousands of glowing specks on two log-spiral arms + a bright core"""
    rr=random.Random(seed); bm=bmesh.new(); bmc=bmesh.new()
    for i in range(5000):
        arm=i%2; t=rr.random()**0.7; th=arm*math.pi+t*4.2; r=R*t
        p=Vector((r*math.cos(th)+rr.gauss(0,R*0.06),r*math.sin(th)+rr.gauss(0,R*0.06),rr.gauss(0,R*0.02)))
        g=bmesh.ops.create_icosphere(bm if rr.random()<0.85 else bmc,subdivisions=1,radius=R*rr.uniform(0.002,0.006))
        for v in g["verts"]: v.co+=p
    q=Euler(tilt).to_matrix()
    a=from_bm(bm,"galaxyarm",[simple("galaxyb",(0.6,0.7,1),0.5,0.0,emit=(0.55,0.68,1.0),es=2.5)]); b=from_bm(bmc,"galaxyp",[simple("galaxyp",(1,0.7,0.8),0.5,0.0,emit=(1.0,0.55,0.75),es=3.0)])
    core=sph((0,0,0),R*0.12,simple("galaxyc",(1,0.9,0.7),0.5,0.0,emit=(1.0,0.85,0.6),es=10.0),(1,1,0.45),24)
    for o in (a,b,core): o.location=c; o.rotation_euler=tilt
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
        L(nt,math_(nt,'MULTIPLY',d,vb=40.0),pv.inputs["Emission Strength"]); pv.inputs["Emission Color"].default_value=(*ec,1)
        L(nt,pv.outputs[0],out.inputs["Volume"])
        o=sph((c[0]+rr.uniform(-R,R)*0.5,c[1]+rr.uniform(-R,R)*0.3,c[2]+rr.uniform(-R,R)*0.5),R*rr.uniform(0.7,1.0),m,(1.3,1.0,0.8),24)
        o.visible_shadow=False
def column(base,h,w=0.9,d=0.7,bands=6,name="strip"):
    o=stack(base,h,w,d,bands,name); return o

if SC in (1,3,4):
    grid_studio(2.0); counter_light()
    sp=sm(T)
    if SC==1:   # hook: the sheet turns in the air and the far half folds over
        a1=math.pi*sm((T-0.15)/0.7); a2=0.0; rz=0.6-1.0*sp; C=(Vector((0.0,-6.4,4.4)).lerp(Vector((0.6,-4.6,3.6)),sp),Vector((0,0,2.4)),40)
    elif SC==3: # second fold: right half over
        a1=math.pi; a2=math.pi*sm((T-0.1)/0.7); rz=-0.4+0.8*sp; C=(Vector((-3.2,-4.4,2.2+0.8*sp)),Vector((0,0,2.4)),42)
    else:       # third fold, seen from above, the sheet already doubled twice: fold the stack once more (roll the whole thing)
        a1=math.pi; a2=math.pi*sm((T-0.05)/0.6); rz=1.2-0.9*sp; C=(Vector((1.0,-2.6,7.8-1.2*sp)),Vector((0,0,2.4)),38)
    sh=fold_sheet(2.1,2.97,a1,a2,0.012,(0,0,0)); sh.location=(0,0,2.4+0.15*math.sin(T*3.0)); sh.rotation_euler=(math.radians(18),math.radians(-8),rz)
    FST=6.0

elif SC==2:     # 14 folds = 1.64 m: as tall as a person, on the grid floor (1 unit = 10 cm)
    grid_studio(5.0); counter_light()
    HL=os.path.join(here,'..','humans','lib')
    if os.path.exists(os.path.join(HL,'man.blend')):      # the real man from the humans library (metres -> x10 here), looking up at the column, surprised
        import sys; sys.path.insert(0,os.path.join(here,'..','humans')); import hload, hmotion
        rig=hload.load_character("man",lib=HL,location=(0,0,0),yaw=float(os.environ.get("MYAW","55")),scale=1.0)
        hmotion.apply_bvh(rig,os.path.join(here,'..','humans','mocap','79_73.bvh'),frame_start=1,src_start=250,src_end=250+4*120,in_place=True)
        S.frame_set(1+int(T*(3.0*30)))
        PE=bpy.data.objects.new("manroot",None); link(PE); PE.location=(-3.0,0.2,0); PE.scale=(10,10,10)
        for o in list(rig.users_collection[0].objects):
            if o.parent is None: o.parent=PE
    else: mannequin((-3.2,0.6,0),17.5,sm((T-0.25)/0.5))
    column((2.2,0.6,0),16.4,1.0,0.75,60,"stack14")
    e=sm(T); C=(Vector((0.6+1.0*e,-34+5*e,7.0)),Vector((0,0.6,8.6)),30); FST=7.0

elif SC==6:     # 23 folds = 839 m beside a stepped desert skyscraper (828 m); the camera climbs to the top (1 unit = 1 m)
    sky_grad(SKYD,1.3,6000)
    sun=light('SUN',(0,0,10),4.5,(1.0,0.92,0.80)); sun.rotation_euler=(math.radians(58),0,math.radians(105)); sun.data.angle=math.radians(2)
    ground(12000,SOILD,0.0,1.0,(0,0,0),1)
    rr=random.Random(3)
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
    sp=from_bm(bm,"spire",[gm]); sp.location=(-70,120,0)
    for i in range(90):
        x,y=rr.uniform(-1200,1200),rr.uniform(-200,2400)
        if abs(x+70)<110 and abs(y-120)<110 or abs(x-40)<60 and abs(y-80)<60: continue
        tower(x,y,rr.uniform(20,50),rr.uniform(20,50),rr.uniform(30,260),(0.70,0.64,0.54))
    for i in range(10):     # a few soft cumulus clouds high up (three layers: dark base, body, bright tops)
        cx,cy,cz=rr.uniform(-1500,1500),rr.uniform(800,3500),rr.uniform(900,1300)
        for j in range(9):
            sph((cx+rr.uniform(-160,160),cy+rr.uniform(-60,60),cz+rr.uniform(0,70)),rr.uniform(60,120),simple("cloud",(0.86,0.87,0.90),0.9,0.0),(1.3,1.0,0.6),20)
    column((40,80,0),839,9,6.5,0.05,"stack23")
    e=sm(T); C=(Vector((330,-720,60+760*e)),Vector((-15,100,260+600*e)),30); FST=80.0

elif SC in (7,8,9,10):   # space
    starfield()
    if SC==7:   # 42 folds: riding up the strip; the Earth falls away below, the blue rim of the atmosphere, the space station drifts by
        sun=light('SUN',(0,0,10),5.0,(1.0,0.96,0.90)); sun.rotation_euler=(math.radians(40),0,math.radians(300)); sun.data.angle=math.radians(1)
        E=globe(face_quat(25,40),{},False,True); E.scale=(60,60,60); E.location=(0,0,-60*1.0-8-60*sm(T))
        iss((-9,8,6+2*T),1.0,0.4)
        column((2.0,-1.0,-60),140,0.9,0.7,6,"stack42")
        C=(Vector((-6.0,-13.0,-1.0+4.0*sm(T))),Vector((2.0,-1.0,8.0+5*sm(T))),30); FST=8.0
    elif SC==8:   # the strip comes up from below and touches the Moon; a puff of dust; an astronaut on the rim looks down at it
        sun=light('SUN',(0,0,10),5.0,(1.0,0.96,0.90)); sun.rotation_euler=(math.radians(115),0,math.radians(300)); sun.data.angle=math.radians(1)
        mo=sph((0,0,0),60,moon_mat(),(1,1,1),180); mo.location=(0,0,60)
        top=-6+6*sm(T/0.55)
        column((0,0,top-400),400,1.2,0.9,2,"stack42")
        a_=astronaut((7,-9,-5),1.0,sm((T-0.35)/0.4)); a_.rotation_euler=(0.3,0.2,0.5)
        if T>0.5:
            rr=random.Random(4); bm=bmesh.new(); k_=sm((T-0.5)/0.5)
            for i in range(140):
                a=rr.uniform(0,6.28); r_=0.8+7*k_*rr.uniform(0.3,1.0); g=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(0.06,0.2))
                for v in g["verts"]: v.co+=Vector((r_*math.cos(a),r_*math.sin(a),-2.5*math.sin(math.pi*min(1,k_*1.3))*rr.random()+0.2))
            from_bm(bm,"dust",[simple("dustm",(0.45,0.44,0.42),0.9,0.3)])
        C=(Vector((40,-62,-26)),Vector((0,0,6)),30); FST=20.0
    elif SC==9:   # 103 folds: flying up the strip, Jupiter then Saturn rush past
        sun=light('SUN',(0,0,10),5.0,(1.0,0.95,0.88)); sun.rotation_euler=(math.radians(80),0,math.radians(60)); sun.data.angle=math.radians(1)
        sph((70,90,260),70,jupiter_mat(),(1,1,0.94),128)
        saturn((-80,110,820),55)
        column((0,0,-200),2000,2.0,1.5,1,"stack103")
        z=-20+980*T; C=(Vector((-8,-26,z)),Vector((1,4,z+60)),26); FST=40.0
    else:         # the strip runs on into a nebula among galaxies
        rr=random.Random(7)
        for k in range(12): galaxy((rr.uniform(-300,300),rr.uniform(200,700),rr.uniform(-200,250)),rr.uniform(25,65),k,(rr.uniform(0,3),rr.uniform(0,3),0))
        nebula((0,300,60),110,3)
        aim(light('AREA',(300,-100,100),3e6,(0.8,0.85,1.0),80),(0,250,0))
        column((0,0,-2000),2060,6,4.5,0.002,"stack103")
        e=sm(T); C=(Vector((40-10*e,-140+60*e,-40+40*e)),Vector((0,120,50)),30); FST=200.0

# ============================ camera, render ============================
finish()
if RIG: studio_rig(C[0],C[1],*RIG)
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.002 if SC in (1,2,3,4,11) else 0.05; S.camera.data.clip_end=100000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.03"))
import time as _t; _T0=_t.time()
S.view_settings.exposure=float(os.environ.get("EXP","0.0"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
