import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"lib.py")).read())
u=sm(CT)
random.seed(SCN*13+1)

# ===== shared parts =====
riceM=mat("rice",(0.93,0.91,0.84),0.45,noise=0.02,nscale=400)
riceM=mat("rice2",(0.95,0.93,0.86),0.35,trans=0.0,noise=0.03,nscale=900,coat=0.2)
riceM.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.35
riceM.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value=(0.002,0.002,0.0015)
bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1.0,location=(0,0,0)); G=bpy.context.object; G.scale=(0.38,0.38,1.0); bpy.ops.object.transform_apply(scale=True)
for p_ in G.data.polygons: p_.use_smooth=True
put(G,riceM); G.name="grain"
SRC=bpy.data.collections.new("src"); S.collection.children.link(SRC); SRC.objects.link(G); S.collection.objects.unlink(G)
bpy.context.view_layer.layer_collection.children["src"].exclude=True
GS=0.0032
def grain(p,r=None,s=1.0):
    o=G.copy(); S.collection.objects.link(o); o.location=p
    o.rotation_euler=r or (random.random()*3,random.random()*3,random.random()*3); o.scale=(GS*s,GS*s,GS*s); return o
def rice_cover(obj,n,seed=1):
    md=obj.modifiers.new("ps","PARTICLE_SYSTEM"); ps=md.particle_system; ps.seed=seed; st=ps.settings
    st.type='HAIR'; st.count=n; st.hair_length=1.0; st.emit_from='FACE'; st.distribution='RAND'; st.use_emit_random=True
    st.render_type='OBJECT'; st.instance_object=G; st.particle_size=GS; st.size_random=0.3
    st.use_advanced_hair=True; st.use_rotations=True; st.rotation_mode='NOR'; st.rotation_factor_random=1.0; st.phase_factor_random=2.0
    for k in range(2):
        md2=obj.modifiers.new("ps%d"%k,"PARTICLE_SYSTEM"); ps2=md2.particle_system; ps2.settings=st; ps2.seed=seed+k+5
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=10); DR=bpy.context.object; put(DR,water); DR.name="drop"; DR.hide_render=True
def drop(p,s,el=1.0,rot=(0,0,0)):
    o=DR.copy(); bpy.context.collection.objects.link(o); o.location=p; o.scale=(s,s,s*el); o.rotation_euler=rot; o.hide_render=False; return o
def phone(loc,rot,screen_on=0.6,icon=False):
    body=box("phone",(0,0,0),(0.075,0.16,0.008),phoneM,bw=0.009)
    parts=[box("back",(0,0,-0.0041),(0.07,0.154,0.001),glassBk,bw=0.004)]
    scm=mat("scr%d"%random.randint(0,99999),(0.01,0.01,0.015),0.05,coat=1.0,emit=(0.05,0.25,0.7),es=screen_on)
    parts.append(box("screen",(0,0,0.0041),(0.07,0.154,0.001),scm,bw=0.004))
    parts.append(box("bump",(-0.016,0.05,-0.0055),(0.034,0.036,0.003),glassBk,bw=0.006))
    for (x,y) in [(-0.024,0.058),(-0.024,0.042),(-0.008,0.05)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0068,depth=0.003,location=(x,y,-0.0075)); r=bpy.context.object; put(r,ring); parts.append(r)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0052,depth=0.0032,location=(x,y,-0.0078)); r=bpy.context.object; put(r,lens); parts.append(r)
    parts.append(box("port",(0,-0.0801,0),(0.009,0.002,0.0032),mat("portm",(0.01,0.01,0.01),0.4),bw=0.0012))
    parts.append(box("btn",(0.0378,0.02,0),(0.0016,0.018,0.003),phoneM,bw=0.0007))
    if icon:
        im=mat("icon",(1,1,1),0.3,emit=(0.9,0.95,1.0),es=4)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.012,minor_radius=0.0014,location=(0,0,0.0048)); t=bpy.context.object; put(t,im); parts.append(t)
        parts.append(box("bar",(0,0.009,0.0049),(0.003,0.014,0.001),im))
        parts.append(box("gap",(0,0.012,0.0047),(0.009,0.006,0.0006),scm))
    for p_ in parts: p_.parent=body
    body.location=loc; body.rotation_euler=rot
    return body

