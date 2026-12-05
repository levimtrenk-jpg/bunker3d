import os,sys,math,random
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,"..","lock","scene.py")).read()
head=src[:src.index("# ---------- shared lock section")]
head=head.replace('os.environ.get("SCN","5")','os.environ.get("SCN","1")').replace("lock_section","x")
exec(compile(head,"scene_head","exec"))
def load_avatar():
    src=open(os.path.join(HERE,"..","blender","avatar.py")).read()
    code=src[:src.index("def area(n,loc")]
    code=code.replace("bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene","S=bpy.context.scene")
    code=code.replace("ANG=float(sys.argv[1]); OUT=sys.argv[2]; RES=int(sys.argv[3]); SMP=int(sys.argv[4]);","ANG=0.0; OUT=''; RES=1; SMP=1;")
    code=code.replace('STYLE=sys.argv[6] if len(sys.argv)>6 else "strands"','STYLE="s2"')
    ns={"__name__":"avatar_ns"}; exec(compile(code,"avatar_lib","exec"),ns); return ns
# extra materials
M.update(coat=mat("coat",(0.70,0.28,0.10),0.8), tape=mat("tape",(0.12,0.14,0.2),0.9), zbrass=mat("zbrass",(0.85,0.6,0.22),0.28,m=1.0), zsil=mat("zsil",(0.7,0.72,0.76),0.3,m=1.0),
 paper=mat("paper",(0.9,0.84,0.66),0.9), rubber=mat("rubber",(0.06,0.06,0.07),0.55,coat=0.15), rubred=mat("rubred",(0.55,0.08,0.06),0.5,coat=0.3), floor=mat("floor",(0.35,0.22,0.12),0.6), cloth=mat("cloth",(0.55,0.12,0.12),0.9), ink=mat("ink",(0.02,0.02,0.03),0.3), candle=mat("candle",(0.95,0.9,0.75),0.6), flame=mat("flame",(1,0.7,0.2),0.3,em=25,emc=(1,0.6,0.15)), sky=mat("skyb",(0.5,0.65,0.8),0.9), road=mat("road",(0.28,0.27,0.27),0.9), stone=mat("stone",(0.6,0.55,0.48),0.9), leaf=mat("leaf",(0.8,0.4,0.1),0.7), ruler=mat("ruler",(0.85,0.7,0.35),0.5), gray=mat("gray",(0.25,0.27,0.3),0.7))
noise_bump(M["tape"],600,0.5,0.001); noise_bump(M["floor"],8,0.4,0.004,"wood"); noise_bump(M["paper"],200,0.25,0.001); noise_bump(M["road"],80,0.4,0.004); noise_bump(M["rubber"],300,0.15,0.001); noise_bump(M["coat"],300,0.25,0.002)
def world(top,bot):
    cr.color_ramp.elements[0].color=(*bot,1); cr.color_ramp.elements[1].color=(*top,1)
def zipper(x,y,z0,L,pitch,closed=1.0,tw=0.035,gap=0.012,td=0.01,m=None,tape=True,hot=True,tapem=None):
    tapem=tapem or M['tape']; y=y+0.0055
    m=m or M["zbrass"]; n=int(L/pitch)
    if tape:
        for sd in (-1,1): box("tp%d"%sd,(x+sd*(tw*1.7+gap*0+0.02+(1-closed)*0.04),y+0.003,z0+L/2),(tw*1.5,0.004,L+0.02),tapem,0.001)
    for i in range(n):
        z=z0+i*pitch+pitch/2; cl=sm(closed*1.3-(i/n)*0.3) if closed<1 else 1.0
        op=(1-cl)*0.012
        for sd in (-1,1):
            side=(i%2==0)==(sd==1)
            ox=x+sd*(tw*0.55+op)
            yy=y-0.0 + (0.0 if side else 0.0)
            box("t",(ox,yy,z+(pitch*0.25 if side else -pitch*0.25)*cl),(tw,td,pitch*0.5),m,pitch*0.12,3)
def slider(x,y,z,s=1.0,m=None):
    """Zipper slider: Y/trapezoid body - wide at top (teeth enter apart), narrow at bottom (teeth exit locked), centre divider, pull tab."""
    import bmesh as _b
    m=m or M["zsil"]
    def trap(name,wt,wb,h,zc,yc,th):
        me=bpy.data.meshes.new(name); ob=bpy.data.objects.new(name,me); link(ob); bm=_b.new()
        v=[bm.verts.new((x-wt/2,yc,zc+h/2)),bm.verts.new((x+wt/2,yc,zc+h/2)),bm.verts.new((x+wb/2,yc,zc-h/2)),bm.verts.new((x-wb/2,yc,zc-h/2))]
        bm.faces.new(v); bm.to_mesh(me); bm.free()
        sl=ob.modifiers.new("s","SOLIDIFY"); sl.thickness=th; sl.offset=0
        bv=ob.modifiers.new("b","BEVEL"); bv.width=th*0.35; bv.segments=3
        for p in me.polygons: p.use_smooth=True
        me.materials.append(m); return ob
    trap("sl_top",0.092*s,0.052*s,0.120*s,z,y-0.014*s,0.010*s)         # upper plate (Y silhouette)
    trap("sl_wing",0.034*s,0.034*s,0.090*s,z,y-0.020*s,0.008*s)         # raised centre rib
    for sd in (-1,1):                                                    # side rails
        box("rail",(x+sd*0.040*s,y-0.006*s,z-0.012*s),(0.007*s,0.026*s,0.100*s),m,0.002*s,2,rot=(0,0,-sd*0.28))
    box("neck",(x,y-0.024*s,z+0.050*s),(0.020*s,0.016*s,0.018*s),m,0.004*s,3)                          # pull-tab bridge
    box("pull",(x,y-0.040*s,z-0.015*s),(0.034*s,0.006*s,0.100*s),m,0.004*s,3)
    sph("ring",(x,y-0.040*s,z-0.070*s),0.013*s,m,(1,0.5,1))
