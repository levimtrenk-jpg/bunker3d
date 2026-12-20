# Hearing hairs: "you only get 15,000 of these" (line A, Levi's queue; remake of In Plain Motion's reel, word for word).
# SCN = shot, CT = 0..1. Units: field scenes 1 = one stereocilium height; people scenes reuse the monster teen at 35x.
#  1 bus: teen with a white earbud pushes the volume up, sound rings pulse, camera dives at the ear
#  2 inner ear: rows of golden hair bundles on pink tissue; a sound wave bends them hard, a few snap
#  3 inner ear: gentle sway with a sound, golden signal pulses run down each cell (this is how you hear)
#  4 quiet street at dusk: he takes the earbud out, thin ringing rings around his head
#  5 next morning: he sits up in bed in warm sunlight, a bird on the sill (hearing is back)
#  6 inner ear: the snapped bundles are still lying there
#  7 wide over the whole field: the "15,000" counter rises
#  8 the dark patch of dead bundles spreads; 9 back on the bus: he turns the volume up even more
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

# ============================ inner ear field ============================
def wave_mat(name,col,strength):
    m,nt,b=NM(name); out=nt.nodes["Material Output"]
    tr=N(nt,"ShaderNodeBsdfTransparent"); em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(*col,1); em.inputs["Strength"].default_value=strength
    lw=N(nt,"ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.35
    mx=N(nt,"ShaderNodeMixShader"); L(nt,lw.outputs["Facing"],mx.inputs[0]); L(nt,tr.outputs[0],mx.inputs[1]); L(nt,em.outputs[0],mx.inputs[2])
    L(nt,mx.outputs[0],out.inputs["Surface"]); return m

TISSUE=nmat("tissue",[(0.25,(0.62,0.22,0.24)),(0.55,(0.78,0.36,0.36)),(0.85,(0.86,0.50,0.46))],scale=1.4,rough=0.55,bump=0.6,bscale=40.0)
_tb=TISSUE.node_tree.nodes["Principled BSDF"]; _tb.inputs["Subsurface Weight"].default_value=0.35; _tb.inputs["Subsurface Radius"].default_value=(0.9,0.3,0.25)
CELL=nmat("cellbody",[(0.3,(0.80,0.42,0.36)),(0.8,(0.92,0.58,0.48))],scale=6.0,rough=0.5,bump=0.3)
_cb=CELL.node_tree.nodes["Principled BSDF"]; _cb.inputs["Subsurface Weight"].default_value=0.4; _cb.inputs["Subsurface Radius"].default_value=(0.8,0.35,0.25)
CIL=nmat("cilia",[(0.3,(0.80,0.40,0.08)),(0.7,(0.97,0.62,0.18))],scale=9.0,rough=0.45,bump=0.25)
_cl=CIL.node_tree.nodes["Principled BSDF"]; _cl.inputs["Subsurface Weight"].default_value=0.75; _cl.inputs["Subsurface Radius"].default_value=(1.4,0.8,0.25); _cl.inputs["Subsurface Scale"].default_value=0.08
DEAD=nmat("ciliadead",[(0.3,(0.20,0.12,0.20)),(0.8,(0.34,0.22,0.30))],scale=9.0,rough=0.6,bump=0.3)
DEADC=nmat("celldead",[(0.3,(0.30,0.16,0.22)),(0.8,(0.42,0.24,0.30))],scale=6.0,rough=0.6,bump=0.3)
PILL=nmat("pillar",[(0.3,(0.66,0.30,0.30)),(0.8,(0.80,0.44,0.40))],scale=5.0,rough=0.55,bump=0.4)

def stereo(bm,base,dirv,h,r,seg=7,cut=None,fall=None):
    """one stereocilium: a thin rod with a rounded tip, pivoting at its narrow base; cut=fraction -> snapped, top part falls"""
    up=dirv.normalized(); side=up.orthogonal().normalized(); s2=up.cross(side)
    def rod(p0,u,ln,rr,taper=True):
        rings=[]
        for k,(t,rad) in enumerate(((0.0,rr*0.55),(0.12,rr),(0.92,rr),(1.0,rr*0.6))):
            if not taper and k==0: rad=rr
            c=p0+u*ln*t; ring=[]
            for i in range(seg):
                a=2*math.pi*i/seg; ring.append(bm.verts.new(c+(side*math.cos(a)+s2*math.sin(a))*rad))
            rings.append(ring)
        for j in range(len(rings)-1):
            for i in range(seg): bm.faces.new((rings[j][i],rings[j][(i+1)%seg],rings[j+1][(i+1)%seg],rings[j+1][i]))
        tip=bm.verts.new(p0+u*(ln+rr*0.5))
        for i in range(seg): bm.faces.new((rings[-1][i],rings[-1][(i+1)%seg],tip))
        bot=bm.verts.new(p0-u*rr*0.2)
        for i in range(seg): bm.faces.new((rings[0][(i+1)%seg],rings[0][i],bot))
    if cut is None: rod(base,up,h,r); return
    rod(base,up,h*cut,r,True)
    if fall is not None:
        p,u=fall; rod(p,u,h*(1-cut)*0.95,r,False)

def bundle(bmA,bmB,c,fw,kind,bend,broken=0.0,seed=0,sway=0.0,links=None):
    """hair bundle on a cell top at c. kind 'V' (outer hair cell: three rows in a V, tallest row at the back)
    or 'L' (inner hair cell: three rows in a gentle arc). bend: tilt (rad) toward +fw. broken 0..1: share of snapped rods"""
    rr=random.Random(seed); up=Vector((0,0,1)); sd=up.cross(fw).normalized(); tips={}
    n=8 if kind=='V' else 10; hs=(0.62,0.95,1.35)
    for row in range(3):
        for i in range(n):
            u=(i/(n-1))*2-1
            if kind=='V': p=c+sd*(u*0.98)+fw*(0.62*abs(u)-0.36+0.19*row)
            else: p=c+sd*(u*1.05)+fw*(0.12*u*u-0.20+0.19*row)
            h=hs[row]*(0.92+0.10*rr.random())*(1.0-0.12*abs(u) if kind=='V' else 1.0)
            if kind=='L': h*=1.15
            tilt=bend*(0.85+0.3*rr.random())+sway*math.sin(u*1.3+row)
            d=(up*math.cos(tilt)+fw*math.sin(tilt)+sd*0.03*u).normalized()
            if broken>0 and rr.random()<broken:
                cut=0.35+0.25*rr.random(); top=p+d*h*cut
                ang=rr.uniform(-1,1)*2.5; fd=(fw*math.cos(ang)+sd*math.sin(ang)); fd.z=0; fd.normalize()
                fall=(top+fd*0.05-up*h*cut*0.85+fd*0.02,(fd+up*rr.uniform(0.02,0.12)).normalized())
                stereo(bmB,p,d,h,0.062,cut=cut,fall=fall)
            else:
                stereo(bmA,p,d,h,0.062); tips[(row,i)]=(p,d,h)
    if links is not None: _tiplinks(links,tips)
def _tiplinks(bm,tips):
    for (row,i),(p,d,h) in tips.items():
        if (row+1,i) in tips:
            q,d2,h2=tips[(row+1,i)]; a=p+d*h; b=q+d2*(h*0.97)
            v=b-a
            if v.length>0.01: stereo(bm,a,v,v.length,0.012,seg=4)
def field(nx=10,ny=4,c0=Vector((0,0,0)),wave=None,dead=None,sway=0.0,broken_fn=None,span=2.25,glow=None,tunnel=True):
    """pink tissue with ny rows (3 outer 'V' rows + 1 inner 'L' row) of hair cells along x.
    wave(x,y)->bend angle; dead(x,y)->0..1 snapped share; glow(x,y)->signal brightness"""
    bmA=bmesh.new(); bmB=bmesh.new(); bmC=bmesh.new(); bmD=bmesh.new(); bmS=bmesh.new()
    fw=Vector((0,1,0))
    cells=[]
    for row in range(ny):
        kind='V' if row%4<3 else 'L'; y=c0.y+row*2.3+(1.2 if kind=='L' else 0)+(1.6 if row>=4 else 0)
        for k in range(-nx,nx+1):
            x=c0.x+k*span+(0.6 if row%2 else 0)
            cells.append((x,y,kind,row,k))
    for (x,y,kind,row,k) in cells:
        c=Vector((x,y,0.0))
        b=wave(x,y) if wave else 0.0; dd=dead(x,y) if dead else 0.0
        tgt_cell=bmD if dd>0.5 else bmC
        # cell top: a slightly domed round plate in a ring of supporting cells
        bmesh.ops.create_uvsphere(tgt_cell,u_segments=20,v_segments=10,radius=1.0,matrix=Matrix.Translation(c-Vector((0,0,0.36)))@Matrix.Diagonal((1.12,1.0,0.48,1)))
        for q in (-1,1):   # supporting-cell bumps packed between the hair cells
            bmesh.ops.create_uvsphere(bmS,u_segments=12,v_segments=6,radius=1.0,matrix=Matrix.Translation(c+Vector((span*0.5*q,1.15,-0.42)))@Matrix.Diagonal((0.62,0.55,0.30,1)))
        bundle(bmA if dd<0.5 else bmB,bmB,c+Vector((0,0,0.06)),fw,kind,b,broken=min(1.0,dd*1.15),seed=row*100+k,sway=sway,links=bmA if dd<0.5 else None)
    oA=from_bm(bmA,"cilia",[CIL],True,0); oB=from_bm(bmB,"ciliad",[DEAD],True,0)
    oC=from_bm(bmC,"cells",[CELL],True,0); oD=from_bm(bmD,"cellsd",[DEADC],True,0); oS=from_bm(bmS,"support",[PILL],True,0)
    # tissue floor between the cells: rolling, bumpy membrane with grooves between rows
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=220,y_subdivisions=120,size=1.0); g=bpy.context.object; g.name="tissue"
    g.scale=(nx*span*2+60,ny*2.4+60,1); bpy.ops.object.transform_apply(scale=True)
    for v in g.data.vertices:
        X=v.co.x+c0.x; Y=v.co.y+c0.y+ny*1.2
        v.co.x=X; v.co.y=Y
        v.co.z=-0.30+0.18*noise.noise(Vector((X*0.25,Y*0.25,0.3)))+0.05*noise.noise(Vector((X*1.3,Y*1.3,1.7)))-0.25*max(0,(abs(Y-ny*1.2)-ny*1.6)/6.0)**1.4*0
        if Y>ny*2.4+3: v.co.z+=0.8*sm((Y-ny*2.4-3)/8.0)
        if Y<-3: v.co.z+=0.6*sm((-3-Y)/8.0)
    put(g,TISSUE); [setattr(f,'use_smooth',True) for f in g.data.polygons]
    yc=c0.y+ny*1.15; R=ny*1.15+7.0; bm=bmesh.new(); NA=40; NX=80; grid=[]
    for i in range((NA+1) if tunnel else 0):
        a=math.radians(-8+78*i/NA)                               # from the back floor edge curving up into a back wall
        row=[]
        for j in range(NX+1):
            x=c0.x-nx*span-30+(2*nx*span+60)*j/NX
            rr_=R*(1+0.05*noise.noise(Vector((x*0.08,a*2,0.5)))+0.02*noise.noise(Vector((x*0.5,a*9,1.5))))
            row.append(bm.verts.new((x,yc+rr_*math.cos(a),-0.3+rr_*math.sin(a))))
        grid.append(row)
    for i in range(NA if tunnel else 0):
        for j in range(NX): bm.faces.new((grid[i][j],grid[i][j+1],grid[i+1][j+1],grid[i+1][j]))
    if tunnel: tw=from_bm(bm,"tunnel",[TISSUE],True,0); tw.visible_shadow=False
    if glow:
        GL=simple("sigpulse",(1.0,0.75,0.3),0.4,0.0,emit=(1.0,0.72,0.28),es=1.0)
        for (x,y,kind,row,k) in cells:
            gg=glow(x,y)
            if gg<=0.02: continue
            o=sph(Vector((x,y,-0.15)),0.55*gg,GL,(1.0,1.0,0.5),16); o.data.materials[0]=GL
    return oA

