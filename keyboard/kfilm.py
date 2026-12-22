# Keyboard: "why your keyboard is not in ABC order" (line A, 1:1 remake of zhscience). SCN = script line, CT = 0..1.
# Our giant table (pine-green set): an 1870s front-strike typewriter, the piano-like first prototype, a phone.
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

GLOSS_OK=GLOSS_OK+("keyglass","chromek","screen","phoneglass","inkfresh")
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

FTOP=-18.0

# ============================ materials ============================
ENAMEL=nmat("enamelblack",[(0.30,(0.018,0.017,0.016)),(0.75,(0.05,0.047,0.044))],scale=9.0,rough=0.5,bump=0.35,bscale=220.0)   # old black japanning, worn
GOLD=simple("goldleaf",(0.80,0.58,0.22),0.42,0.15,metal=0.9)
STEEL=nmat("barsteel",[(0.3,(0.42,0.42,0.43)),(0.8,(0.62,0.62,0.63))],scale=14.0,rough=0.42,bump=0.3,bscale=400.0)
STEEL.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=0.9
CHROME=simple("chromek",(0.78,0.78,0.80),0.26,0.05,metal=1.0)
KEYG=simple("keyglass",(0.025,0.025,0.028),0.30,0.05,coat=0.4)
KEYW=simple("keyletter",(0.86,0.84,0.78),0.6,0.0)
RUBBER=simple("platenrubber",(0.035,0.033,0.032),0.8,0.4,bscale=300.0)
PAPER=nmat("paperfibre",[(0.3,(0.80,0.78,0.72)),(0.8,(0.87,0.85,0.80))],scale=40.0,rough=0.9,bump=0.25,bscale=900.0)
INK=simple("inkprint",(0.03,0.03,0.035),0.8,0.0)
RIBR=simple("ribbonred",(0.45,0.04,0.035),0.85,0.3,bscale=500.0)
RIBB=simple("ribbonblack",(0.03,0.03,0.03),0.85,0.3,bscale=500.0)
HOT=simple("barhot",(0.95,0.32,0.08),0.45,0.1,metal=0.3)        # the bar we follow: orange, like the original reel
BRASS=nmat("brassplate",[(0.3,(0.48,0.34,0.12)),(0.8,(0.66,0.50,0.20))],scale=12.0,rough=0.45,bump=0.3,bscale=300.0)
BRASS.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=0.85
WALNUT=nmat("walnutcase",[(0.25,(0.12,0.06,0.03)),(0.55,(0.22,0.11,0.05)),(0.85,(0.32,0.17,0.08))],scale=5.0,rough=0.6,bump=0.5,bscale=140.0)
IVORY=nmat("ivorykey",[(0.3,(0.80,0.76,0.66)),(0.8,(0.88,0.85,0.77))],scale=20.0,rough=0.5,bump=0.15,bscale=300.0)
EBONY=simple("ebonykey",(0.03,0.025,0.022),0.45,0.2)

# ============================ the 1870s typewriter ============================
OY=1.6; ZS=6.2; PR=0.9            # basket centre (y), strike point height, platen radius
PC=Vector((0,OY+PR,ZS))           # platen axis centre; its front face is the strike point S
SP=Vector((0,OY-0.02,ZS))
BR=3.2; BZ=3.0                    # pivot arc radius and height
ROWS=["ZXCVBNM","ASDFGHJKL","QWERTYUIOP","2345678965"]
def key_pos(r,i,n):
    x=(i-(n-1)/2)*1.36+0.32*(r-1); y=-6.0+r*1.22; z=2.25+r*0.55
    return Vector((x,y,z))
