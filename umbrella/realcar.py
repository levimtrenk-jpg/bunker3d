# A real, ordinary red sedan at the teen's scale (1 m = U units), built from code. Car faces +x, centre at (0,0), wheels on GZ.
# exec'd inside ufilm.py (needs its helpers: simple, nmat, NM, N, L, sweep, sph, box, put, link, from_bm, text3d, light, aim).
M_=U
def _ss(a,b,x): t=max(0.0,min(1.0,(x-a)/(b-a))); return t*t*(3-2*t)
def _pw(pts,x):
    """smooth piecewise curve through (x,y) control points sorted by x"""
    if x<=pts[0][0]: return pts[0][1]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        if x<=x1: return y0+(y1-y0)*_ss(x0,x1,x)
    return pts[-1][1]
CAR_HALF=0.90; WB_F=1.33; WB_R=-1.32; WR=0.316; TRK=0.775
def car_w(x):
    w=CAR_HALF
    if x>1.45: w-=0.30*((x-1.45)/0.80)**2.4
    if x<-1.65: w-=0.22*((-1.65-x)/0.60)**2.2
    return w
TOPC=[(-2.27,0.80),(-2.12,0.97),(-1.70,1.005),(-1.30,0.99),(0.00,0.965),(0.89,0.93),(1.75,0.81),(2.17,0.71),(2.27,0.56)]
BOTC=[(-2.27,0.42),(-2.05,0.27),(-1.70,0.19),(1.75,0.18),(2.10,0.24),(2.27,0.36)]
def car_top(x): return _pw(TOPC,x)
def car_bot(x): return _pw(BOTC,x)
ROOFC=[(-1.62,0.0),(-1.12,0.455),(-0.98,0.48),(0.02,0.48),(0.18,0.445),(0.90,0.0)]   # greenhouse height above the belt
def paint_mat(name,col):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    v=N(nt,"ShaderNodeTexVoronoi",Scale=2600.0); L(nt,tc.outputs["Object"],v.inputs["Vector"])
    cr=N(nt,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*col,1); cr.color_ramp.elements[1].color=tuple(min(1,c*1.9+0.02) for c in col)+(1,)
    L(nt,v.outputs["Distance"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Metallic"].default_value=0.55; b.inputs["Roughness"].default_value=0.30
    b.inputs["Coat Weight"].default_value=1.0; b.inputs["Coat Roughness"].default_value=0.04
    n=N(nt,"ShaderNodeTexNoise",Scale=9.0,Detail=4.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])      # faint orange-peel in the clear coat
    bp=N(nt,"ShaderNodeBump",Strength=0.015,Distance=0.002); L(nt,n.outputs["Fac"],bp.inputs["Height"]); L(nt,bp.outputs["Normal"],b.inputs["Coat Normal"])
    return m
def car_mats():
    g={}
    g['paint']=paint_mat("carpaint",(0.42,0.012,0.018))
    # window glass as see-through + a thin fresnel reflection (a full refractive glass read as milky white from inside the cabin)
    m,nt,b_=NM("carglass"); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(0.60,0.66,0.66,1)
    gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=0.02
    fr=nt.nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value=1.5
    mf=nt.nodes.new('ShaderNodeMath'); mf.operation='MULTIPLY'; mf.inputs[1].default_value=float(os.environ.get("GREF","0.7")); nt.links.new(fr.outputs[0],mf.inputs[0])
    mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mf.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gl.outputs[0],mx.inputs[2])
    nt.links.new(mx.outputs[0],out.inputs['Surface']); g['glass']=m
    g['tint']=simple("cartint",(0.012,0.015,0.018),0.03,0.0,coat=1.0)           # dark privacy glass (rear)
    g['trim']=simple("blacktrim",(0.018,0.018,0.02),0.35,0.1,bscale=500.0)
    g['chrome']=simple("carchrome",(0.92,0.92,0.94),0.08,0.0,metal=1.0)
    g['inner']=nmat("carinterior",[(0.3,(0.035,0.035,0.038)),(0.8,(0.07,0.07,0.075))],scale=180.0,rough=0.8,bump=0.25)
    g['seat']=nmat("seatfabric",[(0.3,(0.05,0.05,0.055)),(0.8,(0.11,0.11,0.12))],scale=420.0,rough=0.9,bump=0.6,bscale=900.0)
    g['headliner']=nmat("headliner",[(0.3,(0.42,0.41,0.39)),(0.8,(0.52,0.51,0.49))],scale=300.0,rough=0.95,bump=0.3)
    g['tyre']=nmat("tyrerub",[(0.3,(0.022,0.022,0.024)),(0.8,(0.045,0.045,0.048))],scale=240.0,rough=0.82,bump=0.35)
    g['alloy']=simple("alloyrim",(0.74,0.75,0.77),0.22,0.08,bscale=800.0,metal=1.0)
    g['disc']=nmat("brakedisc",[(0.3,(0.28,0.27,0.26)),(0.8,(0.42,0.40,0.38))],scale=60.0,rough=0.45,bump=0.4)
    g['caliper']=simple("caliper",(0.55,0.04,0.03),0.35,0.0,coat=0.5)
    g['head']=simple("headlens",(0.9,0.92,0.95),0.02,0.0); g['head'].node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value=1.0
    g['drl']=simple("drlstrip",(1,1,1),0.2,0.0,emit=(0.85,0.92,1.0),es=6.0)
    g['tail']=simple("taillens",(0.45,0.01,0.01),0.05,0.0,coat=1.0,emit=(1.0,0.02,0.01),es=1.2)
    g['amber']=simple("amberlens",(0.9,0.45,0.03),0.05,0.0,coat=1.0)
    g['plate']=simple("plateyellow",(0.92,0.70,0.03),0.35,0.05,coat=0.3)
    g['ink']=simple("plateink",(0.01,0.01,0.012),0.4,0.0)
    g['screen']=simple("dashscreen",(0.02,0.03,0.05),0.15,0.0,emit=(0.30,0.45,0.75),es=0.25)
    g['grille']=simple("grilleblack",(0.012,0.012,0.014),0.3,0.3,bscale=300.0,coat=0.4)
    return g