def toilet(TX,TY):
    lathe("toilet",[(0.0,0.0),(0.16,0.0),(0.175,0.012),(0.16,0.04),(0.125,0.12),(0.115,0.22),(0.14,0.29),(0.2,0.345),(0.255,0.385),(0.275,0.405),(0.285,0.425),(0.28,0.44),(0.262,0.447),(0.24,0.44),(0.215,0.41),(0.17,0.37),(0.12,0.335),(0.07,0.315),(0.0,0.31)],porc,(TX,TY,0),sy=1.35)
    lathe("seat",[(0.2,0.0),(0.258,0.0),(0.268,0.012),(0.258,0.024),(0.2,0.024),(0.192,0.012),(0.2,0.0)],porc,(0,0,0),sy=1.32)
    st=bpy.data.objects["seat"]; st.rotation_euler=(math.radians(-84),0,0); st.location=(TX,TY+0.3,0.45+0.3)
    for sx in (-1,1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012,depth=0.05,location=(TX+sx*0.1,TY+0.33,0.455),rotation=(0,math.radians(90),0)); put(bpy.context.object,chrome)
    bpy.ops.mesh.primitive_circle_add(vertices=96,radius=0.2,fill_type='NGON',location=(TX,TY,0.37)); w=bpy.context.object
    w.scale=(1,1.33,1); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=8); bpy.ops.object.mode_set(mode='OBJECT')
    tx=bpy.data.textures.new("rip","CLOUDS"); tx.noise_scale=0.04
    d=w.modifiers.new("d","DISPLACE"); d.texture=tx; d.strength=0.012; put(w,water)
    box("tank",(TX,TY+0.43,0.7),(0.5,0.2,0.5),porc,bw=0.045)
    box("lid",(TX,TY+0.43,0.965),(0.54,0.24,0.05),porc,bw=0.02)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025,depth=0.02,location=(TX,TY+0.43,0.995)); put(bpy.context.object,chrome)
    box("tankneck",(TX,TY+0.36,0.43),(0.3,0.12,0.06),porc,bw=0.02)

def bathroom():
    box("floor",(0,0,-0.02),(8,8,0.04),floorM)
    for i in range(-10,11):
        box("gx",(i*0.4,0,0.001),(0.012,8,0.004),grout); box("gy",(0,i*0.4,0.001),(8,0.012,0.004),grout)
    for ix in range(-8,9):
        for iz in range(0,12): box("t",(ix*0.3,1.25,0.15+iz*0.3),(0.285,0.04,0.285),tile,bw=0.012)
    box("wallbk",(0,1.28,2.0),(8,0.02,4.2),grout)
    for iy in range(-6,5):
        for iz in range(0,12): box("t",(-1.45,iy*0.3,0.15+iz*0.3),(0.04,0.285,0.285),tile,bw=0.012)
    box("wallsd",(-1.48,0,2.0),(0.02,8,4.2),grout)
    box("plate",(-1.43,0.2,0.65),(0.02,0.04,0.04),chrome,bw=0.005)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.006,depth=0.14,location=(-1.38,0.2,0.65),rotation=(math.radians(90),0,0)); put(bpy.context.object,chrome)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.055,depth=0.11,location=(-1.38,0.2,0.65),rotation=(math.radians(90),0,0)); put(bpy.context.object,mat("paper",(0.92,0.92,0.9),0.9,noise=0.3,nscale=120))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07,depth=0.38,location=(-1.2,0.95,0.19)); put(bpy.context.object,mat("bin",(0.7,0.72,0.75),0.3,metal=1.0))
    lathe("pot",[(0.0,0),(0.06,0),(0.08,0.12),(0.0,0.12)],mat("pot",(0.15,0.1,0.08),0.6),(-0.05,1.12,1.0))
    for k in range(10):
        a=k*0.63; bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05,location=(-0.05+0.05*math.cos(a),1.12+0.03*math.sin(a),1.17+0.02*(k%3)))
        l=bpy.context.object; l.scale=(1.5,0.3,0.6); l.rotation_euler=(0.3,0,a); put(l,mat("leaf",(0.05,0.25,0.08),0.5))
    box("shelf",(-0.05,1.14,0.99),(0.6,0.2,0.025),mat("wood",(0.25,0.14,0.07),0.5,noise=0.3,nscale=8),bw=0.006)
    box("mat",(-0.45,-0.25,0.008),(0.6,0.45,0.016),mat("rug",(0.03,0.06,0.1),0.95,noise=0.6,nscale=300),bw=0.008)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05,depth=0.08,location=(-1.15,0.5,0.04)); put(bpy.context.object,porc)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.008,depth=0.42,location=(-1.15,0.5,0.25)); put(bpy.context.object,chrome)