def keycap(c,ch,mat_ring=None,lift=0.0,pressed=0.0,tilt=(0,0,0),stem=True,glow=None):
    c=Vector(c)+Vector((0,0,lift-0.35*pressed))
    if stem: sweep([c-Vector((0,0,0.05)),Vector((c.x,c.y+0.35,1.4))],0.06,0,8,False,"keystem",(STEEL,None))
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=0.47,depth=0.16,location=tuple(c),rotation=tilt); cap=put(bpy.context.object,KEYG)
    for p in cap.data.polygons: p.use_smooth=True
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5,minor_radius=0.065,location=tuple(c+Vector((0,0,0.02))),rotation=tilt,major_segments=40,minor_segments=10)
    put(bpy.context.object,mat_ring or CHROME)
    if glow is not None:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.64,minor_radius=0.06,location=tuple(c+Vector((0,0,-0.02))),rotation=tilt,major_segments=40,minor_segments=8)
        put(bpy.context.object,simple("sunring",(1.0,0.7,0.3),0.4,0.0,emit=(1.0,0.62,0.25),es=30.0*glow)); bpy.context.object.visible_shadow=False
    t=text3d(ch,tuple(c+Vector((0,0,0.085))),0.66,KEYW,rot=tilt,ext=0.004); t.data.bevel_depth=0.0
    return cap
def bar_dir(k,N,th):
    a=math.radians(198+(342-198)*k/(N-1)); rad=Vector((math.cos(a),math.sin(a),0))
    P=Vector((0,OY,BZ))+rad*BR; L_=(SP-P).length
    return P,rad,L_,(rad*math.cos(th)+Vector((0,0,1))*math.sin(th))