def _section(pts_yz,x): return [Vector((x,y,z)) for (y,z) in pts_yz]
def loft(name,xs,secfun,mats,close_ends=True,smooth=True):
    bm=bmesh.new(); rings=[]
    for x in xs: rings.append([bm.verts.new(p) for p in secfun(x)])
    n=len(rings[0]); faces=[]
    for A,B in zip(rings,rings[1:]):
        for k in range(n):
            f=bm.faces.new((A[k],B[k],B[(k+1)%n],A[(k+1)%n])); faces.append(f)
    if close_ends:
        for R,sgn in ((rings[0],-1),(rings[-1],1)):
            c=bm.verts.new(sum((v.co for v in R),Vector())/len(R))
            for k in range(n):
                q=(R[k],R[(k+1)%n],c) if sgn<0 else (R[(k+1)%n],R[k],c); bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    return from_bm(bm,name,mats,smooth_=smooth)
def body_section(x,n=56,ex=3.2):
    w=car_w(x); zt=car_top(x); zb=car_bot(x); zc=(zt+zb)/2+0.02; h=(zt-zb)/2
    out=[]
    for i in range(n):
        t=2*math.pi*i/n; c=math.cos(t); s=math.sin(t)
        y=w*math.copysign(abs(c)**(2/ex),c)
        z=zc+h*math.copysign(abs(s)**(2/(ex+0.8 if s>0 else ex)),s)
        if s>0: y*=1.0-0.10*s**4                         # shoulder rolls in toward the belt
        out.append((y,z))
    return out
def car_xs(a,b,n,dense_ends=True):
    return [a+(b-a)*(0.5-0.5*math.cos(math.pi*i/n)) if dense_ends else a+(b-a)*i/n for i in range(n+1)]
def _apply(o,mod):
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
def _cutter(name,loc,size,mat=None,rot=(0,0,0),cyl=False,r=0.0,depth=0.0,bw=0.0):
    if cyl:
        bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r,depth=depth,location=loc,rotation=rot); o=bpy.context.object
    else:
        bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(scale=True)
        if bw>0: bevel(o,bw,4); _apply(o,o.modifiers[-1])
    if mat: o.data.materials.append(mat)
    return o
def bdiff(o,cut,transfer=True):
    b=o.modifiers.new("bd","BOOLEAN"); b.operation='DIFFERENCE'; b.object=cut; b.solver='EXACT'
    try: b.material_mode='TRANSFER' if transfer else 'INDEX'
    except Exception: pass
    _apply(o,b); bpy.data.objects.remove(cut)
