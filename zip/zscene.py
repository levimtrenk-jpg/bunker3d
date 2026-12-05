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
def zipper(x,y,z0,L,pitch,closed=1.0,tw=0.035,gap=0.012,td=0.01,m=None,tape=True,hot=True):
    m=m or M["zbrass"]; n=int(L/pitch)
    if tape:
        for sd in (-1,1): box("tp%d"%sd,(x+sd*(tw*1.7+gap*0+0.02+(1-closed)*0.04),y+0.003,z0+L/2),(tw*2.4,0.004,L+0.02),M["tape"],0.001)
    for i in range(n):
        z=z0+i*pitch+pitch/2; cl=sm(closed*1.3-(i/n)*0.3) if closed<1 else 1.0
        op=(1-cl)*0.03
        for sd in (-1,1):
            side=(i%2==0)==(sd==1)
            ox=x+sd*(tw*0.55+op)
            yy=y-0.0 + (0.0 if side else 0.0)
            box("t",(ox,yy,z+(pitch*0.25 if side else -pitch*0.25)*cl),(tw,td,pitch*0.5),m,pitch*0.12,3)
def slider(x,y,z,s=1.0,m=None):
    m=m or M["zsil"]
    box("sl",(x,y-0.012*s,z),(0.07*s,0.02*s,0.11*s),m,0.008*s,4)
    box("pull",(x,y-0.035*s,z-0.03*s),(0.03*s,0.006*s,0.09*s),m,0.003*s,3)
    sph("ring",(x,y-0.035*s,z-0.08*s),0.012*s,m)
def person_at(X,Y,coat=True,arm=0,sc=1.0,col=None):
    ns=load_avatar()
    jk=ns["cmat"]("jk",col or (0.70,0.28,0.10),"knit",0.85,220,0.5)
    pd=ns["cmat"]("pd",(0.09,0.09,0.12),"n",0.85,900,0.4)
    fig=ns["person"]("pp_",X,Y,sc,jk,pd,ns["hair"],ns["skin"])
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
def plane(n,c,sz,m): return box(n,c,(sz[0],sz[1],0.02),m,0.0,1)
def lights(key,fill=None,rim=None):
    area("key",*key); 
    if fill: area("fill",*fill)
    if rim: area("rim",*rim)
def ground(m,y=0,sz=40): box("gr",(0,y,-0.05),(sz,sz,0.1),m)
if SCN==1:      # hook: wind, open coat
    world((0.45,0.55,0.7),(0.25,0.2,0.18)); ground(M["road"])
    fig,ns=person_at(0,0.4)
    for i,(a,b,c) in enumerate([(-0.5,-0.2,1.5),(0.6,-0.4,1.2),(0.3,0.0,1.8),(-0.7,0.3,0.9),(0.8,0.1,1.6)]):
        sph("leaf%d"%i,(a,b,c),0.04,M["leaf"],(1.6,0.2,1)).rotation_euler=(i,i*0.7,i*1.3)
    for k in range(5):
        box("bld%d"%k,(-4+k*2.2,6,1.8),(1.8,1.4,3.6+k%2),M["stone"],0.05)
        box("win%d"%k,(-4+k*2.2,5.28,2.0),(0.6,0.05,0.8),M["dark"],0.01)
    box("lamp",(-1.2,1.5,1.2),(0.07,0.07,2.4),M["steel"],0.01); sph("lamph",(-1.2,1.5,2.5),0.16,M["flame"])
    area("k",(-2.2,-2.6,3.0),(0,0.4,1.2),160,3,(1.0,0.9,0.75)); area("f",(2.5,-2.0,1.0),(0,0.4,1.2),30,3,(0.6,0.75,1.0)); area("r",(1.5,3,2.5),(0,0.4,1.4),60,2,(0.9,0.9,1.0))
    zipper(0.0,0.284,0.66,0.46,0.03,0.0,tw=0.02,td=0.006,tape=False); 
    camera(lerp((0.5,-2.6,1.45),(0.25,-1.5,1.4),0.7),(0,0.4,1.3),lens=42,fstop=2.8)
