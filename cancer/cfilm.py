# Cancer: what it is, how it starts, why there are 200+ kinds (line A, script v3 approved 15.12/17.12).
# Everything happens on the channel's giant wooden table (pine-green studio). Cells are soft jelly toys about 5 units across,
# their instruction book is a small glowing book inside. SCN picks the shot, CT (0..1) its time.
#  1 hook: five coloured tags stand on the table, then burst into a cloud of two hundred      2 dive into a slab of skin: the cut face is packed with cells
#  3 a street of cells, each with a glowing book; DNA spirals up out of one book               4 a cell pinches in two, the book is copied page by page
#  5 the copied page: rows of letter tiles, one tile flips red                                  6 a pink eraser rubs the red tile clean
#  7 years pass: red tiles pile up, cigarette smoke drifts in, a sun beam hits the page        8 the "when to stop" page: a stop sign, red tiles creep over it
#  9 the cell stops listening: it divides faster and faster into a heap                        10 a glass figure on the table, organs dim inside, turning
# 11 skin, lungs, bones, blood light up one after another                                      12 a glass vein: red discs flow, broken white cells float, no lump
# 13 the cloud of tags swirls back into one cell with one red tile
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, Euler, Quaternion, noise
here=os.path.dirname(os.path.abspath(__file__))
_h=open(os.path.join(here,'..','hummus','hfilm.py')).read()
_h=_h.replace("here=os.path.dirname(os.path.abspath(__file__))","here=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','hummus')")
exec(_h[:_h.index("\nif SC==1:")])
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
for _n in ("gel_mat","cushion","smoke"):
    if _n not in globals(): exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0))
GLOSS_OK=GLOSS_OK+("cellm","nucm","glow","book","vein","glassfig","redt","plasma","sunbeam")
T=CT; SC=SCN; C=None; FST=float(os.environ.get("FST","4.0"))

# ============================ materials ============================
CELL=gel_mat("cellm",(0.92,0.66,0.62),(0.74,0.40,0.42),0.22,0.75,0.35,9.0,0.5)          # healthy cell: peach jelly
for _m in (CELL,):
    _b=_m.node_tree.nodes["Principled BSDF"]; _b.inputs["Transmission Weight"].default_value=0.8; _b.inputs["IOR"].default_value=1.36; _b.inputs["Subsurface Weight"].default_value=0.35
CELLB=gel_mat("cellmb",(0.62,0.30,0.52),(0.36,0.10,0.30),0.25,0.6,0.5,9.0,0.4)          # cancer cell: bruised purple
NUCM=gel_mat("nucm",(0.48,0.22,0.46),(0.26,0.08,0.26),0.3,0.5,0.7,30.0,0.3)
SKIN=gel_mat("skinm",(0.86,0.58,0.46),(0.62,0.34,0.26),0.45,0.5,0.9,4.0,0.2)
FAT=gel_mat("fatm",(0.98,0.86,0.52),(0.86,0.66,0.30),0.3,0.6,0.5,6.0,0.4)
PAGE=nmat("pagem",[(0.3,(0.80,0.76,0.66)),(0.8,(0.88,0.85,0.76))],scale=40.0,rough=0.8,bump=0.15)
COVER=nmat("bookcover",[(0.3,(0.10,0.22,0.42)),(0.8,(0.16,0.32,0.56))],scale=20.0,rough=0.6,bump=0.3)
GLOWP=simple("bookglow",(1.0,0.86,0.55),0.5,0.1,emit=(1.0,0.78,0.42),es=5.0)
TILE=simple("tilew",(0.86,0.84,0.78),0.55,0.25,90)
INK=simple("ink",(0.06,0.07,0.10),0.6,0.1)
REDT=simple("redt",(0.75,0.02,0.02),0.4,0.2,emit=(0.9,0.02,0.01),es=0.9)
ERASER=nmat("eraserm",[(0.3,(0.86,0.42,0.48)),(0.8,(0.95,0.56,0.60))],scale=30.0,rough=0.75,bump=0.4)
GLASSF=simple("glassfig",(0.90,0.95,1.0),0.06,0.0,trans=0.96,ior=1.35)
BONE=nmat("bonem",[(0.3,(0.78,0.74,0.64)),(0.8,(0.92,0.89,0.80))],scale=14.0,rough=0.6,bump=0.5)
LUNG=gel_mat("lungm",(0.88,0.48,0.52),(0.64,0.24,0.32),0.4,0.5,0.8,12.0,0.2)
RBC=gel_mat("rbcm",(0.70,0.04,0.04),(0.42,0.01,0.02),0.3,0.6,0.4,20.0,0.5)
WBC=gel_mat("wbcm",(0.92,0.90,0.86),(0.74,0.70,0.70),0.35,0.6,0.6,16.0,0.3)
PLASMA=simple("plasma",(1.0,0.90,0.70),0.02,0.0,trans=1.0,ior=1.05)
TAGC=[nmat("tag%d"%i,[(0.3,c),(0.8,tuple(min(1,x*1.25) for x in c))],scale=25.0,rough=0.7,bump=0.3) for i,c in enumerate(
      ((0.80,0.18,0.24),(0.92,0.52,0.12),(0.56,0.22,0.62),(0.18,0.46,0.74),(0.22,0.56,0.32),(0.90,0.78,0.20),(0.86,0.42,0.58)))]