def ricebag(BX,BY,full=1.0,crater=None):
    lathe("bag",[(0.0,0.0),(0.2,0.0),(0.245,0.04),(0.265,0.18),(0.255,0.3),(0.265,0.38),(0.29,0.405),(0.305,0.395),(0.3,0.35),(0.282,0.33)],bagM,(BX,BY,0),sy=0.88)
    bg=bpy.data.objects["bag"]; ns=bpy.data.textures.new("crumple","STUCCI"); ns.noise_scale=0.07
    dd=bg.modifiers.new("d","DISPLACE"); dd.texture=ns; dd.strength=0.025
    top=0.47
    lathe("ricefill",[(0.0,top+0.03),(0.1,top+0.015),(0.18,top-0.02),(0.25,top-0.06),(0.29,0.39),(0.282,0.36),(0.0,0.36)],riceM,(BX,BY,0),sy=0.88)
    rice_cover(bpy.data.objects["ricefill"],26000)
    for i in range(700):
        a=random.random()*6.283; rr=0.33+0.4*random.random()**2
        grain((BX+rr*math.cos(a),BY+rr*math.sin(a),0.006),(math.pi/2,0,random.random()*6.28))
    return top

def studio(col=(0.02,0.05,0.1)):
    fl=mat("st",col,0.45,noise=0.08,nscale=25)
    box("fl",(0,0,-0.02),(10,10,0.04),fl)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0,depth=10,location=(0,2.0,1.0),rotation=(0,math.radians(90),0),vertices=64)
    c=bpy.context.object; put(c,fl)
    box("bw",(0,3.0,3),(10,0.04,6),fl)
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.006,0.02,0.05,1)