elif SCN==2:    # wide, buttons, wind
    world((0.45,0.55,0.7),(0.25,0.2,0.18)); ground(M["road"])
    fig,ns=person_at(0.3,0.5,arm=70)
    for i in range(5): sph("btn%d"%i,(0.3,0.345,1.35-i*0.08),0.014,M["dark"])
    for i,(a,b,c) in enumerate([(-1.0,-0.2,1.5),(1.6,-0.4,1.2),(-0.3,0.0,1.9),(-1.3,0.3,0.9),(1.8,0.1,1.6),(0.9,-0.2,2.0)]):
        sph("leaf%d"%i,(a,b,c),0.045,M["leaf"],(1.6,0.2,1)).rotation_euler=(i,i*0.7,i*1.3)
    for k in range(7):
        box("bld%d"%k,(-6+k*2.2,7,2.0),(1.9,1.4,4.0+k%3),M["stone"],0.05); box("win%d"%k,(-6+k*2.2,6.28,2.2),(0.6,0.05,0.8),M["dark"],0.01)
    box("bench",(-1.6,1.4,0.3),(1.2,0.4,0.08),M["wood"],0.01); box("benchl",(-2.1,1.4,0.15),(0.06,0.3,0.3),M["steel"]); box("benchl2",(-1.1,1.4,0.15),(0.06,0.3,0.3),M["steel"])
    area("k",(-3,-3.2,3.4),(0,0.5,1.0),230,4,(1.0,0.9,0.75)); area("f",(3,-2.5,1.0),(0,0.5,1.0),40,3,(0.6,0.75,1.0))
    camera((2.2,-4.2,1.9),(0.1,0.4,1.0),lens=34,fstop=3.5)
elif SCN==3:    # Howe 1851 study
    world((0.08,0.05,0.03),(0.02,0.015,0.01)); box("fl",(0,0,-0.05),(8,8,0.1),M["floor"])
    box("wall",(0,2.2,1.5),(8,0.1,3),mat("wp",(0.35,0.2,0.12),0.9),0.0,1); box("wallL",(-2.6,0.5,1.5),(0.1,5,3),mat("wp2",(0.3,0.17,0.1),0.9),0.0,1)
    box("desk",(0,0.9,0.72),(1.7,0.8,0.08),M["wood"],0.015); 
    for sx in (-0.8,0.8):
        for sy in (0.6,1.2): box("dl",(sx,sy,0.35),(0.07,0.07,0.7),M["wood"],0.01)
    box("patent",(0.05,0.8,0.775),(0.5,0.38,0.006),M["paper"],0.002,2,rot=(0,0,0.15))
    box("strip",(-0.45,0.78,0.775),(0.30,0.12,0.012),mat("lin",(0.5,0.45,0.35),0.9),0.004,2)
    for i in range(7):
        for sd in (-1,1): sph("ring",(-0.45-0.12+i*0.04,0.78+sd*0.04,0.79),0.009,M["zsil"])
    cyl("cord",(-0.62,0.78,0.795),(-0.30,0.78,0.795),0.003,M["white"],8)
    for i in range(6): box("line",(0.05,0.8-0.14+i*0.055,0.781),(0.38,0.006,0.002),M["ink"],0,1,rot=(0,0,0.15))
    cyl("can",(0.5,1.1,0.76),(0.5,1.1,0.9),0.035,M["candle"],24); sph("fl",(0.5,1.1,0.935),0.022,M["flame"],(0.7,0.7,1.6)); cyl("hol",(0.5,1.1,0.76),(0.5,1.1,0.77),0.07,M["brass"],24)
    cyl("ink",(-0.5,0.95,0.76),(-0.5,0.95,0.82),0.04,M["ink"],24); cyl("quill",(-0.5,0.95,0.82),(-0.42,0.85,1.0),0.004,M["white"],8)
    # sewing machine silhouette
    box("smb",(-0.95,1.5,0.82),(0.5,0.22,0.06),M["steel"],0.02); box("sma",(-0.95,1.58,0.98),(0.46,0.07,0.28),M["dark"],0.03); cyl("smn",(-0.8,1.5,0.9),(-0.8,1.5,0.7),0.008,M["steel"],12)
    for i,(x,z) in enumerate([(-2.0,1.8),(1.6,2.0)]): box("pic%d"%i,(x if i==0 else 1.8,2.14,z),(0.5,0.04,0.65),M["frame"],0.02); box("pici",(x if i==0 else 1.8,2.11,z),(0.4,0.01,0.55),mat("pc%d"%i,(0.25,0.2,0.15),0.8))
    fig,ns=person_at(0.0,0.2,arm=0,col=(0.18,0.12,0.08))
    area("c",(0.5,1.0,1.5),(0.0,0.5,1.0),90,1.2,(1.0,0.6,0.25)); area("rim",(-2,2,2.2),(0,0.5,1.2),25,2,(0.9,0.7,0.4)); area("fill",(-1.5,-2.5,1.5),(0,0.5,1.1),18,3,(0.8,0.6,0.4))
    camera(lerp((-0.9,-1.7,1.5),(-0.4,-1.2,1.4),0.5),(0.1,0.7,1.0),lens=40,fstop=2.4)