TH0=math.radians(-34); TH1=None
def typebar(k,N,u,mat=None):
    """bar k of N; u 0 = resting in the basket, 1 = slug on the paper"""
    P,rad,L_,_=bar_dir(k,N,0)
    th1=math.atan2((SP-P).z,-(SP-P).dot(rad))      # angle above the inward horizontal
    th1=math.pi-th1
    th=TH0+(th1-TH0)*u
    d=rad*math.cos(th)+Vector((0,0,1))*math.sin(th)
    tip=P+d*(L_-0.18)
    side=Vector((0,0,1)).cross(rad).normalized()
    m=mat or STEEL
    # flat bar: a thin plate along d, wider near the pivot (like the real stamped bars)
    bm=bmesh.new(); up=d.cross(side).normalized()
    pts=[(0.0,0.12),(0.15,0.08),(0.85,0.055),(1.0,0.06)]
    vs=[]
    for f,w in pts:
        q=P+d*(L_-0.18)*f
        vs.append([bm.verts.new(q+side*sx*0.04+up*sy*w) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))])
    for j in range(len(vs)-1):
        for i in range(4): bm.faces.new((vs[j][i],vs[j][(i+1)%4],vs[j+1][(i+1)%4],vs[j+1][i]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    from_bm(bm,"typebar",[m],False,0)
    o=box("typeslug",tuple(tip),(0.14,0.30,0.22),m,0.03); o.location=tip; o.rotation_euler=d.to_track_quat('Y','Z').to_euler()
    return tip,d
def typewriter(press=None,jam=None,lifted=None,glowrow=None,plate1874=False,swaps=None,keys=True):
    # base plinth + side frames + back
    box("plinth",(0,0,0.45),(16.8,13.4,0.9),ENAMEL,0.25)
    for sx in (-1,1):
        bm=bmesh.new(); prof=[(-6.6,0.9),(-6.6,1.7),(-1.6,3.7),(0.6,6.0),(1.4,7.1),(4.9,7.1),(6.1,5.6),(6.1,0.9)]
        a=[bm.verts.new((sx*7.9,y,z)) for y,z in prof]; b=[bm.verts.new((sx*8.4,y,z)) for y,z in prof]
        bm.faces.new(a); bm.faces.new(b[::-1])
        for i in range(len(prof)): bm.faces.new((a[i],a[(i+1)%len(prof)],b[(i+1)%len(prof)],b[i]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        o=from_bm(bm,"sideframe",[ENAMEL],False,0); md=o.modifiers.new("b","BEVEL"); md.width=0.12; md.segments=3
        # gold pinstripe following the frame edge, a hair inside it
        pin=[Vector((sx*8.42,y*0.93,0.9+(z-0.9)*0.9+0.15)) for y,z in prof[1:-1]]
        sweep(pin,0.035,0,6,False,"pinstripe",(GOLD,None))
        sweep([Vector((sx*8.42,-6.0,1.25)),Vector((sx*8.42,5.6,1.25))],0.03,0,6,False,"pinstripe",(GOLD,None))
    box("backpanel",(0,5.85,3.6),(16.0,0.5,5.4),ENAMEL,0.15)
    box("frontrail",(0,-6.55,1.15),(16.0,0.35,0.6),ENAMEL,0.1)
    t=text3d("THE  TYPE-WRITER",(0,-6.74,1.15),0.42,GOLD,rot=(math.pi/2,0,0),ext=0.004)
    # sloping key deck under the levers
    deck=box("keydeck",(0,-3.9,1.75),(15.4,6.2,0.18),ENAMEL,0.05,rot=(math.atan2(2.0,5.0),0,0))
    # crescent that the resting bars lie on
    bpy.ops.mesh.primitive_torus_add(major_radius=6.9,minor_radius=0.18,location=(0,OY,1.55),major_segments=96,minor_segments=10); seg=bpy.context.object; put(seg,ENAMEL)
    bm=bmesh.new(); bm.from_mesh(seg.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y>-1.5],context='VERTS'); bm.to_mesh(seg.data); bm.free()
    # platen, knobs, paper, ribbon, carriage
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=PR,depth=14.6,location=tuple(PC),rotation=(0,math.pi/2,0)); put(bpy.context.object,RUBBER)
    for p in bpy.context.object.data.polygons: p.use_smooth=True
    for sx in (-1,1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.75,depth=0.55,location=(sx*7.65+sx*1.1,PC.y,PC.z),rotation=(0,math.pi/2,0)); put(bpy.context.object,RUBBER)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.32,depth=0.6,location=(sx*7.65+sx*1.45,PC.y,PC.z),rotation=(0,math.pi/2,0)); put(bpy.context.object,CHROME)
    box("carriagerail",(0,PC.y+1.35,ZS+0.55),(17.2,0.45,0.35),CHROME,0.08)
    box("carriagerail2",(0,PC.y+1.35,ZS-0.35),(17.2,0.35,0.30),ENAMEL,0.06)
    sweep(catmull([Vector((-8.4,PC.y-0.2,ZS+0.6)),Vector((-9.4,PC.y-1.0,ZS+1.2)),Vector((-10.2,PC.y-2.4,ZS+1.0)),Vector((-10.4,PC.y-3.2,ZS+0.7))],8),0.11,0,10,False,"returnlever",(CHROME,None))
    sph(Vector((-10.4,PC.y-3.3,ZS+0.7)),0.28,CHROME,(1,1,1),20)
    pr=PR+0.03; bm=bmesh.new(); prof=[]
    for j in range(25):
        ph=math.radians(-90+180*j/24); prof.append((PC.y-pr*math.cos(ph),PC.z+pr*math.sin(ph)))
    for j in range(1,7): prof.append((PC.y+0.11*j,PC.z+pr+0.95*j))
    W_=10.4
    A=[bm.verts.new((-W_/2,y,z)) for y,z in prof]; B=[bm.verts.new((W_/2,y,z)) for y,z in prof]
    for i in range(len(prof)-1): bm.faces.new((A[i],B[i],B[i+1],A[i+1]))
    from_bm(bm,"paper",[PAPER],True,0)
    # typed lines on the sheet above the platen (printed ink, lying on the paper)
    ln=["Dear Sir,","the new machine writes","faster than any pen."]
    for j,s in enumerate(ln):
        jj=2-j; y=PC.y+0.11*(1.4+jj*1.5)-0.03; z=PC.z+pr+0.95*(1.4+jj*1.5)
        tt=text3d(s,(-4.6+len(s)*0.135,y,z),0.42,INK,rot=(math.pi/2-math.atan2(0.11,0.95),0,0),ext=0.002,font='rubik-la.ttf'); tt.data.bevel_depth=0.0
        tt.location.x=-4.4; tt.data.align_x='LEFT'
    # ribbon: two spools and the band across the strike point
    for sx in (-1,1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.0,depth=0.35,location=(sx*5.2,OY+0.4,ZS-0.9)); put(bpy.context.object,CHROME)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.75,depth=0.5,location=(sx*5.2,OY+0.4,ZS-0.62)); put(bpy.context.object,RIBB)
    box("ribbonred",(0,SP.y-0.06,ZS-0.12),(10.0,0.03,0.22),RIBR,0.0)
    box("ribbonblack",(0,SP.y-0.06,ZS+0.10),(10.0,0.03,0.22),RIBB,0.0)
    box("ribbonguide",(0,SP.y-0.12,ZS-0.42),(1.2,0.05,0.18),CHROME,0.02)
    # the type bar basket: 40 bars fanned round the strike point, hinged in one curved steel segment
    seg_pts=[Vector((0,OY,BZ))+Vector((math.cos(math.radians(a_)),math.sin(math.radians(a_)),0))*BR for a_ in range(192,350,4)]
    sweep(seg_pts,0.13,0,16,False,"segmentarc",(ENAMEL,None))
    seg_pts2=[Vector((0,OY,BZ-0.35))+Vector((math.cos(math.radians(a_)),math.sin(math.radians(a_)),0))*(BR+0.15) for a_ in range(192,350,4)]
    sweep(seg_pts2,0.16,0,12,False,"segmentbase",(ENAMEL,None))
    NB=40; hot={}
    if press is not None: hot[press[0]]=press[1]
    if jam: hot[jam[0]]=jam[2]; hot[jam[1]]=jam[2]-0.05
    tips={}
    for k in range(NB):
        u=hot.get(k,0.0); tips[k]=typebar(k,NB,u,HOT if k in hot else None)
    # keys
    if keys:
        for r,row in enumerate(ROWS):
            for i,ch in enumerate(row):
                c=key_pos(r,i,len(row)); lf=0.0; tl=(0,0,0); dx=Vector((0,0,0))
                if lifted and (r,i) in lifted: lf,dx,tl=lifted[(r,i)]
                g=None
                if glowrow is not None and r==2 and i<6: g=max(0.0,min(1.0,(glowrow*6.0-i)))
                pressed=1.0 if (press is not None and r==2 and ch==press[2]) else 0.0
                keycap(c+dx,ch,lift=lf,tilt=tl,stem=(lf<0.3),glow=g,pressed=pressed*press[1] if press else 0.0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.16,depth=11.0,location=(0.2,-7.15,1.65),rotation=(0,math.pi/2,0)); put(bpy.context.object,WALNUT)  # space bar (wood)
    if plate1874:
        box("plate1874",(5.2,-6.76,0.46),(3.4,0.06,0.70),BRASS,0.03)
        t=text3d("1874",(5.2,-6.80,0.46),0.55,INK,rot=(math.pi/2,0,0),ext=0.004); t.data.bevel_depth=0.0
    return tips