pcbM=mat("pcb",(0.01,0.12,0.06),0.35,noise=0.06,nscale=120,coat=0.5)
gold=mat("gold",(1.0,0.72,0.32),0.22,metal=1.0)
chipM=mat("chip",(0.025,0.025,0.03),0.45,noise=0.05,nscale=200)
canM=mat("can",(0.72,0.74,0.78),0.3,metal=1.0,noise=0.04,nscale=80)
capM=mat("cap",(0.55,0.42,0.25),0.5)
corrM=mat("corr",(0.12,0.32,0.26),0.9,noise=1.0,nscale=300)
rustM=mat("rust",(0.12,0.05,0.02),0.95,noise=1.0,nscale=250)
dustM=mat("dust",(0.92,0.9,0.85),0.95,noise=0.8,nscale=400)
glowM=mat("glow",(0.2,0.8,1.0),0.3,emit=(0.2,0.8,1.0),es=6)
def pcb(cx,cy,w=0.6,h=0.9,corr=0.0,wet=0.0,glow=0.0,dust=0.0,scars=0.0):
    box("board",(cx,cy,0.0),(w,h,0.012),pcbM,bw=0.004)
    pins=[]
    for k in range(70):
        if random.random()<0.5:
            x=cx+random.uniform(-w/2+0.02,w/2-0.02); box("tr",(x,cy,0.0062),(0.003,h*random.uniform(0.2,0.9),0.0006),gold)
        else:
            y=cy+random.uniform(-h/2+0.02,h/2-0.02); box("tr",(cx,y,0.0062),(w*random.uniform(0.2,0.9),0.003,0.0006),gold)
    chips=[(-0.12,0.2,0.16,0.16),(0.13,0.22,0.12,0.12),(-0.1,-0.1,0.1,0.18),(0.15,-0.12,0.14,0.09),(0.0,-0.33,0.2,0.07)]
    for (x,y,a,b) in chips:
        box("chip",(cx+x,cy+y,0.012),(a,b,0.014),chipM,bw=0.003)
        n=int(a/0.012)
        for i in range(n):
            for sgn in (-1,1):
                px=cx+x-a/2+0.006+i*a/n; py=cy+y+sgn*(b/2+0.006)
                box("pin",(px,py,0.0075),(0.004,0.012,0.002),gold,bw=0.0006); pins.append((px,py))
    box("can",(cx-0.13,cy+0.38,0.016),(0.25,0.1,0.022),canM,bw=0.004)
    for k in range(40):
        x=cx+random.uniform(-w/2+0.03,w/2-0.03); y=cy+random.uniform(-h/2+0.03,h/2-0.03)
        if random.random()<0.6: box("smd",(x,y,0.009),(0.012,0.006,0.006),capM,bw=0.001)
        else:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.012,depth=0.03,location=(x,y,0.021)); put(bpy.context.object,canM)
    for k in range(10):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.01,minor_radius=0.003,location=(cx+random.uniform(-w/2+0.02,w/2-0.02),cy+random.uniform(-h/2+0.02,h/2-0.02),0.0065)); put(bpy.context.object,gold)
    # water beads
    for k in range(int(60*wet)):
        x=cx+random.uniform(-w/2,w/2); y=cy+random.uniform(-h/2,h/2); s=random.uniform(0.006,0.025)
        thr=random.random()*0.8
        if SCN==3:
            y=cy-h/2+(h*0.9)*min(1,max(0,(CT-thr)*2.5))*random.uniform(0.3,1.0)
            if CT<thr: continue
            s*=min(1,(CT-thr)*4+0.3)
        drop((x,y,0.012+s*0.25),s,0.45)
    if SCN==3:
        for k in range(30):
            t=(random.random()+CT*1.5)%1.0
            drop((cx+random.uniform(-0.25,0.25),cy-h/2-0.02+t*0.06,0.02+0.03*(1-t)),0.004,1.5)
    # corrosion crust at pins
    for k in range(int(len(pins)*corr)):
        px,py=random.choice(pins); s=random.uniform(0.004,0.012)
        o=drop((px+random.gauss(0,0.004),py+random.gauss(0,0.004),0.009),s,0.6); o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(random.choice([corrM,corrM,rustM]))
    for k in range(int(14*scars)):
        x=cx+random.uniform(-w/2+0.03,w/2-0.03); y=cy+random.uniform(-h/2+0.03,h/2-0.03)
        for j in range(random.randint(4,9)):
            o=drop((x+random.gauss(0,0.012),y+random.gauss(0,0.012),0.0066),random.uniform(0.004,0.012),0.12)
            o.scale=(o.scale[0]*random.uniform(0.6,1.6),o.scale[1],o.scale[2]); o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(random.choice([corrM,rustM,rustM]))
    for k in range(int(18*glow)):
        if random.random()<0.5: box("gl",(cx+random.uniform(-w/2,w/2),cy,0.0068),(0.002,h*random.uniform(0.2,0.7),0.0008),glowM)
        else: box("gl",(cx,cy+random.uniform(-h/2,h/2),0.0068),(w*random.uniform(0.2,0.7),0.002,0.0008),glowM)
    for k in range(int(500*dust)):
        x=cx+random.gauss(0,0.08); y=cy-h/2+abs(random.gauss(0,0.12)); s=random.uniform(0.002,0.006)
        o=drop((x,y,0.009+random.random()*0.01),s,0.7); o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(dustM)
    return pins