elif SCN==4:    # Judson 1893 fair booth
    world((0.55,0.5,0.4),(0.2,0.15,0.1)); box("fl",(0,0,-0.05),(14,14,0.1),M["floor"])
    box("back",(0,3.5,1.8),(8,0.1,3.6),mat("bb",(0.75,0.7,0.6),0.9)); 
    for i in range(7): box("col%d"%i,(-3.6+i*1.2,3.3,1.8),(0.22,0.22,3.6),M["stone"],0.04)
    box("arch",(0,3.3,3.7),(8,0.4,0.4),M["stone"],0.05)
    box("tbl",(0,1.2,0.8),(2.2,0.9,0.08),M["wood"],0.02); box("cloth",(0,0.78,0.5),(2.25,0.04,0.55),M["cloth"],0.01)
    for i in range(3): box("flag%d"%i,(-1.0+i*1.0,3.2,3.0),(0.7,0.03,0.45),[M["cloth"],M["white"],mat("bl",(0.1,0.15,0.5),0.8)][i],0.01)
    # boot on table with open clasp
    box("sole",(0.1,1.2,0.86),(0.32,0.11,0.04),M["rubber"],0.01); box("upper",(0.1,1.2,1.0),(0.12,0.1,0.26),mat("lea",(0.25,0.14,0.08),0.5,coat=0.3),0.03)
    zipper(0.06,1.14,0.9,0.22,0.03,0.4,tw=0.02,td=0.008,m=M["zsil"])
    box("sign",(-0.6,1.0,1.15),(0.5,0.02,0.32),M["paper"],0.005,2,rot=(0,0,0.1)); 
    box("catalog",(0.75,1.1,0.85),(0.25,0.18,0.03),M["paper"],0.004)
    ns=load_avatar()
    jk=ns["cmat"]("jk",(0.13,0.12,0.10),"knit",0.85,220,0.5); pd=ns["cmat"]("pd",(0.08,0.08,0.09),"n",0.85,900,0.4)
    fig=ns["person"]("jd_",-0.6,2.1,1.0,jk,pd,ns["hair"],ns["skin"])
    # crowd silhouettes
    for i,(x,y) in enumerate([(-2.5,-1.5),(-1.4,-2.2),(1.6,-1.8),(2.6,-1.0),(0.9,-2.6),(-0.2,-2.0)]):
        cyl("cr%d"%i,(x,y,0),(x,y,1.3),0.2,mat("cc%d"%i,(0.07+i*0.01,0.06,0.06),0.9),24); sph("ch%d"%i,(x,y,1.5),0.13,mat("ch%d"%i,(0.06,0.05,0.05),0.9)); cyl("hat%d"%i,(x,y,1.62),(x,y,1.7),0.16,mat("hat%d"%i,(0.05,0.05,0.05),0.8),24)
    area("k",(-2.5,-2,3.8),(0,1.3,1.0),380,3,(1.0,0.85,0.6)); area("f",(3,-1.5,1.5),(0,1.3,1.0),60,3,(0.9,0.8,0.7)); area("r",(0,4.5,3.5),(0,1.5,1.4),90,2,(1,0.9,0.7))
    camera(lerp((0.9,-0.6,1.35),(0.45,0.2,1.25),0.5),(0.1,1.2,1.0),lens=42,fstop=2.4)
