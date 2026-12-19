# Monster cans: how many will kill you? (line A, Levi 18.12). Channel table dioramas; SCN = shot 1..12, CT = 0..1.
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
GLOSS_OK=GLOSS_OK+("heartm_nih","canalu","monlabel","foam","drop","cupglass","flame","screen","ecg","glassw")
T=CT; SC=SCN; C=None; FST=float(os.environ.get("FST","5.0"))
import sys; sys.path.insert(0,os.path.join(here,'..','humans')); import hload, hmotion
HL=os.path.join(here,'..','humans','lib'); MC=os.path.join(here,'..','humans','mocap')
def human(name,loc,yaw=0.0,s=5.0,bvh='82_08',a=30,b=None,suffix=None,frame=1,zoff=0.0,tilt=(0,0,0),air=None,desk=None,outfit=False):
    """a humans-library character at 5x on the table; bvh window a..b (120 fps source), posed at output frame"""
    rig=hload.load_character(name,lib=HL,location=(0,0,0),yaw=0.0,scale=1.0,suffix=suffix)
    hmotion.apply_bvh(rig,os.path.join(MC,bvh+'.bvh'),frame_start=1,src_start=a,src_end=b or a+480,in_place=True)
    S.frame_set(int(frame))
    if air is not None:                                   # trampoline pose: arms swing up in the air, knees bend at landing
        import hacts; f=int(frame); w=max(0.0,min(1.0,air))
        for sd,sx in (('l',1),('r',-1)):
            eo,ho=hacts.aim_arm(rig,sd,(sx*0.36,-0.05+0.1*w,1.38+0.42*w),(sx*(0.46+0.1*w),-0.18,1.20+0.95*w),f-2,f-1,f+1,f+2,tag="air")
        kb=28*(1-w)+6
        for bn,ax,dg in (('thigh_l','x',-kb),('thigh_r','x',-kb),('calf_l','x',kb*1.8),('calf_r','x',kb*1.8)):
            hacts.add_rot(rig,bn,ax,dg,f-2,f-1,f+1,f+2,f-1,f+1)
        S.frame_set(f)
    if desk is not None:                                  # forearms resting on the desk in front (desk = desk height in metres)
        import hacts; f=int(frame)
        for sd,sx in (('l',1),('r',-1)):
            hacts.aim_arm(rig,sd,(sx*0.32,-0.14,desk+0.30),(sx*0.20,-0.42,desk+0.16),f-2,f-1,f+1,f+2,tag="desk")
        S.frame_set(f)
    PE=bpy.data.objects.new((suffix or name)+"root",None); link(PE); PE.location=(loc[0],loc[1],loc[2]+zoff); PE.scale=(s,s,s); PE.rotation_euler=(tilt[0],tilt[1],tilt[2]+math.radians(yaw))
    for o in list(rig.users_collection[0].objects):
        if o.parent is None: o.parent=PE
    if outfit: dress_black(rig,PE,s)
    return PE