def glow_of(m,es):
    """turn up (or down) the glow of an emissive material on this frame"""
    b=m.node_tree.nodes.get("Principled BSDF")
    if b: b.inputs["Emission Strength"].default_value=es

# ============================ props ============================
def cell(c,r=2.4,seed=0,m=None,book=True,squash=0.62,red=0.0):
    """a soft jelly cell resting on the table: wobbly dome, darker nucleus inside, a small glowing book in the nucleus"""
    o=blob((c[0],c[1],c[2]+r*squash*0.92),(r,r*0.96,r*squash),m or CELL,seed,0.10,40,1.3)
    blob((c[0]+0.15*r,c[1]-0.1*r,c[2]+r*squash*1.05),(r*0.42,r*0.40,r*0.30),NUCM,seed+7,0.12,28)
    if book: mini_book((c[0]+0.15*r,c[1]-0.1*r,c[2]+r*squash*1.36),r*0.22,seed,red)
    return o
def mini_book(c,s,seed=0,red=0.0):
    """a tiny open book that glows from its pages"""
    rz=random.Random(seed).uniform(-0.6,0.6)
    for sg in (-1,1):
        box("bpage",(c[0]+sg*0.52*s*math.cos(rz),c[1]+sg*0.52*s*math.sin(rz),c[2]+0.06*s),(1.0*s,1.3*s,0.12*s),GLOWP if red<0.5 else REDT,0.02*s,rot=(0,sg*-0.18,rz))
        box("bcover",(c[0]+sg*0.55*s*math.cos(rz),c[1]+sg*0.55*s*math.sin(rz),c[2]-0.02*s),(1.1*s,1.4*s,0.06*s),COVER,0.02*s,rot=(0,sg*-0.18,rz))
def page(c,w,h,rows,cols,seed=0,reds=(),rz=0.0,tilt=0.0,lift=0.0):
    """one big book page lying on the table: off-white paper, rows of little letter tiles; tiles listed in reds glow red"""
    rr=random.Random(seed); q=Euler((tilt,0,rz)).to_matrix()
    p=box("page",c,(w,h,0.12),PAGE,0.04,rot=(tilt,0,rz))
    gw=w*0.84/cols; gh=h*0.84/rows; LET="ATGC"
    for i in range(rows):
        for j in range(cols):
            if rr.random()<0.12: continue                                    # word gaps
            red=(i,j) in reds; kz=lift if red else 0.0
            lp=q@Vector((-w*0.42+gw*(j+0.5),h*0.42-gh*(i+0.5),0.07+kz))+Vector(c)
            cu=bpy.data.curves.new("let",'FONT'); cu.body=LET[rr.randrange(4)]; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=gh*0.85; cu.extrude=0.03; cu.bevel_depth=0.006
            o=bpy.data.objects.new("let",cu); link(o); o.location=lp; o.rotation_euler=(tilt,0,rz); o.data.materials.append(REDT if red else INK)
    return p
def big_book(c=(-4.15,0.2,0),s=8.2,open_=1.0,rz=0.0):
    """the open instruction book under the two big pages: blue cover and a thick page block on each side, a rounded spine"""
    for sg in (-1,1):
        box("cover",(c[0]+sg*s*0.51,c[1],0.06),(s*1.03,s*1.36,0.12),COVER,0.05)
        box("block",(c[0]+sg*s*0.50,c[1],0.50),(s*0.98,s*1.30,0.80),PAGE,0.06)
    sweep([Vector((c[0],c[1]-s*0.66,0.35)),Vector((c[0],c[1]+s*0.66,0.35))],0.45,0,24,False,"spine",(COVER,None))
HEF=None
def tag(c,rot,m,s=1.0,word=None):
    """a stiff felt name tag; word = an organ name printed on its face (Hebrew typed reversed: Blender lays text left to right)"""
    global HEF
    o=box("tag",c,(1.6*s,0.08*s,2.2*s),m,0.12*s,rot=rot)
    if word:
        if HEF is None: HEF=bpy.data.fonts.load(os.path.join(here,'..','popcorn','rubik-he.ttf'))
        heb=any('\u0590'<=ch<='\u05ff' for ch in word); fnt=HEF if heb else bpy.data.fonts.load(os.path.join(here,'..','popcorn','rubik-la.ttf'),check_existing=True)
        cu=bpy.data.curves.new("tagword",'FONT'); cu.body=word[::-1] if heb else word; cu.font=fnt; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=0.62*s*(4.0/max(4,len(word))); cu.extrude=0.01
        t=bpy.data.objects.new("tagword",cu); link(t); t.data.materials.append(simple("tagink",(0.05,0.05,0.06),0.6,0.1))
        q=Euler(rot).to_matrix(); t.location=Vector(c)+q@Vector((0,-0.06*s,-0.15*s)); t.rotation_euler=(Euler(rot).to_matrix()@Euler((math.pi/2,0,0)).to_matrix()).to_euler()
    return o