def surf_pt(o,p,d):
    """ray from p along d onto object o (world), returns (hit point, normal) or (None,None)"""
    inv=o.matrix_world.inverted(); a=inv@p; dl=(inv.to_3x3()@d).normalized()
    h,loc,nrm,_=o.ray_cast(a,dl,distance=50.0)
    if not h: return None,None
    return o.matrix_world@loc,(o.matrix_world.to_3x3()@nrm).normalized()
def seam_on(o,pts_m,side_y,mat,r=0.0045,out=0.0):
    """dark seam line on the body: pts are (x,z) in metres on the side y=+/-, projected from outside"""
    P=[]
    for (x,z) in pts_m:
        p,nrm=surf_pt(o,Vector((x*M_,side_y*3.0*M_,GZ+z*M_)),Vector((0,-side_y,0)))
        if p: P.append(p+nrm*out*M_)
    if len(P)>1: return sweep(P,r*M_,0,6,False,"seam",(mat,None))
def seam_top(o,pts_m,mat,r=0.0045):
    P=[]
    for (x,y) in pts_m:
        p,nrm=surf_pt(o,Vector((x*M_,y*M_,GZ+3.0*M_)),Vector((0,0,-1)))
        if p: P.append(p)
    if len(P)>1: return sweep(P,r*M_,0,6,False,"seamt",(mat,None))
def place_on(o,x,z,side_y,obj,depth=0.0):
    p,nrm=surf_pt(o,Vector((x*M_,side_y*3.0*M_,GZ+z*M_)),Vector((0,-side_y,0)))
    if p: obj.location=p-nrm*depth*M_
    return p,nrm
