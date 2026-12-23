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
BARS=nmat("barsteelold",[(0.25,(0.13,0.12,0.11)),(0.6,(0.24,0.22,0.20)),(0.9,(0.34,0.27,0.18))],scale=22.0,rough=0.66,bump=0.55,bscale=520.0)   # old type bars: dark oiled steel with brown wear (Levi review 23.12: not a shiny lampshade)
BARS.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=0.75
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

# ============================ printed textures (PIL) ============================
def _font(sz,mono=True):
    from PIL import ImageFont
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f,sz)
    return ImageFont.truetype(os.path.join(here,'..','popcorn','rubik-la.ttf'),sz)
def bouquet(d,cx,cy,s,seed):
    """painted flower bouquet like the S&G decals: stems, leaves, layered roses with shading, buds, small blossoms"""
    import random as R_; r=R_.Random(seed)
    for i in range(14):     # stems
        a=r.uniform(-0.6,0.6); d.line((cx,cy+s*0.9,cx+math.sin(a)*s*0.9,cy-math.cos(a)*s*0.3),fill=(40,80,35),width=4)
    for i in range(34):     # leaves: two-tone with a vein
        a=r.uniform(0,6.28); L_=r.uniform(0.45,1.05)*s
        x=cx+math.cos(a)*L_; y=cy+math.sin(a)*L_*0.75; g=r.randint(80,130)
        d.ellipse((x-s*0.17,y-s*0.07,x+s*0.17,y+s*0.07),fill=(r.randint(25,50),g,r.randint(25,45)))
        d.ellipse((x-s*0.13,y-s*0.05,x+s*0.03,y+s*0.03),fill=(r.randint(45,70),g+35,r.randint(40,60)))
        d.line((x-s*0.15,y,x+s*0.15,y),fill=(20,55,25),width=2)
    cols=[(185,30,40),(220,95,115),(235,185,60),(240,232,210),(160,50,130),(230,120,50)]
    for i in range(12):
        x=cx+r.gauss(0,s*0.36); y=cy+r.gauss(0,s*0.26); rr=r.uniform(0.15,0.27)*s; c=r.choice(cols)
        for layer,(k_,f_) in enumerate(((10,1.0),(8,0.75),(6,0.5),(4,0.28))):
            for k in range(k_):
                a=k*6.28/k_+layer*0.4+r.random()*0.3; px=x+math.cos(a)*rr*0.45*f_; py=y+math.sin(a)*rr*0.40*f_
                sh=0.55+0.45*(layer/3.0); cc=tuple(int(min(255,v*sh+40*(1-f_))) for v in c)
                d.ellipse((px-rr*0.42*f_,py-rr*0.36*f_,px+rr*0.42*f_,py+rr*0.36*f_),fill=cc,outline=tuple(int(v*0.55) for v in c))
        d.ellipse((x-rr*0.12,y-rr*0.10,x+rr*0.12,y+rr*0.10),fill=tuple(int(v*0.45) for v in c))
    for i in range(18):     # buds and tiny blossoms
        x=cx+r.gauss(0,s*0.55); y=cy+r.gauss(0,s*0.38); rr=r.uniform(0.04,0.08)*s; c=r.choice(cols)
        d.ellipse((x-rr,y-rr*1.3,x+rr,y+rr*1.3),fill=c,outline=tuple(int(v*0.5) for v in c))
def scroll_border(d,W_,H_,m,gold=(190,140,55)):
    d.rectangle((m,m,W_-m,H_-m),outline=gold,width=6); d.rectangle((m+18,m+18,W_-m-18,H_-m-18),outline=gold,width=2)
    for (cx,cy,sx,sy) in ((m+18,m+18,1,1),(W_-m-18,m+18,-1,1),(m+18,H_-m-18,1,-1),(W_-m-18,H_-m-18,-1,-1)):
        for k in range(5):
            rr=30+k*22; d.arc((cx-rr,cy-rr,cx+rr,cy+rr),0 if sx>0 and sy>0 else (90 if sx<0 and sy>0 else (270 if sx>0 else 180)),(90 if sx>0 and sy>0 else (180 if sx<0 and sy>0 else (360 if sx>0 else 270))),fill=gold,width=3)
        for k in range(6):
            x=cx+sx*(40+k*30); y=cy+sy*(14+8*math.sin(k)); d.ellipse((x-9,y-5,x+9,y+5),outline=gold,width=2)