def helix(c,h,r,turn,col_a,col_b,rise=1.0):
    """DNA: two glossy strands twisting up with coloured rungs between them (only the part that has risen)"""
    n=int(60*rise)+2; pa=[];pb=[]
    for k in range(n):
        u=k/60.0; a=turn+u*math.pi*5; z=c[2]+u*h
        pa.append(Vector((c[0]+r*math.cos(a),c[1]+r*math.sin(a),z))); pb.append(Vector((c[0]-r*math.cos(a),c[1]-r*math.sin(a),z)))
    sweep(pa,0.10*r,0,12,False,"dnaa",(simple("dnaA",col_a,0.3,0.1,emit=col_a,es=0.6),None))
    sweep(pb,0.10*r,0,12,False,"dnab",(simple("dnaB",col_b,0.3,0.1,emit=col_b,es=0.6),None))
    RC=[simple("rung%d"%i,cl,0.4,0.1) for i,cl in enumerate(((0.95,0.75,0.15),(0.20,0.70,0.40),(0.85,0.25,0.30),(0.25,0.45,0.90)))]
    for k in range(2,n,3): sweep([pa[k],pb[k]],0.05*r,0,8,False,"rung",(RC[k%4],None))
def eraser(c,rz,squash=0.0):
    o=box("eraser",c,(2.6,1.2,0.9*(1-0.12*squash)),ERASER,0.18,rot=(0,0,rz))
    box("sleeve",(c[0],c[1],c[2]+0.02),(1.2,1.26,0.96),simple("sleevem",(0.12,0.30,0.70),0.5,0.2),0.06,rot=(0,0,rz))
    return o
def crumbs_pink(c,n,seed,spread=1.2):
    rr=random.Random(seed)
    for i in range(n): blob((c[0]+rr.uniform(-spread,spread),c[1]+rr.uniform(-spread,spread),c[2]+0.05),(0.10,0.06,0.05),ERASER,i,0.3,10)
def stop_sign(c,r,rz=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=0.14,location=c,rotation=(0,0,rz+math.pi/8)); o=bpy.context.object; put(o,simple("stopred",(0.78,0.06,0.05),0.45,0.2)); bevel(o,0.04)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r*0.86,depth=0.16,location=c,rotation=(0,0,rz+math.pi/8)); i=bpy.context.object; put(i,simple("stopw",(0.92,0.90,0.86),0.5,0.2))
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r*0.78,depth=0.18,location=c,rotation=(0,0,rz+math.pi/8)); i2=bpy.context.object; put(i2,simple("stopred2",(0.78,0.06,0.05),0.45,0.2))
    box("stopbar",(c[0],c[1],c[2]+0.1),(r*1.0,r*0.26,0.06),simple("stopbarw",(0.94,0.92,0.88),0.5,0.2),0.03,rot=(0,0,rz))
def glass_figure(c,s,turn,lit):
    """the real man from the humans library, turned to clear glass, standing on the table; organs inside glow when lit (0..1)"""
    import sys; sys.path.insert(0,os.path.join(here,'..','humans')); import hload
    HL=os.path.join(here,'..','humans','lib')
    rig=hload.load_character("man",lib=HL,location=(0,0,0),yaw=math.degrees(turn),scale=1.0)
    import hmotion; hmotion.apply_bvh(rig,os.path.join(here,'..','humans','mocap','82_08.bvh'),frame_start=1,src_start=30,src_end=30+4*120,in_place=True); S.frame_set(1+int(T*60))
    sk=lit.get('skin',0)
    gm=simple("glassfigsk",(0.92,0.96,1.0),0.08,0.0,trans=0.95-0.35*sk,ior=1.25,emit=(1.0,0.55,0.42),es=1.4*sk)
    for o in rig.users_collection[0].objects:
        if o.type=='MESH':
            if any(k in o.name.lower() for k in ('hair','brow','lash','eye','teeth','tongue')): o.hide_render=True; continue
            o.data.materials.clear(); o.data.materials.append(gm)
    PE=bpy.data.objects.new("manroot",None); link(PE); PE.location=c; PE.scale=(s,s,s)
    for o in list(rig.users_collection[0].objects):
        if o.parent is None: o.parent=PE
    q=Matrix.Rotation(turn,3,'Z')
    def P(x,y,z): return Vector(c)+(q@Vector((x,y,z)))*s
    lu=lit.get('lungs',0); lm=gel_mat("lungm%d"%int(lu*9),(0.88,0.48,0.52),(0.64,0.24,0.32),0.4,0.5,0.8,12.0,0.2)
    b=lm.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(1.0,0.35,0.35,1); b.inputs["Emission Strength"].default_value=2.5*lu
    for sg in (-1,1): blob(tuple(P(sg*0.075,0.01,1.30)),(0.065*s,0.055*s,0.12*s),lm,sg+5,0.08,24)
    bo=lit.get('bones',0); bmn=nmat("bonem%d"%int(bo*9),[(0.3,(0.78,0.74,0.64)),(0.8,(0.92,0.89,0.80))],scale=14.0,rough=0.6,bump=0.5,emit=(1.0,0.95,0.75),es=3.0*bo)
    for a_,b_ in (((-0.09,0.0,0.06),(-0.09,0.0,0.48)),((-0.09,0.0,0.50),(-0.10,0.0,0.90)),((0.09,0.0,0.06),(0.09,0.0,0.48)),((0.09,0.0,0.50),(0.10,0.0,0.90)),
                  ((0,0.03,0.95),(0,0.03,1.50)),((-0.19,0.0,1.42),(-0.24,0.0,1.12)),((0.19,0.0,1.42),(0.24,0.0,1.12))):
        sweep([P(*a_),P(*b_)],0.018*s,0,12,False,"bone",(bmn,None))
    for k in range(6): sweep(catmull([P(-0.12,0.0,1.18+k*0.045),P(-0.07,-0.07,1.20+k*0.045),P(0.07,-0.07,1.20+k*0.045),P(0.12,0.0,1.18+k*0.045)],4),0.008*s,0,8,False,"rib",(bmn,None))
    sph(tuple(P(0,0.0,0.97)),0.09*s,bmn,(1.3,0.6,0.5),24)
    bl=lit.get('blood',0); vm=simple("vein%d"%int(bl*9),(0.70,0.04,0.04),0.35,0.2,emit=(1.0,0.06,0.04),es=3.0*bl)
    for a_,b_ in (((-0.03,0.0,1.36),(-0.09,0.0,0.10)),((0.03,0.0,1.36),(0.09,0.0,0.10)),((0,0.0,1.36),(-0.22,0.0,1.00)),((0,0.0,1.36),(0.22,0.0,1.00)),((0,0.0,1.38),(0,0.0,1.62))):
        sweep(catmull([P(*a_),(P(*a_)+P(*b_))*0.5+Vector((0.01*s,0,0)),P(*b_)],6),0.007*s,0,8,False,"vessel",(vm,None))
    sph(tuple(P(0.025,-0.02,1.33)),0.04*s,vm,(1,0.9,1.1),24)

