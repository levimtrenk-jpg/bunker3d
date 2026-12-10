import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("SCN","1")
exec(open(os.path.join(HERE,'scenes.py')).read().split("\nTH=1.3\nMP=")[0])
TH=1.3; MP=(-3.6,3.2); FPS=30; HANDLE=1.2
S.cycles.max_bounces=6; S.cycles.diffuse_bounces=2; S.cycles.glossy_bounces=3; S.cycles.transmission_bounces=4
# shot list: (name, nominal seconds). Rendered length = nominal*HANDLE so the edit can be conformed to the narration later.
SHOTS=[("wide",1.6),("cut",1.8),("bite",1.8),("push",3.6),("title",1.2),("macro",4.0),("roots",5.5),("holes",2.6),("creep",4.4),
       ("poison",4.6),("toaster",2.0),("fuzz",3.0),("bag",3.8),("follow",4.2),("trash",3.6),("end",2.2)]
NFR=[int(round(d*HANDLE*FPS)) for _,d in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
if os.environ.get("INFO"):
    import json; print(json.dumps({"total":TOTAL,"shots":[[n,d,s,c] for (n,d),s,c in zip(SHOTS,START,NFR)]})); raise SystemExit(0)
Fr=int(os.environ.get("F","0")); si=max(i for i in range(len(SHOTS)) if START[i]<=Fr); SH,D=SHOTS[si]; t=(Fr-START[si])/FPS
def ss(x0,x1,x):
    x=max(0.0,min(1.0,(x-x0)/(x1-x0))); return x*x*(3-2*x)
def lerp(p,q,k): return Vector(p)*(1-k)+Vector(q)*k
def pulse(x0,x,r=7): return math.exp(-(x-x0)*r) if x>=x0 else 0.0
u=t/D                      # 0..1 over the nominal length, up to 1.2 in the handle
# multi-angle coverage: each shot is split into ~1.6 s segments, each from a different camera setup around the same target
_cam0=camera
SETUPS=[(0,1.0,1.0,0.0),(38,0.72,1.25,-0.25),(-34,0.85,1.1,0.35),(20,0.6,1.35,-0.1)]
def camera(loc,tgt,lens=35,fstop=4.0,focus=None):
    if SH in ("wide","title","end","follow","cut","bite") or os.environ.get("ANG")=="0": return _cam0(loc,tgt,lens,fstop,focus)
    nseg=max(1,min(4,int(round(D/1.6)))); k=min(nseg-1,int(t/(D/nseg))) if "SEG" not in os.environ else int(os.environ["SEG"])
    az,dm,lm,zl=SETUPS[k]; L=Vector(loc); T=Vector(tgt); v=L-T
    a=math.radians(az); v=Vector((v.x*math.cos(a)-v.y*math.sin(a),v.x*math.sin(a)+v.y*math.cos(a),v.z*(1-zl)))*dm
    return _cam0(T+v,T,lens*lm,fstop*0.85 if k else fstop)
def balls_obj(P,Rad,m,sub=2):
    V,F=_ico(sub); P=np.asarray(P,dtype=np.float32); Rad=np.asarray(Rad,dtype=np.float32); k=len(P)
    if k==0: return None
    vv=(V[None]*Rad[:,None,None]+P[:,None,:]).reshape(-1,3); ff=(F[None]+(np.arange(k)*len(V))[:,None,None]).reshape(-1,3)
    me=bpy.data.meshes.new("balls"); me.vertices.add(len(vv)); me.vertices.foreach_set("co",vv.ravel())
    me.loops.add(len(ff)*3); me.loops.foreach_set("vertex_index",ff.ravel()); me.polygons.add(len(ff))
    me.polygons.foreach_set("loop_start",np.arange(0,len(ff)*3,3,dtype=np.int32)); me.polygons.foreach_set("loop_total",np.full(len(ff),3,dtype=np.int32))
    me.polygons.foreach_set("use_smooth",np.ones(len(ff),dtype=bool)); me.update(calc_edges=True)
    o=bpy.data.objects.new("balls",me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
sporeM=mat("spore",(0.05,0.55,0.42),0.4,emit=(0.05,0.8,0.55),es=2.2)
def threads(starts,n_br,seed,rad,grow,length,steps=22,toward=None,fix=None,down=True,branch=0.3):
    """hyphae that GROW: every thread is cut to the first `grow` share of its points (0..1)"""
    rr=random.Random(seed)
    def walk(p,d,st,lvl,born):
        pts=[tuple(p)]; p=Vector(p); d=Vector(d)
        for i in range(st):
            d=(d+Vector((rr.uniform(-1,1),rr.uniform(-1,1) if fix and fix[0]=='z' else 0,(rr.uniform(-.9,.5) if not (fix and fix[0]=='z') else 0)))*0.85).normalized()
            if toward is not None: d=(d+(Vector(toward)-p).normalized()*0.3).normalized()
            p=p+d*(length/steps)*rr.uniform(0.7,1.3)
            if fix: setattr(p,fix[0],fix[1]+rr.uniform(-0.02,0.02))
            pts.append(tuple(p))
            if lvl<2 and rr.random()<branch:
                bd=Vector((rr.choice((-1,1))*rr.uniform(0.5,1),rr.uniform(-1,1) if fix and fix[0]=='z' else 0,-rr.uniform(0.1,0.8) if not (fix and fix[0]=='z') else 0))
                walk(p,bd,max(3,st-i-1),lvl+1,born+(i+1)/steps)
        g=(grow-born*0.75)/max(0.05,1-born*0.75); k=int(len(pts)*max(0.0,min(1.0,g)))
        if k>2: tubeP(pts[:k],rad*(1.0 if lvl==0 else 0.7),hyph)
    for s_ in starts:
        for k in range(n_br): walk(s_,Vector((rr.uniform(-.5,.5),0,-1)) if down else Vector((rr.uniform(-1,1),rr.uniform(-1,1),0)),steps,0,0.0)
def bool_op(o,c,op='DIFFERENCE',keep=False):
    md=o.modifiers.new("b","BOOLEAN"); md.operation=op; md.object=c; md.solver='EXACT'
    try: md.use_self=True
    except Exception: pass
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=md.name)
    if not keep: bpy.data.objects.remove(c,do_unlink=True)
def corner_cutter(sy,bt): return cutter_box((MP[0]-2.0,sy+MP[1]-2.2,bt+0.6),(9,9,6),math.radians(38))
SY=-4.5
def board_set(cut=False,bite=False,slide=0.0,knife_mode=None,kz=0.0,mold_n=2600,hairs=2200,crumb_burst=0.0):
    """slice on the cutting board. cut -> the mouldy corner is a separate piece pushed `slide` away. returns bt"""
    bt=cutting_board(0,2,22,17); sy=SY; sd=Vector((-0.74,-0.67,0))*slide
    sl=slice_obj("slice",(0,sy,bt),TH)
    if not cut:
        mold_patch(MP[0],sy+MP[1],bt+TH,2.3,mold_n,seed=1,sc=0.6,hs=1.5,hairs=hairs)
        mold_patch(MP[0]+2.6,sy+MP[1]-1.7,bt+TH,0.6,140,seed=5,sc=0.6,hs=1.3,hairs=60)
    else:
        cp=slice_obj("cornerp",(0,sy,bt),TH); c=corner_cutter(sy,bt); bool_op(cp,c,'INTERSECT',keep=True); bool_op(sl,c,'DIFFERENCE')
        m1=mold_patch(MP[0],sy+MP[1],bt+TH,2.3,mold_n,seed=1,sc=0.6,hs=1.5,hairs=hairs); cp.location=cp.location+sd; m1.location=sd
        if bite: bool_op(sl,cutter_bite(7.4,sy+5.0),'DIFFERENCE')
    if crumb_burst>0:
        rr=random.Random(8); P=[]; Rr=[]
        for k in range(26):
            a=rr.uniform(-1.2,1.2); r_=(0.6+3.2*rr.random())*crumb_burst; hgt=max(0.07,(1.6*rr.random())*math.sin(min(1,crumb_burst)*math.pi)*(1-crumb_burst*0.3))
            P.append((7.2+r_*math.cos(a),sy+5+r_*math.sin(a),bt+hgt if crumb_burst<1 else bt+0.08)); Rr.append(rr.uniform(.07,.17))
        balls_obj(P,Rr,crumb)
    if knife_mode=='cut': knife((0.6+sd.x,sy-1.9+sd.y,bt+TH*0.35+kz),ang_z=math.radians(-47),L=15)
    elif knife_mode=='rest': knife((-3.5,sy-5.6,bt+0.02),ang_z=math.radians(8),L=14,roll=math.radians(84))
    return bt
def section_set(grow_a=1.0,grow_b=0.0,tox_n=0,tglow=1.0,mold=True):
    bt=cutting_board(0,1,24,9,0.6); X0,X1,Y0,Y1,Z0,Z1=-9,9,-2,4,bt,bt+5.2
    crumb_block(X0,X1,Y0,Y1,Z0,Z1,170,bite=(X1+0.6,Z1+0.4,2.3))
    box("crustb",(0,(Y0+Y1)/2,Z0+0.09),(X1-X0+0.02,Y1-Y0+0.02,0.18),crust,0.0); box("crustL",(X0-0.09,(Y0+Y1)/2,(Z0+Z1)/2),(0.2,Y1-Y0+0.02,Z1-Z0),crust,0.05)
    if mold: mold_patch(-5.2,0.6,Z1,2.5,3200,seed=1,sc=0.55,sub=1,hs=1.7,hairs=2500)
    st=[(-5.2+dx,Y0-0.03,Z1-0.05) for dx in (-1.6,-0.8,0,0.8,1.6)]
    if grow_a>0.02: threads(st,2,2,0.011,grow_a,4.4,steps=18,fix=('y',Y0-0.03))
    if grow_b>0.02: threads(st,3,7,0.010,grow_b,11.0,steps=28,toward=(X1-1.0,Y0,Z1-2.0),fix=('y',Y0-0.03),branch=0.22)
    if tox_n>0:
        rr=random.Random(9); P=[]; Rr=[]
        for k in range(70):
            x=rr.uniform(2.5,X1-0.6); z=rr.uniform(Z0+1.2,Z1-0.3); r_=rr.uniform(0.04,0.1)
            if k<tox_n: P.append((x,Y0-0.12,z)); Rr.append(r_*min(1.0,(tox_n-k)/4)*(1+0.15*math.sin(t*6+k)))
        balls_obj(P,Rr,tox,sub=2); light('POINT',(6,Y0-1.5,4),45*tglow*min(1,tox_n/30),(0.7,1.0,0.2))
    fill((-10,-14,3),600,10); kitchen(-1); return bt,(X0,X1,Y0,Y1,Z0,Z1)
def loaf_bag(n=9,shake=0.0):
    for i in range(n):
        o=slice_obj("ls%d"%i,(0,0,0),TH,w=9.5,h=10.5); o.rotation_euler=(math.radians(84),0,0); o.location=(shake,-7+i*1.75,0.15)
    box("bag",(shake,1.0,5.6),(13.5,17.5,11.6),bagM,1.6); box("clip",(shake,10.2,9.5),(3.5,0.5,1.6),mat("clip",(0.9,0.75,0.1),0.4,coat=0.5),0.15)
    m=mold_patch(-1.5,6.2,TH,2.2,1500,seed=1,sc=0.8,hs=1.3,hairs=300); m.rotation_euler=(math.radians(84),0,0); m.location=(shake,-7,0.15)
def wide_cam(az,Rr,z,tz=1.5,lens=30): an=math.radians(az); return camera(Vector((Rr*math.cos(an),Rr*math.sin(an),z)),Vector((0,-1,tz)),lens=lens,fstop=5.6)

# ================================ shots ================================
if SH=="wide":       # the whole table -> spiral in on the tiny slice
    board_set(mold_n=900,hairs=500); kitchen(); fill(); k=ss(0,1.15,u)
    wide_cam(-130+24*k,82-46*k,36-19*k,lens=30)
elif SH=="cut":      # the knife comes down, the mouldy corner is pushed away
    down=ss(0.12,0.42,u); cut=u>=0.45; sl=2.6*ss(0.5,0.95,u)
    board_set(cut=cut,slide=sl,knife_mode='cut',kz=7.0*(1-down)); kitchen(); fill()
    k=ss(0,1.2,u); camera(lerp((-19,-26,17.5),(-15,-23,14.5),k),Vector((-1.5,0.2,1.0)),lens=32,fstop=4.5)
elif SH=="bite":     # a bite out of the clean part
    b=u>=0.4; cb=0.0 if not b else min(1.0,(u-0.4)/0.35)
    board_set(cut=True,bite=b,slide=2.6,knife_mode='rest',crumb_burst=cb,mold_n=1600,hairs=1200); kitchen(); fill()
    k=ss(0,1.2,u); camera(lerp((4,-27,17),(8,-22,13),k),Vector((1.5*k,0.5,1.0)),lens=32,fstop=4.5)
elif SH=="push":     # ...that bite probably already has mould in it: push in, faint threads surface at the bite
    bt=board_set(cut=True,bite=True,slide=2.6,knife_mode='rest',crumb_burst=1.0,mold_n=900,hairs=600); kitchen(); fill()
    g=ss(0.25,0.9,u); src=[(MP[0]+1.5+dx,SY+MP[1]+0.5+dy,bt+TH+0.02) for dx,dy in ((0,0),(0.9,-0.9),(0.4,1.2))]
    threads(src,1,5,0.012,g,12.0,steps=26,toward=(6.2,SY+5.0,bt+TH+0.02),fix=('z',bt+TH+0.02),down=False,branch=0.14)
    k=ss(0,1.2,u); camera(lerp((13,-19,11),(9.5,-9.5,5.2),k),lerp((2,-0.5,1.5),(5.2,SY+5.2,bt+0.9),k),lens=33,fstop=3.5)
elif SH=="title":
    board_set(cut=True,bite=True,slide=2.6,knife_mode='rest',crumb_burst=1.0,mold_n=600,hairs=300); kitchen(); fill()
    wide_cam(-104+10*u,60,27,lens=30)
elif SH in ("macro","fuzz"):   # macro: the fuzzy spot is only the top / fuzz: it is loaded with tiny seeds
    bt=cutting_board(0,2,22,17); slice_obj("slice",(0,-4.5,bt),TH)
    mold_patch(0,2.4,bt+TH,2.7,5200,seed=1,sc=0.5,sub=2,hs=2.0,hairs=6000); fill((-6,-8,3),150,6)
    if SH=="macro":
        k=ss(0,1.2,u); camera(lerp((-3.6,-3.4,bt+TH+1.0),(2.6,-2.6,bt+TH+1.7),k),lerp((0.0,2.2,bt+TH+0.45),(0.3,2.2,bt+TH+0.2),k),lens=45,fstop=2.6)
    else:
        rr=np.random.default_rng(4); n=900; a=rr.random(n)*6.283; d=2.6*rr.random(n)**0.6; born=rr.random(n)*0.8; age=np.clip(u-born,0,None)
        P=np.stack([d*np.cos(a)+np.sin(age*5+a)*0.25*age+0.5*age,2.4+d*np.sin(a)+np.cos(age*4+a)*0.2*age,bt+TH+0.9+age*2.6+0.1*np.sin(a*7)],1)
        vis=u>=born; balls_obj(P[vis],(0.016+0.016*rr.random(n))[vis],sporeM,sub=2)
        k=ss(0,1.2,u); camera(lerp((3.4,-3.0,bt+TH+0.8),(1.0,-4.4,bt+TH+1.9),k),lerp((0.0,2.2,bt+TH+0.8),(0.2,2.2,bt+TH+1.5),k),lens=42,fstop=2.8)
elif SH=="roots":    # underneath: thin white roots reach deep into the bread
    bt,(X0,X1,Y0,Y1,Z0,Z1)=section_set(grow_a=ss(0.1,0.85,u))
    k=ss(0,1.2,u); camera(lerp((-9.5,-15,8.6),(-8.5,-17,6.4),k),lerp((-4.2,Y0,4.6),(-3.6,Y0,3.0),k),lens=36,fstop=4.0)
elif SH=="holes":    # bread is packed with tiny air holes
    bt,(X0,X1,Y0,Y1,Z0,Z1)=section_set(grow_a=1.0,grow_b=0.12*ss(0.3,1.1,u))
    k=ss(0,1.2,u); camera(lerp((-2.5,-6.5,4.3),(1.5,-6.0,4.0),k),lerp((-1.5,Y0,3.4),(2.0,Y0,3.3),k),lens=40,fstop=2.8)
elif SH=="creep":    # so the roots creep through them, right into the part that looks clean
    g=0.12+0.88*ss(0.05,0.88,u); bt,(X0,X1,Y0,Y1,Z0,Z1)=section_set(grow_a=1.0,grow_b=g)
    k=ss(0,1.2,u); camera(lerp((0.5,-15,6.4),(6.0,-13.5,5.6),k),lerp((-0.5,Y0,3.3),(4.6,Y0,3.4),k),lens=35,fstop=4.0)
elif SH=="poison":   # some moulds also make poison, right there in your bite
    bt,(X0,X1,Y0,Y1,Z0,Z1)=section_set(grow_a=1.0,grow_b=1.0,tox_n=int(70*ss(0.12,0.75,u)),tglow=1+0.25*math.sin(t*5))
    k=ss(0,1.2,u); camera(lerp((10.5,-11.5,6.0),(8.0,-7.6,4.8),k),lerp((4.8,Y0,3.6),(5.6,Y0,3.6),k),lens=40,fstop=3.0)
elif SH=="toaster":  # and a toaster does not remove it
    x,y=0,2; pop=ss(0.25,0.42,u); bounce=0.5*pulse(0.42,u,9)*math.sin((u-0.42)*40)
    box("tbody",(x,y,3.6),(11,6.4,7.2),chrome,1.2); box("tbase",(x,y,0.3),(11.4,6.8,0.6),binD,0.2)
    for sy_ in (-1.3,1.3):
        box("slot",(x,y+sy_,7.15),(8.4,1.5,0.2),binD,0.05); box("glow",(x,y+sy_,6.6),(8.0,1.1,0.2),hot,0.02)
    box("lever",(x+5.75,y,2.6+2.0*pop),(0.5,1.6,0.9),binD,0.15); cyl((x+5.56,y,2.0),0.7,0.3,binD,(0,math.pi/2,0),24)
    tubeP([(x-5.6,y+1,0.5),(x-9,y+2,0.15),(x-13,y+6,0.15),(x-15,y+12,0.15),(x-20,y+19,0.15)],0.14,binD)
    for k_ in range(5): box("vent",(x-3+k_*1.5,y-3.22,1.6),(0.9,0.05,0.25),binD,0.02)
    dz=-3.6*(1-pop)+bounce
    for sy_ in (-1.3,1.3):
        o=slice_obj("tsl",(0,0,0),TH*0.85,w=7.4,h=8.2); o.rotation_euler=(math.pi/2,0,0); o.location=(0,2+sy_+TH*0.42,4.2+dz)
    rr=random.Random(5); P=[]; Rr=[]
    for k_ in range(34): P.append((rr.uniform(-3,3),2-1.3-TH*0.45,rr.uniform(8.6,11.6)+dz)); Rr.append(rr.uniform(0.07,0.18)*(1+0.12*math.sin(t*6+k_)))
    balls_obj(P,Rr,tox,sub=2)
    threads([(dx,2-1.3-TH*0.44,12.2+dz) for dx in (-2,0,2)],1,4,0.02,1.0,3.4,steps=14,fix=('y',2-1.3-TH*0.45))
    light('POINT',(0,2,9.5),420,(1.0,0.4,0.1)); kitchen(); fill()
    k=ss(0,1.2,u); camera(lerp((-14,-24,13.5),(-11.5,-20.5,12),k),Vector((0,1.5,6.2+0.8*pop)),lens=32,fstop=4.0)
elif SH=="bag":      # move the bag and they drift onto the other slices
    sh=0.3*math.sin(t*7)*(1-ss(0.15,0.5,u)); loaf_bag(shake=sh)
    rr=np.random.default_rng(6); n=900; uu=rr.random(n); born=rr.random(n)*0.55; prog=np.clip((u*1.25-born)/0.6,0,1)*uu
    g1=rr.normal(0,1,n); g2=rr.normal(0,1,n); g3=rr.normal(0,1,n)
    P=np.stack([-1.5+g1*2.2*prog*1.4,-7.2+prog*16+g2*0.8*np.minimum(1,prog*4),6.3+np.sin(prog*3.1)*3.0+g3*0.9*np.minimum(1,prog*4)],1)
    vis=(u*1.25>=born); balls_obj(P[vis],(0.1+0.1*rr.random(n))[vis],sporeM)
    kitchen(); fill(); k=ss(0,1.2,u); camera(lerp((-19,-21,13.5),(-15,-21,12.5),k),Vector((0,0.5,5.6)),lens=32,fstop=4.0)
elif SH=="follow":   # "we spread fast too": the spores gather into a follow button
    loaf_bag()
    rr=np.random.default_rng(6); W_,H_,rc=13.0,4.4,2.2; cz=16.5; T_=[]
    while len(T_)<1300:
        x=rr.uniform(-W_/2,W_/2); z=rr.uniform(-H_/2,H_/2); dx=max(0,abs(x)-(W_/2-rc)); dz=max(0,abs(z)-(H_/2-rc))
        if dx*dx+dz*dz<=rc*rc: T_.append((x,-9+rr.normal(0,0.25),cz+z))
    T_=np.array(T_); n=len(T_); S0=np.stack([rr.normal(0,3.5,n),-7.2+rr.normal(0,3.0,n),7+rr.random(n)*9],1)
    k_=np.clip((u-rr.random(n)*0.25-0.08)/0.42,0,1); k_=k_*k_*(3-2*k_)
    P=S0*(1-k_[:,None])+T_*k_[:,None]+np.stack([np.sin(t*3+np.arange(n))*0.05,np.zeros(n),np.cos(t*2.6+np.arange(n))*0.05],1)
    balls_obj(P,0.07+0.07*rr.random(n),sporeM); kitchen(); fill()
    camera(Vector((-6,-34+1.2*ss(0,1.2,u),12)),Vector((0,-2,10.5)),lens=33,fstop=5.6)
elif SH in ("trash","end"):
    drop=ss(0.12,0.55,u) if SH=="trash" else 1.0; lid=ss(0.62,0.85,u) if SH=="trash" else 1.0
    cyl((0,2,5.5),5.0,11.0,binM,seg=64); cyl((0,2,10.95),4.7,0.12,mat('binIn',(0.015,0.015,0.017),0.6),seg=64); cyl((0,2,0.35),5.15,0.7,binD,seg=64); cyl((0,2,10.6),5.12,0.5,binD,seg=64)
    la=math.radians(-72*(1-lid)); bpy.ops.mesh.primitive_cylinder_add(location=(0,7.1-5.1*math.cos(la),11.35-5.1*math.sin(la)),radius=5.1,depth=0.5,vertices=64,rotation=(la,0,0)); put(bpy.context.object,binM); bpy.ops.object.shade_smooth()
    box("hinge",(0,7.25,11.2),(3.2,0.6,0.6),binD,0.2)
    for hx in (-1.2,1.2): cyl((hx,7.25,11.35),0.35,0.9,binD,rot=(0,math.radians(90),0),seg=24)
    box("pedal",(0,-3.6,0.35),(2.6,1.8,0.3),binD,0.1)
    if drop<0.999 or lid<0.5:
        grp=bpy.data.objects.new("loaf",None); bpy.context.collection.objects.link(grp)
        for i in range(7):
            o=slice_obj("ls%d"%i,(0,0,0),TH,w=7.5,h=8.4); o.rotation_euler=(math.radians(90),0,0); o.location=(0,-4.5+i*1.5,-4.2); o.parent=grp
        mm=mold_patch(-1.2,5.0,TH,1.8,900,seed=1,sc=0.8,hs=1.3,hairs=200); mm.rotation_euler=(math.radians(90),0,0); mm.location=(0,-4.5,-4.2); mm.parent=grp
        b=box("bag",(0,0,0),(10.5,13,9.4),bagM,1.4); b.parent=grp
        sc_=0.86-0.34*ss(0.5,1.0,drop); grp.scale=(sc_,sc_,sc_); grp.location=(0,2,30-25.5*drop*drop); grp.rotation_euler=(math.radians(35+55*drop),math.radians(62+28*drop),math.radians(10+40*drop))
    kitchen(); fill()
    if SH=="trash": k=ss(0,1.2,u); camera(lerp((-19,-29,19),(-15,-26,15.5),k),Vector((0,1.5,10-1.5*k)),lens=30,fstop=4.5)
    else: wide_cam(-112+16*ss(0,1.2,u),44+26*ss(0,1.2,u),20+10*ss(0,1.2,u),tz=4,lens=30)
S.cycles.samples=SMP
if os.environ.get("NORENDER"): raise SystemExit(0)
RP=os.path.splitext(OUT)[0]+'_raw.png'; S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
x=np.asarray(Image.open(RP).convert('RGB')).astype(np.float32)/255; os.remove(RP)
hh,ww,_=x.shape; yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
x=x*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
o=Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2))
if OUT.lower().endswith(".jpg"): o.save(OUT,quality=95,subsampling=0)
else: o.save(OUT)