def key_lights(c,k=1.0):
    aim(light('AREA',tuple(c+Vector((-22,-24,26))),9000*k,(1.0,0.86,0.68),14),tuple(c))
    aim(light('AREA',tuple(c+Vector((26,-14,8))),1600*k,(0.70,0.80,1.0),16),tuple(c))
    aim(light('AREA',tuple(c+Vector((8,26,18))),5000*k,(1.0,0.74,0.48),8),tuple(c))

# ============================ the 1868 piano-like prototype ============================
def prototype(c):
    c=Vector(c)
    box("protocase",tuple(c+Vector((0,0,2.2))),(16,8,2.0),WALNUT,0.2)
    for sx in (-1,1):
        for sy in (-1,1):
            p=c+Vector((sx*7.2,sy*3.2,0))
            sweep(catmull([p,p+Vector((0,0,0.6)),p+Vector((0,0,1.2))],4),0.32,0,16,False,"protoleg",(WALNUT,None),rfun=lambda j,k:1.0+0.25*math.sin(j*1.3))
    # front row: long ivory keys A..M; back row: raised ebony keys N..Z (both in alphabet order)
    for i,ch in enumerate("ABCDEFGHIJKLM"):
        x=(i-6)*1.12+c.x; box("ivk",(x,c.y-4.3,c.z+3.3),(1.0,3.0,0.42),IVORY,0.06)
        t=text3d(ch,(x,c.y-5.1,c.z+3.52),0.78,INK,rot=(0,0,0),ext=0.004); t.data.bevel_depth=0.0
    for i,ch in enumerate("NOPQRSTUVWXYZ"):
        x=(i-6)*1.12+c.x+0.0; box("ebk",(x,c.y-3.0,c.z+3.75),(0.72,1.9,0.5),EBONY,0.05)
        t=text3d(ch,(x,c.y-3.4,c.z+4.01),0.58,KEYW,rot=(0,0,0),ext=0.004); t.data.bevel_depth=0.0
    box("protorail",(c.x,c.y-2.0,c.z+3.9),(15.6,0.4,0.8),WALNUT,0.08)
    # a small iron frame with the platen and a sheet on top, behind the keys
    for sx in (-1,1):
        sweep([c+Vector((sx*6.0,1.5,3.2)),c+Vector((sx*6.0,1.5,7.0))],0.22,0,12,False,"protopost",(ENAMEL,None))
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.7,depth=12.6,location=tuple(c+Vector((0,1.5,7.2))),rotation=(0,math.pi/2,0)); put(bpy.context.object,RUBBER)
    bm=bmesh.new(); prof=[(1.5-0.74*math.cos(math.radians(-90+180*j/16)),7.2+0.74*math.sin(math.radians(-90+180*j/16))) for j in range(17)]+[(1.5+0.1*j,7.94+0.8*j) for j in range(1,7)]
    A=[bm.verts.new((c.x-4.5,c.y+y,c.z+z)) for y,z in prof]; B=[bm.verts.new((c.x+4.5,c.y+y,c.z+z)) for y,z in prof]
    for i in range(len(prof)-1): bm.faces.new((A[i],B[i],B[i+1],A[i+1]))
    from_bm(bm,"protopaper",[PAPER],True,0)
    for k in range(28):     # upstrike: a ring of bars under the platen, all aimed up at one point
        a_=2*math.pi*k/28; p=c+Vector((2.6*math.cos(a_),1.5+2.6*math.sin(a_)*0.55,3.35))
        sweep([p,c+Vector((0.35*math.cos(a_),1.5+0.35*math.sin(a_)*0.55,6.4))],0.05,0,6,False,"protobar",(STEEL,None))
    bpy.ops.mesh.primitive_torus_add(major_radius=2.6,minor_radius=0.14,location=tuple(c+Vector((0,1.5,3.35))),major_segments=64,minor_segments=8); bpy.context.object.scale=(1,0.55,1); put(bpy.context.object,ENAMEL)
    t=text3d("A B C D",(c.x-1.8,c.y+1.5+0.1*3,c.z+7.94+0.8*3),0.45,INK,rot=(math.pi/2-0.12,0,0),ext=0.002); t.data.bevel_depth=0.0