# ============================ the set ============================
exec(open(os.path.join(here,"..","common","stage.py")).read())
def stage_on():
    _l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
    build_stage(W,S,mat,put,light)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.35'))
    # keep the stage's scale props (pencil, coin, clips) away from our subjects: drop the ones near the middle
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.name.split('.')[0] in ('Cylinder','Cone','Cube') and max(o.dimensions)<20:
            if abs(o.location.x)<16 and abs(o.location.y)<16: bpy.data.objects.remove(o)
stage_on(); counter_light()
rr=random.Random(SC*7+1); e=sm(T)

if SC==1:      # hook: five tags, then a burst into ~200
    k_=sm((T-0.35)/0.5)
    for i in range(5):
        x=(i-2)*2.6
        tag((x,0,1.1+0.25*math.sin(T*6+i)*(1-k_)),(0,0,0.15*(i-2)),TAGC[i],1.0,os.environ.get('TAGW','עור,ריאות,דם,עצמות,מוח').split(',')[i])
    rb=random.Random(9)
    for j in range(200):
        if k_<=0: break
        src=Vector(((j%5-2)*2.6,0,1.1)); a=rb.uniform(0,6.283); el=rb.uniform(-0.3,1.0); R_=rb.uniform(3,13)
        dst=Vector((R_*math.cos(a),R_*0.5*math.sin(a)+2,2+R_*0.55*(0.6+el)))
        p=src.lerp(dst,k_); tag(tuple(p),(rb.uniform(-0.5,0.5)*k_,rb.uniform(-0.5,0.5)*k_,rb.uniform(-1,1)*k_),TAGC[j%7],0.45+0.25*rb.random())
    C=(Vector((0,-15.5-9*k_,3.4+6.3*k_)),Vector((0,0,1.5+3.6*k_)),34); FST=6.0+6*k_   # close on the named tags, pull back as they burst

elif SC==2:    # dive into a slab of skin: cut face packed with cells
    sx,sy=16,10
    box("skinslab",(0,0,1.2),(sx,sy,2.4),SKIN,0.3)
    for i in range(40):                                   # cut face (front): packed round cells of different sizes, flatter near the top
        for j in range(9):
            x=-7.6+i*0.39+0.19*(j%2)+rr.uniform(-0.05,0.05); z=0.16+j*0.255; r_=rr.uniform(0.15,0.21)*(1.25 if j<2 else 1.0)
            blob((x,-sy/2-0.02,z),(r_,0.10,r_*(0.6 if j>6 else 0.95)),FAT if j<2 else CELL,i*9+j,0.12,14)
    HM=simple("hairm",(0.20,0.13,0.08),0.5,0.1)
    for k in range(160):
        b0=Vector((rr.uniform(-7.5,7.5),rr.uniform(-4.6,4.6),2.38)); d0=Vector((rr.uniform(-.25,.25),rr.uniform(-.25,.25),1)).normalized()*rr.uniform(0.4,0.9)
        sweep([b0,b0+d0*0.5+Vector((0.08,0,0)),b0+d0],0.022,0,6,False,"hair",(HM,None),rfun=lambda j,kk: 1.0-0.6*j/6)
    C=(Vector((0,-30,9)).lerp(Vector((0.6,-9.0,1.5)),e),Vector((0,-sy/2,1.2+0.6*(1-e))),36); FST=6.0+4*(1-e)