def soundwave(y0,amp=1.0,col=(0.35,0.62,1.0)):
    """the sound crossing the field: a see-through glowing wave crest moving away from us over the bundles"""
    m=wave_mat("waveglow",col,1.1*amp)
    for k,(dy,hh,sc) in enumerate(((0,2.4,1.0),(2.6,1.3,0.55))):
        bm=bmesh.new(); NX=70; NZ=14; grid=[]
        for j in range(NX+1):
            x=-26+52*j/NX; row=[]
            for i in range(NZ+1):
                v=i/NZ; ang=math.pi*v; yy=y0+dy-1.1*sc*math.cos(ang)+0.6*math.sin(x*0.25); zz=0.2+hh*math.sin(ang)*(1+0.08*math.sin(x*0.7))
                row.append(bm.verts.new((x,yy,zz)))
            grid.append(row)
        for j in range(NX):
            for i in range(NZ): bm.faces.new((grid[j][i],grid[j+1][i],grid[j+1][i+1],grid[j][i+1]))
        o=from_bm(bm,"wavecrest",[m],True,0); o.visible_shadow=False
def haze(d=0.007,col=(0.95,0.55,0.50)):
    """soft pink depth haze in the inner-ear fluid, so the far rows melt into colour instead of ending in a hard band"""
    vm=bpy.data.materials.new("hazevol"); vm.use_nodes=True; nt=vm.node_tree; out=nt.nodes["Material Output"]
    for n in list(nt.nodes):
        if n.type=='BSDF_PRINCIPLED': nt.nodes.remove(n)
    pv=nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value=d; pv.inputs["Color"].default_value=(*col,1)
    nt.links.new(pv.outputs[0],out.inputs["Volume"])
    o=box("hazebox",(0,8,6),(140,120,16),vm,0.0); o.data.materials[0]=vm; return o
def field_light(warm=1.0,back=1.0):
    if os.environ.get('HAZE','1')=='1': haze()
    aim(light("AREA",(-20,6,16),2600*warm,(1.0,0.84,0.66),10),(0,4,0))         # key, high left
    aim(light('AREA',(16,-6,8),500,(0.70,0.80,1.0),12),(0,4,0))                  # weak cool fill
    aim(light('AREA',(3,24,2.5),5200*back,(1.0,0.62,0.30),9),(0,0,1.0))           # low warm back light: the hairs light up at their edges
    aim(light('AREA',(-8,20,6),2200*back,(1.0,0.72,0.42),6),(0,2,0.8))            # second rim from behind-left
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.30,0.09,0.10,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.8


# ============================ people scenes ============================
def rig_of(PE):
    for o in PE.children_recursive:
        if o.type=='ARMATURE': return o
def head_frame(rig):
    bpy.context.view_layer.update(); pb=rig.pose.bones['head']; mw=rig.matrix_world
    h=mw@pb.head; t=mw@pb.tail; up=(t-h).normalized(); L=(t-h).length
    lft=(mw@rig.pose.bones['upperarm_l'].head)-(mw@rig.pose.bones['upperarm_r'].head)
    fw=lft.cross(up).normalized(); fw=(fw-up*fw.dot(up)).normalized(); sd=up.cross(fw).normalized()   # sd = his left
    return h,up,fw,sd,L