# ============================ the phone ============================
def phone_tex(path):
    from PIL import Image, ImageDraw, ImageFont
    W_,H_=540,1170; im=Image.new('RGB',(W_,H_),(18,18,22)); d=ImageDraw.Draw(im)
    fl=ImageFont.truetype(os.path.join(here,'..','popcorn','rubik-la.ttf'),34); fh=ImageFont.truetype(os.path.join(here,'..','popcorn','rubik-he.ttf'),34)
    d.rounded_rectangle((330,150,510,230),26,fill=(40,120,250)); d.text((420,190),"hi!",font=fl,fill=(255,255,255),anchor="mm")
    d.rounded_rectangle((30,270,230,350),26,fill=(52,52,58)); d.text((130,310),"hey :)",font=fl,fill=(235,235,240),anchor="mm")
    d.rounded_rectangle((20,610,520,680),30,fill=(44,44,50)); d.text((50,645),"qwerty|",font=fl,fill=(235,235,240),anchor="lm")
    d.rectangle((0,700,W_,H_),fill=(32,32,38))
    rows=["QWERTYUIOP","ASDFGHJKL","ZXCVBNM"]
    for r,row in enumerate(rows):
        n=len(row); kw=48; gap=5; tot=n*kw+(n-1)*gap; x0=(W_-tot)/2
        for i,ch in enumerate(row):
            x=x0+i*(kw+gap); y=730+r*88
            d.rounded_rectangle((x,y,x+kw,y+72),9,fill=(80,80,88)); d.text((x+kw/2,y+36),ch,font=fl,fill=(250,250,252),anchor='mm')
    d.rounded_rectangle((130,1000,410,1072),9,fill=(80,80,88))
    im.save(path); return path