elif SC==3:    # a street of cells, each with a glowing book; DNA spirals up out of the hero cell's book
    for i in range(-2,3):
        for j in range(0,4):
            if (i,j)==(0,0): continue
            cell((i*5.6+(j%2)*2.8,j*5.2+2,0),rr.uniform(2.1,2.6),i*9+j,squash=rr.uniform(0.55,0.68))
    cell((0,0,0),2.6,1)
    k_=sm((T-0.45)/0.5)
    if k_>0: helix((0.4,-0.26,2.0),6.5,0.9,T*3,(0.25,0.55,1.0),(1.0,0.45,0.25),k_)
    C=(Vector((-3+2*e,-13+3*e,5.5+1.5*e)),Vector((0.3,0,2.0+2.8*k_)),34); FST=6.0

elif SC==4:    # division: the cell pinches in two, the book is copied
    d=1.2+1.7*e; neck=1-0.7*sm(T/0.8)
    for sg in (-1,1):
        blob((sg*d,0,1.55),(2.4,2.3,1.45*(0.8+0.2*neck)),CELL,4+sg,0.10,40,1.3)
        blob((sg*d+0.2,-0.2,1.7),(0.9,0.85,0.62),NUCM,9+sg,0.12,28)
    if neck>0.35: blob((0,0,1.4),(1.2*neck+0.4,1.3*neck+0.3,0.9),CELL,11,0.06,30)
    mini_book((-d+0.2,-0.2,2.5),0.55,1)
    f_=sm((T-0.2)/0.6)                                    # the copy slides across, pages fluttering
    mini_book((d*f_+0.2,-0.2,2.5+0.8*math.sin(math.pi*f_)),0.55,2)
    for k in range(int(6*f_)): box("flypage",((d*f_)-0.3*k,-0.2,2.7+0.25*k*math.sin(T*9+k)),(0.5,0.65,0.03),GLOWP,0.01,rot=(0.4*k,0.2,0.3*k))
    C=(Vector((0,-18.5+1.5*e,8.0)),Vector((0,0,1.6)),34); FST=8.0

elif SC==5:    # the copy: rows of letter tiles, one tile turns red
    red=sm((T-0.45)/0.15)
    page((0,0,1.0),8.0,10.5,13,9,5,reds=(((6,4),) if red>0.5 else ()),lift=0.15*red)
    page((-8.3,0.2,1.0),8.0,10.5,13,9,6)
    big_book()
    sx=-3.8+7.6*sm(T/0.5)                                   # the copy scanner: a glowing bar sweeps down the page
    box("scan",(0,4.6-9.0*sm(T/0.5),1.25),(8.2,0.12,0.05),GLOWP,0.03)
    tgt=Vector((0.2,-1.0,0.2))
    C=(Vector((0.8,-9.5+2*e,10.5-1.5*e)),Vector((0.2,-0.9,1.1)),34+12*red); FST=5.0

elif SC==6:    # repair: an eraser rubs the red tile clean
    gone=sm((T-0.45)/0.35)
    page((0,0,1.0),8.0,10.5,13,9,5,reds=(((6,4),) if gone<0.5 else ()))
    big_book(); page((-8.3,0.2,1.0),8.0,10.5,13,9,6)
    ex=0.2+0.6*math.sin(T*18)*sm(T/0.3)*(1-sm((T-0.75)/0.2)); ez=1.75+2.5*(1-sm(T/0.3))+2.5*sm((T-0.78)/0.22)
    eraser((ex,-1.0,ez),0.5+0.2*math.sin(T*9),0.5)
    crumbs_pink((0.2,-1.0,1.1),int(14*gone),3,1.3)
    C=(Vector((4,-8.5,8)),Vector((0.2,-1.0,1.4)),40); FST=4.0

elif SC==7:    # years pass: red tiles pile up; smoke drifts in from the left, a sun beam from the right; a red tile arrives from the parents
    n=int(2+22*e); rd=random.Random(4); reds=tuple((rd.randrange(13),rd.randrange(9)) for _ in range(n))
    page((0,0,1.0),8.0,10.5,13,9,5,reds=reds)
    big_book(); page((-8.3,0.2,1.0),8.0,10.5,13,9,6)
    C=(Vector((1.5,-11+2*e,10.5-1.5*e)),Vector((0.0,-0.5,1.1)),32); FST=6.0

elif SC==8:    # the "when to stop" page: a stop sign, red tiles creep over it
    page((0,0,1.0),8.0,10.5,13,9,8)
    stop_sign((0,0.2,1.2),2.3,0.0)
    big_book(); page((-8.3,0.2,1.0),8.0,10.5,13,9,6)
    rd=random.Random(2); n=int(40*e)
    for i in range(n):
        a_=rd.uniform(0,6.283); r_=rd.uniform(0.3,2.4)
        cu=bpy.data.curves.new("let",'FONT'); cu.body="ATGC"[rd.randrange(4)]; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=0.7; cu.extrude=0.04
        o=bpy.data.objects.new("let",cu); link(o); o.location=(r_*math.cos(a_),0.2+r_*math.sin(a_),1.32); o.rotation_euler=(0,0,rd.uniform(-0.5,0.5)); o.data.materials.append(REDT)
    C=(Vector((1,-8.0+1.5*e,9.5)),Vector((0,0.2,1.2)),36); FST=5.0