def person_at(X,Y,coat=True,arm=0,sc=1.0,col=None,tan=None):
    ns=load_avatar()
    jk=ns["cmat"]("jk",col or (0.70,0.28,0.10),"knit",0.85,220,0.5)
    pd=ns["cmat"]("pd",(0.09,0.09,0.12),"n",0.85,900,0.4)
    sk=ns["mat"]("tanskin",tan,0.45,0.2) if tan else ns["skin"]
    fig=ns["person"]("pp_",X,Y,sc,jk,pd,ns["hair"],sk,coat=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(("cyc","Circle")): bpy.data.objects.remove(o,do_unlink=True)
    if arm: fig["arm"][1].rotation_euler=(math.radians(-arm),0,0)
    return fig,ns
def boot(X,Y,rot=0.0):
    r=M["rubred"]; k=M["rubber"]
    fo=box("foot",(X,Y-0.07,0.085),(0.150,0.360,0.150),r,0.065,6)
    toe=sph("toe",(X,Y-0.205,0.085),0.078,r,(1,1.1,0.95))
    sh=cyl("shaft",(X,Y,0.12),(X,Y,0.56),0.088,r,48); sh.scale=(1,0.95,1)
    rim=cyl("rim",(X,Y,0.535),(X,Y,0.565),0.096,r,48); rim.scale=(1,0.95,1)
    cuf=cyl("cuffl",(X,Y,0.50),(X,Y,0.515),0.092,k,48); cuf.scale=(1,0.95,1)
    ank=cyl("ankle",(X,Y,0.15),(X,Y,0.19),0.093,r,48); ank.scale=(1,0.95,1)
    box("sole",(X,Y-0.075,0.020),(0.168,0.385,0.036),k,0.016,4); box("heel",(X,Y+0.095,0.040),(0.150,0.100,0.050),k,0.014,4); box("welt",(X,Y-0.075,0.044),(0.162,0.375,0.012),k,0.005,3)
    for i in range(9): box("tread",(X,Y-0.23+i*0.043,0.0045),(0.172,0.012,0.012),k,0.003,2)
    for sd in (-1,1):
        box("flap",(X+sd*0.030,Y-0.083,0.37),(0.012,0.010,0.40),r,0.004,3)
        for z in (0.24,0.34,0.44):
            box("seamrib",(X,Y+0.05,z),(0.190,0.002,0.003),k,0.0005,1)
    # zipper on front, attached with tape
    yf=Y-0.0805
    box("ztape",(X,yf-0.002,0.37),(0.052,0.004,0.40),M["tape"],0.001,1)
    n=26
    for i in range(n):
        z=0.18+i*0.0145
        for sd in (-1,1):
            side=(i%2==0)==(sd==1)
            box("zt",(X+sd*0.0055,yf-0.007,z+(0.003 if side else -0.003)),(0.011,0.007,0.0066),M["zsil"],0.0012,2)
    slider(X,yf-0.006,0.46,0.85)
    box("zstop",(X,yf-0.006,0.555),(0.03,0.01,0.012),M["zsil"],0.002,2)
def zip_slider(x,y,z0,L,pitch,zs,tw=0.022,td=0.012,m=None,tapem=None):
    m=m or M["zsil"]; tapem=tapem or M["tape"]; n=int(L/pitch)
    import bmesh as _bm
    for sd in (-1,1):
        me=bpy.data.meshes.new("tape"); ob=bpy.data.objects.new("tape",me); link(ob); bm=_bm.new(); N=40; rows=[]
        for k in range(N+1):
            z=z0+L*k/N; off=tw*0.15+(max(0,z-zs)*0.45)
            inner=x+sd*off; outer=x+sd*(off+tw*2.6)
            rows.append((bm.verts.new((inner,y+0.004,z)),bm.verts.new((outer,y+0.004,z))))
        for k in range(N): bm.faces.new((rows[k][0],rows[k][1],rows[k+1][1],rows[k+1][0]))
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth=True
        sl=ob.modifiers.new("s","SOLIDIFY"); sl.thickness=0.003; me.materials.append(tapem)
    for i in range(n):
        z=z0+i*pitch+pitch/2
        if z<zs:
            for sd in (-1,1):
                side=(i%2==0)==(sd==1)
                box("t",(x+sd*tw*0.5,y,z+(pitch*0.25 if side else -pitch*0.25)),(tw,td,pitch*0.5),m,pitch*0.1,3)
        else:
            sp=tw*0.55+(z-zs)*0.45; ang=0.42
            for sd in (-1,1):
                side=(i%2==0)==(sd==1)
                box("t",(x+sd*(sp+tw*0.0),y,z+(pitch*0.25 if side else -pitch*0.25)),(tw,td,pitch*0.5),m,pitch*0.1,3,rot=(0,0,-sd*ang))
    slider(x,y,zs,1.15,m)
def desk_props(x,y,z,seed=1):
    rr=random.Random(seed)
    for i in range(4): box("book",(x,y,z+0.02+i*0.035),(0.22-0.01*i,0.16,0.03),mat("bk%d_%d"%(seed,i),[(0.4,0.1,0.1),(0.1,0.25,0.3),(0.3,0.25,0.1),(0.15,0.3,0.15)][i],0.8),0.006,2,rot=(0,0,rr.uniform(-0.2,0.2)))
    for i in range(3): box("paper",(x+0.3,y-0.1+i*0.002,z+0.003+i*0.002),(0.22,0.30,0.002),M["paper"],0,1,rot=(0,0,rr.uniform(-0.3,0.3)))
    cyl("mag",(x-0.3,y,z+0.02),(x-0.3,y,z+0.022),0.05,M["brass"],24); cyl("magh",(x-0.3,y,z+0.02),(x-0.38,y-0.05,z+0.03),0.008,M["wood"],10)
    cyl("pens",(x+0.55,y,z),(x+0.55,y,z+0.1),0.03,M["brass"],16)
    for i in range(3): cyl("pen",(x+0.55,y,z+0.1),(x+0.55+0.02*(i-1),y,z+0.2),0.004,M["ink"],8)
def wall_clock(x,y,z,r=0.17):
    cyl("clk",(x,y,z),(x,y-0.04,z),r,M["frame"],40).rotation_euler=(math.pi/2,0,0)
    cyl("clkf",(x,y-0.04,z),(x,y-0.05,z),r*0.85,M["paper"],40).rotation_euler=(math.pi/2,0,0)
    box("ch1",(x,y-0.055,z+r*0.25),(0.008,0.004,r*0.55),M["ink"],0,1); box("ch2",(x+r*0.2,y-0.055,z),(r*0.45,0.004,0.008),M["ink"],0,1)
def plane(n,c,sz,m): return box(n,c,(sz[0],sz[1],0.02),m,0.0,1)
def lights(key,fill=None,rim=None):
    area("key",*key); 
    if fill: area("fill",*fill)
    if rim: area("rim",*rim)
def ground(m,y=0,sz=40): box("gr",(0,y,-0.05),(sz,sz,0.1),m)

def tree(x,y,h=2.6,col=(0.55,0.35,0.1)):
    cyl("trunk",(x,y,0),(x,y,h*0.55),0.09,mat("bark",(0.2,0.12,0.07),0.9),16)
    for i,(dx,dy,dz,r) in enumerate([(0,0,h*0.8,0.55),(0.3,0.1,h*0.7,0.4),(-0.3,-0.1,h*0.72,0.42),(0.1,0.25,h*0.95,0.35)]):
        sph("crown%d"%i,(x+dx,y+dy,dz),r,mat("crn%d_%d"%(int(x*10),i),col,0.9),(1,1,0.85))
def street(wind=True):
    world((0.55,0.62,0.72),(0.3,0.25,0.2)); ground(M["road"])
    box("walk",(0,0.6,0.01),(14,3.0,0.04),M["stone"],0.01)
    for i in range(14):
        box("jt",(-6.5+i,0.6,0.032),(0.01,3.0,0.004),M["dark"],0,1)
    box("curb",(0,-0.95,0.03),(14,0.14,0.08),M["stone"],0.02)
    for i in range(9):
        x=-8.0+i*2.0; h=4.0+(i%3)*0.8
        box("bld%d"%i,(x,5.0,h/2),(1.9,1.6,h),mat("b%d"%i,[(0.55,0.4,0.32),(0.6,0.55,0.45),(0.45,0.35,0.3)][i%3],0.9),0.04); noise_bump(bpy.data.materials["b%d"%i],60,0.3,0.003)
        for r in range(int(h//1.2)):
            for cx in (-0.5,0.5):
                lit=(i+r+int(cx*2))%3==0
                box("win",(x+cx,4.17,0.9+r*1.15),(0.45,0.04,0.7),mat("wn%d%d"%(i,r),(1.0,0.75,0.35),0.2,em=3.0,emc=(1,0.7,0.3)) if lit else mat("wg",(0.12,0.17,0.22),0.1,m=0.3),0.01)
                box("wfr",(x+cx,4.19,0.9+r*1.15),(0.54,0.03,0.80),M["frame"],0.01)
        box("cornice",(x,4.15,h),(2.0,0.15,0.12),M["stone"],0.03)
    box("shopfront",(-1.5,4.1,0.9),(1.8,0.05,1.6),mat("shopw",(0.1,0.2,0.18),0.3,m=0.2),0.02); box("awn",(-1.5,3.7,1.8),(2.0,0.7,0.07),M["cloth"],0.02,3,rot=(0.35,0,0))
    tree(3.4,2.4,3.2,(0.20,0.42,0.15)); tree(-4.6,2.4,3.0,(0.18,0.38,0.14)); tree(6.0,2.5,3.4,(0.22,0.45,0.16))
    for lx in (-1.6,3.9): 
        cyl("lpost",(lx,1.6,0),(lx,1.6,2.8),0.045,M["dark"],12); sph("lglass",(lx,1.6,2.9),0.17,mat("lg",(1,0.85,0.5),0.3,em=6,emc=(1,0.8,0.4)))
    box("bin",(-2.4,1.7,0.35),(0.4,0.4,0.7),M["steel"],0.04); box("hyd",(1.2,2.2,0.3),(0.2,0.2,0.6),M["red"],0.04)
def street_extras():
    cb=mat("carb",(0.15,0.25,0.4),0.35,coat=0.4)
    box("car",(4.6,-1.9,0.45),(2.2,1.0,0.5),cb,0.12,5); box("cabin",(4.5,-1.9,0.95),(1.2,0.9,0.4),cb,0.12,5); box("cglass",(4.5,-2.36,0.95),(1.0,0.03,0.3),mat("cgl",(0.25,0.3,0.35),0.1,m=0.5),0.02,3)
    for wx in (-1,1):
        for wy in (-2.4,-1.4): cyl("wh",(4.6+wx*0.7,wy,0.2),(4.6+wx*0.7,wy+0.001,0.2),0.2,M["dark"],24).rotation_euler=(math.pi/2,0,0)
    for i,x in enumerate((-4.3,-0.2,2.2)):
        cyl("pot%d"%i,(x,2.3,0),(x,2.3,0.4),0.22,M["pot"],24); sph("plant%d"%i,(x,2.3,0.62),0.26,M["green"],(1,1,0.9))
    box("sign",(-1.5,3.5,2.4),(1.4,0.05,0.35),M["frame"],0.02); text("shopn","CAFE",(-1.5,3.46,2.4),0.2,M["brass"],0.01)
    for k in range(3): box("flagp%d"%k,(-0.2+k*0.12,3.9,3.0),(0.1,0.02,0.16),[M["cloth"],M["white"],M["green"]][k],0.004,2)
    box("poster",(2.5,4.12,1.6),(0.5,0.02,0.75),M["paper"],0.004,2)
    box("mailbox",(-3.0,1.9,0.55),(0.3,0.25,0.5),mat("mbx",(0.1,0.2,0.5),0.4),0.04)
def leaves(n=14,spread=2.0,seed=2):
    rr=random.Random(seed)
    for i in range(n):
        o=sph("leaf%d"%i,(rr.uniform(-spread,spread),rr.uniform(-0.6,1.0),rr.uniform(0.4,2.4)),0.045,mat("lf%d"%i,rr.choice([(0.8,0.4,0.1),(0.7,0.2,0.05),(0.85,0.6,0.1)]),0.7),(1.7,0.2,1)); o.rotation_euler=(rr.random()*3,rr.random()*3,rr.random()*3)
def dress(X,Y,vest=(0.08,0.07,0.08),tie=True,moustache=False,hat=False,beard=False,sc=1.0):
    box("vest",(X,Y,0.86),(0.392,0.234,0.40),mat("vst",vest,0.7),0.10,8); box("vpocket",(X+0.09,Y-0.12,0.75),(0.08,0.012,0.045),mat("vpk",vest,0.7),0.006,2); noise_bump(bpy.data.materials["vst"],200,0.3,0.001)
    for k in range(5): sph("vb%d"%k,(X,Y-0.118,0.75+k*0.07),0.010,M["zbrass"])
    box("shirtc",(X,Y-0.03,1.125),(0.17,0.11,0.05),M["white"],0.015,4)
    if tie: box("cravat",(X,Y-0.108,1.06),(0.05,0.012,0.11),M["cloth"],0.01,3)
    cyl("chain",(X-0.07,Y-0.119,0.80),(X-0.14,Y-0.119,0.78),0.0025,M["zbrass"],6)
    box("lapL",(X-0.10,Y-0.112,0.97),(0.07,0.01,0.2),mat("lp",vest,0.6),0.004,3,rot=(0,0,0.25)); box("lapR",(X+0.10,Y-0.112,0.97),(0.07,0.01,0.2),mat("lp2",vest,0.6),0.004,3,rot=(0,0,-0.25))
    if moustache:
        for sd in (-1,1): sph("mou",(X+sd*0.026,Y-0.152,1.304),0.026,mat("mst",(0.09,0.06,0.04),0.8),(1.5,0.5,0.55))
    if beard:
        box("beard",(X,Y-0.11,1.22),(0.2,0.1,0.10),mat("brd",(0.55,0.5,0.45),0.9),0.04,4)
    if hat:
        cyl("brim",(X,Y,1.50),(X,Y,1.515),0.21,mat("hat",(0.06,0.06,0.07),0.5),40); cyl("crown",(X,Y,1.51),(X,Y,1.76),0.135,mat("hat2",(0.06,0.06,0.07),0.5),40); cyl("hband",(X,Y,1.52),(X,Y,1.56),0.138,M["cloth"],40)
def coat_flaps(X,Y,ang=38):
    lin=mat("lining",(0.75,0.65,0.5),0.9)
    for sd in (-1,1):
        o=box("flap%d"%sd,(X+sd*0.255,Y-0.14,0.85),(0.11,0.03,0.52),M["coat"],0.012,3,rot=(0,0,math.radians(sd*ang)))
        box("lin%d"%sd,(X+sd*0.245,Y-0.125,0.85),(0.10,0.01,0.50),lin,0.004,2,rot=(0,0,math.radians(sd*ang)))
def scarf(X,Y):
    box("sknot",(X,Y-0.10,1.14),(0.20,0.14,0.08),M["cloth"],0.03,4)
    for i in range(18):
        t=i/17; box("sc%d"%i,(X+0.06+t*0.55,Y-0.10+0.02*math.sin(t*9),1.12+0.10*math.sin(t*7)+0.05*t),(0.05,0.03,0.09-0.03*t),M["cloth"],0.008,2,rot=(0,0.4*math.cos(t*7),0.2*math.sin(t*9)))
SCEN_CODE=1
if SCN==1:
    street(); street_extras(); fig,ns=person_at(0,0.4,arm=0,tan=(0.78,0.47,0.32))
    box('openstrip',(0,0.2915,1.015),(0.10,0.004,0.22),mat('inner',(0.12,0.08,0.06),0.9),0.002,1)
    zipper(0.0,0.2835,0.66,0.46,0.014,0.65,tw=0.014,td=0.006,tape=True,tapem=mat("tapec",(0.60,0.24,0.09),0.85))
    slider(-0.0,0.2835,0.90,0.55)
    area("k",(-2.2,-2.6,3.4),(0,0.4,1.2),260,3,(1.0,0.9,0.75)); area("f",(2.5,-2.0,1.0),(0,0.4,1.2),50,3,(0.6,0.75,1.0)); area("r",(1.5,4,3.0),(0,0.4,1.4),90,2,(1.0,0.9,0.8))
    camera(lerp((0.9,-3.4,1.5),(0.25,-1.7,1.4),sm(CT)),(0,0.4,1.25),lens=42,fstop=3.2)
elif SCN==2:
    street(); street_extras(); fig,ns=person_at(0.3,0.5,arm=70,tan=(0.78,0.47,0.32))
    for i in range(5): sph("btn%d"%i,(0.3,0.388,1.30-i*0.09),0.015,M["dark"])
    box("hatfly",(0.6+1.4*CT,0.2-0.3*CT,1.5+0.9*CT),(0.3,0.3,0.12),mat("hatf",(0.1,0.1,0.12),0.6),0.05,3,rot=(0.5,0.3,0.8))
    box("bench",(-1.6,1.6,0.3),(1.2,0.4,0.08),M["wood"],0.01); box("bl1",(-2.1,1.6,0.15),(0.06,0.3,0.3),M["steel"]); box("bl2",(-1.1,1.6,0.15),(0.06,0.3,0.3),M["steel"]); box("bback",(-1.6,1.78,0.55),(1.2,0.05,0.3),M["wood"],0.01)
    area("k",(-3,-3.2,3.8),(0,0.5,1.0),330,4,(1.0,0.9,0.75)); area("f",(3,-2.5,1.0),(0,0.5,1.0),60,3,(0.6,0.75,1.0)); area("r",(2,5,3),(0,0.5,1.3),90,2,(1,0.9,0.8))
    camera(lerp((3.0,-5.0,1.9),(1.8,-3.6,1.6),sm(CT)),(0.1,0.4,1.0),lens=34,fstop=3.5)
elif SCN==3:    # Howe 1851 study
    world((0.3,0.2,0.12),(0.12,0.08,0.05)); box("fl",(0,0,-0.05),(8,8,0.1),M["floor"]); box("rug",(0,0.8,0.005),(3.4,2.4,0.01),mat("rug",(0.35,0.1,0.08),0.95),0.003,1); noise_bump(bpy.data.materials["rug"],300,0.5,0.002)
    wp=mat("wp",(0.42,0.27,0.17),0.9); noise_bump(wp,40,0.2,0.002)
    box("wall",(0,2.2,1.5),(8,0.1,3),wp,0.0,1); box("wallL",(-2.6,0.5,1.5),(0.1,5,3),wp,0.0,1); box("wain",(0,2.14,0.4),(8,0.04,0.8),M["wood"],0.01); box("skirt",(0,2.12,0.06),(8,0.05,0.12),M["frame"],0.01)
    box("desk",(0,0.95,0.72),(1.7,0.8,0.08),M["wood"],0.015)
    for sx in (-0.8,0.8):
        for sy in (0.65,1.25): box("dl",(sx,sy,0.35),(0.07,0.07,0.7),M["wood"],0.01)
    box("patent",(0.15,0.85,0.775),(0.5,0.38,0.006),M["paper"],0.002,2,rot=(0,0,0.15))
    for i in range(6): box("line",(0.15,0.85-0.14+i*0.055,0.781),(0.38,0.006,0.002),M["ink"],0,1,rot=(0,0,0.15))
    # Howe closure: cloth strip, row of ring clasps on both edges, cord zig-zag
    box("strip",(-0.45,0.85,0.775),(0.34,0.14,0.012),mat("lin",(0.55,0.5,0.4),0.9),0.004,2)
    for i in range(8):
        for sd in (-1,1): sph("ring",(-0.60+i*0.043,0.85+sd*0.05,0.792),0.010,M["zsil"],(1,1,0.6))
    for i in range(7):
        cyl("cord",(-0.60+i*0.043,0.80,0.797),(-0.60+(i+1)*0.043,0.90,0.797),0.0025,M["white"],8)
    cyl("can",(0.55,1.15,0.76),(0.55,1.15,0.92),0.035,M["candle"],24); sph("fl",(0.55,1.15,0.955),0.022,M["flame"],(0.7,0.7,1.6)); cyl("hol",(0.55,1.15,0.76),(0.55,1.15,0.77),0.07,M["brass"],24)
    cyl("ink",(-0.15,1.15,0.76),(-0.15,1.15,0.82),0.04,M["ink"],24); cyl("quill",(-0.15,1.15,0.82),(-0.05,1.05,1.0),0.004,M["white"],8)
    box("smb",(-1.65,1.7,0.82),(0.5,0.22,0.06),M["steel"],0.02); box("sma",(-1.65,1.78,0.98),(0.46,0.07,0.28),M["dark"],0.03); cyl("smn",(-1.5,1.7,0.9),(-1.5,1.7,0.7),0.008,M["steel"],12)
    box("stand",(-1.65,1.7,0.4),(0.5,0.25,0.8),M["wood"],0.02,3)
    # bookshelf, window with curtains, globe, picture frames
    box("bks",(1.9,2.0,1.1),(1.2,0.3,2.2),M["wood"],0.02)
    for r in range(4):
        for k in range(9): box("bk",(1.45+k*0.11,1.88,0.35+r*0.5),(0.09,0.2,0.34+0.04*(k%3)),mat("bk%d_%d"%(r,k),[(0.4,0.1,0.1),(0.1,0.2,0.3),(0.3,0.25,0.1)][(r+k)%3],0.8),0.01)
    box("win",(-1.7,2.12,1.8),(0.9,0.04,1.2),mat("nw",(0.1,0.12,0.2),0.1,em=0.4,emc=(0.3,0.4,0.7)),0.01); box("wf",(-1.7,2.10,1.8),(1.0,0.03,1.3),M["frame"],0.02)
    for sd in (-1,1): box("curt",(-1.7+sd*0.55,2.05,1.7),(0.25,0.05,1.5),M["cloth"],0.04)
    sph("globe",(-0.7,1.3,0.97),0.14,mat("gl3",(0.3,0.4,0.5),0.4),(1,1,1)); cyl("gst",(-0.7,1.3,0.75),(-0.7,1.3,0.85),0.012,M["brass"],8)
    box("pic",(0.4,2.14,1.9),(0.5,0.04,0.65),M["frame"],0.02); box("pici",(0.4,2.11,1.9),(0.4,0.01,0.55),mat("pc",(0.35,0.3,0.22),0.8))
    desk_props(-0.45,1.1,0.76,3); wall_clock(1.3,2.1,2.3)
    fig,ns=person_at(0.0,1.55,arm=0,col=(0.85,0.8,0.7)); dress(0.0,1.55,vest=(0.12,0.08,0.06),moustache=True,beard=False)
    area("c",(0.55,1.15,1.5),(0.0,0.5,1.0),150,1.2,(1.0,0.65,0.3)); area("rim",(-2,2,2.4),(0,0.5,1.2),45,2,(0.9,0.7,0.45)); area("fill",(-1.2,-2.5,1.8),(0,0.5,1.1),10,3,(0.9,0.7,0.5)); spot("moon",(-1.9,0.3,2.6),(0.0,1.0,0.8),900,45,(0.75,0.85,1.0),0.03); spot("cand",(0.55,0.7,1.6),(0.1,1.0,0.8),160,70,(1.0,0.6,0.25),0.02)
    camera(lerp((0.9,-0.9,1.25),(0.35,-0.2,1.1),sm(CT)),(-0.1,0.95,0.85),lens=34,fstop=3.2)
elif SCN==4:    # Judson 1893 fair booth
    world((0.6,0.55,0.45),(0.25,0.2,0.14)); box("fl",(0,0,-0.05),(16,16,0.1),M["floor"])
    box("back",(0,4.0,2.0),(10,0.1,4.0),mat("bb",(0.8,0.75,0.65),0.9),0,1)
    for i in range(8): box("col%d"%i,(-4.2+i*1.2,3.7,1.8),(0.26,0.26,3.6),M["stone"],0.04); box("cap%d"%i,(-4.2+i*1.2,3.7,3.65),(0.36,0.36,0.14),M["stone"],0.03)
    box("arch",(0,3.7,3.85),(10,0.4,0.3),M["stone"],0.05)
    text("banner","EXPOSITION 1893",(0,3.45,3.35),0.34,M["ink"],0.01)
    for i in range(7):
        c=[M["cloth"],M["white"],mat("bl",(0.1,0.15,0.5),0.8)][i%3]; box("bunt%d"%i,(-3.0+i*1.0,3.4,3.0-0.1*(i%2)),(0.55,0.03,0.4),c,0.01,3,rot=(0,0,0.2*(1 if i%2 else -1)))
    box("tbl",(0,1.4,0.8),(2.4,1.0,0.08),M["wood"],0.02); box("cloth",(0,0.9,0.5),(2.45,0.04,0.6),M["cloth"],0.01); box("cloth2",(0,1.4,0.78),(2.5,1.05,0.02),mat("tc",(0.9,0.88,0.8),0.9),0.005,1)
    box("sole",(0.1,1.3,0.86),(0.34,0.12,0.04),M["rubber"],0.01); box("upper",(0.1,1.3,1.02),(0.14,0.11,0.30),mat("lea",(0.25,0.14,0.08),0.5,coat=0.3),0.03)
    # Judson clasp: hooks and eyes along a shoe, open, with a key-like guide
    for i in range(8):
        z=0.90+i*0.035
        for sd in (-1,1): box("hk",(0.1+sd*0.025,1.235,z),(0.018,0.01,0.012),M["zsil"],0.003,2); 
        for sd in (-1,1): cyl("eye",(0.1+sd*0.045,1.232,z),(0.1+sd*0.045,1.238,z),0.007,M["zsil"],12)
    box("sign",(-0.7,1.0,1.2),(0.55,0.02,0.34),M["paper"],0.005,2,rot=(0,0,0.1)); text("sg","CLASP LOCKER",(-0.7,0.985,1.2),0.05,M["ink"],0.002,rot=(math.pi/2,0,0.1))
    box("catalog",(0.9,1.2,0.84),(0.25,0.18,0.03),M["paper"],0.004)
    for i in range(3): box("shoe%d"%i,(-0.95+i*0.14,1.5,0.86+0.0),(0.12,0.28,0.1),mat("sh%d"%i,(0.2,0.12,0.08),0.5,coat=0.3),0.03)
    for i in range(3): cyl("chain%d"%i,(-2+i*2,3.0,4.5),(-2+i*2,3.0,3.9),0.01,M["steel"],6); sph("chl%d"%i,(-2+i*2,3.0,3.8),0.14,mat("chm%d"%i,(1,0.85,0.5),0.3,em=8,emc=(1,0.8,0.4)))
    desk_props(-0.85,1.35,0.82,4)
    for i in range(4): box("crate",(1.5+0.0,3.3,0.25+i*0.01),(0.5,0.4,0.5),M["wood"],0.02)
    fig,ns=person_at(-0.55,2.4,col=(0.85,0.8,0.7)); dress(-0.55,2.4,vest=(0.1,0.1,0.12),moustache=True,hat=True)
    for i,(x,y) in enumerate([(-2.8,-0.6),(-1.6,-1.4),(1.9,-1.0),(3.0,-0.4),(0.8,-1.8),(-0.2,-1.2),(2.4,-2.2),(-2.2,-2.3)]):
        c=mat("cc%d"%i,(0.07+i*0.01,0.06,0.06),0.9)
        cyl("cr%d"%i,(x,y,0),(x,y,1.3),0.2,c,24); sph("ch%d"%i,(x,y,1.5),0.13,mat("chd%d"%i,(0.5,0.35,0.28),0.7)); cyl("hat%d"%i,(x,y,1.62),(x,y,1.72),0.17,c,24)
        if i%2==0: cyl("hcr%d"%i,(x,y,1.70),(x,y,1.82),0.11,c,24)
    area("k",(-2.5,-2,4.0),(0,1.3,1.0),380,3,(1.0,0.9,0.7)); area("f",(3,-1.5,1.8),(0,1.3,1.0),40,3,(0.9,0.85,0.8)); area("r",(0,5,3.8),(0,1.5,1.4),90,2,(1,0.9,0.7)); spot("top",(0.5,0.0,4.2),(0,1.4,0.9),1100,50,(1,0.9,0.7),0.05)
    camera(lerp((1.3,-0.6,1.4),(0.7,0.2,1.25),0.5),(0.0,1.35,1.0),lens=36,fstop=3.0)
elif SCN==5:    # Sundback night
    world((0.1,0.1,0.15),(0.03,0.03,0.04)); box("fl",(0,0,-0.05),(8,8,0.1),M["floor"]); wp=mat("wp5",(0.3,0.2,0.14),0.9); noise_bump(wp,40,0.2,0.002); box("wall",(0,2.2,1.5),(8,0.1,3),wp,0,1); box("wallL",(-2.6,0.5,1.5),(0.1,5,3),wp,0,1)
    box("desk",(0,0.95,0.72),(1.9,0.9,0.08),M["wood"],0.015)
    for sx in (-0.9,0.9):
        for sy in (0.6,1.3): box("dl",(sx,sy,0.35),(0.07,0.07,0.7),M["wood"],0.01)
    box("blue",(0.0,0.9,0.766),(0.8,0.55,0.004),mat("bp",(0.2,0.35,0.6),0.9),0,1)
    for i in range(7): box("bl",(0.0,0.72+i*0.045,0.769),(0.62,0.004,0.002),M["white"],0,1)
    for k in range(10): box("tooth",(-0.22+k*0.045,0.95,0.775),(0.03,0.024,0.012),M["zbrass"],0.003)
    for k in range(10): box("tooth2",(-0.22+k*0.045+0.02,0.98,0.775),(0.03,0.024,0.012),M["zbrass"],0.003)
    cyl("lb",(-0.6,1.25,0.76),(-0.6,1.25,0.8),0.07,M["brass"],24); cyl("la",(-0.6,1.25,0.8),(-0.52,1.15,1.15),0.01,M["brass"],12); sph("lh",(-0.5,1.1,1.16),0.09,M["flame"],(1,1,0.6)); cyl("shade",(-0.5,1.1,1.3),(-0.5,1.1,1.12),0.12,M["green"],32)
    for i,x in enumerate((0.55,0.7,0.85)): cyl("tool%d"%i,(x,1.2,0.77),(x+0.1,1.1,0.77),0.008,M["steel"],12)
    box("shelf",(1.5,2.0,1.6),(1.6,0.3,0.06),M["wood"],0.01); box("shelf2",(1.5,2.0,1.1),(1.6,0.3,0.06),M["wood"],0.01)
    for i in range(7): cyl("sp%d"%i,(0.9+i*0.2,2.0,1.66),(0.9+i*0.2,2.0,1.82),0.05,mat("spl%d"%i,(0.4+0.07*i,0.2,0.2),0.7),20)
    for i in range(5): box("bx%d"%i,(0.9+i*0.28,2.0,1.22),(0.22,0.2,0.2),M["wood"],0.01)
    box("win",(-1.8,2.14,1.7),(0.9,0.04,1.1),M["dark"],0.02); box("wf",(-1.8,2.12,1.7),(1.0,0.03,1.2),M["frame"],0.02)
    for i in range(7): sph("st%d"%i,(-2.1+i*0.1,2.1,1.5+(i%3)*0.2),0.012,M["flame"])
    for i in range(4): box("dr%d"%i,(-1.2+i*0.3,2.13,2.5),(0.22,0.01,0.3),mat("dr",(0.2,0.35,0.6),0.9),0,1)
    box("tbl2",(1.9,0.5,0.45),(0.9,0.5,0.9),M["wood"],0.02); box("vise",(1.9,0.5,0.95),(0.2,0.15,0.1),M["steel"],0.01)
    desk_props(0.35,1.15,0.76,5); wall_clock(0.2,2.1,2.35)
    for i in range(6): cyl("gear%d"%i,(1.6+i*0.12,0.5,0.95),(1.6+i*0.12,0.5,0.975),0.05,M["steel"],16)
    fig,ns=person_at(0.1,1.6,col=(0.85,0.8,0.7)); dress(0.1,1.6,vest=(0.12,0.12,0.14),moustache=False,tie=False)
    area("l",(-0.5,1.1,1.12),(0.0,0.9,0.9),260,0.7,(1.0,0.65,0.3)); area("rim",(1.8,2,2.2),(0,0.7,1.2),50,2,(1.0,0.7,0.35)); area("f",(-1.5,-2,1.8),(0,0.5,1.1),45,3,(0.8,0.65,0.5)); spot("lampcone",(-0.5,1.1,1.6),(0.0,1.0,0.8),420,60,(1.0,0.7,0.35),0.04)
    camera(lerp((0.9,-0.8,1.5),(0.5,-0.4,1.4),0.6),(0.0,1.0,0.95),lens=34,fstop=3.0)
elif SCN==6:    # 4 vs 10 teeth per inch, ruler
    world((0.08,0.09,0.11),(0.02,0.02,0.03)); box("tab",(0,0,-0.03),(3,3,0.06),mat("slate",(0.12,0.13,0.16),0.5,coat=0.2),0.01)
    noise_bump(M["gray"],5,0.1,0.001)
    for r,(pitch,tw,y,lab) in enumerate([(0.0254/4,0.016,0.038,"4"),(0.0254/10,0.0065,-0.038,"10")]):
        # tape strips horizontal along x, one inch + margin
        box("tp",(0.0,y,0.002),(0.12,0.05,0.003),M["tape"],0.001,1); 
        for i in range(int(0.0254*1.6/pitch)):
            x=-0.0254*0.3+i*pitch+pitch/2-0.0254*0.8+0.0254*0.3
            for sd in (-1,1):
                side=(i%2==0)==(sd==1)
                box("t",(x+(pitch*0.25 if side else -pitch*0.25),y+sd*(tw*0.55),0.012),(pitch*0.5,tw,0.014),M["zbrass"],pitch*0.12,3)
        text("n%d"%r,lab,(-0.062,y,0.02),0.04,M["num"],0.004,rot=(0,0,0))
    # ruler 1 inch
    box("rul",(0.0,0.0,0.004),(0.0254*2.1,0.014,0.002),M["ruler"],0,1)
    for k in range(0,21): box("tk",(-0.0254*1.0+k*0.0254/10,0.0,0.006),(0.0006,0.012 if k%10==0 else 0.006,0.001),M["dark"],0,1)
    spot("key",(-0.15,-0.25,0.35),(0,0,0),45,60,(1.0,0.85,0.6),0.02); area("rim",(0.2,0.3,0.15),(0,0,0),6,0.3,(1,0.7,0.4)); area("fill",(0.3,-0.3,0.2),(0,0,0),3,0.5,(0.6,0.7,1))
    camera((-0.03,-0.15,0.15),(0.0,0.0,0.0),lens=50,fstop=11)
elif SCN==7:    # slider closeup
    world((0.07,0.08,0.1),(0.02,0.02,0.03)); 
    box("cloth7",(0,0.02,-0.01),(0.5,0.02,0.6),M["coat"],0.004,1)
    zip_slider(0.0,-0.01,-0.2,0.45,0.0165,0.02)
    spot("key",(-0.25,-0.35,0.35),(0,0,0.0),45,50,(1.0,0.85,0.6),0.02); area("rim",(0.3,0.3,0.2),(0,0,0),8,0.4,(1,0.7,0.4)); area("fill",(0.4,-0.3,0.1),(0,0,0),3,0.5,(0.6,0.7,1))
    camera(lerp((-0.30,-0.50,0.10),(-0.2,-0.42,0.06),0.5),(0.0,0.0,0.0),lens=60,fstop=7)
elif SCN==8:    # rubber boots
    world((0.25,0.2,0.15),(0.08,0.06,0.05)); box("fl",(0,0,-0.05),(8,8,0.1),M["floor"]); box("wall",(0,2.0,1.5),(8,0.1,3),mat("wp8",(0.45,0.38,0.28),0.9))
    boot(-0.17,0.8); boot(0.19,0.78)
    box("shelf",(0,1.7,1.3),(2.4,0.35,0.05),M["wood"],0.01)
    box("tag",(0.5,0.45,0.35),(0.2,0.01,0.12),M["paper"],0.003,2,rot=(0,0,0.2)); text("tg","ZIPPER",(0.5,0.435,0.35),0.045,M["ink"],0.002,rot=(math.pi/2,0,0.2))
    for i in range(4): box("crate%d"%i,(-1.0+i*0.5,1.7,1.45),(0.35,0.3,0.25),M["wood"],0.02)
    box("rug",(0,0.4,0.0),(2.6,2.0,0.02),M["cloth"],0.005,1)
    for i in range(6): box("b8c%d"%i,(-1.0+i*0.4,1.72,1.05),(0.3,0.25,0.3),M["wood"],0.02)
    for i in range(5): box("shl%d"%i,(-1.0+i*0.5,1.9,0.5+0.0),(0.4,0.3,0.4),M["wood"],0.02)
    box("shelf2",(0,1.7,0.85),(2.4,0.35,0.05),M["wood"],0.01)
    for i in range(4): cyl("bt%d"%i,(-0.9+i*0.5,1.7,0.9),(-0.9+i*0.5,1.7,1.25),0.08,M["rubred"],24)
    box("win8",(1.4,1.95,1.7),(0.7,0.04,1.0),mat("w8",(0.8,0.9,1.0),0.1,em=3,emc=(0.9,0.95,1.0)),0.01); box("wf8",(1.4,1.93,1.7),(0.8,0.03,1.1),M["frame"],0.02)
    box("mat",(0.0,-0.3,0.0),(1.2,0.6,0.02),mat("dm",(0.15,0.1,0.08),0.95),0.005,1)
    area("k",(-1.6,-1.6,2.6),(0,0.8,0.3),260,2,(1.0,0.85,0.65)); area("f",(2,-1,1.0),(0,0.8,0.3),30,2,(0.7,0.8,1)); area("r",(0,3,2.5),(0,0.8,0.5),50,2,(1,0.9,0.7))
    camera(lerp((0.9,-1.2,0.8),(0.6,-0.9,0.7),0.5),(0.0,0.7,0.33),lens=45,fstop=3.5)
elif SCN==9:    # wide, closing coat
    world((0.55,0.5,0.4),(0.25,0.2,0.15)); box("fl",(0,0,-0.05),(10,10,0.1),M["floor"]); box("wall",(0,2.6,1.5),(8,0.1,3),mat("wp9",(0.75,0.65,0.5),0.9))
    box("door9",(-2.4,2.54,1.1),(0.9,0.06,2.2),M["door"],0.03); sph("dk",(-2.1,2.48,1.1),0.03,M["brass"])
    box("win9",(2.2,2.55,1.7),(0.8,0.04,1.1),mat("w9",(0.85,0.92,1.0),0.1,em=3,emc=(0.9,0.95,1.0)),0.01); box("wf9",(2.2,2.53,1.7),(0.9,0.03,1.2),M["frame"],0.02)
    box("rack",(0.9,2.5,1.75),(0.6,0.04,0.05),M["wood"],0.01); box("scarfh",(0.6,2.44,1.45),(0.12,0.04,0.55),M["cloth"],0.02)
    box("lamp9",(-1.0,2.3,0.55),(0.3,0.3,0.05),M["brass"],0.01); cyl("lp9",(-1.0,2.3,0.55),(-1.0,2.3,1.2),0.02,M["brass"],8); sph("lh9",(-1.0,2.3,1.25),0.14,M["flame"])
    box("hook",(1.3,2.5,1.7),(0.3,0.05,0.04),M["brass"],0.01); box("coatbk",(1.3,2.45,1.2),(0.3,0.06,0.9),M["coat"],0.05)
    box("shoe",(-1.2,2.0,0.1),(0.5,0.3,0.2),M["wood"],0.02); box("mirror",(-0.2,2.54,1.4),(0.8,0.04,1.4),M["frame"],0.03); box("mi",(-0.2,2.51,1.4),(0.7,0.01,1.3),mat("mir",(0.7,0.8,0.85),0.05,m=1.0))
    fig,ns=person_at(0.0,0.6,arm=25,tan=(0.78,0.47,0.32))
    zipper(0.0,0.484,0.66,0.46,0.014,0.7,tw=0.014,td=0.006,m=M["zsil"],tape=True,tapem=mat("tapec",(0.60,0.24,0.09),0.85)); slider(0.0,0.484,0.98,0.55)
    area("k",(-2.4,-2.2,3.0),(0,0.6,1.1),180,3,(1.0,0.88,0.7)); area("f",(2.5,-1.5,1.0),(0,0.6,1.1),30,3,(0.8,0.85,1)); area("r",(1,3,2.6),(0,0.6,1.3),50,2,(1,0.9,0.7))
    camera((1.2,-2.4,1.55),(0.0,0.6,1.2),lens=38,fstop=2.8)
else:           # 10 fade-out closeup
    world((0.1,0.06,0.04),(0.03,0.02,0.015)); box("fab",(0,0.03,0.0),(1.2,0.02,1.0),M["coat"],0.003,1)
    zip_slider(0.0,-0.005,-0.30,0.55,0.0165,-0.08,tapem=mat("tp10",(0.45,0.15,0.05),0.9))
    spot("key",(-0.25,-0.3,0.35),(0,0,0.0),55,50,(1.0,0.75,0.45),0.03); area("rim",(0.3,0.3,0.2),(0,0,0),10,0.4,(1,0.7,0.4)); area("fill",(0.4,-0.3,0.1),(0,0,0),3,0.5,(0.8,0.6,0.4))
    camera((-0.18,-0.40,0.05),(0.0,0.0,-0.10),lens=60,fstop=6)
if SCN in (3,4,5): S.view_settings.exposure=-0.9
S.render.filepath=OUT; bpy.ops.render.render(write_still=True); print("saved",OUT)