def lights_main(t,k=420,rim_t=None):
    a=light('AREA',(t[0]+1.6,t[1]-1.2,t[2]+2.0),k*1.1,(1.0,0.86,0.72),2.2); aim(a,t)
    f=light('AREA',(t[0]-1.2,t[1]-1.4,t[2]+0.8),k*0.18,(0.45,0.65,1.0),1.5); aim(f,t)
    r=light('AREA',(t[0]+0.2,t[1]+1.2,t[2]+1.6),k*0.4,(0.3,0.55,1.0),0.8); aim(r,rim_t or t)

TX,TY=-0.4,0.5
BX,BY=0.32,0.18
if SCN==1:  # phone comes out of the toilet
    bathroom(); toilet(TX,TY); ricebag(BX,BY)
    P=Vector((TX,TY-0.02,0.38)).lerp(Vector((TX+0.12,TY-0.12,0.78)),u)
    ph=phone(P,(math.radians(-60+30*u),math.radians(15),math.radians(20+25*u)))
    bot=P+Vector((0,0,-0.05))
    for i in range(80):
        t=random.random(); pos=bot.lerp(Vector((TX+random.uniform(-0.04,0.04),TY-0.02+random.uniform(-0.04,0.04),0.375)),t**0.8)
        pos+=Vector((random.gauss(0,0.02*t),random.gauss(0,0.02*t),0)); s=random.uniform(0.003,0.009); drop(pos,s,random.uniform(1.4,3.0))
    for i in range(45): s=random.uniform(0.0015,0.005); drop(P+Vector((random.gauss(0,0.06),random.gauss(0,0.04),random.gauss(0,0.05))),s,1.6)
    for i in range(28):
        a=i/28*6.283; r=0.06+random.random()*0.02; h=random.uniform(0.02,0.08)
        drop((TX+r*math.cos(a),TY-0.02+1.3*r*math.sin(a),0.375+h/2),0.005,h/0.01,(math.sin(a)*0.5,-math.cos(a)*0.5,0))
    lights_main(Vector((TX,TY,0.6)),420,P)
    sp=light('SPOT',(TX+0.3,TY-0.9,2.0),220,(0.85,0.92,1.0)); aim(sp,P); sp.data.spot_size=math.radians(25); sp.data.spot_blend=0.8
    CL=Vector((-0.12+0.04*u,0.02,0.66+0.06*u)); tg=P*0.8+Vector((BX,BY,0.4))*0.2
    camera(CL,tg,lens=24,fstop=2.6,focus=(P-CL).length)
elif SCN==2:  # lands in rice
    bathroom(); toilet(TX,TY)
    top=ricebag(BX,BY,crater=(BX,BY,0.06))
    P=Vector((BX,BY,top+0.045-0.03*u))
    phone(P,(math.radians(-25),math.radians(10),math.radians(35)))
    for i in range(600):
        a=random.random()*6.283; r=random.uniform(0.04,0.16); h=random.uniform(0.0,0.25)*(1-u*0.5)
        grain((BX+r*math.cos(a),BY+r*math.sin(a),top+h))
    for i in range(30): drop(P+Vector((random.gauss(0,0.08),random.gauss(0,0.06),random.uniform(0,0.12))),random.uniform(0.002,0.006),1.5)
    lights_main(Vector((BX,BY,0.45)),380)
    CL=Vector((BX-0.16+0.06*u,BY-0.3,0.66-0.04*u)); camera(CL,Vector((BX,BY,0.47)),lens=32,fstop=2.2)