elif SC==9:    # the cell stops listening: divides faster and faster into a heap
    n=min(140,int(2**(1+6.8*T**1.4))); rd=random.Random(1); pts=[]
    gold=2.39996
    for i in range(n):
        r_=1.25*math.sqrt(i); a=i*gold; z=0
        p=Vector((r_*math.cos(a)*0.9,r_*math.sin(a)*0.9,0)); h_=max(0.0,4.5-r_*0.45)*min(1,n/60)
        pts.append((p,h_))
    for i,(p,h_) in enumerate(pts):
        s=rd.uniform(1.0,1.35); blob((p.x,p.y,0.9*s+h_*0.6),(s,s*0.95,s*0.75),CELLB,i,0.16,22,1.5)
        if i<30: blob((p.x+0.2,p.y-0.1,1.1*s+h_*0.6),(0.38*s,0.36*s,0.26*s),NUCM,i+3,0.14,14)
    R_=1.25*math.sqrt(max(1,n))+3
    C=(Vector((0,-6-R_*1.05,3.5+R_*0.55)),Vector((0,0,1.0+0.25*R_)),32); FST=7.0

elif SC in (10,11):   # a clear glass figure on the table; organs light up in turn
    if SC==10: lit={}; turn=-0.6+1.2*e
    else:
        turn=0.0; lit={'skin':sm(T/0.12)*(1-sm((T-0.25)/0.08)),'lungs':sm((T-0.25)/0.08)*(1-sm((T-0.5)/0.08)),
                       'bones':sm((T-0.5)/0.08)*(1-sm((T-0.75)/0.08)),'blood':sm((T-0.75)/0.08)}
    glass_figure((0,0,0),8.0,turn,lit)
    if SC==10: C=(Vector((-5+5*e,-32,9)),Vector((0,0,8.0)),34) if T<0.5 else (Vector((6-3*e,-17,11)),Vector((0,0,10.0)),36)
    else:
        foc=Vector((0,0,8.0)) if T<0.25 else (Vector((0,0,10.4)) if T<0.5 else (Vector((0,0,6.5)) if T<0.75 else Vector((0,0,8.5))))
        C=(Vector((2,-21,10)),foc,34)
    FST=7.0

elif SC==12:   # a glass vein: red discs flow, broken white cells float, no lump
    L_=30; sweep([Vector((-L_/2,0,2.2)),Vector((L_/2,0,2.2))],2.0,1.9,64,False,"veinwall",(simple("veinwall",(0.98,0.88,0.86),0.08,0.05,trans=1.0,ior=1.2),simple("veinwalli",(0.98,0.86,0.84),0.08,0.05,trans=1.0,ior=1.2)))
    aim(light('AREA',(0,-3,9),900,(1.0,0.92,0.85),10),(0,0,2.2))
    rd=random.Random(5)
    for i in range(90):
        x=((rd.uniform(-L_/2,L_/2)+T*7*rd.uniform(0.8,1.2))+L_/2)%L_-L_/2; y=rd.uniform(-1.3,1.3); z=2.2+rd.uniform(-1.3,1.3)
        if y*y+(z-2.2)**2>1.6**2: continue
        o=blob((x,y,z),(0.42,0.42,0.16),RBC,i,0.05,20); o.rotation_euler=(rd.uniform(0,3),rd.uniform(0,3),0)
    for i in range(7):
        x=-10+i*3.2+T*3; blob((x,rd.uniform(-0.6,0.6),2.2+rd.uniform(-0.6,0.6)),(0.55,0.5,0.5),WBC,i+40,0.28,28,2.2)
    C=(Vector((-5+6*e,-13,5.0)),Vector((0+3*e,0,2.0)),32); FST=6.0

elif SC==14:   # cigarette smoke: an ashtray on the table, a lit cigarette, grey smoke curling up with red letters riding in it
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=3.2,depth=0.9,location=(0,0,0.45)); at=bpy.context.object; put(at,simple("ashtray",(0.30,0.32,0.34),0.25,0.2,trans=0.6,ior=1.5)); bevel(at,0.15)
    blob((0,0,0.7),(2.4,2.4,0.15),simple("ash",(0.42,0.40,0.38),0.9,0.6),1,0.3,30)
    sweep([Vector((-2.8,-4.6,1.0)),Vector((-0.6,0.2,1.25))],0.32,0,20,False,"cig",(simple("cigw",(0.92,0.90,0.86),0.6,0.2),None))
    sweep([Vector((-2.8,-4.6,1.0)),Vector((-2.2,-3.3,1.05))],0.33,0,20,False,"filter",(nmat("cigf",[(0.3,(0.72,0.46,0.18)),(0.8,(0.86,0.60,0.28))],scale=60.0,rough=0.7,bump=0.4),None))
    sweep([Vector((-0.6,0.2,1.25)),Vector((-0.35,0.3,1.27))],0.33,0,20,False,"cigtip",(simple("cigtip",(1.0,0.35,0.05),0.5,0.2,emit=(1.0,0.3,0.03),es=6.0),None))
    smoke((0.0,0.4,1.3),2.2+1.0*e,9.0,(0.78,0.80,0.84),4.0,0.0,T)
    rd=random.Random(3)
    for i in range(int(3+9*e)):
        u=rd.random(); z=1.8+u*7.5*(0.4+0.6*e); x=0.4*math.sin(z*0.9+i)+rd.uniform(-0.6,0.6)
        cu=bpy.data.curves.new("let",'FONT'); cu.body="ATGC"[i%4]; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=0.55; cu.extrude=0.03
        o=bpy.data.objects.new("let",cu); link(o); o.location=(x,0.4,z); o.rotation_euler=(1.4,0,rd.uniform(-0.4,0.4)); o.data.materials.append(REDT)
    C=(Vector((1.5,-15+2*e,4.5+1.5*e)),Vector((-0.5,0.3,3.6+1.2*e)),34); FST=6.0