def phone(c,yaw=0.0):
    c=Vector(c)
    o=box("phonebody",tuple(c+Vector((0,0,0.22))),(3.6,7.6,0.42),simple("phoneframe",(0.12,0.12,0.13),0.45,0.1,metal=0.6),0.35,rot=(0,0,yaw))
    m,nt,b=NM("screenphone"); tc=N(nt,"ShaderNodeTexCoord"); im=N(nt,"ShaderNodeTexImage"); im.image=bpy.data.images.load(phone_tex('/tmp/kb_phone.png'))
    L(nt,tc.outputs["UV"],im.inputs["Vector"]); L(nt,im.outputs["Color"],b.inputs["Base Color"]); L(nt,im.outputs["Color"],b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value=1.2; b.inputs["Roughness"].default_value=0.3; b.inputs["Coat Weight"].default_value=0.05; b.inputs["Specular IOR Level"].default_value=0.15
    bpy.ops.mesh.primitive_plane_add(size=1,location=tuple(c+Vector((0,0,0.445))),rotation=(0,0,yaw)); sc=bpy.context.object; sc.scale=(3.3,7.2,1); put(sc,m)
    return o

# ============================ scenes ============================
SC=SCN; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
e=sm(T)
stage_on()
if SC==1:     # hook: the top row lifts off and starts sorting itself into ABC
    lifted={}
    order="QWERTYUIOP"; tgt="EIOPQRTUWY"
    for i,ch in enumerate(order):
        j=tgt.index(ch); fr=key_pos(2,i,10); to=key_pos(2,j,10)
        u=sm((T-0.05*i)*1.5); h=(2.6+0.5*(i%3))*math.sin(math.pi*u)
        lifted[(2,i)]=(h,(to-fr)*u,(0.12*math.sin(6*u+i),0.10*math.cos(5*u+i),0))
    typewriter(lifted=lifted)
    C=(Vector((3.0,-20.5,11.5))+Vector((-1.2,3.0,-1.2))*e,Vector((0.0,-2.6,4.8)),34); FST=5.0
    key_lights(Vector((0,-2,3)))
elif SC==2:   # the first machine looked like a piano: two rows, A B C D in order
    prototype(Vector((0,0,0)))
    C=(Vector((-10,-24,12))+Vector((6,2.0,-1.5))*e,Vector((-2+3*e,-2.5,4.4)),34); FST=5.0
    key_lights(Vector((0,-2,3)))
elif SC==3:   # press a key: its bar flies up and hits the paper
    k=21
    u=sm(T/0.75)
    tips=typewriter(press=(k,u,"Y"))
    zz=ZS+0.5; yy=PC.y-math.sqrt(max(0.0,(PR+0.035)**2-0.5**2)); rx=math.pi/2-math.asin(0.5/(PR+0.035))
    for i_,ch in enumerate("THE KE"):
        if ch!=" ": t_=text3d(ch,(-0.34*(6-i_),yy,zz),0.34,INK,rot=(rx,0,0),ext=0.002); t_.data.bevel_depth=0.0
    if T>0.72: t_=text3d("Y",(0.0,yy-0.003,zz),0.34,simple("inkfresh",(0.02,0.02,0.03),0.7,0.0),rot=(rx,0,0),ext=0.002); t_.data.bevel_depth=0.0
    C=(Vector((10.5,-3.8,8.8))+Vector((-0.8,0.6,-0.3))*e,Vector((0.2,OY-0.8,5.0)),38); FST=3.5
    key_lights(Vector((0,OY,ZS)),0.8)
elif SC==4:   # two neighbours fast: the bars collide and jam
    u=0.84+0.08*sm(T/0.5)
    typewriter(jam=(19,22,u))
    C=(Vector((-9.5,-3.2,8.6))+Vector((0.8,0.6,-0.3))*e,Vector((0.0,OY-0.5,5.6)),46); FST=3.0
    key_lights(Vector((0,OY,ZS)),0.8)
elif SC==6:   # letters used together most are moved apart: T and H, E and R fly to new places
    lifted={}
    moves=[((2,4),(2,1),0),((1,5),(0,6),0.15),((2,2),(1,0),0.3),((2,3),(2,8),0.45)]
    for (fr,to,dl) in moves:
        u=sm((T-dl)*1.6); a=key_pos(fr[0],fr[1],len(ROWS[fr[0]])); b=key_pos(to[0],to[1],len(ROWS[to[0]]))
        lifted[fr]=(2.4*math.sin(math.pi*u),(b-a)*u,(0.3*math.sin(5*u),0.25*math.sin(4*u+1),0))
    typewriter(lifted=lifted)
    C=(Vector((-6.0,-20.5,12.5))+Vector((2.5,2.5,-1.0))*e,Vector((0.0,-3.6,3.6)),36); FST=5.0
    key_lights(Vector((0,-2,3)))
elif SC==7:   # 1874: the machine goes on sale with Q W E R T Y
    typewriter(glowrow=T,plate1874=True)
    C=(Vector((15,-23,12))+Vector((-3,3,-1.5))*e,Vector((0.5,-2.0,3.2)),34); FST=6.0
    key_lights(Vector((0,0,3)),1.1)
elif SC==8:   # today: no bars to jam, the same row sits in your phone
    typewriter()
    phone(Vector((5.0,-13.8,0.0)),yaw=0.30)
    C=(Vector((11,-27,8.5))+Vector((-2,2.5,-1.5))*e,Vector((3.0,-9.5,1.4)),38); FST=4.0
    key_lights(Vector((6,-8,1)),1.0)
elif SC==9:   # close on the phone: QWERTY, 150 years later
    typewriter()
    phone(Vector((5.0,-13.8,0.0)),yaw=0.30)
    C=(Vector((5.6,-21.0,4.6))+Vector((0.2,0.8,-0.5))*e,Vector((5.0,-15.2,0.45)),46); FST=2.4
    key_lights(Vector((9,-12,1)),0.7)

if os.environ.get('CHK'): exec(open(os.environ['CHK']).read())
finish()
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.05; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.05"))
S.view_settings.exposure=float(os.environ.get("EXP","-0.55"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else: bpy.ops.render.render(write_still=True); post()