def wheel(c,g,spin=0.0,side=1):
    """205/55 R16 tyre, five double-spoke alloy, disc and red caliper. c = hub centre (world), side=+1 left (+y)"""
    objs=[]
    def rev(name,prof,mat,seg=96):
        bm=bmesh.new(); rings=[]
        for i in range(seg):
            a=2*math.pi*i/seg; rings.append([bm.verts.new((r*math.cos(a),y*side,r*math.sin(a))) for (y,r) in prof])
        n=len(prof)
        for i in range(seg):
            A=rings[i]; B=rings[(i+1)%seg]
            for k in range(n-1): bm.faces.new((A[k],B[k],B[k+1],A[k+1]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        o=from_bm(bm,name,[mat]); o.location=c; objs.append(o); return o
    s=M_
    rev("tyre",[(-0.09*s,0.205*s),(-0.10*s,0.245*s),(-0.103*s,0.28*s),(-0.095*s,0.305*s),(-0.075*s,0.316*s),(0.075*s,0.316*s),(0.095*s,0.305*s),(0.103*s,0.28*s),(0.10*s,0.245*s),(0.09*s,0.205*s),(0.07*s,0.20*s),(-0.07*s,0.20*s),(-0.09*s,0.205*s)],g['tyre'])
    for yy in (-0.045,-0.015,0.015,0.045):                 # tread grooves
        bpy.ops.mesh.primitive_torus_add(major_radius=0.316*s,minor_radius=0.006*s,location=tuple(c+Vector((0,yy*s*side,0))),rotation=(math.pi/2,0,0),major_segments=96,minor_segments=6)
        put(bpy.context.object,simple("groove",(0.008,0.008,0.009),0.9,0.0)); objs.append(bpy.context.object)
    rev("rimbarrel",[(-0.085*s,0.198*s),(-0.07*s,0.203*s),(0.07*s,0.203*s),(0.085*s,0.198*s),(0.085*s,0.19*s),(-0.085*s,0.19*s)],g['alloy'])
    rev("disc",[(-0.03*s,0.06*s),(-0.03*s,0.15*s),(0.0,0.15*s),(0.0,0.06*s)],g['disc'],64)
    ca=Vector((math.cos(0.6),0,math.sin(0.6)))*0.13*s
    cal=box("caliper",tuple(c+ca+Vector((0,0.03*s*side,0))),(0.07*s,0.06*s,0.11*s),g['caliper'],0.012*s); cal.rotation_euler=(0,-0.6,0); objs.append(cal)
    fy=0.085*s*side
    rev("hub",[(fy*side-0.005*s,0.0),(fy*side,0.045*s),(fy*side-0.02*s,0.055*s),(fy*side-0.03*s,0.055*s)],g['alloy'],48)
    sph(c+Vector((0,fy+0.006*s*side,0)),0.032*s,simple("centercap",(0.05,0.05,0.06),0.3,0.0,coat=0.8),(1,0.25,1),24); objs.append(bpy.context.object)
    for k in range(5):
        a0=spin+2*math.pi*k/5
        for da in (-0.13,0.13):
            a=a0+da; d=Vector((math.cos(a),0,math.sin(a)))
            p0=c+d*0.05*s+Vector((0,fy,0)); p1=c+Vector((math.cos(a0+da*0.55),0,math.sin(a0+da*0.55)))*0.195*s+Vector((0,fy-0.03*s*side,0))
            objs.append(sweep([p0,(p0+p1)/2+Vector((0,0.008*s*side,0)),p1],0.017*s,0,10,False,"spoke",(g['alloy'],None)))
        ln=c+Vector((math.cos(a0+0.63),0,math.sin(a0+0.63)))*0.045*s+Vector((0,fy+0.004*s*side,0))
        sph(ln,0.009*s,g['chrome'],(1,0.8,1),10)
    return objs
def plate_digits(c,nrm,txt,g,s):
    """Israeli plate: yellow, black digits, blue IL strip on the left"""
    up=Vector((0,0,1)); rt=up.cross(nrm).normalized()
    pl=box("plate",tuple(c),(0.52*s,0.012*s,0.115*s),g['plate'],0.006*s); pl.rotation_euler=(0,0,math.atan2(nrm.y,nrm.x)-math.pi/2)
    st=box("platebl",tuple(c+nrm*0.007*s+rt*(-0.235*s)),(0.045*s,0.006*s,0.10*s),simple("plateblue",(0.02,0.08,0.45),0.35,0.0),0.0); st.rotation_euler=pl.rotation_euler
    t=text3d(txt,c+nrm*0.008*s+rt*0.02*s,0.085*s,g['ink'],rot=(math.pi/2,0,math.atan2(nrm.y,nrm.x)+math.pi/2),ext=0.0015*s)
    return [pl,st,t]
def real_car(spin=0.0,interior=True,wipe=0.0):
    """the whole car; returns (objects, dict of handy points)"""
    g=car_mats(); objs=[]; s=M_
    # ---- lower body: lofted rounded section, arches and the cabin opening cut out
    xs=car_xs(-2.25,2.25,110)
    body=loft("carbody",xs,lambda x:[Vector((x*s,y*s,GZ+z*s)) for (y,z) in body_section(x)],[g['paint']])
    # round the nose and tail ends: squash the end rings toward the middle
    for v in body.data.vertices:
        xm=v.co.x/s
        for (x0,sg) in ((2.25,1),(-2.25,-1)):
            if (xm-x0)*sg>-0.001:
                v.co.y*=0.78; v.co.z=GZ+((v.co.z-GZ)/s*0.9+0.06)*s
    sub=body.modifiers.new("sub","SUBSURF"); sub.levels=1; _apply(body,sub)
    for ax in (WB_F,WB_R):
        cyl=_cutter("arch",(ax*s,0,GZ+WR*s),None,rot=(math.pi/2,0,0),cyl=True,r=0.375*s,depth=2.2*s); cyl.data.materials.append(g['inner']); bdiff(body,cyl)
    if interior:
        cav=_cutter("cabin",(-0.22*s,0,GZ+0.92*s),(1.10*s,0.755*s,0.62*s),g['inner'],bw=0.06*s); bdiff(body,cav)
    for p in body.data.polygons: p.use_smooth=True
    objs.append(body)
    # ---- greenhouse: glass all round, paint roof, black B-pillar, paint C-pillar
    NS=34
    def gh_sec(x):
        h=_pw(ROOFC,x); zb=car_top(x)-0.012; wb=car_w(x)-0.045; wt=wb-0.15*min(1,h/0.30)-0.0001
        pts=[]
        for i in range(NS+1):                 # left side up, roof, right side down
            u=i/NS
            if u<0.28: k=u/0.28; y=-(wb+(wt-wb)*k); z=zb+(h-0.06)*k
            elif u<0.72:
                k=(u-0.28)/0.44; a=math.pi*(1-k); y=wt*math.cos(a); z=zb+h-0.06+0.06*math.sin(a)**0.5
            else: k=(u-0.72)/0.28; y=wt+(wb-wt)*k; z=zb+h-0.06-(h-0.06)*k
            pts.append(Vector((x*s,y*s,GZ+z*s)))
        return pts
    gx=car_xs(-1.62,0.90,80)
    bm=bmesh.new(); rings=[[bm.verts.new(p) for p in gh_sec(x)] for x in gx]
    mats=[g['paint'],g['glass'],g['trim'],g['tint']]
    for i,(A,B) in enumerate(zip(rings,rings[1:])):
        xm=(gx[i]+gx[i+1])/2
        for k in range(NS):
            f=bm.faces.new((A[k],B[k],B[k+1],A[k+1])); u=(k+0.5)/NS
            side=(u<0.28 or u>0.72); corner=(0.22<u<0.36 or 0.64<u<0.78)
            top=not side
            if top and not corner:
                f.material_index=1 if (xm>0.04 or xm<-0.98) else 0
                if xm<-0.98: f.material_index=3
            elif corner: f.material_index=0 if not (xm>0.06 and u not in ()) else 0
            else:
                lowrow=(u<0.035 or u>0.965)
                if lowrow: f.material_index=2
                elif -0.40<xm<-0.27: f.material_index=2          # B pillar, black
                elif xm<-1.08: f.material_index=0                # C pillar
                elif -1.08<=xm<=-0.98: f.material_index=2
                elif xm>0.78: f.material_index=2
                else: f.material_index=1 if xm>-0.27 else 3
    for f in bm.faces:                       # normals out from the car's long axis
        c=f.calc_center_median(); ref=c-Vector((c.x,0,GZ+0.75*s))
        if f.normal.dot(ref)<0: f.normal_flip()
    gh=from_bm(bm,"greenhouse",mats+[g['headliner'],g['glass'],g['inner'],g['tint']])
    so=gh.modifiers.new("so","SOLIDIFY"); so.thickness=0.012*s; so.offset=-1; so.material_offset=4; so.use_flip_normals=False
    objs.append(gh)
    # ---- seams: hood, doors, trunk, bumpers, fuel door
    for sy in (1,-1):
        objs.append(seam_on(body,[(0.86,0.93),(0.88,0.75),(0.92,0.62),(0.97,0.50),(0.98,0.30)],sy,g['trim']))           # front door, front edge
        objs.append(seam_on(body,[(-0.335,0.955),(-0.34,0.6),(-0.34,0.29)],sy,g['trim']))                                 # front/rear door split
        objs.append(seam_on(body,[(-1.06,0.97),(-1.08,0.80),(-1.04,0.70),(-0.97,0.66),(-0.93,0.55),(-0.93,0.29)],sy,g['trim']))  # rear door round the arch
        objs.append(seam_on(body,[(0.98,0.29),(0.2,0.285),(-0.93,0.29)],sy,g['trim']))                                      # door bottoms
        objs.append(seam_on(body,[(2.02,0.70),(1.85,0.55),(1.82,0.40),(2.05,0.30)],sy,g['trim']))                           # front bumper / fender
        objs.append(seam_on(body,[(-2.02,0.83),(-1.95,0.62),(-2.05,0.42)],sy,g['trim']))                                    # rear bumper
        for (hx,ln) in ((0.40,0.13),(-0.78,0.13)):                                                                           # door handles
            p,nrm=surf_pt(body,Vector((hx*s,sy*3*s,GZ+0.835*s)),Vector((0,-sy,0)))
            if p:
                hd=sweep([p+Vector((-ln/2*s,0,0))+nrm*0.012*s,p+Vector((ln/2*s,0,0))+nrm*0.012*s],0.012*s,0,10,False,"handle",(g['chrome'],None)); objs.append(hd)
                sph(p+nrm*0.002*s,0.04*s,g['trim'],(2.2,0.25,0.7),16)
        # side mirror on the front door
        p,nrm=surf_pt(body,Vector((0.76*s,sy*3*s,GZ+0.92*s)),Vector((0,-sy,0)))
        if p:
            stem=sweep([p,p+Vector((0.02*s,sy*0.08*s,0.03*s))],0.02*s,0,10,False,"mirstem",(g['trim'],None)); objs.append(stem)
            mh=p+Vector((-0.01*s,sy*0.12*s,0.05*s))
            hs=box("mirhouse",tuple(mh),(0.11*s,0.20*s,0.12*s),g['paint'],0.04*s); hs.rotation_euler=(0,0,-sy*0.12); objs.append(hs)
            gl=box("mirglass",tuple(mh+Vector((-0.057*s,0,0))),(0.008*s,0.17*s,0.095*s),g['chrome'],0.02*s); gl.rotation_euler=hs.rotation_euler; objs.append(gl)
            sph(mh+Vector((0.0,sy*0.06*s,-0.04*s)),0.03*s,g['amber'],(0.7,1.2,0.35),16)
        # side indicator on the front fender, fuel door on the rear right
        p,nrm=surf_pt(body,Vector((1.62*s,sy*3*s,GZ+0.66*s)),Vector((0,-sy,0)))
        if p: sph(p,0.03*s,g['amber'],(1.3,0.25,0.5),12)
    p,nrm=surf_pt(body,Vector((-1.72*s,-3*s,GZ+0.80*s)),Vector((0,1,0)))
    if p:
        fd=sweep([p+Vector((0,0.0,0))-Vector((0,0.004*s,0)),p+Vector((0,0.004*s,0))],0.085*s,0.08*s,40,False,"fuelseam",(g['trim'],None)); fd.rotation_euler=(0,0,0); objs.append(fd)
    seam_top(body,[(0.82,-0.62),(1.2,-0.66),(1.7,-0.62),(2.06,-0.48)],g['trim']); seam_top(body,[(0.82,0.62),(1.2,0.66),(1.7,0.62),(2.06,0.48)],g['trim'])
    seam_top(body,[(-1.55,-0.62),(-1.85,-0.64),(-2.12,-0.55)],g['trim']); seam_top(body,[(-1.55,0.62),(-1.85,0.64),(-2.12,0.55)],g['trim'])
    seam_top(body,[(-2.12,-0.55),(-2.14,0.0),(-2.12,0.55)],g['trim'])
    # chrome belt strip under the side glass
    for sy in (1,-1):
        P=[Vector((x*s,sy*(car_w(x)-0.040)*s,GZ+(car_top(x)-0.004)*s)) for x in car_xs(-1.06,0.76,30,False)]
        objs.append(sweep(P,0.007*s,0,8,False,"beltch",(g['chrome'],None)))
    # ---- front: headlights with DRL strip, grille, intake, badge, plate
    for sy in (1,-1):
        # slim headlight sunk into the corner: projected onto the body so it follows the surface
        p_,n_=surf_pt(body,Vector((3.0*s,sy*0.60*s,GZ+0.70*s)),Vector((-1,0,0)))
        hl=(p_-n_*0.005*s) if p_ else Vector((2.02*s,sy*0.60*s,GZ+0.70*s))
        sph(hl,0.17*s,g['trim'],(0.42,1.15,0.30),32); hb=bpy.context.object; hb.rotation_euler=(0,0.30,-sy*0.55); objs.append(hb)
        sph(hl+Vector((0.012*s,0,0.0)),0.17*s,g['head'],(0.42,1.15,0.30),32); hlc=bpy.context.object; hlc.rotation_euler=hb.rotation_euler; objs.append(hlc)
        for j,dy in enumerate((-0.07,0.05)):
            sph(hl+Vector((0.0,sy*dy*s,0.005*s)),0.040*s,g['chrome'],(0.6,1,1),20)
            sph(hl+Vector((0.028*s,sy*dy*s,0.005*s)),0.024*s,simple("projlens",(0.9,0.95,1.0),0.02,0.0,emit=(0.9,0.95,1.0),es=0.6),(0.5,1,1),16)
        P=[hl+Vector(((0.045-0.12*abs(t))*s,sy*t*s,(-0.040+0.02*t)*s)) for t in (-0.15,-0.08,0.0,0.08,0.14)]
        objs.append(sweep(P,0.007*s,0,8,False,"drl",(g['drl'],None)))
        fl=Vector((2.19*s,sy*0.55*s,GZ+0.33*s)); sph(fl,0.055*s,g['trim'],(0.4,1.6,0.6),16)
    gr=box("grille",(2.17*s,0,GZ+0.53*s),(0.10*s,0.92*s,0.14*s),g['grille'],0.04*s); objs.append(gr)
    for k in range(-7,8):
        objs.append(box("grbar",(2.22*s,k*0.06*s,GZ+0.53*s),(0.02*s,0.012*s,0.12*s),g['trim'],0.0))
    objs.append(box("intake",(2.20*s,0,GZ+0.30*s),(0.08*s,1.10*s,0.13*s),g['grille'],0.04*s))
    sph(Vector((2.235*s,0,GZ+0.54*s)),0.05*s,g['chrome'],(0.25,1.2,0.8),24)
    objs+=plate_digits(Vector((2.265*s,0,GZ+0.40*s)),Vector((1,0,0)),"12-345-67",g,s)
    # ---- rear: tail lights, third brake light, plate, reflector, exhaust tip
    for sy in (1,-1):
        tl=Vector((-2.17*s,sy*0.64*s,GZ+0.86*s))
        sph(tl,0.17*s,g['tail'],(0.35,1.0,0.32),32); t_=bpy.context.object; t_.rotation_euler=(0,0,sy*0.5); objs.append(t_)
        sph(tl+Vector((-0.03*s,-sy*0.02*s,-0.02*s)),0.06*s,simple("revlens",(0.9,0.9,0.92),0.05,0.0,coat=1.0),(0.4,1.0,0.5),16)
        sph(Vector((-2.235*s,sy*0.62*s,GZ+0.40*s)),0.04*s,g['tail'],(0.3,1.6,0.35),12)
    objs+=plate_digits(Vector((-2.26*s,0,GZ+0.62*s)),Vector((-1,0,0)),"12-345-67",g,s)
    objs.append(sweep([Vector((-2.05*s,0.45*s,GZ+0.24*s)),Vector((-2.28*s,0.45*s,GZ+0.24*s))],0.032*s,0.026*s,20,False,"exhaust",(g['chrome'],g['trim'])))
    # roof antenna (shark fin)
    sph(Vector((-0.85*s,0,GZ+(car_top(-0.85)+0.49)*s)),0.09*s,g['paint'],(1.2,0.3,0.45),20)
    # ---- wipers parked on the windscreen base, moving with 'wipe'
    for k,piv in enumerate((Vector((0.86*s,-0.05*s,GZ+0.95*s)),Vector((0.86*s,0.55*s,GZ+0.95*s)))):
        a=math.radians(8+82*(0.5-0.5*math.cos(wipe*2*math.pi)))
        d=Vector((-0.40*math.sin(a)*0.55,-math.cos(a)*0.96,0.40*math.sin(a)*0.9)).normalized()
        tip=piv+d*0.55*s
        objs.append(sweep([piv,tip],0.009*s,0,8,False,"wiper",(g['trim'],None)))
        objs.append(sweep([piv+d*0.08*s+Vector((0,0,0.006*s)),tip+Vector((0,0,0.006*s))],0.005*s,0,6,False,"blade",(g['trim'],None)))
    # ---- wheels
    for (ax,sy) in ((WB_F,1),(WB_F,-1),(WB_R,1),(WB_R,-1)):
        objs+=wheel(Vector((ax*s,sy*TRK*s,GZ+WR*s)),g,spin=spin,side=sy)
    # dark underbody so the road shadow reads
    objs.append(box("underbody",(0,0,GZ+0.20*s),(4.0*s,1.55*s,0.06*s),g['trim'],0.02*s))
    pts={}
    if interior:
        IN=g['inner']
        objs.append(box("floor",(-0.30*s,0,GZ+0.31*s),(1.95*s,1.48*s,0.04*s),simple("carpet",(0.03,0.03,0.032),0.95,0.6,bscale=900.0),0.0))
        # dashboard: a long soft shape under the windscreen, instrument binnacle, centre screen, vents, glovebox line
        dash=loft("dash",car_xs(0.45,0.86,12,False),lambda x:[Vector((x*s,y*0.72*s,GZ+(0.70+0.30*_ss(0.45,0.67,x)-0.06*_ss(0.72,0.86,x)+0.012*math.cos(y*3))*s)) for y in [k/16-1 for k in range(33)]]+[Vector((x*s,0.72*s,GZ+0.62*s)),Vector((x*s,-0.72*s,GZ+0.62*s))],[IN])
        objs.append(dash)
        objs.append(box("binnacle",(0.57*s,0.37*s,GZ+1.00*s),(0.12*s,0.30*s,0.06*s),IN,0.03*s))
        objs.append(box("cluster",(0.515*s,0.37*s,GZ+0.955*s),(0.01*s,0.26*s,0.08*s),g['screen'],0.0))
        sc_=box("cscreen",(0.55*s,0.0,GZ+1.02*s),(0.02*s,0.19*s,0.11*s),g['screen'],0.005*s); sc_.rotation_euler=(0,-0.25,0); objs.append(sc_)
        for vy in (-0.55,-0.12,0.12,0.55):
            objs.append(box("vent",(0.475*s,vy*s,GZ+0.90*s),(0.01*s,0.12*s,0.045*s),g['trim'],0.005*s))
        objs.append(box("console",(0.05*s,0,GZ+0.48*s),(0.75*s,0.20*s,0.30*s),IN,0.05*s))
        objs.append(box("shifter",(0.22*s,0,GZ+0.68*s),(0.05*s,0.04*s,0.12*s),g['trim'],0.02*s))
        # steering wheel (driver on the left = +y), column and airbag hub
        wc=Vector((0.36*s,0.37*s,GZ+0.95*s)); tilt=math.radians(68)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.185*s,minor_radius=0.018*s,location=tuple(wc),rotation=(0,tilt,0),major_segments=64,minor_segments=12)
        put(bpy.context.object,simple("wheelleather",(0.025,0.025,0.027),0.55,0.35,bscale=700.0)); objs.append(bpy.context.object)
        hub=sph(wc+Vector((0.01*s,0,0)),0.075*s,IN,(0.45,1,1),24); bpy.context.object.rotation_euler=(0,tilt-math.pi/2,0)
        ax_=Vector((math.cos(tilt),0,-math.sin(tilt))).normalized()*-1
        for a in (math.pi/2,-math.pi/2,math.pi):
            d=Matrix.Rotation(tilt,3,'Y')@Vector((0,math.cos(a),math.sin(a)))
            objs.append(sweep([wc,wc+d*0.175*s],0.016*s,0,8,False,"wspoke",(IN,None)))
        objs.append(sweep([wc+Vector((0.03*s,0,-0.01*s)),wc+Vector((0.24*s,0,-0.10*s))],0.04*s,0,12,False,"column",(IN,None)))
        pts['wheel']=wc; pts['tilt']=tilt
        # seats: base, back, headrest (front pair), rear bench
        def seat(x,y,wdt):
            b_=box("seatbase",(x*s,y*s,GZ+0.47*s),(0.50*s,wdt*s,0.12*s),g['seat'],0.05*s); b_.rotation_euler=(0,-0.08,0)
            k_=box("seatback",((x-0.27)*s,y*s,GZ+0.80*s),(0.12*s,wdt*s,0.62*s),g['seat'],0.05*s); k_.rotation_euler=(0,-0.28,0)
            objs.extend([b_,k_])
            for dy in ((0.0,) if wdt<0.8 else (-0.38,0.0,0.38)):
                objs.append(box("headrest",((x-0.37)*s,(y+dy)*s,GZ+1.20*s),(0.09*s,0.26*s,0.17*s),g['seat'],0.04*s))
        seat(-0.22,0.37,0.52); seat(-0.22,-0.37,0.52); seat(-1.06,0.0,1.38)
        pts['seat']=Vector((-0.22*s,0.37*s,GZ+0.53*s))
        # rear-view mirror
        objs.append(box("rvmirror",(0.36*s,0,GZ+1.33*s),(0.03*s,0.24*s,0.065*s),g['trim'],0.02*s))
        objs.append(sweep([Vector((0.37*s,0,GZ+1.36*s)),Vector((0.36*s,0,GZ+1.43*s))],0.01*s,0,8,False,"rvstem",(g['trim'],None)))
        # inner door trims: armrest, handle, speaker
        for sy in (1,-1):
            for x0 in (0.15,-0.80):
                objs.append(box("armrest",(x0*s,sy*0.74*s,GZ+0.68*s),(0.40*s,0.04*s,0.04*s),IN,0.015*s))
                sph(Vector(((x0-0.05)*s,sy*0.745*s,GZ+0.45*s)),0.07*s,simple("speaker",(0.02,0.02,0.022),0.7,0.5,bscale=1500.0),(1,0.15,1),20)
    for o in objs:
        if o is not None and o.type=='MESH':
            for p in o.data.polygons: p.use_smooth=True
    for o in (body,gr):
        for p in o.data.polygons: p.use_smooth=True
    return [o for o in objs if o is not None],pts,g