elif SC==15:   # strong sun: a beach diorama on the table, a man in the sun, red letters drop out of the rays onto his skin
    box("sand",(0,2,0.4),(26,18,0.8),nmat("sandm",[(0.3,(0.62,0.48,0.30)),(0.8,(0.74,0.60,0.40))],scale=12.0,rough=0.9,bump=0.8),0.4)
    box("sea",(0,13,0.55),(26,6,0.5),simple("seab",(0.10,0.42,0.62),0.15,0.3,trans=0.4,ior=1.33),0.2)
    box("towel",(3.5,0,0.86),(4.0,7.0,0.1),nmat("towelm",[(0.3,(0.85,0.20,0.25)),(0.8,(0.95,0.85,0.30))],scale=4.0,rough=0.9,bump=0.6),0.1)
    sweep([Vector((-5,4,0.8)),Vector((-5,4,10))],0.12,0,12,False,"pole",(simple("polem",(0.9,0.9,0.88),0.4,0.2),None))
    bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=5,radius2=0.2,depth=2.0,location=(-5,4,10.4)); um=bpy.context.object; put(um,nmat("umbr",[(0.3,(0.10,0.45,0.75)),(0.8,(0.95,0.95,0.92))],scale=3.0,rough=0.7,bump=0.2))
    import sys; sys.path.insert(0,os.path.join(here,'..','humans')); import hload, hmotion
    rig=hload.load_character("man",lib=os.path.join(here,'..','humans','lib'),location=(0,0,0),yaw=10,scale=1.0)
    hmotion.apply_bvh(rig,os.path.join(here,'..','humans','mocap','82_08.bvh'),frame_start=1,src_start=30,src_end=30+4*120,in_place=True); S.frame_set(1+int(T*60))
    PE=bpy.data.objects.new("manroot",None); link(PE); PE.location=(0.5,-1.5,0.8); PE.scale=(5,5,5)
    for o in list(rig.users_collection[0].objects):
        if o.parent is None: o.parent=PE
    SP=(7.0,9.0,17.0)
    sph(SP,1.8,simple("toysun",(1.0,0.75,0.2),0.5,0.3,emit=(1.0,0.62,0.15),es=8.0),(1,1,1),40)
    for k in range(14):
        a_=k*math.pi/7+T*0.8; sweep([Vector((SP[0]+2.1*math.cos(a_),SP[1],SP[2]+2.1*math.sin(a_))),Vector((SP[0]+3.3*math.cos(a_),SP[1],SP[2]+3.3*math.sin(a_)))],0.2,0,10,False,"ray",(simple("toysunray",(1.0,0.7,0.2),0.5,0.3,emit=(1.0,0.6,0.15),es=5.0),None))
    aim(light('SUN',(0,0,20),1.6,(1.0,0.86,0.66)),(-7,-9,-17))
    rd=random.Random(5)
    for i in range(9):
        f=((rd.random()+T*1.2)%1.0); p=Vector(SP).lerp(Vector((0.5+rd.uniform(-0.8,0.8),-1.5+rd.uniform(-0.5,0.5),6.5+rd.uniform(0,1.5))),f)
        cu=bpy.data.curves.new("let",'FONT'); cu.body="ATGC"[i%4]; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=1.1; cu.extrude=0.05
        o=bpy.data.objects.new("let",cu); link(o); o.location=p; o.rotation_euler=(1.4,0,rd.uniform(-0.4,0.4)); o.data.materials.append(REDT)
    C=(Vector((-6+3*e,-24,7)),Vector((1.5,0,6.0)),30); FST=9.0