def ear_point(rig,h,up,fw,sd,L,side):
    """the ear opening, measured on the body mesh: the outermost skin points at ear height, then a bit inward/forward"""
    dg=bpy.context.evaluated_depsgraph_get(); best=[]
    for o in rig.children_recursive:
        if o.type!='MESH' or '.body' not in o.name: continue
        ev=o.evaluated_get(dg); me=ev.to_mesh(); mw=o.matrix_world
        for v in me.vertices:
            p=mw@v.co; d=p-h; u_=d.dot(up); f_=d.dot(fw); s_=d.dot(sd)*side
            if 0.25*L<u_<0.60*L and -0.30*L<f_<0.0*L and 0.3*L<s_<0.95*L: best.append((s_,p))
        ev.to_mesh_clear()
    best.sort(key=lambda x:-x[0]); pts=[p for _,p in best[:40]]
    if not pts: return h+up*(0.4*L)+sd*(side*0.6*L)
    c=sum(pts,Vector())/len(pts); print("EARMEAS",len(best),round(best[0][0]/L,2))
    return c-sd*(side*0.06*L)-up*(0.11*L)+fw*(0.05*L)
EARW=simple("earbudw",(0.93,0.93,0.91),0.25,0.1,coat=0.6)
EARG=simple("earbudgrille",(0.12,0.12,0.13),0.6,0.4)
def earbud(h,up,fw,sd,L,side=1,out=0.0,ear=None):
    """white in-ear bud in the ear opening, its stem hanging down along the cheek; out>0 pulls it away from the ear"""
    ear=ear+sd*(side*(0.05+out*0.6)*L)
    sz=0.11*L
    o=sph(ear,sz,EARW,(1.0,0.85,0.9),24)
    g=sph(ear+sd*(side*0.06*L)+fw*0.02*L,sz*0.40,EARG,(0.5,0.8,0.8),12)
    stem=[ear+fw*0.04*L-up*0.02*L, ear+fw*0.07*L-up*0.20*L, ear+fw*0.08*L-up*0.32*L]
    sweep(stem,0.032*L,0,12,False,"stem",(EARW,None))
    sph(stem[-1],0.034*L,simple("earbudtip",(0.55,0.56,0.58),0.3,0.2,metal=0.8),(1,1,0.6),10)
    return ear
def sound_rings(c,axis,L,T,n=3,col=(0.55,0.78,1.0),es=3.0,rmax=1.6,thick=0.012):
    """see-through glowing ripples leaving the ear: thick soft tori with glowing rims (Fresnel), fading as they grow"""
    q=axis.to_track_quat('Z','Y').to_matrix()
    for k in range(n):
        u=((T*2.2+k/n)%1.0); r=(0.25+rmax*u)*L
        m=wave_mat("ripple%d"%k,col,es*(1-u)**1.4)
        bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=(0.05+0.05*u)*L,major_segments=72,minor_segments=16)
        o=bpy.context.object; o.data.materials.append(m); o.visible_shadow=False
        o.matrix_world=Matrix.Translation(c+axis*(0.3*L*u))@q.to_4x4()
        o.scale=(1,1,0.35)
def phone(hand,fw,up,L,lit=True):
    m=simple("phoneb",(0.03,0.03,0.035),0.35,0.2)
    o=box("phone",tuple(hand),(0.35*L,0.05*L,0.70*L),m,0.04*L)
    scr=simple("screenph",(0.2,0.4,0.9),0.2,0.0,emit=(0.35,0.55,1.0),es=2.0 if lit else 0.0)
    return o