def panel_tex(path,two=True,seed=1):
    from PIL import Image, ImageDraw, ImageFilter
    import random as R_; r=R_.Random(seed)
    W_,H_=900,1100 if two else 900; im=Image.new('RGB',(W_,H_),(10,9,8)); d=ImageDraw.Draw(im)
    for i in range(4000):
        x=r.randint(0,W_); y=r.randint(0,H_); v=r.randint(6,24); d.point((x,y),fill=(v,v-1,v-2))
    scroll_border(d,W_,H_,30)
    if two:
        d.line((60,H_*0.36,W_-60,H_*0.36),fill=(190,140,55),width=4)
        bouquet(d,W_/2,H_*0.20,150,seed); bouquet(d,W_/2,H_*0.64,170,seed+5)
    else: bouquet(d,W_/2,H_/2,170,seed)
    for i in range(60):    # wear: a few scratches through the paint
        x=r.randint(0,W_); y=r.randint(0,H_); d.line((x,y,x+r.randint(-60,60),y+r.randint(-8,8)),fill=(40,36,30),width=1)
    im=im.filter(ImageFilter.GaussianBlur(0.8)); im.save(path); return path
def paper_tex(path,lines,fresh=None,under=None):
    from PIL import Image, ImageDraw, ImageFilter
    import random as R_; r=R_.Random(3)
    W_,H_=900,1200; im=Image.new('RGB',(W_,H_),(226,220,204)); d=ImageDraw.Draw(im)
    for i in range(9000):
        x=r.randint(0,W_); y=r.randint(0,H_); v=r.randint(205,235); d.point((x,y),fill=(v,v-5,v-18))
    f=_font(40)
    for j,s in enumerate(lines):
        x=90
        for ch in s:     # each letter slightly uneven, like real type
            d.text((x,170+j*62+r.uniform(-2,2)),ch,font=f,fill=(int(25+r.uniform(0,30)),)*3); x+=24.5
    if under:
        x=90
        for i,ch in enumerate(under):
            col=(10,10,14) if (fresh and i==len(under)-1) else (int(30+r.uniform(0,25)),)*3
            d.text((x,H_-140),ch,font=f,fill=col); x+=24.5
    im=im.filter(ImageFilter.GaussianBlur(0.6)); im.save(path); return path
def tex_mat(name,path,rough=0.6,base=None,relief=0.0):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); im=N(nt,"ShaderNodeTexImage"); im.image=bpy.data.images.load(path,check_existing=True)
    L(nt,tc.outputs["UV"],im.inputs["Vector"]); L(nt,im.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=rough
    n=N(nt,"ShaderNodeTexNoise",Scale=300.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    bp=N(nt,"ShaderNodeBump",Strength=0.15,Distance=0.01); L(nt,n.outputs["Fac"],bp.inputs["Height"])
    if relief>0:     # paint stands up from the japanning: brighter paint = thicker layer
        bw=N(nt,"ShaderNodeRGBToBW"); L(nt,im.outputs["Color"],bw.inputs["Color"])
        bp2=N(nt,"ShaderNodeBump",Strength=relief,Distance=0.02); L(nt,bw.outputs["Val"],bp2.inputs["Height"]); L(nt,bp2.outputs["Normal"],bp.inputs["Normal"])
    L(nt,bp.outputs["Normal"],b.inputs["Normal"])
    return m
def tplane(name,c,w,h,rot,m):
    bpy.ops.mesh.primitive_plane_add(size=1,location=tuple(c),rotation=rot); o=bpy.context.object; o.name=name; o.scale=(w,h,1); put(o,m); return o

# ============================ Sholes & Glidden "Type-Writer", 1874 ============================
IV=nmat("ivorycap",[(0.3,(0.80,0.77,0.68)),(0.8,(0.88,0.85,0.77))],scale=25.0,rough=0.5,bump=0.1,bscale=400.0)
PC=Vector((0,1.9,15.1)); PR=1.1; SP=Vector((0,PC.y,PC.z-PR-0.03))
RR=2.4; RZ=9.0; NBAR=44
SG_ROWS=["AX&CVBN?;R","ZSDFGHJKLM","QWE.TYIUOP","23456789-,"]     # the real 1874 rows, front to back
def sg_key(r,i):
    return Vector(((i-4.5)*1.1+0.22*(r-1.5),-6.5+r*1.05,1.75+r*0.48))
def sg_cap(c,ch,lift=0.0,pressed=0.0,tilt=(0,0,0),glow=None,stem=True):
    c=Vector(c)+Vector((0,0,lift-0.30*pressed))
    if stem and lift<0.2: sweep([c-Vector((0,0,0.05)),Vector((c.x,c.y+0.2,0.9))],0.06,0,8,False,"keystem",(STEEL,None))
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=0.40,depth=0.14,location=tuple(c),rotation=tilt); cap=put(bpy.context.object,IV)
    for p in cap.data.polygons: p.use_smooth=True
    bpy.ops.mesh.primitive_torus_add(major_radius=0.42,minor_radius=0.05,location=tuple(c+Vector((0,0,0.02))),rotation=tilt,major_segments=40,minor_segments=8); put(bpy.context.object,CHROME)
    if glow is not None and glow>0.01:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.50,minor_radius=0.06,location=tuple(c+Vector((0,0,-0.04))),rotation=tilt,major_segments=40,minor_segments=8)
        put(bpy.context.object,simple("sunring",(1.0,0.7,0.3),0.4,0.0,emit=(1.0,0.62,0.25),es=30.0*glow)); bpy.context.object.visible_shadow=False
    t=text3d(ch,tuple(c+Vector((0,0,0.075))),0.52,INK,rot=tilt,ext=0.002); t.data.bevel_depth=0.0