elif SCN==5:    # Sundback night
    world((0.03,0.03,0.05),(0.01,0.01,0.015)); box("fl",(0,0,-0.05),(8,8,0.1),M["floor"]); box("wall",(0,2.2,1.5),(8,0.1,3),mat("wp",(0.22,0.15,0.1),0.9))
    box("desk",(0,0.9,0.72),(1.9,0.9,0.08),M["wood"],0.015)
    for sx in (-0.9,0.9):
        for sy in (0.55,1.25): box("dl",(sx,sy,0.35),(0.07,0.07,0.7),M["wood"],0.01)
    box("blue",(0.0,0.85,0.766),(0.7,0.5,0.004),mat("bp",(0.2,0.35,0.6),0.9),0,1)
    for i in range(7): box("bl",(0.0,0.7+i*0.04,0.769),(0.55,0.004,0.002),M["white"],0,1)
    for k in range(10): box("tooth",(-0.2+k*0.04,0.88,0.774),(0.025,0.02,0.01),M["zbrass"],0.003)
    zipper(0.55,0.85,0.77,0.0001,1,1) 
    # lamp
    cyl("lb",(-0.6,1.2,0.76),(-0.6,1.2,0.8),0.07,M["brass"],24); cyl("la",(-0.6,1.2,0.8),(-0.52,1.1,1.15),0.01,M["brass"],12); sph("lh",(-0.5,1.05,1.18),0.1,M["flame"],(1,1,0.6)); cyl("shade",(-0.5,1.05,1.3),(-0.5,1.05,1.12),0.12,M["green"],32)
    for i,x in enumerate((0.5,0.65,0.8)): cyl("tool%d"%i,(x,1.15,0.77),(x+0.1,1.05,0.77),0.008,M["steel"],12)
    # pliers box, shelf with spools
    box("shelf",(1.5,2.0,1.6),(1.4,0.3,0.06),M["wood"],0.01)
    for i in range(6): cyl("sp%d"%i,(0.95+i*0.2,2.0,1.66),(0.95+i*0.2,2.0,1.8),0.05,mat("spl%d"%i,(0.5+0.08*i,0.2,0.2),0.7),20)
    box("win",(-1.8,2.14,1.7),(0.8,0.04,1.0),M["dark"],0.02); 
    for i in range(5): sph("st%d"%i,(-2.0+i*0.1,2.1,1.6+(i%3)*0.2),0.012,M["flame"])
    fig,ns=person_at(0.1,0.2,col=(0.15,0.15,0.17))
    area("l",(-0.5,1.05,1.12),(0.0,0.8,0.9),180,0.6,(1.0,0.6,0.25)); area("rim",(1.8,2,2.0),(0,0.7,1.2),22,2,(1.0,0.7,0.35)); area("f",(-1.5,-2,1.5),(0,0.5,1.1),8,3,(0.7,0.6,0.5))
    camera(lerp((0.9,-1.4,1.6),(0.5,-0.7,1.5),0.6),(0.0,0.8,1.0),lens=42,fstop=2.2)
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
    camera((-0.02,-0.11,0.12),(0.0,0.0,0.0),lens=50,fstop=11)
elif SCN==7:    # slider closeup
    world((0.07,0.08,0.1),(0.02,0.02,0.03)); box("tab",(0,0.1,-0.03),(2,2,0.06),mat("slate",(0.12,0.13,0.16),0.5,coat=0.2),0.01)
    zipper(0.0,0.0,-0.12,0.28,0.016,0.0,tw=0.022,td=0.012,m=M["zsil"])
    # closed lower part
    for i in range(10):
        z=-0.12+i*0.016
        for sd in (-1,1):
            side=(i%2==0)==(sd==1); box("ct",(sd*0.012+(0.0),0.0,z+(0.004 if side else -0.004)),(0.022,0.012,0.0076),M["zsil"],0.002)
    slider(0.0,-0.0,0.02,1.4)
    # handle arrow motion cues
    spot("key",(-0.25,-0.35,0.35),(0,0,0.0),40,50,(1.0,0.85,0.6),0.02); area("rim",(0.3,0.3,0.2),(0,0,0),8,0.4,(1,0.7,0.4)); area("fill",(0.4,-0.3,0.1),(0,0,0),3,0.5,(0.6,0.7,1))
    camera((-0.22,-0.42,0.16),(0.0,0.0,0.03),lens=60,fstop=9)