SEAT=nmat("busseat",[(0.3,(0.08,0.14,0.36)),(0.7,(0.14,0.22,0.48))],scale=60.0,rough=0.95,bump=1.0)
POLE=simple("buspole",(0.85,0.62,0.10),0.35,0.2,metal=0.6)
BUSW=nmat("buswall",[(0.3,(0.72,0.72,0.70)),(0.8,(0.82,0.82,0.80))],scale=10.0,rough=0.7,bump=0.2)
FLOOR=nmat("busfloor",[(0.3,(0.20,0.20,0.22)),(0.8,(0.30,0.30,0.32))],scale=30.0,rough=0.8,bump=0.6)
def city_window_mat():
    m,nt,b=NM("wincity"); tc=N(nt,"ShaderNodeTexCoord")
    ns=N(nt,"ShaderNodeTexNoise",Scale=0.08,Detail=2.0,Roughness=0.4); L(nt,tc.outputs["Object"],ns.inputs["Vector"])
    cr=ramp(nt,[(0.30,(0.30,0.40,0.55)),(0.45,(0.85,0.78,0.62)),(0.58,(0.55,0.68,0.85)),(0.72,(0.95,0.72,0.42))]); L(nt,ns.outputs["Fac"],cr.inputs["Fac"])
    L(nt,cr.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=0.9; b.inputs["Base Color"].default_value=(0,0,0,1); b.inputs["Roughness"].default_value=0.1
    return m
def bus_set(p,fw,sd):
    """bus interior built around the seated teen: p = pelvis, fw = where he faces (bus forward), sd = toward the window"""
    U=35.0; up=Vector((0,0,1))
    def at(f,sv,z): return p+fw*f+sd*sv+Vector((0,0,z-p.z))
    def rotz(): return (0,0,math.atan2(fw.y,fw.x)-math.pi/2)
    rz=rotz()
    box("busfloor",tuple(at(0,0,-0.5)),(400,400,1.0),FLOOR,0.0)
    box("buswall",tuple(at(0,0.95*U,1.2*U)),(2.0 if abs(sd.x)>0.5 else 400,400 if abs(sd.x)>0.5 else 2.0,2.6*U),BUSW,0.1)
    W_=city_window_mat(); FR=simple("winframeb",(0.12,0.12,0.13),0.5,0.3,metal=0.5)
    for k in range(-4,5):
        c=at(k*1.15*U,0.93*U,1.62*U)
        box("win",tuple(c),(0.98*U,1.0,0.80*U) if abs(sd.y)>0.5 else (1.0,0.98*U,0.80*U),W_,0.2)
        box("winframe",tuple(at(k*1.15*U+0.575*U,0.90*U,1.62*U)),(0.07*U,0.07*U,0.86*U),FR,0.02*U)
    box("winsill",tuple(at(0,0.88*U,1.20*U)),(0.14*U if abs(sd.x)>0.5 else 400,400 if abs(sd.x)>0.5 else 0.14*U,0.05*U),FR,0.02*U)
    box("busceil",tuple(at(0,0,2.40*U)),(400,400,1.0),BUSW,0.0)
    for k in range(-3,4):
        f=k*0.95*U
        sc=at(f,0.32*U,0)
        def bx(name,off,size,mat,bw,rx=0.0):
            loc=sc+fw*off[0]+sd*off[1]+Vector((0,0,off[2]))
            sz=(size[1],size[0],size[2]) if abs(fw.x)>0.5 else (size[0],size[1],size[2])
            box(name,tuple(loc),sz,mat,bw)
        bx("seatbase",(0.05*U,0,0.42*U),(0.95*U,0.50*U,0.14*U),SEAT,0.06*U)
        bx("seatback",(-0.26*U,0,0.82*U),(0.95*U,0.12*U,0.78*U),SEAT,0.05*U)
        bx("seatleg",(0.05*U,-0.30*U,0.20*U),(0.10*U,0.10*U,0.40*U),POLE,0.03*U)
        top=sc+fw*(-0.26*U)+Vector((0,0,1.22*U))-sd*0.40*U
        sweep([top-Vector((0,0,0.02*U)),top+Vector((0,0,0.05*U))],0.03*U,0,10,False,"grip",(POLE,None))
        if k%2==0 and k!=0:
            pp=at(f+0.45*U,-0.62*U,0); sweep([pp,pp+Vector((0,0,2.40*U))],0.025*U,0,12,False,"pole",(POLE,None))
    for k in range(-3,4):
        box("ceillight",tuple(at(k*1.6*U,-0.1*U,2.38*U)),(0.25*U,0.25*U,0.03*U),simple("glowceil",(1,1,1),0.3,0.0,emit=(1.0,0.95,0.85),es=3.0),0.0)
def sit_teen(loc,yaw=90,frame=20,phone_=True):
    PE=human("boy",loc,yaw=yaw,s=35.0,bvh='13_01',a=1822,frame=frame,suffix="teen",outfit=True)
    rig=rig_of(PE)
    if phone_:   # both hands hold a phone in front of the chest, looking down at it
        for sd_,sx in (('l',1),('r',-1)): arm_to(rig,sd_,(sx*0.19,-0.12,0.64),(sx*0.05,-0.32,0.74),"phone")
    return PE,rig
def phone_in_hands(rig,L):
    mw=rig.matrix_world; a=mw@rig.pose.bones['hand_l'].tail; b=mw@rig.pose.bones['hand_r'].tail
    c=(a+b)/2; x=(a-b).normalized(); up=Vector((0,0,1)); n=(x.cross(up)).normalized()
    PHB=simple("phoneb",(0.03,0.03,0.035),0.35,0.2); SCR=simple("screenph",(0.05,0.08,0.15),0.2,0.0,emit=(0.30,0.50,1.0),es=0.7)
    M=Matrix((x,up.cross(x).normalized()*-1,up)).transposed()
    o=box("phone",tuple(c),(0.55*L,1.12*L,0.06*L),PHB,0.05*L); o.matrix_world=Matrix.Translation(c)@Matrix.Rotation(-0.9,4,x)@M.to_4x4()
    s_=box("phonescr",(0,0,0),(0.50*L,1.05*L,0.01*L),SCR,0.02*L); s_.parent=o; s_.matrix_parent_inverse=Matrix(); s_.location=(0,0,0.032*L)
    return c

def arm_to(rig,side,elbow_l,hand_l,tag):
    """aim an arm straight at rig-local points (metres of this character): empties parented to the rig, full influence"""
    for bn,p in (("upperarm_"+side,elbow_l),("lowerarm_"+side,hand_l)):
        e_=bpy.data.objects.new("%s_%s_%s"%(tag,bn,rig.name),None); link(e_); e_.parent=rig; e_.location=Vector(p)
        con=rig.pose.bones[bn].constraints.new('DAMPED_TRACK'); con.target=e_; con.track_axis='TRACK_Y'
    bpy.context.view_layer.update()
def aim_local(rig,side,elbow_w,hand_w,frame,tag):
    inv=rig.matrix_world.inverted(); arm_to(rig,side,inv@elbow_w,inv@hand_w,tag)
CONC=nmat("concrete",[(0.3,(0.42,0.41,0.39)),(0.8,(0.55,0.54,0.51))],scale=4.0,rough=0.9,bump=0.8,bscale=120.0)
ASPH=nmat("asphalt",[(0.3,(0.07,0.07,0.08)),(0.8,(0.16,0.16,0.17))],scale=20.0,rough=0.92,bump=1.0,bscale=200.0)
BRICK=nmat("brickw",[(0.3,(0.45,0.25,0.16)),(0.8,(0.60,0.36,0.24))],scale=3.0,rough=0.9,bump=0.7)
def street_set(c,fw,sd):
    U=35.0; z0=0.0
    def P(f,s_,z): return c+fw*f+sd*s_+Vector((0,0,z))
    big=(abs(fw.x)>0.5)
    def B(name,f,s_,z,lf,ls,lz,m,bw=0.0):
        size=(lf,ls,lz) if big else (ls,lf,lz); box(name,tuple(P(f,s_,z)),size,m,bw)
    for i in range(-8,9):                      # sidewalk slabs with gaps
        for j in range(-2,3):
            B("slab",i*1.2*U*0.5,j*0.6*U,-0.05*U,0.58*U,0.58*U,0.1*U,CONC,0.01*U)
    B("curb",0,-1.65*U,-0.02*U,30*U,0.22*U,0.2*U,CONC,0.02*U)
    B("road",0,-6*U,-0.12*U,40*U,8*U,0.1*U,ASPH)
    B("bldg",0,2.2*U,3*U,40*U,0.6*U,8*U,BRICK,0.02*U)
    WL=simple("winwarm",(0.1,0.08,0.05),0.3,0.0,emit=(1.0,0.72,0.40),es=2.5)
    for i in range(-6,7):
        for zz in (1.4,3.2):
            B("bwin",i*1.6*U,1.88*U,zz*U,0.8*U,0.06*U,1.0*U,WL if (i*7+int(zz*3))%3 else simple("windark",(0.04,0.05,0.07),0.2,0.0),0.02*U)
    lp=P(1.8*U,-1.4*U,0); sweep([lp,lp+Vector((0,0,3.6*U))],0.05*U,0,12,False,"lamppost",(simple("lampp",(0.08,0.09,0.1),0.5,0.4,metal=0.7),None))
    sph(lp+Vector((0,0,3.6*U)),0.22*U,simple("lampglow",(1,1,1),0.3,0.0,emit=(1.0,0.78,0.48),es=12.0),(1,1,0.8),16)
    light('POINT',tuple(lp+Vector((0,0,3.3*U))),60000,(1.0,0.75,0.45),0.4*U)
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.18,0.20,0.34,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.8
WOODB=nmat("bedwood",[(0.3,(0.32,0.19,0.10)),(0.8,(0.48,0.30,0.17))],scale=6.0,rough=0.75,bump=0.5)
DUVET=nmat("duvet",[(0.3,(0.80,0.80,0.84)),(0.8,(0.92,0.92,0.95))],scale=30.0,rough=0.95,bump=1.2)
WALLR=nmat("wallroom",[(0.3,(0.66,0.70,0.74)),(0.8,(0.74,0.78,0.82))],scale=8.0,rough=0.9,bump=0.25)
def cloth_box(name,c,size,m,amp,seed):
    """soft fabric block (duvet, pillow): subdivided rounded box with folds"""
    o=box(name,tuple(c),size,m,min(size)*0.25); sb=o.modifiers.new("s",'SUBSURF'); sb.levels=2; sb.render_levels=2
    tx=bpy.data.textures.new(name+"tx",'CLOUDS'); tx.noise_scale=min(size)*0.6; d=o.modifiers.new("d",'DISPLACE'); d.texture=tx; d.strength=amp; d.mid_level=0.5
    return o
def bird(p,yaw,s):
    """a house sparrow on the sill: long low body, streaked brown back, darker wings, grey-buff belly, long tail, small dark beak"""
    BR=nmat("birdbrown",[(0.25,(0.22,0.13,0.06)),(0.55,(0.42,0.27,0.13)),(0.8,(0.55,0.40,0.24))],scale=55.0,rough=0.85,bump=0.9)
    WG=nmat("birdwing",[(0.3,(0.12,0.07,0.04)),(0.7,(0.38,0.24,0.12))],scale=30.0,rough=0.85,bump=0.9)
    BL=nmat("birdbelly",[(0.3,(0.52,0.50,0.46)),(0.8,(0.66,0.63,0.58))],scale=50.0,rough=0.85,bump=0.8)
    f=Vector((math.cos(yaw),math.sin(yaw),0)); sd=Vector((0,0,1)).cross(f); up=Vector((0,0,1))
    def ell(c,r,a,b,cc,m):     # ellipsoid along f (a), sd (b), up (cc)
        o=sph(c,r,m,(1,1,1),20); M=Matrix((f*a,sd*b,up*cc)).transposed().to_4x4(); o.matrix_world=Matrix.Translation(c)@M@Matrix.Diagonal((r,r,r,1)); return o
    body=p+up*0.55*s
    ell(body,1.0,0.62*s,0.36*s,0.34*s,BR)
    ell(body-up*0.10*s+f*0.10*s,1.0,0.46*s,0.30*s,0.26*s,BL)
    for q in (-1,1): ell(body+sd*q*0.22*s-f*0.12*s+up*0.05*s,1.0,0.48*s,0.10*s,0.24*s,WG)
    hd=body+f*0.62*s+up*0.30*s; ell(hd,1.0,0.27*s,0.24*s,0.25*s,BR)
    ell(hd-up*0.10*s+f*0.05*s,1.0,0.18*s,0.20*s,0.12*s,BL)
    for q in (-1,1): sph(hd+f*0.14*s+sd*q*0.19*s+up*0.05*s,0.045*s,simple("eyeb",(0.01,0.01,0.01),0.1,0.0),(1,1,1),8)
    sweep([hd+f*0.24*s,hd+f*0.42*s-up*0.03*s],0.07*s,0,8,False,"beak",(simple("beakm",(0.16,0.14,0.13),0.5,0.3),None),rfun=lambda j,k:1-0.85*j)
    sweep([body-f*0.50*s+up*0.05*s,body-f*1.15*s+up*0.28*s],0.13*s,0,8,False,"tail",(WG,None),rfun=lambda j,k:1-0.2*j)
    for q in (-1,1): sweep([body+sd*q*0.12*s-up*0.30*s,p+sd*q*0.12*s+f*0.05*s],0.025*s,0,6,False,"leg",(simple("legm",(0.42,0.30,0.22),0.6,0.3),None))
def bedroom_set(c,fw,sd,T):
    U=35.0
    def P(f,s_,z): return c+fw*f+sd*s_+Vector((0,0,z))
    big=(abs(fw.x)>0.5)
    def B(name,f,s_,z,lf,ls,lz,m,bw=0.0):
        size=(lf,ls,lz) if big else (ls,lf,lz); return box(name,tuple(P(f,s_,z)),size,m,bw)
    B("floor",0,0,-0.02*U,30*U,30*U,0.04*U,nmat("floorw",[(0.3,(0.40,0.27,0.16)),(0.8,(0.55,0.38,0.24))],scale=2.0,rough=0.7,bump=0.5))
    B("wallback",-1.3*U,0,1.5*U,0.1*U,12*U,3.2*U,WALLR)
    B("wallside",0,1.5*U,1.5*U,12*U,0.1*U,3.2*U,WALLR)
    B("bedframe",0.6*U,0.6*U,0.22*U,2.1*U,1.1*U,0.30*U,WOODB,0.03*U)
    B("headboard",-0.45*U,0.6*U,0.62*U,0.08*U,1.1*U,0.9*U,WOODB,0.03*U)
    B("mattress",0.6*U,0.6*U,0.46*U,2.0*U,1.0*U,0.2*U,simple("mattressw",(0.85,0.85,0.86),0.9,0.5),0.05*U)
    size=(0.9*U,1.05*U,0.22*U) if big else (1.05*U,0.9*U,0.22*U)
    cloth_box("duvet",P(1.05*U,0.6*U,0.66*U),size,DUVET,0.06*U,1)
    size=(0.35*U,0.7*U,0.18*U) if big else (0.7*U,0.35*U,0.18*U)
    cloth_box("pillow",P(-0.22*U,0.6*U,0.70*U),size,DUVET,0.03*U,2)
    # window on the side wall with morning sun pouring in; a bird on the sill
    WG=simple("winmorning",(0.9,0.85,0.7),0.2,0.0,emit=(1.0,0.84,0.60),es=0.55)
    wc=P(0.3*U,1.46*U,1.65*U); B("window",0.3*U,1.46*U,1.65*U,1.1*U,0.04*U,1.0*U,WG)
    for q in (-1,0,1): B("wframe",0.3*U+q*0.55*U,1.42*U,1.65*U,0.06*U,0.08*U,1.06*U,simple("framewhite",(0.85,0.85,0.83),0.6,0.3),0.01*U)
    for q in (-1,1): B("wframeh",0.3*U,1.42*U,1.65*U+q*0.53*U,1.16*U,0.08*U,0.06*U,simple("framewhite",(0.85,0.85,0.83),0.6,0.3),0.01*U)
    B("sill",0.3*U,1.36*U,1.10*U,1.3*U,0.24*U,0.05*U,simple("framewhite",(0.85,0.85,0.83),0.6,0.3),0.01*U)
    bird(P(0.45*U,1.34*U,1.125*U),math.atan2(-sd.y,-sd.x)+0.9+0.3*math.sin(T*9),0.13*U)
    sun=light('SUN',(0,0,0),2.5,(1.0,0.86,0.66)); sun.rotation_euler=(-(fw*0.3-sd*1.0+Vector((0,0,0.55)))).to_track_quat('-Z','Y').to_euler(); sun.data.angle=0.05
    B("nightstand",-0.9*U*0+(-0.2*U),-0.25*U,0.25*U,0.5*U,0.5*U,0.5*U,WOODB,0.03*U)
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.55,0.62,0.75,1); W.node_tree.nodes["Background"].inputs[1].default_value=0.5