def dress_black(rig,PE,s):
    """Levi 18.12: the teen gets black hair, a black T-shirt and a black cap"""
    for o in rig.users_collection[0].objects:
        if o.type!='MESH': continue
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            b_=m.node_tree.nodes.get("Principled BSDF")
            if b_ is None: continue
            if 'short02' in m.name or 'eyebrow' in m.name:
                for l_ in list(b_.inputs["Base Color"].links): m.node_tree.links.remove(l_)
                b_.inputs["Base Color"].default_value=(0.012,0.010,0.009,1); b_.inputs["Roughness"].default_value=0.55
            elif 'casualsuit' in m.name:
                nt=m.node_tree; im=[n for n in nt.nodes if n.type=='TEX_IMAGE' and 'diffuse' in (n.image.name if n.image else '')]
                if im:
                    for l_ in list(b_.inputs["Base Color"].links): nt.links.remove(l_)
                    # keep the skin (hands/neck parts of the texture are on the body mesh, not here): darken the cloth, keep its folds
                    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0
                    nt.links.new(im[0].outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(0.05,0.05,0.055,1); nt.links.new(mx.outputs[2],b_.inputs["Base Color"])
                    b_.inputs["Roughness"].default_value=0.8
    bpy.context.view_layer.update()
    pb=rig.pose.bones['head']; h=rig.matrix_world@pb.head; t=rig.matrix_world@pb.tail; up=(t-h).normalized(); L=(t-h).length
    r=0.84*L; base=h+up*(0.44*L)
    fw=Vector((0,-1,0)); fw=(fw-up*fw.dot(up)).normalized(); sd=up.cross(fw).normalized()
    M=Matrix((sd,fw,up)).transposed()                    # cap axes: x side, y forward, z up along the head
    # light teen fuzz above the upper lip (Levi 18.12): many very thin short dark hairs placed on the skin by ray casts from the front
    dg=bpy.context.evaluated_depsgraph_get(); body=[o for o in rig.users_collection[0].objects if o.type=='MESH' and '.body' in o.name]
    _hm=(rig.matrix_world@pb.matrix).to_3x3().normalized(); fw0=-_hm.col[2].normalized() if _hm.col[2].y>0 else _hm.col[2].normalized()
    fw0=(fw0-up*fw0.dot(up)).normalized(); sd0=up.cross(fw0).normalized(); print("HEADFW",tuple(round(c,3) for c in fw0),tuple(round(c,3) for c in _hm.col[2]))
    if body:
        # a teen's first mustache (Levi 19.12): sparse very fine short hairs ONLY on the upper lip, following the lip line,
        # densest just left and right of the centre groove, thinning toward the mouth corners and up toward the nose
        bo_=body[0]; FUZZ=simple("fuzzhair",(0.045,0.032,0.024),0.6,0.1); rr2=random.Random(4); n_hit=0
        LIP=float(os.environ.get('FUZA','-0.03')); W_=0.23
        mw=bo_.matrix_world; inv_=mw.inverted(); ev=bo_.evaluated_get(dg)
        for i in range(int(os.environ.get('FUZN','0'))):
            u_=rr2.uniform(-1,1); au=abs(u_)
            dens=(0.35+0.65*math.exp(-((au-0.38)/0.30)**2))*(1-au**4)      # peak beside the centre, fade to the corners
            if rr2.random()>dens: continue
            band=0.075*(1-0.55*au*au)                                      # zone height shrinks toward the corners
            v_=rr2.random()**1.9                                           # most hairs near the lip edge, few up toward the nose
            if rr2.random()<v_*0.85: continue
            zl=(LIP-0.035*au*au+v_*band)*L
            org=h+up*zl+sd0*(u_*W_*L)+fw0*(1.2*L)
            ok_,loc_,nor_,_=ev.ray_cast(inv_@org,(inv_.to_3x3()@(-fw0)).normalized())
            if not ok_: continue
            p0=mw@loc_; nw=(mw.to_3x3()@nor_).normalized()
            d_=(nw*0.30-up*0.95+sd0*(0.55*u_)+sd0*rr2.uniform(-0.15,0.15)).normalized(); ln=rr2.uniform(0.007,0.015)*L
            sweep([p0-nw*0.0015*L,p0+d_*ln],0.00055*L,0,3,False,"fuzz",(FUZZ,None)); n_hit+=1
        print("FUZZ hairs",n_hit)
    # cap follows the head's real facing and tips forward so the front brim sits a bit lower (Levi 18.12)
    # Levi 19.12 (his photo): for him "כובע שמש" = a plain black BASEBALL CAP. 6-panel cotton crown fitted to the measured head
    # (halfwidth ~0.53L, depth ~0.70L at the forehead), seams + eyelets + top button, curved stitched bill pointing forward and a bit down.
    CAP=nmat("capblack",[(0.25,(0.017,0.017,0.019)),(0.75,(0.050,0.050,0.053))],scale=900.0,rough=0.98,bump=1.4)   # cotton twill grain
    _a=float(os.environ.get('CAPT','0.14'))                          # opening plane: front higher than the back
    upc=(up*math.cos(_a)-fw0*math.sin(_a)).normalized(); fwc=(fw0*math.cos(_a)+up*math.sin(_a)).normalized(); sdc=sd0
    B0=h+up*(float(os.environ.get('CAPB','0.44'))*L)+fw0*(0.05*L)
    RX,RY,RZ=0.63*L,0.79*L,0.76*L
    W_=lambda x,y,z: B0+sdc*x+fwc*y+upc*z
    NU,NV=96,26; bm=bmesh.new(); grid=[]
    for j in range(NV+1):
        el=(math.pi/2)*j/NV; row=[]
        for k in range(NU):
            th=2*math.pi*k/NU
            seam=min(abs(((th-math.pi/2)+math.pi/6+2*math.pi) % (math.pi/3) - math.pi/6),9)   # 6 seams, one at the front centre
            dent=1-0.020*math.exp(-(seam/0.028)**2)*(1 if j<NV else 0)
            ce=max(0.0,math.cos(el))**0.62; se=max(0.0,math.sin(el))**1.25                      # boxier: near-vertical sides, broad rounded top
            fr=1+0.07*max(0,math.sin(th))**2*math.sin(2*el)                      # structured front panels stand upright                                  # structured front panels stand up a little
            row.append(bm.verts.new(tuple(W_(RX*ce*math.cos(th)*dent*fr,RY*ce*math.sin(th)*dent*fr,RZ*se*(0.96 if j<NV else 1)))))
        grid.append(row)
    for j in range(NV):
        for k in range(NU):
            try: bm.faces.new((grid[j][k],grid[j][(k+1)%NU],grid[j+1][(k+1)%NU],grid[j+1][k]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
    me=bpy.data.meshes.new("capcrown"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("capcrown",me); link(o); me.materials.append(CAP)
    for f in me.polygons: f.use_smooth=True
    so=o.modifiers.new("th",'SOLIDIFY'); so.thickness=0.025*L; so.offset=1.0
    # bill: inner edge on the crown's front rim, outer edge a rounded curve ~0.62*RY ahead; curves down at the sides and pitches down
    NB,MB=48,14; bm=bmesh.new(); gr=[]
    for jv in range(MB+1):
        v=jv/MB; row=[]
        for k in range(NB+1):
            u=-1+2*k/NB; th=math.pi/2-u*1.02
            xi,yi=RX*math.cos(th)*0.995,RY*math.sin(th)*0.995
            ext=max(0.0,1-u*u)**0.5
            xo,yo=xi*(1+0.08*ext),yi+RY*0.90*ext
            x=xi+(xo-xi)*v; y=yi+(yo-yi)*v
            z=0.004*L-v*ext*0.13*L-0.08*L*(u*u)*v*ext
            if jv in (3,5,7,9,11,13): z-=0.006*L                          # stitch rows across the bill
            row.append(bm.verts.new(tuple(W_(x,y,z))))
        gr.append(row)
    for jv in range(MB):
        for k in range(NB):
            bm.faces.new((gr[jv][k],gr[jv][k+1],gr[jv+1][k+1],gr[jv+1][k]))
    me=bpy.data.meshes.new("capbill"); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new("capbill",me); link(ob); me.materials.append(CAP)
    for f in me.polygons: f.use_smooth=True
    sb=ob.modifiers.new("th",'SOLIDIFY'); sb.thickness=0.035*L; sb.offset=0.0
    bv=ob.modifiers.new("bv",'BEVEL'); bv.width=0.01*L; bv.segments=2
    for k6 in range(6):                                          # raised panel seams from the rim up to the button
        th=math.pi/2+k6*math.pi/3; pts=[]
        for j in range(0,NV+1):
            el=(math.pi/2)*j/NV*0.97; ce=max(0.0,math.cos(el))**0.62; se=max(0.0,math.sin(el))**1.25
            fr=1+0.07*max(0,math.sin(th))**2*math.sin(2*el)
            pts.append(W_(RX*ce*math.cos(th)*fr*1.012,RY*ce*math.sin(th)*fr*1.012,RZ*se*0.96+0.004*L))
        sweep(pts,0.0040*L,0,6,False,"capseam",(CAP,None))
    seam_pts=[W_(RX*math.cos(math.pi/2-u*1.0)*1.0,RY*math.sin(math.pi/2-u*1.0)*1.0,0.006*L) for u in [i/30-1 for i in range(61)]]
    sweep(seam_pts,0.010*L,0,8,False,"billseam",(CAP,None))
    rim_pts=[W_(RX*math.cos(2*math.pi*i/96)*1.01,RY*math.sin(2*math.pi*i/96)*1.01,0.0) for i in range(98)]
    sweep(rim_pts,0.012*L,0,8,False,"caprim",(CAP,None))
    # top button and eyelets
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1.0); bt=bpy.context.object; put(bt,CAP)
    bt.location=W_(0,0,RZ*0.96); bt.scale=(0.075*L,0.075*L,0.03*L)
    EYE=simple("capeyelet",(0.010,0.010,0.011),0.8,0.1)
    for k in range(6):
        th=math.pi/2+math.pi/6+k*math.pi/3; el=0.95
        n_=(sdc*(math.cos(el)*math.cos(th))+fwc*(math.cos(el)*math.sin(th))+upc*math.sin(el)).normalized()
        pp=W_(RX*math.cos(el)*math.cos(th),RY*math.cos(el)*math.sin(th),RZ*math.sin(el)*0.96)+n_*0.004*L
        bpy.ops.mesh.primitive_torus_add(major_radius=0.018*L,minor_radius=0.005*L,major_segments=14,minor_segments=5); ey=bpy.context.object; put(ey,EYE)
        ey.matrix_world=Matrix.Translation(pp)@n_.to_track_quat('Z','Y').to_matrix().to_4x4()
def text3d(body,c,size,mat,rot=(math.pi/2,0,0),font='rubik-la.ttf',ext=0.12):
    cu=bpy.data.curves.new("txt",'FONT'); cu.body=body; cu.font=bpy.data.fonts.load(os.path.join(here,'..','popcorn',font),check_existing=True)
    cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size; cu.extrude=ext; cu.bevel_depth=0.02
    t=bpy.data.objects.new("txt",cu); link(t); t.location=c; t.rotation_euler=rot; t.data.materials.append(mat); return t
def back(t): t=max(0,min(1,t)); c=1.70158; return 1+(c+1)*(t-1)**3+c*(t-1)**2
T=CT

# ============================ materials ============================
def label_mat():
    m=bpy.data.materials.new("monlabel"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
    at=N(nt,"ShaderNodeMath",operation='ARCTAN2'); L(nt,sp.outputs["Y"],at.inputs[0]); L(nt,sp.outputs["X"],at.inputs[1])
    u1=N(nt,"ShaderNodeMath",operation='MULTIPLY_ADD'); L(nt,at.outputs[0],u1.inputs[0]); u1.inputs[1].default_value=1/(2*math.pi); u1.inputs[2].default_value=0.75
    u2=N(nt,"ShaderNodeMath",operation='FRACT'); L(nt,u1.outputs[0],u2.inputs[0])
    v1=N(nt,"ShaderNodeMapRange"); L(nt,sp.outputs["Z"],v1.inputs[0]); v1.inputs[1].default_value=CZ0; v1.inputs[2].default_value=CZ1; v1.clamp=True
    cv=N(nt,"ShaderNodeCombineXYZ"); L(nt,u2.outputs[0],cv.inputs[0]); L(nt,v1.outputs[0],cv.inputs[1])
    im=N(nt,"ShaderNodeTexImage"); im.image=bpy.data.images.load(os.path.join(here,'can_label.jpg'),check_existing=True); im.extension='EXTEND'; im.interpolation='Cubic'
    L(nt,cv.outputs[0],im.inputs[0])
    # mask: 1 on the painted body, 0 on the bare aluminium neck, lid and base
    m1=N(nt,"ShaderNodeMath",operation='GREATER_THAN'); L(nt,sp.outputs["Z"],m1.inputs[0]); m1.inputs[1].default_value=CZ0
    m2=N(nt,"ShaderNodeMath",operation='LESS_THAN'); L(nt,sp.outputs["Z"],m2.inputs[0]); m2.inputs[1].default_value=CZ1
    mk=N(nt,"ShaderNodeMath",operation='MULTIPLY'); L(nt,m1.outputs[0],mk.inputs[0]); L(nt,m2.outputs[0],mk.inputs[1])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,mk.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(0.62,0.63,0.65,1); L(nt,im.outputs[0],mx.inputs[7]); L(nt,mx.outputs[2],b.inputs["Base Color"])
    me=N(nt,"ShaderNodeMapRange"); L(nt,mk.outputs[0],me.inputs[0]); me.inputs[3].default_value=1.0; me.inputs[4].default_value=0.12; L(nt,me.outputs[0],b.inputs["Metallic"])
    ns=N(nt,"ShaderNodeTexNoise",Scale=90.0,Detail=8.0); L(nt,tc.outputs["Object"],ns.inputs["Vector"])
    rr=N(nt,"ShaderNodeMapRange"); L(nt,ns.outputs[0],rr.inputs[0]); rr.inputs[3].default_value=0.26; rr.inputs[4].default_value=0.40; L(nt,rr.outputs[0],b.inputs["Roughness"])
    bp=N(nt,"ShaderNodeBump",Strength=0.06); L(nt,ns.outputs[0],bp.inputs["Height"]); L(nt,bp.outputs[0],b.inputs["Normal"])
    return m
MM=6.0/168.0                     # scene units per mm: the 500 ml can is 168 mm tall and 66 mm wide
CZ0,CZ1=6*MM,152*MM
MONL=label_mat()
ALU=simple("canalu",(0.70,0.71,0.73),0.28,0.3,metal=1.0)
FOAM=simple("foamw",(0.86,0.84,0.66),0.5,0.6,trans=0.25)
MUG=simple("mugw",(0.86,0.84,0.80),0.45,0.3)
COFFEE=simple("coffeem",(0.10,0.05,0.02),0.25,0.1)
SODA=nmat("sodacup",[(0.3,(0.70,0.08,0.06)),(0.8,(0.86,0.16,0.10))],scale=12.0,rough=0.6,bump=0.3)
LID=simple("lidw",(0.88,0.88,0.86),0.4,0.2)
OCAN=simple("ocan",(0.30,0.36,0.62),0.35,0.3,metal=0.6)
STEEL=simple("steelsp",(0.42,0.42,0.44),0.32,0.4,metal=1.0)
SUGAR=nmat("sugarm",[(0.4,(0.80,0.80,0.78)),(0.9,(0.96,0.96,0.94))],scale=300.0,rough=0.55,bump=1.2)
WOOD=nmat("deskw",[(0.3,(0.36,0.20,0.09)),(0.8,(0.52,0.32,0.16))],scale=8.0,rough=0.7,bump=0.5)
METL=simple("deskleg",(0.20,0.21,0.23),0.5,0.3,metal=0.8)
WALLS=nmat("wallm",[(0.3,(0.62,0.66,0.62)),(0.8,(0.70,0.74,0.70))],scale=30.0,rough=0.9,bump=0.2)
HEART=gel_mat("heartm",(0.55,0.06,0.05),(0.30,0.02,0.02),rough=0.35,sss=0.5)
HEART2=gel_mat("heartm2",(0.46,0.05,0.04),(0.22,0.015,0.015),rough=0.32,sss=0.6,bump=0.5,scale=18.0)
SCREEN=simple("screenk",(0.01,0.015,0.015),0.3,0.1)
ECG=simple("ecgline",(0.3,1.0,0.5),0.5,0.1,emit=(0.25,1.0,0.45),es=6.0)
ECGR=simple("ecgred",(1.0,0.2,0.15),0.5,0.1,emit=(1.0,0.15,0.1),es=6.0)
GRN=simple("okgreen",(0.10,0.62,0.22),0.5,0.2,emit=(0.05,0.5,0.15),es=0.8)
RED=simple("noredm",(0.80,0.06,0.05),0.5,0.2,emit=(0.7,0.03,0.02),es=0.8)
NUM=simple("numcream",(0.95,0.82,0.55),0.45,0.2)
GLASSW=simple("glassw",(0.9,0.95,1.0),0.05,0.0,trans=1.0,ior=1.45)
LIQ=simple("liqgreen",(0.45,0.80,0.10),0.3,0.1,emit=(0.3,0.6,0.05),es=0.3)
LIQR=simple("liqred",(0.80,0.10,0.06),0.3,0.1,emit=(0.6,0.05,0.03),es=0.4)
PLASTIC=simple("scalebody",(0.86,0.86,0.84),0.5,0.2)

CD=here; exec(open(os.path.join(here,'mheart.py')).read())
# ============================ props ============================
_CANMESH={}
def can_mesh():
    if 'm' in _CANMESH: return _CANMESH['m']
    P=[(0,4),(20,1.6),(26.5,0),(30.5,1.4),(32.6,5.0),(33,8),(33,150),(32.2,155),(30,159.5),(28.4,163),(28.6,166.2),(29.0,167.6),(28.4,168.2),(27.3,167.4),(26.8,165.2),(25.2,164.4),(12,164.1),(0,164.0)]
    o=revolve_z([(r*MM,z*MM) for r,z in P],48,False,"canbody",(MONL,None))
    for f in o.data.polygons: f.use_smooth=True
    _CANMESH['m']=o.data; bpy.data.objects.remove(o); return _CANMESH['m']
def can(c,yaw=0.0,s=1.0,tilt=(0.0,0.0),opened=0.0,name="mcan"):
    """a Monster 500 ml can (label unwrapped from the real can); front (logo) faces -Y before yaw; opened 0..1 lifts the tab"""
    o=bpy.data.objects.new(name,can_mesh()); link(o); o.location=c; o.scale=(s,s,s); o.rotation_euler=(tilt[0],tilt[1],yaw)
    q=o.matrix_world.to_3x3().normalized()
    if tilt[0] or tilt[1]: q=Euler((tilt[0],tilt[1],yaw)).to_matrix()     # matrix_world is stale here; a lying can needs its real rotation or the tab floats
    P=lambda x,y,z: tuple(Vector(c)+q@(Vector((x,y,z))*s))
    zt=164.6*MM
    tab=box("cantab",P(0,-0.32,zt),(0.42*s,0.78*s,0.03*s),ALU,0.12*s,rot=(-1.1*opened+tilt[0],tilt[1],yaw)); 
    sph(P(0,0.05,zt+0.01),0.07*s,ALU,(1,1,0.4))
    if opened>0.3:
        sph(P(0,-0.55,zt-0.02),0.2*s,simple("canhole",(0.01,0.01,0.01),0.6,0.1),(1.2,0.7,0.2))
    return o
def foam(c,n,t,seed=1,spread=1.0,h=3.0):
    r=random.Random(seed)
    if t>0.05: blob((c[0],c[1]+0.05,c[2]-0.05),(0.38+0.25*min(1,t),0.28+0.2*min(1,t),0.10+0.25*min(1,t)),FOAM,seed=seed,amp=0.25)
    for k in range(n):
        a=r.uniform(0,2*math.pi); sp=r.uniform(0.3,1.0)*spread; up=r.uniform(0.5,1.0)*h; ph=min(1,max(0,t*1.6-r.uniform(0,0.4)))
        if ph<=0: continue
        p=Vector(c)+Vector((math.cos(a)*sp*ph,math.sin(a)*sp*ph,up*ph-2.2*ph*ph*h/3))
        sph(tuple(p),r.uniform(0.015,0.045)*(1-0.5*ph),FOAM)
def pyramid(c,rows=(15,13,11,9,7,5),upto=999,step=2.45,yaw=0.0,drop=None):
    """the 60-can pyramid (15+13+11+9+7+5); upto = how many cans are already placed; drop = (index, 0..1) for the falling one"""
    k=0; objs=[]
    for ri,n in enumerate(rows):
        for j in range(n):
            if k>=upto: return objs
            x=(j-(n-1)/2)*step; z=ri*6.05
            if drop and k==drop[0]: z+=14*(1-drop[1])**2
            objs.append(can((c[0]+x,c[1]+ri*0.02,c[2]+z),yaw+((k*37)%11-5)*0.03,name="pc"))
            k+=1
    return objs
def mug(c,s=1.0,yaw=0.0):
    o=revolve_z([(0,0),(1.0*s,0),(1.15*s,0.2*s),(1.25*s,2.2*s),(1.15*s,2.25*s),(1.08*s,0.35*s),(0,0.35*s)],40,False,"mug",(MUG,None)); o.location=c
    cylc(Vector(c)+Vector((0,0,1.9*s)),1.08*s,0.02,COFFEE)
    sweep([Vector(c)+Vector((1.2*s*math.cos(yaw),1.2*s*math.sin(yaw),z*s)) for z in (1.7,1.75)]+[Vector(c)+Vector(((1.2+0.6)*s*math.cos(yaw),(1.8)*s*math.sin(yaw),1.2*s))]+[Vector(c)+Vector((1.2*s*math.cos(yaw),1.2*s*math.sin(yaw),0.6*s))],0.13*s,0,10,False,"mugh",(MUG,None))
def cylc(c,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=h,location=tuple(c)); put(bpy.context.object,m); return bpy.context.object
def soda(c,s=1.0):
    revolve_z([(0,0),(1.0*s,0),(1.45*s,5.0*s),(1.35*s,5.05*s),(0,5.05*s)],40,False,"soda",(SODA,None)).location=c
    cylc(Vector(c)+Vector((0,0,5.12*s)),1.5*s,0.18*s,LID)
    sweep([Vector(c)+Vector((0.3*s,0,4.5*s)),Vector(c)+Vector((0.5*s,0,7.4*s))],0.09*s,0,10,False,"straw",(simple("strawm",(0.95,0.95,0.92),0.5,0.2),None))
def other_can(c,s=0.8):
    o=bpy.data.objects.new("ocan",can_mesh()); link(o); o.location=c; o.scale=(s,s,s*0.62); o.data=o.data.copy(); o.data.materials[0]=OCAN
def spoon(c,rz=0.0,tilt=0.0,sugar=1.0):
    q=Euler((0,tilt,rz)).to_matrix(); P=lambda x,y,z: Vector(c)+q@Vector((x,y,z))
    sweep([P(-4.6,0,0.9),P(-2.6,0,0.45),P(-1.2,0,0.12)],0.13,0,8,False,"spoonh",(STEEL,None))
    sph(tuple(P(0,0,0)),1.1,STEEL,(1.0,0.72,0.22))
    if sugar>0.05: blob(tuple(P(0,0,0.22)),(0.9,0.62,0.38*sugar),SUGAR,seed=int(c[0]*10)%97,amp=0.2)
def heap(c,r,h):
    if h<0.05: return
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r,radius2=0.05,depth=h,location=(c[0],c[1],c[2]+h/2)); o=bpy.context.object; put(o,SUGAR)
    rr_=random.Random(5)
    for k in range(40):
        a=rr_.uniform(0,6.28); d=rr_.uniform(r*0.9,r*1.4); box("grain",(c[0]+d*math.cos(a),c[1]+d*math.sin(a),c[2]+0.04),(0.07,0.07,0.07),SUGAR,0.01,rot=(rr_.random(),rr_.random(),rr_.random()))
def desk(c,w=14,d=7):
    box("desktop",(c[0],c[1],c[2]-0.3),(w,d,0.6),WOOD,0.15)
    for sx in (-1,1):
        for sy in (-1,1): box("dleg",(c[0]+sx*(w/2-0.6),c[1]+sy*(d/2-0.6),c[2]-4.6),(0.5,0.5,8.4),METL,0.1)
def wall_clock(c,ang_h,ang_m,r=2.4):
    o=cylc(c,r,0.3,MUG); o.rotation_euler=(math.pi/2,0,0)
    o2=cylc(Vector(c)+Vector((0,0.02,0)),r+0.18,0.26,METL); o2.rotation_euler=(math.pi/2,0,0)
    for k in range(12): a=k*math.pi/6; box("tick",(c[0]+r*0.82*math.sin(a),c[1]-0.2,c[2]+r*0.82*math.cos(a)),(0.08,0.05,0.35),INKK,0.01,rot=(0,a,0))
    for ang,ln,wd in ((ang_h,1.2,0.16),(ang_m,1.9,0.1)):
        box("hand",(c[0]+ln/2*math.sin(ang),c[1]-0.25,c[2]+ln/2*math.cos(ang)),(wd,0.05,ln),INKK,0.02,rot=(0,ang,0))
INKK=simple("inkk",(0.04,0.04,0.05),0.6,0.1)
def heart(c,s=1.0,beat=0.0):
    """anatomical heart: one smooth metaball body (ventricles + atria), aorta arch with branches, pulmonary trunk, vena cava, coronary vessels"""
    k=1+0.07*beat; g=Vector(c); q=Euler((0.15,0.42,0.3)).to_matrix(); P=lambda x,y,z: g+q@Vector((x*s,y*s,z*s))
    mb=bpy.data.metaballs.new("heartmb"); mb.resolution=0.12*s; mb.render_resolution=0.08*s
    o=bpy.data.objects.new("heartbody",mb); link(o)
    for (x,y,z),(rx,ry,rz),r in (((0,0,-0.2),(1.0,0.85,1.25),1.55),((0.05,0,-1.6),(0.75,0.65,0.9),1.15),((-0.6,-0.1,1.0),(0.9,0.85,0.75),1.0),((0.75,0.1,1.05),(0.8,0.8,0.7),0.9),((0.5,-0.4,-0.4),(0.8,0.7,1.0),1.1)):
        el=mb.elements.new(); el.type='ELLIPSOID'; el.co=q@Vector((x*s,y*s,z*s)); el.radius=1.75*r*s*k; el.size_x,el.size_y,el.size_z=rx,ry,rz
    o.location=g; o.data.materials.append(HEART)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o=bpy.context.object
    for f in o.data.polygons: f.use_smooth=True
    o.data.materials[0]=HEART2
    AO=gel_mat("aortam",(0.86,0.74,0.72),(0.6,0.42,0.40),rough=0.35,sss=0.5); VC=gel_mat("venam",(0.46,0.36,0.72),(0.24,0.18,0.42),rough=0.35,sss=0.5)
    PU=gel_mat("pulmm",(0.55,0.06,0.06),(0.32,0.02,0.02),rough=0.35,sss=0.5)
    sweep(catmull([P(0.1,0.1,0.9),P(0.05,0.15,2.6),P(-0.4,0.25,3.4),P(-1.3,0.35,3.3),P(-1.7,0.45,2.0)],6),0.40*s,0,20,False,"aorta",(AO,None))
    for dx in (-0.55,-0.95,-1.35): sweep(catmull([P(dx,0.3,3.2),P(dx-0.05,0.3,3.9),P(dx-0.15,0.32,4.5)],4),0.14*s,0,12,False,"branch",(AO,None))
    sweep(catmull([P(-0.55,-0.75,0.7),P(-0.8,-0.6,2.1),P(-1.5,-0.4,2.5),P(-2.1,-0.2,2.4)],6),0.36*s,0,20,False,"pulm",(PU,None))
    sweep(catmull([P(1.2,0.1,-2.6),P(1.25,0.15,-1.2),P(1.15,0.2,0.4),P(1.1,0.25,2.0),P(1.05,0.3,3.6)],6),0.30*s,0,20,False,"vcava",(VC,None))
    for z_ in (0.9,1.3): sweep([P(-2.2,0.2,z_),P(-1.4,0.25,z_+0.05)],0.16*s,0,12,False,"pveins",(PU,None))
    CO=gel_mat("coron",(0.78,0.62,0.28),(0.46,0.32,0.10),rough=0.4,sss=0.3)
    bpy.context.view_layer.update(); inv=o.matrix_world.inverted()
    def onsurf(p):
        dr=(q@Vector((0,1,0))).normalized()
        hit,loc,nor,_=o.ray_cast(inv@(p),inv.to_3x3()@dr)
        return (o.matrix_world@loc)+(o.matrix_world.to_3x3()@nor).normalized()*0.04*s if hit else p
    for k_,(x0,sl) in enumerate(((-0.75,0.15),(-0.05,0.25),(0.6,-0.2),(0.25,0.5))):
        pts=[]
        for t_ in [i/12 for i in range(13)]:
            hp=P(x0+0.10*math.sin(t_*7+k_)+sl*t_,-3.2,0.9-3.0*t_*(0.7 if k_==3 else 1.0))
            sp_=onsurf(hp)
            if sp_ is not hp: pts.append(sp_)
        if len(pts)>3: sweep(pts,(0.07 if k_<2 else 0.05)*s,0,8,False,"cor",(CO,None))
def monitor(c,t,bad=0.0,w=7.0,h=4.6):
    box("monb",c,(w+0.6,0.8,h+0.6),PLASTIC,0.3); box("mons",(c[0],c[1]-0.42,c[2]),(w,0.05,h),SCREEN,0.1)
    pts=[]; n=120
    for i in range(n):
        x=-w/2*0.92+w*0.92*i/(n-1); ph=(i/n*5+t*3.0)
        beat=ph%1.0; y=0.0
        if bad<0.5:
            if 0.40<beat<0.44: y=-0.25
            elif 0.44<beat<0.48: y=1.5
            elif 0.48<beat<0.52: y=-0.5
        else:
            y=0.9*math.sin(ph*23.0)+0.6*math.sin(ph*37.0+1.3)+(1.6 if (ph*2.3)%1<0.06 else 0)
        pts.append(Vector((c[0]+x,c[1]-0.5,c[2]+0.3+y*0.55)))
    sweep(pts,0.045,0,6,False,"ecgln",(ECGR if bad>0.5 else ECG,None))
def check3d(c,s=1.0):
    sweep([Vector(c)+Vector((-0.6*s,0,0)),Vector(c)+Vector((-0.15*s,0,-0.5*s)),Vector(c)+Vector((0.8*s,0,0.75*s))],0.16*s,0,10,False,"chk",(GRN,None))
def x3d(c,s=1.0):
    for a,b in (((-0.6,0.6),(0.6,-0.6)),((-0.6,-0.6),(0.6,0.6))): sweep([Vector(c)+Vector((a[0]*s,0,a[1]*s)),Vector(c)+Vector((b[0]*s,0,b[1]*s))],0.17*s,0,10,False,"xx",(RED,None))
def stopwatch(c,ang,s=1.0):
    o=cylc(c,1.6*s,0.5*s,MUG); o.rotation_euler=(math.pi/2,0,0)
    o2=cylc(Vector(c)+Vector((0,0.05,0)),1.78*s,0.42*s,METL); o2.rotation_euler=(math.pi/2,0,0)
    box("crown",(c[0],c[1],c[2]+1.95*s),(0.45*s,0.45*s,0.45*s),METL,0.1)
    box("swh",(c[0]+0.6*s*math.sin(ang),c[1]-0.3,c[2]+0.6*s*math.cos(ang)),(0.07*s,0.05,1.25*s),RED,0.02,rot=(0,ang,0))
def tube(c,fill,over=False,h=9.0,r=1.4):
    cylc((c[0],c[1],c[2]+h/2),r,h,GLASSW)
    lv=min(fill,1.25)*h*0.8
    if lv>0.05: cylc((c[0],c[1],c[2]+lv/2+0.05),r*0.86,lv,LIQR if over else LIQ)
    box("mark",(c[0],c[1]-r-0.02,c[2]+h*0.8),(2.6,0.06,0.12),INKK,0.02)
def bscale(c,shown=50):
    box("scaleb",(c[0],c[1],c[2]+0.4),(6.0,5.4,0.8),PLASTIC,0.6)
    box("scaled",(c[0],c[1]-1.7,c[2]+0.82),(3.2,1.4,0.06),SCREEN,0.1)
    text3d(str(shown),(c[0],c[1]-1.7,c[2]+0.87),1.15,ECG,rot=(0,0,0),ext=0.01)
# ============================ the set ============================
exec(open(os.path.join(here,"..","common","stage.py")).read())
def stage_on():
    _l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
    build_stage(W,S,mat,put,light)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.35'))
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.name.split('.')[0] in ('Cylinder','Cone','Cube') and max(o.dimensions)<20:
            if abs(o.location.x)<24 and abs(o.location.y)<24: bpy.data.objects.remove(o)
stage_on(); counter_light()
rr=random.Random(SC*7+1); e=sm(T)
def _spr(x): return 0.0 if x<=0 else 1-math.exp(-5*x)*math.cos(10*x)

if SC==1:            # hook: close on the tab as it cracks open with a burst of foam, then pull back: stacks of 5, 20 and 100 cans pop up beside it
    if T<0.38:
        u=T/0.38; can((0,0,0),yaw=0.0,opened=_spr(u*1.6)); foam((0,-0.55,5.92),110,max(0,u-0.25)*1.8,seed=2,spread=0.7,h=1.8)
        C=(Vector((1.4-0.6*u,-4.6+0.8*u,7.6-0.4*u)),Vector((0,-0.2,5.6)),40); FST=2.4
    else:
        u=(T-0.38)/0.62; can((0,0,0),yaw=0.0,opened=1.0)
        for k,(n,cols,gx,gy,lab,t0) in enumerate(((5,5,-12.5,4,"5",0.08),(20,5,-1.0,6,"20",0.36),(100,10,13,12,"100",0.66))):
            if u<t0: continue
            g=_spr((u-t0)*3.0)
            for i in range(n):
                rx=i%cols; ry=i//cols
                can((gx+(rx-(cols-1)/2)*2.5,gy+ry*2.5,9.0*(1-min(1,g+((i*13)%7)*0.03))**2),yaw=((i*7)%5-2)*0.08,name="hk")
            text3d(lab,(gx,gy-2,9.5+1.5*g),4.6*g,NUM,rot=(math.pi/2,0,0),ext=0.35)
        C=(Vector((0,-20-20*e,9+11*e)),Vector((0,5,5+2*e)),24); FST=7.0
    aim(light('AREA',(-10,-14,18),1800,(1.0,0.9,0.75),8),(0,0,4))
elif SC==2:          # "about sixty, one after another": cans drop one by one into a 60-can pyramid, the camera rises with it
    n=15+int(45*min(1,T*1.15)); u=(T*1.15*45)%1.0       # opens on a full bottom row, so the first frame is never an empty table
    pyramid((0,6,0),upto=n+1,drop=(n,min(1,u*1.3)) if n<60 else None)
    text3d("60",(13,4,24),4.0*min(1,max(0,(T-0.75)*5)),NUM,rot=(math.pi/2,0,0),ext=0.3)
    C=(Vector((10-14*e,-38,8+20*e)),Vector((0,6,8+12*e)),30); FST=8.0
    aim(light('AREA',(-16,-20,40),3200,(1.0,0.9,0.75),12),(0,6,15))
elif SC==3:          # "almost impossible to get there, but you don't need to": wide on the pyramid, then one can slides out of the row toward the lens
    pyramid((0,10,0),upto=59)
    sl=_spr(max(0,T-0.35)*2.2); can((0,7.4-11.4*sl,0),yaw=0.4*(1-sl),name="hero")
    if T<0.35: C=(Vector((-14+8*e,-34,22-8*e)),Vector((0,10,14)),30); FST=9.0
    else: C=(Vector((3,-14-2*e,5.5)),Vector((0,-2,3.4)),36); FST=3.0
    aim(light('AREA',(14,-12,26),2200,(1.0,0.9,0.75),8),(0,2,4))
elif SC==4:          # 160 mg caffeine, almost two cups of coffee: the can turns slowly, two mugs slide in beside it
    can((0,0,0),yaw=0.5-1.0*e,name="hero")
    for k,x in enumerate((-4.2,4.2)):
        g=_spr(max(0,T-0.45-0.12*k)*2.5); mug((x*g+(1-g)*x*3,-0.5,0),s=1.25,yaw=-math.pi/2 if x<0 else math.pi/2)
    C=(Vector((5*math.sin(0.4-0.6*e),-15+3*e,6.5)),Vector((0,0,3.4)),34); FST=3.2
    aim(light('AREA',(-10,-12,16),1600,(1.0,0.88,0.72),7),(0,0,3))
elif SC==5:          # ...and 14 teaspoons of sugar: 14 sugar cubes (about 4 g each, like a teaspoon) drop one by one into two stacks beside the can
    can((-3.0,1.0,0),yaw=0.3,name="hero")
    n=14*min(1,T*1.2); 
    for k in range(14):
        if k>int(n): break
        fr_=1.0 if k<int(n) else n-int(n)
        sx=1.6 if k<7 else 4.2; z=(k%7)*1.02+0.5+7*(1-fr_)**2
        box("cube",(sx+0.05*math.sin(k*3),1.0+0.06*math.cos(k*5),z),(1.0,1.0,1.0),SUGAR,0.08,rot=(0,0,0.15*math.sin(k*7)))
    C=(Vector((3-4*e,-15,6+1.5*e)),Vector((0.5,1,3.6)),32); FST=4.0
    aim(light('AREA',(-8,-12,15),1500,(1.0,0.88,0.72),7),(0,0,2))
elif SC==6:          # the 16-year-old at his school desk: the wall clock spins two hours while coffee, a big soda and an energy drink land in turn
    box("wallsch",(0,30,10),(90,1.0,70),WALLS,0.1); box("board",(0,29.3,30),(40,0.3,18),simple("boardg",(0.08,0.20,0.14),0.85,0.3),0.1)
    human("boy",(0,9.0,-26.5),yaw=0,s=35.0,frame=20+int(T*24),suffix="teen",desk=26.5/35,outfit=True)
    wall_clock((-22,29.2,32),T*4*math.pi/6,T*4*math.pi,r=4.0)
    for k,(t0,f) in enumerate(((0.10,lambda p: mug(p,s=1.15)),(0.40,lambda p: soda(p,1.35)),(0.70,lambda p: other_can(p,0.9)))):
        if T<t0: continue
        g=_spr((T-t0)*4); x=-6+6*k; f((x,-1.0,4.0*(1-g)))
    C=(Vector((5-4*e,-30,12+2*e)),Vector((0,4,12)),30); FST=7.0
    aim(light('AREA',(-16,-14,34),3200,(1.0,0.88,0.72),12),(0,4,10))
elif SC==7:          # "like three Monster cans": three cans slam down on the desk where the drinks were, the boy behind them
    box("wallsch",(0,30,10),(90,1.0,70),WALLS,0.1)
    human("boy",(0,9.0,-26.5),yaw=0,s=35.0,frame=20+int(T*24),suffix="teen",desk=26.5/35,outfit=True)
    for k in range(3):
        g=_spr(max(0,T-0.12*k)*3.5); can((-3.4+3.4*k,-1.0,5*(1-g)),yaw=0.15*(k-1),name="three")
    C=(Vector((1.5*math.sin(T*2),-26+3*e,9.5)),Vector((0,1,9.5)),30); FST=4.5
    aim(light('AREA',(-10,-12,20),2000,(1.0,0.88,0.72),8),(0,0,4))
elif SC==8:          # the heart loses its beat: a heart beating out of rhythm beside the monitor, red light creeping in
    bt=abs(math.sin(T*22))**6+0.6*abs(math.sin(T*37+1))**8
    _h=heart_nih((-2.4,0,0),scale=float(os.environ.get('HSC','8.6')),beat=bt); bpy.context.view_layer.update(); _z=min((_h.matrix_world@Vector(v)).z for v in _h.bound_box); print('HEART bbox',_h.dimensions); _h.location.z+=0.05-_z; monitor((5.0,2.5,6.0),T,bad=1.0 if T>0.25 else 0.0,w=8.5,h=5.6)
    C=(Vector((-0.5+3*e,-19+3*e,6.5)),Vector((0.8,0.5,5.0)),30); FST=5.0
    aim(light('AREA',(-10,-12,16),1300,(1.0,0.88,0.72),7),(0,0,6)); light('POINT',(6,-6,4),400*min(1,T*2),(1.0,0.15,0.1),2)
elif SC==9:          # not sixty cans, just too fast: the pyramid greys out behind, three cans and a stopwatch racing in front
    pyramid((0,26,0),upto=60)
    for k in range(3): can((-3+3*k,0,0),yaw=0.2*(k-1),name="three")
    stopwatch((6.8,-1.5,2.6),T*18.0)
    C=(Vector((3-3*e,-20,7)),Vector((1.5,3,4.0)),30); FST=4.0
    aim(light('AREA',(-10,-12,16),1700,(1.0,0.88,0.72),7),(0,0,4))
elif SC==10:         # safe for an adult: two and a half cans a day with green ticks, then one can "at once" with its own tick
    if T<0.55:
        for k,x in enumerate((-4,0)): can((x,0,0),name="safe")
        hc=can((4,0,0),name="half"); hc.data=hc.data.copy(); bm=bmesh.new(); bm.from_mesh(hc.data)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,3.0),plane_no=(0,0,1),clear_outer=True); bm.to_mesh(hc.data); bm.free()
        cylc((4,0,2.6),1.12,0.05,LIQ)
        for k,x in enumerate((-4,0,4)):
            g=_spr(max(0,T-0.15-0.1*k)*4); check3d((x,-1.2,8.0 if k<2 else 4.8),1.0*g)
        C=(Vector((1-2*e,-17,6)),Vector((0,0,3.6)),34); FST=4.0
    else:
        can((0,0,0),name="once"); g=_spr((T-0.6)*4); check3d((0,-1.2,8.0),1.2*g)
        for k,x in enumerate((-5,5)): can((x,4,0),name="dim")
        C=(Vector((2,-12+2*e,5.5)),Vector((0,0,3.6)),36); FST=2.8
    aim(light('AREA',(-9,-12,15),1500,(1.0,0.88,0.72),7),(0,0,3))
elif SC==11:         # a 50 kg teenager: one can poured into the day's tube fills it past the line, the liquid turns red
    bscale((-4.5,0,0),50); can((-4.5,0.4,0.8),yaw=0.2,name="oncscale")
    f=min(1.25,T*1.5); tube((4.5,0,0),f,over=f>1.0)
    C=(Vector((1.5*math.sin(T*1.5),-19,7.5)),Vector((0,0,4.6)),30); FST=4.5
    aim(light('AREA',(-9,-12,16),1500,(1.0,0.88,0.72),7),(0,0,4))
elif SC==12:         # "and you? how many did you drink today?": the can alone, a slow push in, a few empty cans lying behind
    can((0,0,0),yaw=-0.25+0.35*e,opened=1.0,name="hero")
    for k,(x,y,a) in enumerate(((-6,7,0.4),(5,8,2.0),(-1.5,11,1.1))): can((x,y,1.18),yaw=a,tilt=(math.pi/2,0.0),name="empty")
    C=(Vector((0,-16+5*e,6.0-0.8*e)),Vector((0,0,3.6)),34); FST=3.0
    aim(light('AREA',(-9,-12,15),1500,(1.0,0.88,0.72),7),(0,0,3))

# ============================ camera, render ============================
if os.environ.get('CHK'): exec(open(os.environ['CHK']).read())
finish()
if RIG: studio_rig(C[0],C[1],*RIG)
lightcheck(C[0],C[1])
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FST)
S.camera.data.clip_start=0.05; S.camera.data.clip_end=5000
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False
    # school scenes have a solid wall behind the boy: a rim light placed behind it leaks through the wall seam as a bright streak
    if o.type=='LIGHT' and SC in (6,7) and o.location.y>30: o.hide_render=True
b_=int(os.environ.get("BNC","4")); S.cycles.max_bounces=b_; S.cycles.diffuse_bounces=min(4,b_); S.cycles.glossy_bounces=min(4,b_); S.cycles.transmission_bounces=max(6,b_); S.cycles.transparent_max_bounces=16
S.cycles.adaptive_threshold=float(os.environ.get("ADT","0.05"))
import time as _t; _T0=_t.time()
S.view_settings.exposure=float(os.environ.get("EXP","-1.0"))
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    _T1=_t.time(); bpy.ops.render.render(write_still=True); post(); print("TIMING build->render %.1fs, render %.1fs"%(_T1-_T0,_t.time()-_T1))