elif SC==16:   # passed down: a family stands inside a big wooden picture frame; a red letter floats from the father to the boy
    import sys; sys.path.insert(0,os.path.join(here,'..','humans')); import hload, hmotion
    F=[("man",(-1.6,0,0),5,10.0),("woman",(1.6,0,0),-5,9.6),("boy",(0.0,-0.8,0),0,6.6)]
    for nm,loc,yw,_ in F:
        rig=hload.load_character(nm,lib=os.path.join(here,'..','humans','lib'),location=(0,0,0),yaw=yw,scale=1.0)
        hmotion.apply_bvh(rig,os.path.join(here,'..','humans','mocap','82_08.bvh'),frame_start=1,src_start=30+40*len(nm),src_end=30+40*len(nm)+4*120,in_place=True)
        PE=bpy.data.objects.new(nm+"root",None); link(PE); PE.location=loc; PE.scale=(5.6,5.6,5.6)
        for o in list(rig.users_collection[0].objects):
            if o.parent is None: o.parent=PE
    S.frame_set(1+int(T*60))
    WF=wood_mat("framewd") if "wood_mat" in globals() else simple("framewd",(0.42,0.22,0.10),0.6,0.4)
    for (x,z,w,h) in ((0,0.4,22,0.8),(0,14.6,22,0.8),(-10.6,7.5,0.8,14.2),(10.6,7.5,0.8,14.2)): box("frame",(x,1.2,z),(w,1.2,h),WF,0.2)
    box("photoback",(0,1.9,7.5),(21,0.2,14),nmat("photobg",[(0.3,(0.80,0.74,0.62)),(0.8,(0.90,0.86,0.76))],scale=3.0,rough=0.8,bump=0.1),0.0)
    f_=sm((T-0.15)/0.7); P0=Vector((-1.6,-0.6,8.4)); P1=Vector((0.0,-1.2,5.6)); p=P0.lerp(P1,f_)+Vector((0,0,1.6*math.sin(math.pi*f_)))
    cu=bpy.data.curves.new("let",'FONT'); cu.body="T"; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=1.1; cu.extrude=0.06
    o=bpy.data.objects.new("let",cu); link(o); o.location=p; o.rotation_euler=(1.4,0,0.2*math.sin(T*6)); o.data.materials.append(simple("redbright",(0.9,0.03,0.02),0.4,0.2,emit=(1.0,0.05,0.02),es=3.0))
    light('POINT',tuple(p+Vector((0,-0.6,0))),40,(1.0,0.2,0.1))
    C=(Vector((1.5,-26+3*e,8.0)),Vector((0,0,6.8)),32); FST=10.0
else:          # 13: the cloud of tags swirls back into one cell with one red tile; pull back: it sits on a slide under a lab microscope
    ZS=6.0; k_=sm(T/0.45); rb=random.Random(9)
    for j in range(200):
        if k_>=0.98: break
        a_=rb.uniform(0,6.283)+k_*3.0; R_=rb.uniform(3,13)*(1-k_); el=rb.uniform(-0.3,1.0)
        p=Vector((R_*math.cos(a_),R_*0.5*math.sin(a_),ZS+1.8+R_*0.55*(0.6+el)*(1-k_)+2.0*k_))
        tag(tuple(p),(rb.uniform(-0.5,0.5),rb.uniform(-0.5,0.5),rb.uniform(-1,1)),TAGC[j%7],(0.45+0.25*rb.random())*(1-0.7*k_))
    cell((0,0,ZS+0.25),2.6,1,red=1.0)
    WHM=simple("microw",(0.88,0.88,0.86),0.35,0.2,coat=0.3); GRM=simple("microg",(0.16,0.17,0.19),0.4,0.2); MET=simple("microm",(0.75,0.76,0.78),0.3,0.2,metal=1.0)
    box("slide",(0,0,ZS+0.12),(12,4.5,0.22),simple("slideg",(0.92,0.96,1.0),0.05,0.0,trans=1.0,ior=1.5),0.05)
    box("stage",(0,0,ZS-0.5),(18,14,1.0),GRM,0.3)
    for sg in (-1,1): box("clip",(sg*5.5,-1.5,ZS+0.3),(1.2,4.0,0.15),MET,0.05)
    box("base",(0,9,0.9),(20,22,1.8),WHM,0.8); box("pillar",(0,13,6),(5,5,9),WHM,0.8)
    sweep(catmull([Vector((0,14,9)),Vector((0,15,14)),Vector((0,11,18.5)),Vector((0,5,19.5))],10),2.6,0,32,False,"arm",(WHM,None))
    box("head",(0,2.5,19.0),(6,7,4),WHM,1.0)
    for k,(ox,ln) in enumerate(((-1.4,4.0),(1.4,3.4))): sweep([Vector((ox,0.4,17.1)),Vector((ox,0.4,17.1-ln))],0.8-0.12*k,0,32,False,"objective",(MET if k else GRM,None))
    sweep([Vector((0,3,21.0)),Vector((0,0.5,26.5))],1.1,0,32,False,"eyepiece",(GRM,None))
    for sg in (-1,1): sph((sg*11,9,4.5),1.6,GRM,(0.5,1,1),32)
    pb=sm((T-0.5)/0.5)
    if T<0.5: C=(Vector((0,-11-6*(1-k_),ZS+3.0+2*(1-k_))),Vector((0.3,0,ZS+2.0+1.0*(1-k_))),36); FST=5.0
    else: C=(Vector((4+10*pb,-12-36*pb,ZS+6+12*pb)),Vector((0,2+3*pb,ZS+2+8*pb)),36); FST=6.0+20*pb

# ============================ camera, render ============================
if os.environ.get('CHK'): exec(open(os.environ['CHK']).read())
finish()
if RIG: studio_rig(C[0],C[1],*RIG)
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.05; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.05"))
import time as _t; _T0=_t.time()
S.view_settings.exposure=float(os.environ.get("EXP","0.0"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