# ---------- small details for the field: tip links, floating particles, fibres, lightning ----------
def particles(n,box_,seed=3,r=(0.02,0.06)):
    """floating specks in the inner-ear fluid, soft and see-through"""
    PM=simple("fluidspeck",(0.70,0.40,0.36),0.4,0.0,trans=0.85)
    rr=random.Random(seed); bm=bmesh.new()
    for i in range(n):
        p=Vector((rr.uniform(box_[0][0],box_[1][0]),rr.uniform(box_[0][1],box_[1][1]),rr.uniform(box_[0][2],box_[1][2])))
        bmesh.ops.create_icosphere(bm,subdivisions=3,radius=rr.uniform(*r),matrix=Matrix.Translation(p))
    o=from_bm(bm,"specks",[PM],True,0); o.visible_shadow=False; return o
def _bolt_pts(p0,p1,rr,lev=6,amp=0.45):
    pts=[p0,p1]
    for l in range(lev):
        npts=[pts[0]]
        for i in range(len(pts)-1):
            a,b=pts[i],pts[i+1]; m=(a+b)/2; L_=(b-a).length
            off=Vector((rr.uniform(-1,1)*0.15,rr.uniform(-1,1)*0.35,rr.uniform(-1,1)*0.12))*L_*amp
            npts+= [m+off,b]
        pts=npts
    return pts