else:
    studio()
    if SCN in (3,5,10):
        pcb(0,0,corr={3:0.45,5:1.6,10:0.9}[SCN],wet={3:1.0,5:0.8,10:0.0}[SCN],glow={3:0,5:1,10:0}[SCN],scars={3:0,5:0,10:1.2}[SCN])
        box("frame",(0,0,-0.012),(0.68,0.98,0.012),phoneM,bw=0.01)
        for k in range(40): grain((random.uniform(-1,1),random.uniform(-0.9,-0.55),0.006),(math.pi/2,0,random.random()*6))
        t=Vector((0,0.05,0))
        lights_main(t,260)
        if SCN==3: camera(Vector((-0.25+0.18*u,-0.42,0.26-0.04*u)),Vector((-0.08,0.12,0.0)),lens=40,fstop=2.0)
        if SCN==5: camera(Vector((0.3-0.2*u,-0.38,0.3)),Vector((0.05,0.1,0)),lens=38,fstop=2.2)
        if SCN==10: camera(Vector((0.0,-0.5-0.4*u,0.45+0.35*u)),Vector((0,0.05,0)),lens=34,fstop=4.0)
    elif SCN==4:  # rice vs air
        lathe("bowlL",[(0.0,0.0),(0.12,0.0),(0.2,0.08),(0.22,0.12),(0.21,0.125),(0.0,0.03)],porc,(-0.16,0,0))
        lathe("riceL",[(0.0,0.13),(0.12,0.12),(0.205,0.1),(0.0,0.03)],riceM,(-0.16,0,0))
        rice_cover(bpy.data.objects["riceL"],16000)
        phone(Vector((-0.16,0.0,0.128)),(math.radians(-12),0,math.radians(15)))
        for i in range(14): drop((-0.16+random.uniform(-0.03,0.03),random.uniform(-0.07,0.07),0.135),random.uniform(0.004,0.008),0.6)
        box("stand",(0.08,0.03,0.02),(0.12,0.12,0.04),mat("standm",(0.1,0.1,0.12),0.4),bw=0.01)
        phone(Vector((0.08,0.0,0.11)),(math.radians(70),0,math.radians(-10)))
        for i in range(30):
            z=0.08+random.random()*0.35; x=0.08+math.sin(z*25+i)*0.03+random.gauss(0,0.01)
            drop((x,0.01,z),0.003*(1-z/0.5)+0.001,1.0)
        lights_main(Vector((0,0,0.1)),260)
        camera(Vector((-0.03+0.04*u,-0.5,0.2)),Vector((-0.03,0,0.1)),lens=24,fstop=3.0)
    elif SCN==6:  # rice dust into port
        pcb(0,0.42,dust=1.0,wet=0.6)
        box("frameB",(0,-0.035,0.004),(0.3,0.04,0.03),phoneM,bw=0.008)
        box("usbc",(0,-0.035,0.008),(0.09,0.045,0.032),mat("usbm",(0.02,0.02,0.02),0.3),bw=0.014)
        box("usbin",(0,-0.03,0.008),(0.05,0.05,0.006),gold,bw=0.002)
        for i in range(2500):
            t=random.random(); y=-0.4+0.38*t; s=random.uniform(0.0004,0.0014)
            o=drop((random.gauss(0,0.03*(1-t)+0.01),y,0.01+random.gauss(0,0.015*(1-t))),s,0.8)
            o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(dustM)
        for i in range(40): grain((random.uniform(-0.4,0.4),random.uniform(-0.55,-0.25),0.006),(math.pi/2,0,random.random()*6),s=2)
        lights_main(Vector((0,0,0)),240)
        camera(Vector((0.03-0.03*u,-0.17,0.085)),Vector((0,-0.03,0.012)),lens=30,fstop=3.2)
    elif SCN==7:  # out of rice, switch off
        ricebag(0.0,0.35)
        P=Vector((0.0,0.1,0.55+0.05*u))
        phone(P,(math.radians(80),0,math.radians(-8)),screen_on=0.9,icon=True)
        for i in range(200): grain(P+Vector((random.gauss(0,0.03),random.gauss(0,0.01),-random.uniform(0.05,0.5))))
        lights_main(P,260)
        camera(Vector((0.08-0.05*u,-0.45,0.58)),P,lens=40,fstop=2.4)
    elif SCN==8:  # port down, gentle tap, drops fall onto towel
        box("towel",(0,0,0.01),(0.6,0.4,0.02),mat("towel",(0.75,0.78,0.82),0.95,noise=1.2,nscale=500),bw=0.008)
        box("book",(0,0.05,0.04),(0.22,0.06,0.06),mat("bk",(0.35,0.12,0.08),0.6),bw=0.006)
        tilt=math.radians(12+8*math.sin(u*12))
        P=Vector((0.0,0.0,0.02+0.08*math.cos(tilt)+0.004))
        ph=phone(P,(math.radians(90)-tilt,0,0),screen_on=0.0)
        for i in range(22):
            z=0.022+random.random()*0.05; drop((random.gauss(0,0.004),-0.012+random.gauss(0,0.003),z),random.uniform(0.002,0.004),1.6)
        for i in range(14): drop((random.gauss(0,0.05),-0.01+random.gauss(0,0.04),0.021),random.uniform(0.004,0.011),0.3)
        lights_main(P,260)
        camera(Vector((0.12,-0.3,0.1)),Vector((0,0,0.06)),lens=35,fstop=2.8)
    elif SCN==9:  # by a fan
        box("standB",(0,0.0,0.02),(0.14,0.12,0.04),mat("standm",(0.1,0.1,0.12),0.4),bw=0.01)
        phone(Vector((0,0.0,0.11)),(math.radians(75),0,0),screen_on=0.0)
        FX,FY=0.3,0.08
        fanM=mat("fan",(0.85,0.88,0.9),0.35,coat=0.4)
        lathe("fbase",[(0,0),(0.12,0),(0.13,0.02),(0.1,0.04),(0,0.04)],fanM,(FX,FY,0))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.015,depth=0.25,location=(FX,FY,0.16)); put(bpy.context.object,fanM)
        hub=Vector((FX,FY,0.32))
        for rr in (0.05,0.1,0.15):
            bpy.ops.mesh.primitive_torus_add(major_radius=rr,minor_radius=0.003,location=hub,rotation=(0,math.radians(90),0)); put(bpy.context.object,chrome)
        for k in range(16):
            a=k/16*6.283
            bpy.ops.mesh.primitive_cylinder_add(radius=0.0025,depth=0.3,location=hub,rotation=(a,0,0)); o=bpy.context.object; o.rotation_euler=(a,math.radians(90)*0,0); o.rotation_euler=(0,0,0)
            o.rotation_mode='XYZ'; o.rotation_euler=(a,0,0); o.location=hub; put(o,chrome)
        for k in range(4):
            a=k/4*6.283+u*3
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065,location=(FX,FY+0.06*math.cos(a),0.32+0.06*math.sin(a))); b=bpy.context.object; b.scale=(0.12,1,0.45); b.rotation_euler=(a,0.4,0); put(b,mat("blade",(0.3,0.75,0.8),0.3,trans=0.3))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.03,depth=0.08,location=(FX+0.04,FY,0.32),rotation=(0,math.radians(90),0)); put(bpy.context.object,fanM)
        for i in range(40):
            z=0.12+random.random()*0.15; x=random.uniform(0.05,0.32)
            drop((x,random.gauss(0,0.04),z),0.0015,1.0).scale=(0.02,0.0012,0.0012)
        lights_main(Vector((0.2,0,0.15)),260)
        camera(Vector((0.02+0.05*u,-0.56,0.25)),Vector((0.14,0.04,0.18)),lens=24,fstop=3.0)
    deco=[(-0.7,0.4),(0.7,0.5),(-0.6,-0.3)]
    for (x,y) in deco[:2]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.04,depth=0.12,location=(x,y,0.06)); put(bpy.context.object,mat("deco",(0.12,0.3,0.6),0.3,coat=0.6))
S.view_settings.exposure=-1.8
S.cycles.max_bounces=8
bpy.ops.render.render(write_still=True)
print("ok",OUT)