def sg_bar(k,u,m=None,wire=True):
    a=2*math.pi*(k+0.5)/NBAR; rad=Vector((math.cos(a),math.sin(a),0)); P=Vector((0,PC.y,RZ))+rad*RR
    L_=(SP-P).length; th0=math.radians(-78); th1=math.pi-math.atan2((SP-P).z,RR)
    th=th0+(th1-th0)*u; d=rad*math.cos(th)+Vector((0,0,1))*math.sin(th)
    side=Vector((0,0,1)).cross(rad).normalized(); up=d.cross(side).normalized()
    bm=bmesh.new(); vs=[]
    for f,w in ((0.0,0.13),(0.12,0.09),(0.9,0.06),(1.0,0.07)):
        q=P+d*(L_-0.2)*f; vs.append([bm.verts.new(q+side*sx*0.045+up*sy*w) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))])
    for j in range(len(vs)-1):
        for i in range(4): bm.faces.new((vs[j][i],vs[j][(i+1)%4],vs[j+1][(i+1)%4],vs[j+1][i]))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    from_bm(bm,"typebar",[m or BARS],False,0)
    tip=P+d*(L_-0.12); o=box("typeslug",tuple(tip),(0.20,0.34,0.24),m or BRASS,0.03); o.location=tip; o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    if wire:
        q=P+d*(L_*0.28); sweep([q,Vector((q.x*0.8,q.y*0.8+0.3,0.85))],0.022,0,6,False,"pullwire",(BARS,None))
    return tip