def lightning(p0,p1,prog,seed=7,col=(0.50,0.70,1.0)):
    """white electric bolt from p0 toward p1 (fractal zigzag), drawn up to prog; returns its main points for hit tests"""
    rr=random.Random(seed); pts=_bolt_pts(p0,p1,rr)
    k=max(2,int(len(pts)*prog)); main=pts[:k]
    core=simple("boltcore",(1,1,1),0.2,0.0,emit=(0.95,0.98,1.0),es=60.0); halo=wave_mat("bolthalo",col,1.3)
    faint=simple("boltfaint",(1,1,1),0.2,0.0,emit=col,es=18.0)
    if len(main)>=2:
        sweep(main,0.026,0,6,False,"bolt",(core,None),rfun=lambda j,k: 1.0+0.6*math.sin(j*1.7)**2)   # thin blinding core, no tube around it
        for t_ in range(0):          # (twins removed: they read as straight lines across the field)
            tw=_bolt_pts(main[0]+Vector((0,0.3*(t_*2-1),0.2)),main[-1]+Vector((0,0.2*(t_*2-1),0)),random.Random(seed+11+t_),lev=5,amp=0.4)
            sweep(tw,0.012,0,5,False,"boltt",(faint,None))
        for i in range(3,len(main)-2,5):      # many fine branches forking down onto the bundles and sideways
            q=main[i]; down=rr.random()<0.65
            end=q+(Vector((rr.uniform(-1.5,1.5),rr.uniform(-1.2,1.2),-q.z+0.6)) if down else Vector((rr.uniform(-1.2,1.2),rr.uniform(-1.5,1.5),rr.uniform(-0.3,0.6))))
            br=_bolt_pts(q,end,random.Random(seed+i),lev=4,amp=0.6)
            sweep(br,0.014 if down else 0.009,0,5,False,"boltbr",(core,None))
            if len(br)>6:
                q2=br[len(br)//2]; br2=_bolt_pts(q2,q2+Vector((rr.uniform(-0.8,0.8),rr.uniform(-0.8,0.8),-0.6)),random.Random(seed+i+50),lev=3,amp=0.6)
                sweep(br2,0.007,0,4,False,"boltbr2",(faint,None))
        gv=bpy.data.materials.new("boltglowvol"); gv.use_nodes=True; nt=gv.node_tree; out=nt.nodes["Material Output"]
        for n_ in list(nt.nodes):
            if n_.type=='BSDF_PRINCIPLED': nt.nodes.remove(n_)
        ev=nt.nodes.new("ShaderNodeEmission"); ev.inputs[0].default_value=(*col,1); ev.inputs[1].default_value=0.0
        vv=nt.nodes.new("ShaderNodeVolumePrincipled"); vv.inputs["Density"].default_value=0.0; vv.inputs["Emission Strength"].default_value=0.7; vv.inputs["Emission Color"].default_value=(*col,1)
        nt.links.new(vv.outputs[0],out.inputs["Volume"])
        gl_=sweep(main,0.32,0,10,False,"boltglow",(gv,None)); gl_.visible_shadow=False          # soft electric glow around the bolt
        SP=simple("sparkm",(1,1,1),0.2,0.0,emit=(0.85,0.93,1.0),es=30.0); rr2=random.Random(seed+5)
        for i in range(4,len(main)-2,9):                       # sparks where the branches land
            q=main[i]
            for k_ in range(10):
                d_=Vector((rr2.uniform(-1,1),rr2.uniform(-1,1),rr2.uniform(0.2,1))).normalized()
                p_=Vector((q.x,q.y,0.6))+d_*rr2.uniform(0.1,0.5); sweep([p_,p_+d_*rr2.uniform(0.08,0.25)],0.012,0,4,False,"spark",(SP,None))
        light('POINT',tuple(main[-1]+Vector((0,0,1.2))),900,col,0.6); light('POINT',tuple(main[len(main)//2]+Vector((0,0,1.0))),600,col,0.8)
    return main
def tip_links(bm,c,fw,kind,bend,seed):
    pass

def stage_on():
    exec(open(os.path.join(here,"..","common","stage.py")).read(),globals())
    _l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
    build_stage(W,S,mat,put,light)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.35'))
def cylc(c,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=h,location=tuple(c)); put(bpy.context.object,m); return bpy.context.object
FTOP=-18.0   # floor level of our set (table top is z=0)
if SC==1:            # original: an ear with a white earbud, sound ripples, the camera pushes in. Ours: the teen on a stool at OUR giant table, pine-green set
    stage_on()
    PE,rig=sit_teen((0,-27,FTOP+0.50*35-19.95),yaw=180)
    h,up,fw,sd,LL=head_frame(rig); pv=rig.matrix_world@rig.pose.bones['pelvis'].head
    STOOL=nmat("stoolw",[(0.3,(0.30,0.16,0.07)),(0.8,(0.46,0.27,0.13))],scale=8.0,rough=0.7,bump=0.6)
    cylc((pv.x,pv.y+0.05*35,pv.z-0.10*35),0.20*35,0.06*35,STOOL)
    for k in range(4):
        a_=k*math.pi/2+math.pi/4; base=Vector((pv.x+0.15*35*math.cos(a_),pv.y+0.05*35+0.15*35*math.sin(a_),FTOP))
        sweep([base,Vector((pv.x+0.12*35*math.cos(a_),pv.y+0.05*35+0.12*35*math.sin(a_),pv.z-0.12*35))],0.018*35,0,10,False,"stoolleg",(STOOL,None))
    phone_in_hands(rig,LL)
    ep=ear_point(rig,h,up,fw,sd,LL,-1); ear=earbud(h,up,fw,sd,LL,side=-1,ear=ep)
    sound_rings(ear-sd*0.15*LL,-sd,LL,T,es=2.2,rmax=1.2)
    # things on the table beside him: open earbud case, a glass of water, a notebook
    CASEW=simple("earbudcase",(0.92,0.92,0.90),0.35,0.2)
    box("case",(-5,-15,0.9),(2.4,1.6,1.8),CASEW,0.6); box("caselid",(-5,-14.1,2.1),(2.4,0.3,1.4),CASEW,0.15,rot=(-0.9,0,0))
    box("notebook",(6,-14,0.15),(6,8,0.3),nmat("notebk",[(0.3,(0.10,0.18,0.35)),(0.8,(0.16,0.26,0.45))],scale=20,rough=0.8,bump=0.5),0.1)
    cam0=ear-sd*(4.8*LL)+fw*(1.4*LL)+up*(0.4*LL); C=(cam0.lerp(ear-sd*(1.8*LL)+fw*(0.15*LL),sm(T*1.1)),ear+fw*(0.3*LL)*(1-e),34+16*e); FST=2.4
    aim(light('AREA',tuple(h-sd*20+fw*25+up*18),9000,(1.0,0.86,0.70),14),tuple(h))
    aim(light('AREA',tuple(h-sd*35-fw*20+up*5),2500,(0.70,0.80,1.0),18),tuple(h))
    aim(light('AREA',tuple(h+sd*20-fw*15+up*20),5000,(1.0,0.75,0.50),8),tuple(h))
elif SC==9:          # ours (new, between the ear and the field): a giant cut-open cochlea model on our table; the camera dives into its spiral
    stage_on()
    BONE=nmat("bonecoch",[(0.3,(0.72,0.66,0.56)),(0.8,(0.84,0.78,0.68))],scale=6.0,rough=0.75,bump=0.8,bscale=90.0)
    PINKC=nmat("cochpink",[(0.3,(0.70,0.26,0.28)),(0.8,(0.86,0.42,0.40))],scale=5.0,rough=0.55,bump=0.6)
    _pc=PINKC.node_tree.nodes["Principled BSDF"]; _pc.inputs["Subsurface Weight"].default_value=0.3; _pc.inputs["Subsurface Radius"].default_value=(0.8,0.3,0.25)
    BONECUT=nmat("bonecut",[(0.25,(0.62,0.52,0.42)),(0.55,(0.80,0.72,0.60)),(0.85,(0.88,0.82,0.72))],scale=22.0,rough=0.8,bump=1.4,bscale=140.0)   # porous cut bone
    def cavity_mat():
        """fake depth: dark red at the middle of each chamber, lighter toward its bony rim"""
        m,nt,b=NM("cavity"); tc=N(nt,"ShaderNodeTexCoord"); ln=N(nt,"ShaderNodeVectorMath",operation='LENGTH'); L(nt,tc.outputs["Object"],ln.inputs[0])
        cr=ramp(nt,[(0.0,(0.18,0.03,0.04)),(0.55,(0.36,0.08,0.09)),(0.95,(0.62,0.26,0.24))]); L(nt,ln.outputs["Value"],cr.inputs["Fac"])
        L(nt,cr.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.35; return m
    CAV=cavity_mat()
    th_max=2.6*2*math.pi; pts=[]; rads=[]
    for i in range(160):
        th=0.35+(th_max-0.35)*i/159; u_=th/th_max; R=7.6*(1-0.86*u_); z=3.0+6.4*u_**0.9      # a cone of 2.6 snail turns, tightly packed
        pts.append(Vector((R*math.cos(th),R*math.sin(th)+0.0,z))); rads.append(2.5*(1-0.60*u_))
    sweep(pts,1.0,0,40,True,"cochlea",(BONE,BONECUT),rfun=lambda j,k: rads[j])
    GH=bpy.data.materials.new("ghostshell"); GH.use_nodes=True; gnt=GH.node_tree; gb=gnt.nodes["Principled BSDF"]
    gb.inputs["Base Color"].default_value=(0.90,0.86,0.80,1); gb.inputs["Roughness"].default_value=0.55; gb.inputs["Transmission Weight"].default_value=0.25; gb.inputs["IOR"].default_value=1.3
    gha=float(os.environ.get('GHA','0.62'))*(1-sm((T-0.30)/0.3))          # the see-through half fades away before the dive
    gb.inputs["Alpha"].default_value=gha
    if gha>0.01:
        gh_=sweep(pts,1.0,0,40,"back","cochleaghost",(GH,GH),rfun=lambda j,k: rads[j]*1.004); gh_.visible_shadow=False
    # inside every cut turn: the chambers and the golden strip of hair cells
    GOLDF=nmat("coch_gold",[(0.3,(0.80,0.50,0.12)),(0.7,(0.96,0.72,0.28))],scale=40.0,rough=0.5,bump=0.8)
    MEM=simple("membr",(0.95,0.80,0.74),0.5,0.2); DUCT=nmat("ductpink",[(0.3,(0.80,0.40,0.40)),(0.8,(0.92,0.55,0.50))],scale=8.0,rough=0.5,bump=0.4)
    done=set()
    for i in range(1,len(pts)):
        a_,b_=pts[i-1],pts[i]
        if (a_.y<0)!=(b_.y<0):                  # the spiral crosses the cut plane: draw this turn's cross-section
            u=a_.y/(a_.y-b_.y); p=a_.lerp(b_,u); r_=rads[i]; sgn=1 if p.x>0 else -1; key=round(p.z,1)
            if key in done: continue
            done.add(key); Y=-0.09
            # each cut turn: a dark hollow chamber inside a rim of porous bone, two real membranes split it into three channels,
            # and on the floor membrane the organ of Corti: a soft ridge with rows of golden hair bundles under a jelly-like flap
            dk=cylc((0,0,0),1.0,0.05,CAV); dk.rotation_euler=(math.pi/2,0,0); dk.location=(p.x,-0.035,p.z); dk.scale=(0.84*r_,0.84*r_,1.0)
            inner=p.x-sgn*0.80*r_; outer=p.x+sgn*0.80*r_
            def mem(p0,p1,sag,th_,m):           # a thin membrane with real thickness and a slight sag
                pts_=[Vector((p0[0]+(p1[0]-p0[0])*t,-0.10,p0[1]+(p1[1]-p0[1])*t-sag*math.sin(math.pi*t))) for t in [i_/12 for i_ in range(13)]]
                sweep(pts_,th_,0,10,False,"membrane",(m,None))
            MEM2=simple("membr2",(0.93,0.78,0.72),0.45,0.2,trans=0.3); _mb=MEM2.node_tree.nodes["Principled BSDF"]; _mb.inputs["Subsurface Weight"].default_value=0.4
            mem((inner,p.z-0.06*r_),(outer,p.z-0.06*r_),0.03*r_,0.035*r_,MEM2)                      # basilar membrane (floor)
            mem((inner,p.z+0.06*r_),(p.x+sgn*0.62*r_,p.z+0.58*r_),-0.04*r_,0.022*r_,MEM2)          # Reissner's membrane (roof)
            oc=sph(Vector((p.x+sgn*0.12*r_,-0.16,p.z+0.02*r_)),1.0,PINKC,(0.30*r_,0.06,0.11*r_),20)  # organ of Corti ridge (pink), golden hairs on top
            for q in range(9):
                hx=p.x+sgn*(-0.06+0.045*q)*r_
                sweep([Vector((hx,-0.2,p.z+0.10*r_)),Vector((hx,-0.2,p.z+0.20*r_))],0.010*r_,0,6,False,"cochhair",(GOLDF,None))
            TECT=simple("tectorial",(0.85,0.80,0.78),0.4,0.0,trans=0.6)
            mem((inner+sgn*0.10*r_,p.z+0.24*r_),(p.x+sgn*0.32*r_,p.z+0.22*r_),0.01*r_,0.03*r_,TECT)   # the jelly flap over the hairs
    sweep([Vector((0,0,0.8)),Vector((0,0,9.8))],1.0,0,32,True,"modiolus",(BONE,BONECUT),rfun=lambda j,k:(1.4,0.3)[j])
    NERV=simple("nervef",(0.85,0.70,0.32),0.5,0.3)
    for i in range(1,len(pts)):                 # hearing nerve fibres fanning out from the bony core to every turn
        a_,b_=pts[i-1],pts[i]
        if (a_.y<0)!=(b_.y<0):
            u=a_.y/(a_.y-b_.y); p=a_.lerp(b_,u); sgn=1 if p.x>0 else -1
            for k_ in range(4):
                z0=p.z-0.15*rads[i]+0.1*k_*rads[i]*0.5
                sweep([Vector((0,-0.12,z0-0.4)),Vector((sgn*0.6,-0.12,z0)),Vector((p.x-sgn*0.75*rads[i],-0.12,z0+0.05))],0.032,0,6,False,"nerve",(NERV,None))
    PL=nmat("plinthw",[(0.3,(0.10,0.08,0.07)),(0.8,(0.18,0.15,0.13))],scale=10,rough=0.55,bump=0.4)
    pb_=cylc((0,1.5,0.4),13.0,0.8,PL)
    BRASS=simple("brassplate",(0.62,0.45,0.18),0.35,0.3,metal=0.9)
    th_=-0.95; pc_=Vector((0,-11.0,0.9)); nrm_=Vector((0,-math.cos(th_),-math.sin(th_)))      # plate leans back so its face looks up at the camera
    pl_=box("plate",tuple(pc_),(8.0,0.3,2.3),BRASS,0.1,rot=(th_,0,0))
    t_=text3d(("COCHLEA" if os.environ.get("EN") else "שבלול"[::-1]),tuple(pc_+nrm_*0.17-Vector((0,0,0))),(1.1 if os.environ.get("EN") else 1.45),simple("engrave",(0.08,0.06,0.03),0.6,0.3),rot=(math.pi/2+th_,0,0),font=("rubik-la.ttf" if os.environ.get("EN") else "rubik-he.ttf"),ext=0.03)
    tgt=Vector((-6.2,0,3.6)); cam0=Vector((3,-26,24)); cam1=tgt+Vector((0.2,-2.4,0.4))
    C=(cam0.lerp(cam1,sm(T)**1.6),Vector((0,1,4.0)).lerp(tgt,sm(T*1.4)),32+20*sm(T)); FST=3.5
    aim(light('AREA',(-20,-22,30),9000,(1.0,0.86,0.70),14),(0,0,4)); aim(light('AREA',(22,-10,10),2200,(0.7,0.8,1.0),18),(0,0,4))
elif SC==2:          # inside: the music bends the golden bundles hard, back and forth, until a few snap
    ph=T*2*math.pi*2.2
    def wv(x,y): return 0.75*math.sin(ph-x*0.25)
    def dd(x,y): return 0.5 if (T>0.6 and abs(x+0.5)<2.0 and 1<y<5) else 0.0
    field(ny=6,wave=wv,dead=dd); field_light(); particles(260,((-14,-4,0.5),(14,14,4.5)))
    C=(Vector((-3+4*e,-7.0,7.5-1.5*e)),Vector((0,3.6,0.6)),40); FST=1.3
elif SC==3:          # gentle sway with the music, golden signals run down into the cells: this is how you hear
    ph=T*2*math.pi*1.5
    def wv(x,y): return 0.22*math.sin(ph-x*0.35)
    def gl(x,y): return max(0.0,math.sin(ph-x*0.35))**3
    field(ny=6,wave=wv,glow=gl); field_light(); particles(260,((-14,-4,0.5),(14,14,4.5)),seed=5)
    C=(Vector((3-5*e,-6.0,9.0)),Vector((0,3.6,0.2)),42); FST=1.2
elif SC==4:          # original: close on one bundle bending hard, yellow hairs blurred in front (the warning sign)
    bnd=1.05*abs(math.sin(T*math.pi*3))
    def wv(x,y): return bnd if (abs(x)<0.5 and abs(y)<0.5) else 0.25*math.sin(T*9+x)
    field(nx=6,ny=4,wave=wv); field_light(); particles(140,((-6,-4,0.3),(6,6,3.5)),seed=9)
    C=(Vector((-1.6,-4.8,1.9)),Vector((0.2,0.3,0.7)),58); FST=1.0
elif SC==5:          # by the next day: all calm again in warm light, the bundles barely move (feels like nothing happened)
    def wv(x,y): return 0.06*math.sin(T*6+x*0.4)
    field(ny=6,wave=wv); field_light(warm=1.15); particles(200,((-14,-4,0.5),(14,14,4.5)),seed=11)
    C=(Vector((5-4*e,-6.5,6.5)),Vector((1,4.0,0.3)),40); FST=1.4
elif SC==6:          # original: a white bolt (the sound) crosses the field; the bundles it hits go dark and snap
    pts=lightning(Vector((-16,3.5,2.4)),Vector((16,4.5,2.2)),0.15+0.85*sm(T*1.3),seed=7+int(T*60)//3)
    head=pts[-1].x
    def dd(x,y): return 1.0 if (x<head-0.5 and abs(y-4)<2.6 and x>-15) else 0.0
    field(ny=6,dead=dd,sway=0.03); field_light(warm=0.8); particles(200,((-14,-4,0.5),(14,14,4.5)),seed=13)
    C=(Vector((-4+6*e,-8.5,8.0)),Vector((-1+4*e,4.0,0.6)),36); FST=1.6
elif SC in (7,8):    # wide: the whole field; 7 = counter rises over the dark patch, 8 = the dark patch spreads
    R=(4.5+12*e) if SC==8 else 4.5
    def dd(x,y): return 1.0 if math.hypot(x-1.6,(y-4)*1.6)<R else 0.0
    field(nx=18,ny=12,dead=dd,sway=0.02,tunnel=False); field_light(back=0.25); particles(400,((-30,-6,0.5),(30,30,5)),seed=17)
    C=(Vector((0,-2+3*e,40-3*e+ (6*e if SC==8 else 0))),Vector((0,10,0)),50 if SC==7 else 50-12*e); FST=8.0
    if SC==7:      # the number rolls up to 15,000 and hangs over the field
        n=int(15000*sm(T*1.7)); n=15000 if T>0.6 else n//10*10
        GOLD=simple("countgold",(0.95,0.52,0.06),0.3,0.2,metal=0.9,emit=(1.0,0.50,0.08),es=1.0)
        cam=Vector(C[0]); tg=Vector((0,17,9)); d=(cam-tg).normalized()
        t3=text3d("{:,}".format(n),tg,3.6,GOLD,ext=0.5); t3.rotation_euler=(math.pi/2-math.atan2(d.z,-d.y),0,0)

elif SC==10:         # original's whole-ear shot: the outer ear filling the frame, the earbud in it, a slow orbit
    stage_on()
    PE,rig=sit_teen((0,-27,FTOP+0.50*35-19.95),yaw=180)
    h,up,fw,sd,LL=head_frame(rig); phone_in_hands(rig,LL)
    ep=ear_point(rig,h,up,fw,sd,LL,-1); ear=earbud(h,up,fw,sd,LL,side=-1,ear=ep)
    a_=-0.05+0.35*e; dirv=(-sd*math.cos(a_)+fw*math.sin(a_)).normalized()
    C=(ep+dirv*(3.4*LL)+up*(0.15*LL),ep+up*(0.05*LL)-sd*(0.1*LL),58); FST=3.2
    aim(light('AREA',tuple(h-sd*20+fw*25+up*18),9000,(1.0,0.86,0.70),14),tuple(h))
    aim(light('AREA',tuple(h-sd*35-fw*20+up*5),2500,(0.70,0.80,1.0),18),tuple(h))
    aim(light('AREA',tuple(h+sd*10-fw*25+up*10),6000,(1.0,0.70,0.45),8),tuple(ep))
elif SC==11:         # original's dive: down the ear canal, skin walls with fine hairs, the sound rings racing ahead to the eardrum
    SKIN=nmat("canalskin",[(0.3,(0.62,0.34,0.26)),(0.7,(0.78,0.48,0.38))],scale=3.0,rough=0.6,bump=0.9,bscale=60.0)
    _sk=SKIN.node_tree.nodes["Principled BSDF"]; _sk.inputs["Subsurface Weight"].default_value=0.5; _sk.inputs["Subsurface Radius"].default_value=(1.0,0.4,0.3)
    cpts=[Vector((0.6*math.sin(t*0.25),t,0.5*math.sin(t*0.18))) for t in [i_*0.5 for i_ in range(61)]]
    sweep(cpts,3.2,3.0,64,False,"canal",(SKIN,None),caps=False,rfun=lambda j,k:1+0.04*math.sin(j*0.35+k*0.20))
    rr_=random.Random(4); HA=simple("canalhair",(0.35,0.22,0.14),0.6,0.2)
    for i_ in range(0):             # (hairs removed: they read as dark scribbles on the wall)
        t=rr_.uniform(0,9); a=rr_.uniform(0,2*math.pi); base=Vector((0.6*math.sin(t*0.25),t,0.5*math.sin(t*0.18)))+Vector((math.cos(a),0,math.sin(a)))*2.98
        tip=base+Vector((-math.cos(a)*0.4,0.5,-math.sin(a)*0.4))*rr_.uniform(0.25,0.45); sweep([base,tip],0.02,0,5,False,"chair",(HA,None))
    ED=simple("eardrum",(0.86,0.78,0.72),0.25,0.1,trans=0.4); dr=cylc((0,30.0,0),3.1,0.05,ED); dr.rotation_euler=(math.pi/2,0,0.2)
    for k in range(4):
        u=((T*1.6+k/4)%1.0); y=2+27*u; m=wave_mat("canalring%d"%k,(0.55,0.78,1.0),2.0*(1-u*0.6))
        bpy.ops.mesh.primitive_torus_add(major_radius=2.3,minor_radius=0.12,major_segments=64,minor_segments=12); o=bpy.context.object
        o.data.materials.append(m); o.rotation_euler=(math.pi/2,0,0); o.location=(0.6*math.sin(y*0.25),y,0.5*math.sin(y*0.18)); o.visible_shadow=False
    cy=1.0+14*e
    C=(Vector((0.3,cy,0.6)),Vector((0.3*math.sin((cy+8)*0.25),cy+8,0.5*math.sin((cy+8)*0.18))),24); FST=4.0
    light('POINT',(0,cy+1,0.8),900,(1.0,0.80,0.62),1.0); light('POINT',(0,29,0),400,(1.0,0.75,0.55),2.0)
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.05,0.02,0.02,1)
elif SC==12:         # original's top view: straight down over the rows of V-shaped bundles, the music sweeps across them
    ph=T*2*math.pi*1.8
    def wv(x,y): return 0.5*math.sin(ph-x*0.3)
    field(ny=6,wave=wv); field_light(); particles(160,((-14,-4,0.5),(14,14,4.5)),seed=21)
    C=(Vector((-2+4*e,1.5,15)),Vector((-2+4*e,4.2,0)),40); FST=2.2
elif SC==13:         # low between the bundles: hair silhouettes glowing against the warm back light
    ph=T*2*math.pi*1.2
    def wv(x,y): return 0.25*math.sin(ph-x*0.35)
    field(ny=6,wave=wv); field_light(back=1.4); particles(220,((-14,-4,0.3),(14,14,4)),seed=23)
    C=(Vector((-1.5+2*e,-1.2,0.55)),Vector((0.5,8,1.6)),26); FST=1.4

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
S.view_settings.exposure=float(os.environ.get("EXP","-1.0"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else: bpy.ops.render.render(write_still=True); post()