elif SCN==8:    # rubber boots
    world((0.25,0.2,0.15),(0.08,0.06,0.05)); box("fl",(0,0,-0.05),(8,8,0.1),M["floor"]); box("wall",(0,2.0,1.5),(8,0.1,3),mat("wp8",(0.45,0.38,0.28),0.9))
    boot(-0.17,0.8); boot(0.19,0.78)
    box("shelf",(0,1.7,1.3),(2.4,0.35,0.05),M["wood"],0.01)
    box("tag",(0.5,0.45,0.35),(0.2,0.01,0.12),M["paper"],0.003,2,rot=(0,0,0.2)); text("tg","ZIPPER",(0.5,0.435,0.35),0.045,M["ink"],0.002,rot=(math.pi/2,0,0.2))
    for i in range(4): box("crate%d"%i,(-1.0+i*0.5,1.7,1.45),(0.35,0.3,0.25),M["wood"],0.02)
    box("rug",(0,0.4,0.0),(2.2,1.6,0.02),M["cloth"],0.005,1)
    area("k",(-1.6,-1.6,2.6),(0,0.8,0.3),260,2,(1.0,0.85,0.65)); area("f",(2,-1,1.0),(0,0.8,0.3),30,2,(0.7,0.8,1)); area("r",(0,3,2.5),(0,0.8,0.5),50,2,(1,0.9,0.7))
    camera(lerp((0.9,-1.2,0.8),(0.6,-0.9,0.7),0.5),(0.0,0.7,0.33),lens=45,fstop=3.5)
elif SCN==9:    # wide, closing coat
    world((0.55,0.5,0.4),(0.25,0.2,0.15)); box("fl",(0,0,-0.05),(10,10,0.1),M["floor"]); box("wall",(0,2.6,1.5),(8,0.1,3),mat("wp9",(0.75,0.65,0.5),0.9))
    box("hook",(1.3,2.5,1.7),(0.3,0.05,0.04),M["brass"],0.01); box("coatbk",(1.3,2.45,1.2),(0.3,0.06,0.9),M["coat"],0.05)
    box("shoe",(-1.2,2.0,0.1),(0.5,0.3,0.2),M["wood"],0.02); box("mirror",(-0.2,2.54,1.4),(0.8,0.04,1.4),M["frame"],0.03); box("mi",(-0.2,2.51,1.4),(0.7,0.01,1.3),mat("mir",(0.7,0.8,0.85),0.05,m=1.0))
    fig,ns=person_at(0.0,0.6,arm=25)
    zipper(0.0,0.484,0.66,0.46,0.03,0.7,tw=0.02,td=0.006,m=M["zsil"],tape=False); slider(0.0,0.484,0.98,0.8)
    area("k",(-2.4,-2.2,3.0),(0,0.6,1.1),180,3,(1.0,0.88,0.7)); area("f",(2.5,-1.5,1.0),(0,0.6,1.1),30,3,(0.8,0.85,1)); area("r",(1,3,2.6),(0,0.6,1.3),50,2,(1,0.9,0.7))
    camera((1.2,-2.4,1.55),(0.0,0.6,1.2),lens=38,fstop=2.8)
else:           # 10 fade-out closeup
    world((0.1,0.06,0.04),(0.03,0.02,0.015)); box("fab",(0,0.1,0.0),(0.9,0.5,0.02),M["coat"],0.003,1)
    zipper(0.0,0.0,-0.18,0.36,0.014,0.75,tw=0.02,td=0.008,m=M["zsil"]); slider(0.0,0.0,0.07,1.5)
    spot("key",(-0.25,-0.3,0.35),(0,0,0.0),55,50,(1.0,0.75,0.45),0.03); area("rim",(0.3,0.3,0.2),(0,0,0),10,0.4,(1,0.7,0.4)); area("fill",(0.4,-0.3,0.1),(0,0,0),3,0.5,(0.8,0.6,0.4))
    camera((-0.2,-0.42,0.08),(0.0,0.0,0.02),lens=60,fstop=8)
S.render.filepath=OUT; bpy.ops.render.render(write_still=True); print("saved",OUT)