def sg(cut=False,press=None,jam=None,lifted=None,glowrow=None,plate=False,under="THE KE",fresh=False,keys=True):
    # base and keyboard tray
    box("sgbase",(0,-0.6,0.45),(13.2,13.4,0.9),ENAMEL,0.2)
    box("sgkeybed",(0,-4.6,1.15),(12.4,5.0,0.5),ENAMEL,0.12,rot=(math.atan2(1.4,4.2),0,0))
    box("sgfrontwood",(0,-7.45,0.85),(12.2,0.45,0.55),WALNUT,0.1)
    # side panels with gold borders and a small bouquet
    side_m=tex_mat("sgsidepaint",panel_tex('/tmp/kb_side.png',two=False,seed=7),rough=0.55,relief=0.6)
    prof=[(-7.2,0.9),(-7.2,1.4),(-2.6,3.2),(-2.2,3.6),(-1.3,13.2),(-1.0,13.7),(5.6,13.7),(5.6,0.9)]
    for sx in (-1,1):
        if cut and sx<0: continue
        bm=bmesh.new(); A=[bm.verts.new((sx*6.25,y,z)) for y,z in prof]; B=[bm.verts.new((sx*6.6,y,z)) for y,z in prof]
        bm.faces.new(A); bm.faces.new(B[::-1])
        for i in range(len(prof)): bm.faces.new((A[i],A[(i+1)%len(prof)],B[(i+1)%len(prof)],B[i]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); o=from_bm(bm,"sgside",[ENAMEL],False,0); md=o.modifiers.new("b","BEVEL"); md.width=0.1; md.segments=3
        tplane("sgsidedecal",(sx*6.62,2.2,8.2),5.6,7.6,(math.pi/2,0,sx*math.pi/2),side_m)
    # front panel: black japanning, gold scrollwork, two painted bouquets (like the museum machine)
    if not cut:
        fm=tex_mat("sgfrontpaint",panel_tex('/tmp/kb_front.png',two=True,seed=3),rough=0.55,relief=0.6)
        ang=math.atan2(1.0,9.6); c=Vector((0,-1.78,8.4))
        box("sgfrontpanel",tuple(c+Vector((0,0.14,0))),(12.5,0.22,9.7),ENAMEL,0.05,rot=(-ang,0,0))
        tplane("sgfrontdecal",c+Vector((0,-0.0,0)),12.3,9.5,(math.pi/2-ang,0,0),fm)
        box("sgslope",(0,-2.45,3.15),(12.5,0.9,0.25),ENAMEL,0.06,rot=(math.radians(-40),0,0))
    box("sgback",(0,5.45,7.3),(12.5,0.3,12.8),ENAMEL,0.08)
    # top deck round the opening under the platen
    for (cx,cy,w,d_) in ((0,-0.5,13.2,1.8),(0,4.6,13.2,2.0),(-4.9,2.0,3.4,3.4),(4.9,2.0,3.4,3.4)):
        box("sgdeck",(cx,cy,13.75),(w,d_,0.3),ENAMEL,0.06)
    # spring drum on the right, small lever on the left
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=1.7,depth=0.8,location=(6.95,1.0,9.6),rotation=(0,math.pi/2,0)); put(bpy.context.object,ENAMEL)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.45,depth=0.9,location=(7.05,1.0,9.6),rotation=(0,math.pi/2,0)); put(bpy.context.object,CHROME)
    # carriage: rails, end plates, platen, knobs, paper
    for y in (0.2,3.6): box("sgrail",(0,y,14.2),(17.5,0.35,0.35),CHROME,0.08)
    for sx in (-1,1):
        box("sgcarend",(sx*8.0,1.9,14.8),(0.35,4.0,1.6),ENAMEL,0.1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.8,depth=0.6,location=(sx*8.6,PC.y,PC.z),rotation=(0,math.pi/2,0)); put(bpy.context.object,RUBBER)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.25,depth=0.7,location=(sx*9.0,PC.y,PC.z),rotation=(0,math.pi/2,0)); put(bpy.context.object,CHROME)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=PR,depth=15.4,location=tuple(PC),rotation=(0,math.pi/2,0)); pl=put(bpy.context.object,RUBBER)
    for p in pl.data.polygons: p.use_smooth=True
    sweep(catmull([Vector((-8.4,PC.y-1.2,14.9)),Vector((-9.4,PC.y-2.2,15.4)),Vector((-9.8,PC.y-3.4,15.3))],8),0.1,0,10,False,"returnlever",(CHROME,None))
    # paper: comes from the back, under the platen (typed there, out of sight), up the front and back over the top
    pm=tex_mat("paperprinted",paper_tex('/tmp/kb_paper_%s.png'%(under or "x").replace(" ","_"),["Dear Sir,","","The new machine writes","faster than any pen."],fresh=fresh,under=under),rough=0.9)
    pr=PR+0.03; pts=[]
    for j in range(31):
        ph=math.radians(-60-270*j/30)     # from behind, round underneath, up the front, over the top
        pts.append((PC.y+pr*math.cos(ph)*-1.0,PC.z+pr*math.sin(ph)))
    pts=pts[::-1]
    top=pts[-1]
    for j in range(1,8): pts.append((top[0]+0.45*j,top[1]+1.05*j))
    W_=10.0; verts=[];faces=[];uvs=[]
    Ls=[0.0]
    for i in range(1,len(pts)): Ls.append(Ls[-1]+math.dist(pts[i],pts[i-1]))
    for i,(y,z) in enumerate(pts):
        verts+= [(-W_/2,y,z),(W_/2,y,z)]
    for i in range(len(pts)-1): faces.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new("paper"); me.from_pydata(verts,[],faces); uv=me.uv_layers.new()
    for f in me.polygons:
        for li,vi in zip(f.loop_indices,f.vertices):
            uv.data[li].uv=(0.0 if vi%2==0 else 1.0, Ls[vi//2]/Ls[-1])
    o=bpy.data.objects.new("paper",me); link(o); o.data.materials.append(pm)
    sol=o.modifiers.new("t","SOLIDIFY"); sol.thickness=0.02
    # inside: the circle of type bars hanging under the platen
    bpy.ops.mesh.primitive_torus_add(major_radius=RR,minor_radius=0.16,location=(0,PC.y,RZ),major_segments=96,minor_segments=10); put(bpy.context.object,STEEL)
    for k in range(4):
        a=k*math.pi/2+math.pi/4; p=Vector((0,PC.y,RZ))+Vector((math.cos(a),math.sin(a),0))*RR
        sweep([p,Vector((p.x*1.25,p.y+(p.y-PC.y)*0.25,0.9))],0.14,0,10,False,"ringpost",(ENAMEL,None))
    hot={}
    if press: hot[press[0]]=press[1]
    if jam: hot[jam[0]]=jam[2]; hot[jam[1]]=jam[3]
    if cut:     # light inside the open case so the bars read, and a warm lamp on the strike point under the platen
        aim(light('AREA',(-4.5,-3.0,6.0),1400,(1.0,0.88,0.72),3),(0,PC.y,10)); aim(light('AREA',(3,PC.y-1,4.0),600,(0.8,0.85,1.0),2),(0,PC.y,12))
        aim(light('AREA',(-2.5,PC.y-3.5,10.5),700,(1.0,0.9,0.78),1.5),tuple(SP)); aim(light('AREA',(2.5,PC.y+1.5,9.5),250,(0.8,0.85,1.0),1.2),tuple(SP))
    for k in range(NBAR): sg_bar(k,hot.get(k,0.0),HOT if k in hot else None,wire=cut)
    box("sgribbon",(0,PC.y,SP.z-0.25),(9.6,0.5,0.025),RIBB,0.0)
    for sx in (-1,1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=0.9,depth=0.5,location=(sx*5.0,PC.y,SP.z-0.5)); put(bpy.context.object,RIBB)
    # keys
    if keys:
        for r,row in enumerate(SG_ROWS):
            for i,ch in enumerate(row):
                c=sg_key(r,i); lf=0.0; dx=Vector((0,0,0)); tl=(0,0,0)
                if lifted and (r,i) in lifted: lf,dx,tl=lifted[(r,i)]
                g=None
                if glowrow is not None and r==2 and i<6: g=max(0.0,min(1.0,glowrow*6.0-i))
                pz=press[2].get((r,i),0.0) if press and len(press)>2 else 0.0
                sg_cap(c+dx,ch,lift=lf,tilt=tl,glow=g,pressed=pz)
        sweep([Vector((-5.2,-7.25,1.5)),Vector((5.2,-7.25,1.5))],0.18,0,16,False,"spacebar",(WALNUT,None))
    if plate:
        box("plate1874",(0,-7.72,0.85),(3.2,0.05,0.42),BRASS,0.02)
        t=text3d("PATENTED 1874",(0,-7.76,0.85),0.26,INK,rot=(math.pi/2,0,0),ext=0.002); t.data.bevel_depth=0.0
    t=text3d("TYPE-WRITER",(0,-7.69,0.55)if not plate else (0,-7.69,0.40),0.001,GOLD)   # placeholder kept tiny
def key_lights(c,k=1.0):
    aim(light('AREA',tuple(c+Vector((-22,-24,26))),9000*k,(1.0,0.86,0.68),14),tuple(c))
    aim(light('AREA',tuple(c+Vector((26,-14,8))),1600*k,(0.70,0.80,1.0),16),tuple(c))
    aim(light('AREA',tuple(c+Vector((8,26,18))),5000*k,(1.0,0.74,0.48),8),tuple(c))

# ============================ 1868: the piano-like patent model ============================
def prototype(c):
    c=Vector(c); TOP=10.0
    box("prototop",tuple(c+Vector((0,0,TOP))),(16,13,0.8),WALNUT,0.15)
    for sx in (-1,1):
        for sy in (-1,1):
            box("protoleg",tuple(c+Vector((sx*7.4,sy*5.9,TOP/2))),(1.0,1.0,TOP),WALNUT,0.1)
        box("protostretch",tuple(c+Vector((sx*7.4,0,1.4))),(0.8,12.0,0.8),WALNUT,0.08)
    for sy in (-1,1): box("protostretch",tuple(c+Vector((0,sy*5.9,1.4))),(14.0,0.8,0.8),WALNUT,0.08)
    box("protokeyframe",tuple(c+Vector((0,-6.2,6.6))),(15.2,1.0,1.0),WALNUT,0.1)
    # two tiers of long wooden key levers, ivory tips with letters: A..M below, N..Z raised behind (like a piano)
    for i,ch in enumerate("ABCDEFGHIJKLM"):
        x=c.x+(i-6)*1.12
        box("protolever",(x,c.y-7.6,6.35),(0.78,4.2,0.35),WALNUT,0.05)
        box("protoivory",(x,c.y-9.3,6.62),(0.92,1.2,0.22),IVORY,0.05)
        t=text3d(ch,(x,c.y-9.3,6.745),0.62,INK,rot=(0,0,0),ext=0.002); t.data.bevel_depth=0.0
    for i,ch in enumerate("NOPQRSTUVWXYZ"):
        x=c.x+(i-6)*1.12
        box("protolever",(x,c.y-7.2,7.05),(0.6,2.8,0.35),WALNUT,0.05)
        box("protoebony",(x,c.y-8.2,7.32),(0.7,0.9,0.24),EBONY,0.05)
        t=text3d(ch,(x,c.y-8.2,7.445),0.5,KEYW,rot=(0,0,0),ext=0.002); t.data.bevel_depth=0.0
    # strings from the levers up to the type ring
    for i in range(13):
        x=c.x+(i-6)*1.12; sweep([Vector((x,c.y-5.6,6.4)),Vector((x*0.25,c.y-1.0,TOP-0.6))],0.025,0,6,False,"protowire",(STEEL,None))
    # brass toothed ring on top with the bars inside, carriage and paper above
    bpy.ops.mesh.primitive_torus_add(major_radius=2.6,minor_radius=0.18,location=tuple(c+Vector((0,0,TOP+0.5))),major_segments=96,minor_segments=10); put(bpy.context.object,BRASS)
    for k in range(48):
        a=2*math.pi*k/48; box("prototeeth",tuple(c+Vector((2.85*math.cos(a),2.85*math.sin(a),TOP+0.5))),(0.22,0.3,0.25),BRASS,0.02,rot=(0,0,a))
    for k in range(26):
        a=2*math.pi*k/26; p=c+Vector((2.4*math.cos(a),2.4*math.sin(a),TOP+0.4))
        sweep([p,c+Vector((0.5*math.cos(a),0.5*math.sin(a),TOP+0.4))],0.05,0,6,False,"protobar",(STEEL,None))
    for sx in (-1,1): box("protopost",tuple(c+Vector((sx*5.5,1.0,TOP+1.6))),(0.5,0.5,2.4),ENAMEL,0.05)
    box("protocarriage",tuple(c+Vector((0,1.0,TOP+2.8))),(12.5,0.6,0.5),CHROME,0.08)
    pm=tex_mat("paperproto",paper_tex('/tmp/kb_paper_proto.png',["A B C D"]),rough=0.9)
    tplane("protopaper",c+Vector((0,3.6,TOP+0.95)),7.0,3.6,(0,0,0),pm)
# ============================ the phone ============================
def phone_tex(path):
    from PIL import Image, ImageDraw, ImageFont
    W_,H_=540,1170; im=Image.new('RGB',(W_,H_),(18,18,22)); d=ImageDraw.Draw(im)
    fl=ImageFont.truetype(os.path.join(here,'..','popcorn','rubik-la.ttf'),46); fb=ImageFont.truetype(os.path.join(here,'..','popcorn','rubik-la.ttf'),72); fh=ImageFont.truetype(os.path.join(here,'..','popcorn','rubik-he.ttf'),34)
    d.rounded_rectangle((280,110,520,240),40,fill=(40,120,250)); d.text((400,175),"hi!",font=fb,fill=(255,255,255),anchor="mm")
    d.rounded_rectangle((20,290,330,420),40,fill=(52,52,58)); d.text((175,355),"hey :)",font=fb,fill=(235,235,240),anchor="mm")
    d.rounded_rectangle((20,580,520,680),34,fill=(44,44,50)); d.text((50,630),"qwerty|",font=fb,fill=(235,235,240),anchor="lm")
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
    b.inputs["Emission Strength"].default_value=1.2; b.inputs["Roughness"].default_value=0.75; b.inputs["Coat Weight"].default_value=0.0; b.inputs["Specular IOR Level"].default_value=0.0
    bpy.ops.mesh.primitive_plane_add(size=1,location=tuple(c+Vector((0,0,0.445))),rotation=(0,0,yaw)); sc=bpy.context.object; sc.scale=(3.3,7.2,1); put(sc,m)
    return o

# ============================ scenes (SCN = shot id, e.g. 3b) ============================
SHOTS=["1a","1b","2a","2b","3b","3c","4c","4a","4b","6a","6b","7c","7b","8a","8d","8b","8c"]   # same order as ktime.SHOTS
SC=os.environ.get("SHOT") or SHOTS[int(SCN)]; T=CT; C=None; FST=float(os.environ.get("FST","3.0"))
# IG trial opening (rule 21.12): OPEN=8d replaces the first two shots (1a, 1b) with one slow slide over the 1874 rows
if os.environ.get("OPEN")=="8d" and SC in ("1a","1b"):
    _t0,_t1=(0.0,1.5086) if SC=="1a" else (1.5086,3.2943)
    T=(_t0+(_t1-_t0)*T)/3.2943; SC="8d"
e=sm(T)
stage_on()
PHONE=Vector((4.6,-14.6,0.0))
def flying(moves,T,h=2.6):
    lifted={}
    for (fr,to,dl) in moves:
        u=sm((T-dl)*1.7); a=sg_key(*fr); b=sg_key(*to)
        lifted[fr]=(h*math.sin(math.pi*u),(b-a)*u,(0.10*math.sin(5*u),0.10*math.sin(4*u+1),0))
    return lifted
TOPROW=[((2,i),(2,"EIOPQTUWY.".index("QWE.TYIUOP"[i]) if "QWE.TYIUOP"[i]!='.' else 9),0.05*i) for i in range(10)]
def cam(a,b,tg,lens,f=4.0):
    global C,FST; C=(Vector(a).lerp(Vector(b),e),Vector(tg),lens); FST=f
if SC in ("1","1a"):
    sg(lifted=flying(TOPROW,T)); cam((10,-27,10),(8,-23,9.5),(0,-3,7.0),32,6.0); key_lights(Vector((0,-3,6)))
elif SC=="1b":
    sg(lifted=flying(TOPROW,0.55+0.3*T,1.3)); cam((1.6,-17.5,10.0),(0.9,-16.2,9.4),(0,-4.2,4.0),36,4.5); key_lights(Vector((0,-5,4)),0.7)
elif SC=="2a":
    prototype(Vector((0,0,0))); cam((-13.5,-21.5,13.0),(-11.5,-20.5,12.2),(0,-1.5,5.0),34,6.0); key_lights(Vector((0,-2,6)))
elif SC=="2b":
    prototype(Vector((0,0,0))); cam((-10,-15,10.5),(-7.5,-14.5,10.0),(-3.5+2*e,-8.8,6.8),40,2.8); key_lights(Vector((-3,-8,7)),0.7)
elif SC=="2c":
    prototype(Vector((0,0,0))); cam((2.5,-7.5,22),(1.5,-6.5,21),(0,0,10.6),36,4.0); key_lights(Vector((0,0,10)),0.8)
elif SC=="3a":
    sg(press=(22,0.0,{(2,5):sm(T/0.5)})); cam((3.2,-12.5,5.2),(2.8,-12.0,4.8),(0.6,-4.4,2.9),50,2.4); key_lights(Vector((0.5,-4.4,3)),0.6)
elif SC=="3b":
    sg(cut=True,press=(22,sm(T),{(2,5):1.0})); cam((-10,-13,9.5),(-9,-12,10.0),(0,1.4,9.8),32,5.0); key_lights(Vector((0,1,8)),0.9)
elif SC=="3c":
    sg(cut=True,press=(22,1.0 if T<0.6 else 0.85,{(2,5):1.0}),under="THE KEY",fresh=True)
    cam((-3.2,-3.2,9.6),(-2.9,-2.9,10.0),(0,PC.y,SP.z-0.3),36,3.0); key_lights(Vector((0,PC.y,13)),0.6)
elif SC=="4a":
    sg(cut=True,jam=(21,22,0.55+0.3*e,0.5+0.3*e),press=(None,0,{(2,4):1.0,(2,5):1.0})); cam((-10,-13,10.5),(-9,-12,11.0),(0,1.4,10.6),32,5.0); key_lights(Vector((0,1,8)),0.9)
elif SC=="4b":
    sg(cut=True,jam=(21,22,0.97,0.94)); cam((-3.6,-3.4,10.6),(-3.3,-3.1,11.0),(0,PC.y,SP.z-0.4),40,2.8); key_lights(Vector((0,PC.y,13)),0.6)
elif SC=="4c":
    sg(press=(None,0,{(2,4):1.0,(2,5):1.0})); cam((-3.2,-12.5,5.4),(-2.8,-12.0,5.0),(0.0,-4.4,3.0),46,2.6); key_lights(Vector((0,-4.4,3)),0.6)
elif SC in ("6","6a"):
    mv=[((2,4),(0,8),0.0),((1,5),(3,1),0.12),((2,1),(1,9),0.24),((2,2),(0,0),0.36)]
    sg(lifted=flying(mv,T,3.0)); cam((-8,-21,12),(-6.5,-19.5,11.5),(0,-4.5,4.0),36,5.0); key_lights(Vector((0,-4,4)))
elif SC=="6b":
    mv=[((2,4),(0,8),0.0),((1,5),(3,1),0.0)]
    sg(lifted=flying(mv,0.45+0.2*T,3.0)); cam((1.2,-13.5,8.2),(0.8,-12.8,7.8),(0,-4.8,4.6),40,3.0); key_lights(Vector((0,-4.8,4)),0.7)
elif SC in ("7","7a"):
    sg(plate=True); cam((16,-28,15),(13,-25,14),(0,-0.5,7.5),32,7.0); key_lights(Vector((0,0,7)),1.1)
elif SC=="7b":
    sg(glowrow=0.3+0.7*T); cam((-2.2,-13.8,8.6),(-1.6,-13.0,8.2),(0.0,-4.4,3.0),40,3.2); key_lights(Vector((0,-4.4,3)),0.7)
elif SC=="7c":
    sg(plate=True); cam((1.4,-12.5,2.4),(1.0,-12.0,2.2),(0,-7.6,0.8),50,2.4); key_lights(Vector((0,-7.6,1)),0.5)
elif SC in ("8","8a"):
    sg(); phone(PHONE,yaw=-0.3); cam((14,-34,11),(12,-31,10),(2.5,-8,4.5),34,6.0); key_lights(Vector((6,-8,3)),1.0)
elif SC=="8d":   # "and nobody wanted to learn again": slow slide along the 1874 rows, the same rows we still type on
    sg(glowrow=1.0); cam((-5.0,-12.2,6.6),(-3.2,-12.0,6.3),(-1.0,-4.6,2.8),44,3.0); key_lights(Vector((0,-4.6,3)),0.7)
elif SC=="8b":
    sg(); phone(PHONE,yaw=-0.3); cam((4.0,-22.6,4.6),(4.1,-21.8,4.1),(4.5,-16.6,0.45),46,2.4); key_lights(Vector((4.5,-15,1)),0.6)
elif SC=="8c":
    sg(); phone(PHONE,yaw=-0.3); cam((4.6,-15.6,13.5),(4.6,-15.4,12.5),(4.6,-14.6,0.4),47,4.0); key_lights(Vector((4.6,-14.6,1)),0.6)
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
