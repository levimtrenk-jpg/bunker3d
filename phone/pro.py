# Round 4 (Levi 21.12): real materials, a real phone, cloth that behaves like cloth, an Israeli window view,
# a real pouch cell and a cut through it with particles, the Red Line carriage with different people.
# exec'd by pfilm.py after its own definitions: the functions here replace the older ones of the same name.
GLOSS_OK=GLOSS_OK+("pro",)
TMPD=os.environ.get("TMPD","/tmp")
def _coord(nt,coord="Object",scale=(1,1,1),rot=(0,0,0)):
    tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=scale; mp.inputs["Rotation"].default_value=rot
    L(nt,tc.outputs[coord],mp.inputs["Vector"]); return mp.outputs["Vector"]
def _noise(nt,v,scale,detail=8.0,rough=0.6,dist=0.0):
    n=N(nt,"ShaderNodeTexNoise",Scale=scale,Detail=detail,Roughness=rough,Distortion=dist); L(nt,v,n.inputs["Vector"]); return n
def _mix(nt,fac,a,b,blend='MIX'):
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type=blend)
    if isinstance(fac,(int,float)): mx.inputs[0].default_value=fac
    else: L(nt,fac,mx.inputs[0])
    for sock,val in ((mx.inputs[6],a),(mx.inputs[7],b)):
        if isinstance(val,tuple): sock.default_value=(*val[:3],1)
        else: L(nt,val,sock)
    return mx.outputs[2]
def _bump(nt,b,h,strength,dist):
    bm=N(nt,"ShaderNodeBump",Strength=strength,Distance=dist); L(nt,h,bm.inputs["Height"])
    if b.inputs["Normal"].is_linked: L(nt,b.inputs["Normal"].links[0].from_socket,bm.inputs["Normal"])
    L(nt,bm.outputs["Normal"],b.inputs["Normal"]); return bm
def _rough(nt,b,src,r0,r1):
    mr=N(nt,"ShaderNodeMapRange"); mr.inputs["To Min"].default_value=r0; mr.inputs["To Max"].default_value=r1
    L(nt,src,mr.inputs["Value"]); L(nt,mr.outputs["Result"],b.inputs["Roughness"])

def pro_fabric(name,c1,c2,scale=90.0,sheen=0.7,rough=0.88,weave=0.35,stripes=None,coord="Object",knit=False):
    """cotton/linen: a woven thread pattern you can see up close, uneven dye, soft sheen, fuzz; stripes=(colour,period,width)"""
    m,nt,b=NM("pro_"+name); v=_coord(nt,coord)
    wx=N(nt,"ShaderNodeTexWave",Scale=scale,Distortion=1.2,Detail=2.0); wx.bands_direction='X'; L(nt,v,wx.inputs["Vector"])
    wy=N(nt,"ShaderNodeTexWave",Scale=scale,Distortion=1.2,Detail=2.0); wy.bands_direction='Y'; L(nt,v,wy.inputs["Vector"])
    if knit: wy.wave_profile='SAW'
    h=math_(nt,'MULTIPLY',wx.outputs["Fac"],wy.outputs["Fac"])
    big=_noise(nt,v,1.6,6.0,0.55); mid=_noise(nt,v,9.0,8.0,0.6)
    col=_mix(nt,big.outputs["Fac"],c1,c2)
    col=_mix(nt,0.35,col,_mix(nt,mid.outputs["Fac"],(0.86,0.86,0.86),(1.08,1.08,1.08)),'MULTIPLY')
    col=_mix(nt,0.25,col,_mix(nt,h,(0.82,0.82,0.82),(1.06,1.06,1.06)),'MULTIPLY')
    if stripes:
        sc_,per,wd=stripes; sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,v,sx.inputs[0])
        st=math_(nt,'FLOORED_MODULO',math_(nt,'MULTIPLY',sx.outputs["X"],vb=1.0/per),vb=1.0)
        msk=math_(nt,'LESS_THAN',st,vb=wd); col=_mix(nt,msk,col,sc_)
    L(nt,col,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=rough
    b.inputs["Sheen Weight"].default_value=sheen; b.inputs["Sheen Roughness"].default_value=0.45; b.inputs["Specular IOR Level"].default_value=0.25
    fz=_noise(nt,v,scale*4.0,4.0,0.7)
    _bump(nt,b,math_(nt,'ADD',math_(nt,'MULTIPLY',h,vb=1.0),math_(nt,'MULTIPLY',fz.outputs["Fac"],vb=0.4)),weave,0.004)
    return m
def pro_plaster(name,col,dirt=0.08):
    """painted plaster: orange-peel roller texture, faint patches, a little grime near the floor"""
    m,nt,b=NM("pro_"+name); v=_coord(nt,"Object")
    big=_noise(nt,v,0.18,6.0,0.6); pe=_noise(nt,v,26.0,3.0,0.5); fine=_noise(nt,v,140.0,2.0,0.5)
    c=_mix(nt,big.outputs["Fac"],tuple(x*0.93 for x in col),tuple(min(1,x*1.03) for x in col))
    sx=N(nt,"ShaderNodeSeparateXYZ"); L(nt,v,sx.inputs[0])
    low=N(nt,"ShaderNodeMapRange"); low.inputs["From Min"].default_value=1.6; low.inputs["From Max"].default_value=0.0; L(nt,sx.outputs["Z"],low.inputs["Value"])
    c=_mix(nt,math_(nt,'MULTIPLY',low.outputs["Result"],vb=dirt*4),c,(0.40,0.37,0.33),'MULTIPLY')
    L(nt,c,b.inputs["Base Color"]); _rough(nt,b,pe.outputs["Fac"],0.78,0.95); b.inputs["Specular IOR Level"].default_value=0.3
    _bump(nt,b,math_(nt,'ADD',pe.outputs["Fac"],math_(nt,'MULTIPLY',fine.outputs["Fac"],vb=0.5)),0.25,0.01)
    return m
def pro_tiles(name,c1,c2,size=3.0,grout=(0.42,0.40,0.37),gw=0.012,rough=(0.22,0.4)):
    """Israeli porcelain floor tiles: 60x60 cm, each tile a slightly different shade with a stone-like speckle, recessed grout"""
    m,nt,b=NM("pro_"+name); v=_coord(nt,"Object")
    br=N(nt,"ShaderNodeTexBrick"); br.offset=0.0; br.squash=1.0
    br.inputs["Scale"].default_value=1.0/size; br.inputs["Mortar Size"].default_value=gw; br.inputs["Mortar Smooth"].default_value=0.2
    br.inputs["Brick Width"].default_value=1.0; br.inputs["Row Height"].default_value=1.0; br.inputs["Bias"].default_value=0.0
    br.inputs["Color1"].default_value=(*c1,1); br.inputs["Color2"].default_value=(*c2,1); br.inputs["Mortar"].default_value=(*grout,1); L(nt,v,br.inputs["Vector"])
    sp=_noise(nt,v,9.0,12.0,0.7); vein=_noise(nt,v,1.5,10.0,0.65,dist=2.0)
    c=_mix(nt,0.5,br.outputs["Color"],_mix(nt,sp.outputs["Fac"],(0.88,0.88,0.87),(1.08,1.07,1.05)),'MULTIPLY')
    c=_mix(nt,0.3,c,_mix(nt,vein.outputs["Fac"],(0.92,0.91,0.90),(1.04,1.03,1.02)),'MULTIPLY')
    L(nt,c,b.inputs["Base Color"])
    mr=N(nt,"ShaderNodeMapRange"); mr.inputs["To Min"].default_value=0.92; mr.inputs["To Max"].default_value=rough[0]; L(nt,br.outputs["Fac"],mr.inputs["Value"])
    rr=math_(nt,'ADD',mr.outputs["Result"],math_(nt,'MULTIPLY',sp.outputs["Fac"],vb=rough[1]-rough[0]))
    L(nt,rr,b.inputs["Roughness"]); b.inputs["Specular IOR Level"].default_value=0.45
    _bump(nt,b,math_(nt,'SUBTRACT',vb=0,va=0) if False else br.outputs["Fac"],-0.6,0.02)
    return m
def pro_wood(name,c1,c2,c3,scale=1.0,rough=0.5,stretch=7.0,axis='X'):
    """sawn wood (flat-cut veneer): long fine grain lines that wander a little, darker latewood streaks, pores, soft lacquer"""
    m,nt,b=NM("pro_"+name); sc=(scale*0.6,scale*14,scale*14) if axis=='X' else (scale*14,scale*0.6,scale*14)
    v=_coord(nt,"Object",sc)
    wn=_noise(nt,_coord(nt,"Object",(scale*0.5,scale*3,scale*3) if axis=='X' else (scale*3,scale*0.5,scale*3)),1.0,4.0,0.5)
    vv=N(nt,"ShaderNodeMix",data_type='VECTOR'); vv.inputs[0].default_value=0.25; L(nt,v,vv.inputs[4]); L(nt,wn.outputs["Color"],vv.inputs[5])
    gr=N(nt,"ShaderNodeTexWave",Scale=1.4,Distortion=2.5,Detail=6.0); gr.bands_direction='Y' if axis=='X' else 'X'; gr.wave_profile='SAW'; L(nt,vv.outputs[1],gr.inputs["Vector"])
    st=_noise(nt,v,0.6,6.0,0.6)
    cr=ramp(nt,[(0.0,c2),(0.7,c3),(0.95,tuple((a+b)/2 for a,b in zip(c1,c2))),(1.0,c2)]); L(nt,gr.outputs["Fac"],cr.inputs["Fac"])
    c=_mix(nt,0.35,cr.outputs["Color"],_mix(nt,st.outputs["Fac"],(0.8,0.8,0.8),(1.08,1.08,1.08)),'MULTIPLY')
    po=_noise(nt,_coord(nt,"Object",(scale*40,scale*400,scale*400) if axis=='X' else (scale*400,scale*40,scale*400)),1.0,2.0,0.5)
    c=_mix(nt,0.2,c,_mix(nt,po.outputs["Fac"],(0.7,0.7,0.7),(1.04,1.04,1.04)),'MULTIPLY')
    L(nt,c,b.inputs["Base Color"]); _rough(nt,b,po.outputs["Fac"],rough,rough+0.15)
    b.inputs["Coat Weight"].default_value=0.12; b.inputs["Coat Roughness"].default_value=0.4
    _bump(nt,b,math_(nt,'ADD',math_(nt,'MULTIPLY',gr.outputs["Fac"],vb=0.3),po.outputs["Fac"]),0.05,0.002)
    return m
def pro_metal(name,col,rough=0.28,aniso=0.6,brush=600.0,axis='X',var=0.12):
    """brushed / blasted metal: fine directional scratches, roughness that varies, a hint of fingerprints"""
    m,nt,b=NM("pro_"+name); sc=(brush*0.02,brush,brush) if axis=='X' else (brush,brush*0.02,brush)
    v=_coord(nt,"Object",sc); br=_noise(nt,v,1.0,4.0,0.6)
    fp=_noise(nt,_coord(nt,"Object"),3.0,6.0,0.65)
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=1.0
    b.inputs["Anisotropic"].default_value=aniso
    rr=math_(nt,'ADD',math_(nt,'MULTIPLY',br.outputs["Fac"],vb=var),math_(nt,'MULTIPLY',fp.outputs["Fac"],vb=var))
    _rough(nt,b,rr,rough-0.06,rough+0.12)
    _bump(nt,b,br.outputs["Fac"],0.05,0.002); return m
def pro_paint(name,col,rough=0.55,var=0.08,bscale=60.0,bump=0.1):
    """matte paint/plastic with soft roughness variation and a fine grain (no CG flatness)"""
    m,nt,b=NM("pro_"+name); v=_coord(nt,"Object")
    a=_noise(nt,v,4.0,6.0,0.6); g=_noise(nt,v,bscale,4.0,0.6)
    L(nt,_mix(nt,a.outputs["Fac"],tuple(x*(1-var) for x in col),tuple(min(1,x*(1+var)) for x in col)),b.inputs["Base Color"])
    _rough(nt,b,a.outputs["Fac"],rough-0.06,rough+0.1); b.inputs["Specular IOR Level"].default_value=0.35
    _bump(nt,b,g.outputs["Fac"],bump,0.004); return m

# ============================ the phone ============================
PH_W,PH_H,PH_D,PH_R=0.0715*U,0.1476*U,0.00825*U,0.0105*U
def rrect(w,h,r,n=10):
    pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for k in range(n+1):
            a=math.radians(a0+90*k/n); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
def rprism(name,w,h,r,z0,z1,m,bev=0.0,seg=4,n=10):
    bm=bmesh.new(); vs=[bm.verts.new((x,y,z0)) for x,y in rrect(w,h,r,n)]; f=bm.faces.new(vs)
    ex=bmesh.ops.extrude_face_region(bm,geom=[f]); top=[e for e in ex["geom"] if isinstance(e,bmesh.types.BMVert)]
    for v_ in top: v_.co.z=z1
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me)); me.materials.append(m)
    if bev>0:
        bv=o.modifiers.new("bv","BEVEL"); bv.width=bev; bv.segments=seg; bv.limit_method='ANGLE'; bv.angle_limit=math.radians(50); bv.harden_normals=False
    for p in me.polygons: p.use_smooth=True
    o.modifiers.new("wn","WEIGHTED_NORMAL")
    return o
LEDT="Next stop: Allenby" if os.environ.get("EN") else "התחנה הבאה אלנבי"; LEDS=0.8 if os.environ.get("EN") else 1.0   # EN=1: English LED sign
def lock_screen_png(clock,pct,charging,paused,bright,path):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W_,H_=620,1280; im=Image.new('RGB',(W_,H_)); px=im.load()
    import math as _m
    for y in range(H_):              # wallpaper: deep navy to violet, soft flowing light bands (like a real lock-screen photo)
        for x in range(0,W_,2):
            u=x/W_; v=y/H_; w=0.5+0.5*_m.sin(u*3.1+v*5.2+_m.sin(v*3.0)*1.3)
            r=int((14+40*v+60*w*w*v)); g=int(16+18*v+20*w*v); b_=int(48+70*v+80*w*(1-v*0.4))
            px[x,y]=(r,g,b_);
            if x+1<W_: px[x+1,y]=(r,g,b_)
    im=im.filter(ImageFilter.GaussianBlur(6)); d=ImageDraw.Draw(im)
    fl=os.path.join(here,'..','popcorn','rubik-la.ttf'); fh=os.path.join(here,'..','popcorn','rubik-he.ttf')
    F=lambda p,s: ImageFont.truetype(p,s)
    d.rounded_rectangle((W_/2-78,30,W_/2+78,78),radius=24,fill=(0,0,0))                         # the camera pill
    EN_=os.environ.get("EN")          # EN=1: English version of the video
    day="Sunday" if EN_ else "ןושאר םוי"
    d.text((W_/2,190),day,font=F(fl if EN_ else fh,34),fill=(235,235,245),anchor="mm")
    d.text((W_/2,300),clock,font=F(fl,168),fill=(245,245,252),anchor="mm")
    col=(70,215,95) if (pct>=80 or charging) else (245,245,250)
    bx,by,bw_,bh_=W_/2-70,430,140,56
    d.rounded_rectangle((bx,by,bx+bw_,by+bh_),radius=16,outline=(235,235,240),width=5)
    d.rounded_rectangle((bx+bw_+4,by+18,bx+bw_+12,by+bh_-18),radius=3,fill=(235,235,240))
    d.rounded_rectangle((bx+9,by+9,bx+9+(bw_-18)*pct/100,by+bh_-9),radius=9,fill=col)
    d.text((W_/2,530),"%d%%"%pct,font=F(fl,58),fill=(245,245,250),anchor="mm")
    if charging:
        d.polygon([(W_/2+8,by+6),(W_/2-14,by+31),(W_/2,by+31),(W_/2-8,by+52),(W_/2+14,by+25),(W_/2,by+25)],fill=(255,255,255))
    if paused:
        for dx in (-12,8): d.rounded_rectangle((W_/2+dx,by+12,W_/2+dx+8,by+bh_-12),radius=3,fill=(255,255,255))
        d.text((W_/2,600),"Charging on hold" if EN_ else "80%-ב הנעט",font=F(fl if EN_ else fh,30),fill=(210,215,230),anchor="mm")
    for cx in (110,W_-110):          # flashlight and camera buttons, home bar
        d.ellipse((cx-44,H_-190,cx+44,H_-102),fill=(40,40,58))
    d.rounded_rectangle((W_/2-120,H_-40,W_/2+120,H_-30),radius=5,fill=(230,230,235))
    if bright<1.0: im=im.point(lambda p:int(p*max(0.15,bright)))
    im.save(path); return path
_scr_n=[0]
def screen_mat(clock,pct,charging,paused,bright):
    _scr_n[0]+=1; p=lock_screen_png(clock,pct,charging,paused,bright,os.path.join(TMPD,"lock%d.png"%_scr_n[0]))
    m,nt,b=NM("pro_screen%d"%_scr_n[0]); tc=N(nt,"ShaderNodeTexCoord"); im=N(nt,"ShaderNodeTexImage"); im.image=bpy.data.images.load(p)
    L(nt,tc.outputs["UV"],im.inputs["Vector"])
    b.inputs["Base Color"].default_value=(0.004,0.004,0.006,1); L(nt,im.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=1.6*bright
    b.inputs["Roughness"].default_value=0.02; b.inputs["Coat Weight"].default_value=1.0
    sm_=_noise(nt,_coord(nt,"Object"),6.0,6.0,0.65); _rough(nt,b,sm_.outputs["Fac"],0.04,0.16)        # faint smudges on the glass
    cr=N(nt,"ShaderNodeMapRange"); cr.inputs["To Min"].default_value=0.02; cr.inputs["To Max"].default_value=0.16; L(nt,sm_.outputs["Fac"],cr.inputs["Value"]); L(nt,cr.outputs["Result"],b.inputs["Coat Roughness"])
    return m
TI=pro_metal("titanium",(0.42,0.41,0.40),rough=0.32,aniso=0.5,brush=900.0,axis='Y')
BACKF=pro_paint("frostedback",(0.10,0.10,0.11),rough=0.38,var=0.05,bscale=900.0,bump=0.02)
GLASS_EDGE=simple("pro_glassedge",(0.01,0.01,0.012),0.03,0.0,coat=1.0)
LENSG=simple("pro_lensglass",(0.005,0.006,0.010),0.02,0.0,coat=1.0)
def phone_at(c,rot,pct=62,clock="23:40",charging=True,bright=1.0,paused=False,M=None):
    """a modern phone lying screen up (iPhone-Pro-like): flat titanium sides, rounded corners, black glass front with a real
       lock screen, frosted back glass with the camera plateau. Returns (root, screen centre, port point, port direction)."""
    root=bpy.data.objects.new("phoneroot",None); link(root); root.location=c; root.rotation_euler=(0,0,rot)
    if M is not None: root.matrix_world=M
    objs=[]
    objs.append(rprism("phframe",PH_W,PH_H,PH_R,0.0006*U,PH_D-0.0006*U,TI,0.0006*U,3))
    objs.append(rprism("phback",PH_W-0.0010*U,PH_H-0.0010*U,PH_R-0.0005*U,0.0,0.0010*U,BACKF,0.0003*U,3))
    objs.append(rprism("phfront",PH_W-0.0008*U,PH_H-0.0008*U,PH_R-0.0004*U,PH_D-0.0010*U,PH_D,GLASS_EDGE,0.0007*U,4))
    sc=rprism("phscreen",PH_W-0.0034*U,PH_H-0.0034*U,PH_R-0.0017*U,PH_D,PH_D+0.00004*U,screen_mat(clock,pct,charging,paused,bright),0.0,1)
    me=sc.data; uvl=me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv=((co.x+PH_W/2)/PH_W,(co.y+PH_H/2)/PH_H)
    objs.append(sc)
    # camera plateau on the back (seen in the hand and when the phone is lifted)
    pl=rprism("phplateau",0.034*U,0.036*U,0.009*U,-0.0012*U,0.0001*U,BACKF,0.0006*U,3); pl.location=(-PH_W/2+0.0215*U,PH_H/2-0.0225*U,0); objs.append(pl)
    for (lx,ly) in ((-0.0085,0.0095),(-0.0085,-0.0085),(0.0085,0.0005)):
        p_=Vector((-PH_W/2+0.0215*U+lx*U,PH_H/2-0.0225*U+ly*U,-0.0012*U))
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.0068*U,depth=0.0016*U,location=tuple(p_-Vector((0,0,0.0007*U)))); put(bpy.context.object,TI); objs.append(bpy.context.object)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.0052*U,depth=0.0004*U,location=tuple(p_-Vector((0,0,0.0016*U)))); put(bpy.context.object,LENSG); objs.append(bpy.context.object)
    for yy,ln in ((0.085,0.010),(0.045,0.016)):           # volume buttons + action button on the left, side button on the right
        objs.append(box("sidebtn",(-PH_W/2-0.0003*U,PH_H/2-yy*U,PH_D/2),(0.0008*U,ln*U,0.0028*U),TI,0.0003*U))
    objs.append(box("sidebtn",(PH_W/2+0.0003*U,PH_H/2-0.055*U,PH_D/2),(0.0008*U,0.018*U,0.0028*U),TI,0.0003*U))
    for sx in (-1,1):                                    # antenna lines on the frame
        for yy in (0.012,PH_H/U-0.012): objs.append(box("antline",(sx*(PH_W/2+0.00005*U),-PH_H/2+yy*U,PH_D/2),(0.0003*U,0.0012*U,PH_D*0.86),simple("pro_antenna",(0.16,0.16,0.17),0.6,0.0),0.0))
    objs.append(box("port",(0,-PH_H/2-0.00005*U,PH_D/2),(0.0090*U,0.0012*U,0.0032*U),simple("pro_portblack",(0.008,0.008,0.009),0.6,0.0),0.0012*U))
    for k in range(6):                                   # speaker and mic holes either side of the port
        for sx in (-1,1): bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=0.0006*U,depth=0.001*U,location=(sx*(0.0085+k*0.0019)*U,-PH_H/2-0.0001*U,PH_D/2),rotation=(math.pi/2,0,0)); put(bpy.context.object,simple("pro_hole",(0.0,0.0,0.0),0.9,0.0)); objs.append(bpy.context.object)
    for o in objs: o.parent=root
    bpy.context.view_layer.update(); mw=root.matrix_world
    return root,mw@Vector((0,0,PH_D)),mw@Vector((0,-PH_H/2,PH_D/2)),(mw.to_3x3()@Vector((0,-1,0))).normalized()
CABLEM=pro_paint("cablerubber",(0.86,0.86,0.84),rough=0.5,var=0.03,bscale=300.0,bump=0.05)
PLUGM=pro_paint("plugwhite",(0.88,0.88,0.86),rough=0.42,var=0.02,bscale=500.0,bump=0.02)
STEELM=pro_metal("plugsteel",(0.75,0.75,0.77),rough=0.22,aniso=0.3,brush=1500.0)
def cable(P,glow=0.0):
    """USB-C plug (steel shell in a white moulded housing with strain relief), a soft rubber cable through the control points"""
    P=[Vector(p) for p in P]; d=(P[1]-P[0]).normalized(); rz=math.atan2(d.y,d.x)-math.pi/2
    o=obox("usbshell",P[0]+d*0.0035*U,(0.0083*U,0.0075*U,0.0025*U),STEELM,0.0011*U,(0,0,rz))
    o=obox("usbplug",P[0]+d*0.0135*U,(0.0105*U,0.0130*U,0.0048*U),PLUGM,0.0020*U,(0,0,rz))
    sweep([P[0]+d*0.019*U,P[0]+d*0.030*U],0.0024*U,0,16,False,"strain",(PLUGM,None),rfun=lambda j,k: 1.0-0.25*j)
    pts=crv([P[0]+d*0.028*U]+P[1:],10)
    sweep(pts,0.0017*U,0,12,False,"cable",(CABLEM,None))
    if glow>0:
        G=simple("cableglow",(0.5,0.8,1.0),0.3,0.0,emit=(0.35,0.75,1.0),es=6.0*glow)
        n=len(pts)
        for k in range(4):
            u=((T*1.6+k/4)%1.0); i=min(n-2,int((1-u)*(n-1))); f=(1-u)*(n-1)-i
            s_=sph(pts[i].lerp(pts[i+1],f),0.0022*U,G,(1,1,1),12); s_.visible_shadow=False
    return pts
def wall_charger(c):
    """an Israeli wall socket (white, square plate) with a small white 20 W brick plugged in"""
    c=Vector(c); WP=pro_paint("socketplate",(0.90,0.90,0.88),rough=0.45,var=0.03)
    box("socketplate",tuple(c),(0.42,0.06,0.42),WP,0.03)
    box("socketring",tuple(c+Vector((0,-0.035,0))),(0.30,0.02,0.30),WP,0.12)
    o=box("charger",tuple(c+Vector((0,-0.15,0))),(0.24,0.24,0.26),PLUGM,0.05)
    box("chargerport",tuple(c+Vector((0,-0.15,-0.131))),(0.05,0.02,0.01),simple("pro_portblack2",(0.01,0.01,0.01),0.6,0.0),0.0)
    return c+Vector((0,-0.15,-0.14))

# ============================ cloth that behaves like cloth (Blender cloth simulation) ============================
def frozen_copy(objs,name="collider",decimate=0.35):
    """static copy of the evaluated (posed) meshes, joined: a collision body for the cloth (hidden in the render)"""
    dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new()
    for o in objs:
        if o.type!='MESH': continue
        ev=o.evaluated_get(dg); me=ev.to_mesh(); me.transform(o.matrix_world); bm.from_mesh(me); ev.to_mesh_clear()
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); c=link(bpy.data.objects.new(name,me))
    if decimate<1.0:
        d=c.modifiers.new("dec","DECIMATE"); d.ratio=decimate
    c.hide_render=True; return c
# per-machine cache (one render shard draws several frames, each in a new Blender): cloth results and particle meshes
import hashlib, pickle
import numpy as np
PCACHE=os.environ.get("PCACHE","/tmp/pcache"); os.makedirs(PCACHE,exist_ok=True)
def _cohash(h,ob):
    me=ob.data; co=np.empty(len(me.vertices)*3,dtype=np.float32); me.vertices.foreach_get("co",co)
    h.update(np.round(co,4).tobytes()); h.update(np.round(np.array(ob.matrix_world,dtype=np.float32),4).tobytes())
def _ckey(o,cols,params):
    h=hashlib.sha1(); _cohash(h,o)
    for c in cols: _cohash(h,c)
    h.update(repr(params).encode()); return h.hexdigest()[:20]
def bake_cloth(o,colliders,frames=45,quality=7,mass=0.4,tension=12.0,bending=2.0,dist=0.05,pins=None,pin_stiff=1.0,pressure=0.0,shrink=0.0,self_col=False,friction=8.0,keep_frame=None):
    """simulate the cloth o falling onto the colliders, then freeze the result as a plain mesh"""
    for c in colliders:
        if not any(m.type=='COLLISION' for m in c.modifiers): c.modifiers.new("col","COLLISION")
        c.collision.thickness_outer=dist; c.collision.cloth_friction=friction; c.collision.damping=0.6
    key=_ckey(o,colliders,(frames,quality,mass,tension,bending,dist,tuple(pins) if pins else None,pin_stiff,pressure,shrink,self_col,friction))
    cf=os.path.join(PCACHE,"cloth_"+key+".npy")
    if os.path.exists(cf):                       # same cloth, same bodies, same settings: the simulation gives the same result
        co=np.load(cf)
        if len(co)==len(o.data.vertices)*3:
            o.data.vertices.foreach_set("co",co); o.data.update()
            for p in o.data.polygons: p.use_smooth=True
            return o
    md=o.modifiers.new("cloth","CLOTH"); s=md.settings; s.quality=quality; s.mass=mass
    s.tension_stiffness=tension; s.compression_stiffness=tension; s.shear_stiffness=tension*0.5; s.bending_stiffness=bending
    s.air_damping=1.5; s.time_scale=1.0; s.shrink_min=shrink
    if pins is not None:
        vg=o.vertex_groups.new(name="pin"); vg.add(pins,1.0,'REPLACE'); s.vertex_group_mass="pin"; s.pin_stiffness=pin_stiff
    if pressure>0: s.use_pressure=True; s.uniform_pressure_force=pressure
    cs=md.collision_settings; cs.distance_min=dist*0.6; cs.collision_quality=3; cs.use_self_collision=self_col; cs.self_distance_min=dist*0.5
    md.point_cache.frame_start=1; md.point_cache.frame_end=frames
    f0=keep_frame if keep_frame is not None else S.frame_current
    for f in range(1,frames+1): S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev)
    o.modifiers.remove(md); old=o.data; o.data=me
    for p in me.polygons: p.use_smooth=True
    if len(me.vertices)==len(old.vertices):
        co=np.empty(len(me.vertices)*3,dtype=np.float32); me.vertices.foreach_get("co",co); np.save(cf,co)
    S.frame_set(f0); return o
def grid_obj(name,c,sx,sy,nx,ny,m,z=None,uv=True,shape=None):
    """flat grid of quads centred on c (in the XY plane), optional shape(x,y)->z offset"""
    bm=bmesh.new(); G=[]
    for i in range(nx+1):
        row=[]
        for j in range(ny+1):
            x=c[0]-sx/2+sx*i/nx; y=c[1]-sy/2+sy*j/ny; zz=c[2]+(shape(x,y) if shape else 0.0)
            row.append(bm.verts.new((x,y,zz)))
        G.append(row)
    uvl=bm.loops.layers.uv.new()
    for i in range(nx):
        for j in range(ny):
            f=bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
            for lp,(a,b_) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): lp[uvl].uv=(a/nx*sx,b_/ny*sy)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me)); me.materials.append(m)
    return o,(nx+1,ny+1)
def thicken(o,t,sub=2):
    so=o.modifiers.new("so","SOLIDIFY"); so.thickness=t; so.offset=0.0
    ss=o.modifiers.new("ss","SUBSURF"); ss.levels=sub; ss.render_levels=sub; return o

# ============================ the bedroom (Israeli flat: porcelain tiles, white plaster, aluminium window with a roller shutter) ============================
FLOORT=pro_tiles("floortile",(0.76,0.73,0.68),(0.71,0.68,0.63),size=3.0)
WALLP=pro_plaster("wallwhite",(0.80,0.79,0.76))
OAK=pro_wood("oak",(0.32,0.20,0.10),(0.50,0.34,0.19),(0.58,0.41,0.24),scale=1.0,rough=0.48)
WALNUT=pro_wood("walnut",(0.14,0.08,0.04),(0.25,0.15,0.08),(0.31,0.19,0.10),scale=1.0,rough=0.5)
ALUW=pro_paint("aluwhite",(0.86,0.86,0.84),rough=0.38,var=0.03,bscale=200.0,bump=0.04)
SHEET=pro_fabric("sheet",(0.80,0.82,0.85),(0.88,0.89,0.91),scale=160.0,sheen=0.5)
DUVET=pro_fabric("duvet",(0.30,0.42,0.56),(0.38,0.50,0.63),scale=140.0,sheen=0.8,stripes=((0.80,0.83,0.87),0.9,0.07))
PILLOWF=pro_fabric("pillow",(0.84,0.85,0.88),(0.92,0.92,0.94),scale=170.0,sheen=0.6)
CURT=pro_fabric("curtain",(0.34,0.30,0.38),(0.42,0.37,0.45),scale=110.0,sheen=0.4,rough=0.92)
RUGF=pro_fabric("rug",(0.28,0.30,0.33),(0.36,0.38,0.42),scale=60.0,sheen=0.9,rough=0.96,weave=0.9,knit=True)
MARBLE=pro_tiles("marblesill",(0.86,0.82,0.74),(0.84,0.80,0.72),size=40.0,gw=0.0,rough=(0.18,0.3))
def body_colliders(PE):
    objs=[o for o in PE.children_recursive if o.type=='MESH' and not any(k in o.name for k in ("eyelash","eyebrow","tongue","teeth","high-poly"))]
    return frozen_copy(objs,"bodycol",0.25)
def bedroom(teen="sleep",pillow=True,moon=0.0,morning=0.0,duvet='sleep',PE=None):
    rw,rh=26.0,24.0
    for o in STAGE_OBJS:
        o.hide_render=True
        if o.type=='LIGHT': o.data.energy=0.0
    bg=W.node_tree.nodes["Background"]; bg.inputs[0].default_value=(*lerp(Vector((0.004,0.006,0.014)),Vector((0.5,0.45,0.4)),morning),1); bg.inputs[1].default_value=0.3+0.7*morning
    box("roomfloor",(0,4,0.05),(rw,18,0.1),FLOORT,0.0)
    box("rug",(-1.0,3.6,0.12),(8.0,6.0,0.05),RUGF,0.04)
    hx0,hx1,hz0,hz1=WC.x-2.6,WC.x+2.6,WC.z-2.6,WC.z+2.6
    for (x0,x1,z0,z1) in ((-rw/2,hx0,0,rh),(hx1,rw/2,0,rh),(hx0,hx1,0,hz0),(hx0,hx1,hz1,rh)):
        box("backwall",((x0+x1)/2,WALLY+0.15,(z0+z1)/2),(x1-x0,0.3,z1-z0),WALLP,0.0)
    for (x0,x1,z0,z1) in ((hx0-0.6,hx0,hz0,hz1),(hx1,hx1+0.6,hz0,hz1)): pass
    box("reveal_l",(hx0+0.05,WALLY+0.9,WC.z),(0.1,1.5,5.2),WALLP,0.0); box("reveal_r",(hx1-0.05,WALLY+0.9,WC.z),(0.1,1.5,5.2),WALLP,0.0)
    box("reveal_t",(WC.x,WALLY+0.9,hz1-0.05),(5.2,1.5,0.1),WALLP,0.0)
    box("sidewall",(rw/2,4,rh/2),(0.3,18,rh),WALLP,0.0); box("leftwall",(-rw/2,4,rh/2),(0.3,18,rh),WALLP,0.0)
    box("skirting",(0,WALLY-0.03,0.25),(rw,0.06,0.5),FLOORT,0.01)
    room_props(morning)
    # outside: night sky, Israeli apartment blocks, the moon
    skyc=lerp(Vector((0.010,0.020,0.060)),Vector((0.30,0.50,0.85)),morning)
    m,nt,b_=NM("pro_sky"); tc=N(nt,"ShaderNodeTexCoord"); gr=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Generated"],gr.inputs[0])
    cr=ramp(nt,[(0.0,tuple(lerp(Vector((0.05,0.05,0.10)),Vector((1.0,0.82,0.62)),morning))),(0.25,tuple(lerp(Vector((0.03,0.04,0.09)),Vector((0.75,0.78,0.85)),morning))),(0.6,tuple(skyc))]); L(nt,gr.outputs["Z"],cr.inputs["Fac"])
    b_.inputs["Base Color"].default_value=(0,0,0,1); L(nt,cr.outputs["Color"],b_.inputs["Emission Color"]); b_.inputs["Emission Strength"].default_value=1.0+1.4*morning
    sky=box("skyplane",(WC.x,WALLY+400.0*U,60.0*U),(1400.0*U,0.05,400.0*U),m,0.0)
    city(morning)
    if morning<0.5:
        mx=lerp(WC.x-25*U,WC.x+30*U,moon); mz=(40+12*math.sin(math.pi*moon))*U; mp=Vector((mx,WALLY+380.0*U,mz))
        sph(mp,7.0*U,moon_mat(4.0),(1,0.15,1),48); bpy.context.object.rotation_euler=(0,0.4,0)
        halo(mp+Vector((0,-8*U,0)),30*U,(0.75,0.82,1.0),0.8,"moonhalo",0.45)
    israeli_window(morning)
    # bed: oak frame, upholstered headboard, mattress with a fitted sheet, duvet and pillow simulated as cloth
    bx,by=BED.x,BED.y; L_,W_=10.5,5.0; z_m=2.4
    box("bedframe",(bx,by+L_/2,0.75),(W_+0.4,L_+0.4,1.0),OAK,0.08)
    box("headboard",(bx,WALLY-0.32,3.1),(W_+0.6,0.45,4.6),pro_fabric("headboard",(0.36,0.34,0.32),(0.42,0.40,0.37),scale=70.0,sheen=0.6,weave=0.6),0.2)
    for k in range(5): box("hbseam",(bx-W_/2+0.5+k*1.0,WALLY-0.55,3.1),(0.04,0.02,4.3),simple("pro_seam",(0.22,0.21,0.20),0.9,0.0),0.0)
    for sx in (-1,1):
        for sy in (0,1): box("bedleg",(bx+sx*(W_/2),by+sy*L_,0.2),(0.35,0.35,0.4),WALNUT,0.04)
    mt=box("mattress",(bx,by+L_/2,1.8),(W_,L_,1.2),SHEET,0.0); ss=mt.modifiers.new("ss","SUBSURF"); ss.levels=2; ss.render_levels=2
    mt.scale=(1.0,1.0,1.0)
    pz=z_m+0.32
    ns=Vector((bx+W_/2+2.0,WALLY-1.3,0))
    box("nightstand",tuple(ns+Vector((0,0,1.4))),(2.4,2.2,2.8),OAK,0.05)
    box("nstop",tuple(ns+Vector((0,0,2.78))),(2.5,2.3,0.06),OAK,0.02)
    for zz,hh in ((2.05,0.85),(1.05,0.95)):
        box("drawer",tuple(ns+Vector((0,-1.10,zz))),(2.2,0.05,hh),OAK,0.02)
        box("pull",tuple(ns+Vector((0,-1.16,zz+0.1))),(0.7,0.06,0.06),pro_metal("pullbrass",(0.55,0.45,0.30),rough=0.35,aniso=0.3),0.02)
    top=ns+Vector((0,0,2.81))
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=0.16,depth=0.5,location=tuple(top+Vector((0.75,-0.55,0.25)))); put(bpy.context.object,WGLASS)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=0.145,depth=0.3,location=tuple(top+Vector((0.75,-0.55,0.16)))); put(bpy.context.object,glass_mat("water",(0.75,0.85,0.92),0.4))
    book(top+Vector((0.55,0.35,0)),0.3)
    sock=wall_charger(Vector((ns.x+1.75,WALLY-0.03,1.0)))
    R=dict(top=top,ns=ns,bed=BED,zm=z_m,pz=pz,L=L_,W=W_,sock=sock,mattress=mt)
    return R
def book(c,rz=0.0):
    """a closed paperback: cover, page block with visible page edges"""
    PAGES=pro_fabric("pages",(0.86,0.83,0.76),(0.90,0.87,0.80),scale=900.0,sheen=0.0,rough=0.9,weave=0.5)
    o=obox("bookpages",c+Vector((0,0,0.06)),(0.75,1.05,0.11),PAGES,0.01,(0,0,rz))
    o=obox("bookcover",c+Vector((0,0,0.006)),(0.78,1.08,0.012),pro_paint("bookcover",(0.55,0.12,0.08),rough=0.5),0.004,(0,0,rz))
    o=obox("bookcover2",c+Vector((0,0,0.122)),(0.78,1.08,0.012),pro_paint("bookcover",(0.55,0.12,0.08),rough=0.5),0.004,(0,0,rz))
def duvet_on(R,PE=None,mode='sleep'):
    """the duvet: a real cloth dropped over the sleeper and the mattress; or pushed back to the foot of the bed in the morning"""
    bx,by=R['bed'].x,R['bed'].y; L_,W_=R['L'],R['W']; zt=R['zm']+0.0
    cols=[R['mattress']]
    if PE is not None: cols.append(body_colliders(PE))
    if mode=='sleep':
        y0,y1=by-0.3,by+L_-2.6
        o,(nx,ny)=grid_obj("duvet",(bx,(y0+y1)/2,zt+2.6),W_+1.6,y1-y0,56,64,DUVET)
        bake_cloth(o,cols,frames=55,mass=0.6,tension=10.0,bending=1.2,dist=0.07,friction=12.0)
    else:     # morning: thrown back, bunched up at the foot of the bed
        y0,y1=by-0.2,by+L_-2.8
        o,(nx,ny)=grid_obj("duvet",(bx,(y0+y1)/2,zt+0.6),W_+1.6,y1-y0,56,64,DUVET,shape=lambda x,y: 0.9*max(0,(by+4.5-y))**1.4*0.0+0.6*math.sin((y-by)*1.6)*max(0,(y-by-4)/4) )
        bake_cloth(o,cols,frames=45,mass=0.6,tension=10.0,bending=1.2,dist=0.07,friction=12.0,shrink=0.0)
    thicken(o,0.16,1)
    for c in cols[1:]: c.hide_viewport=False
    return o
def pillow_cloth(c,sx=3.3,sy=1.7,sz=0.55,cols=(),rz=0.0):
    """a pillow: a closed cloth bag inflated with pressure that settles on the mattress (real creases at the seams)"""
    bpy.ops.mesh.primitive_cube_add(location=tuple(c+Vector((0,0,0.5))),rotation=(0,0,rz)); o=bpy.context.object; o.name="pillow"
    o.scale=(sx/2,sy/2,sz/2); bpy.ops.object.transform_apply(scale=True,rotation=True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=14); bpy.ops.object.mode_set(mode='OBJECT')
    put(o,PILLOWF)
    bake_cloth(o,list(cols),frames=30,quality=6,mass=0.3,tension=15.0,bending=0.5,dist=0.04,pressure=2.2,friction=10.0)
    ss=o.modifiers.new("ss","SUBSURF"); ss.levels=1; ss.render_levels=2
    return o
def curtains():
    """two curtains hanging from the rod in real folds (gathered at the top, simulated hanging)"""
    for sx in (-1,1):
        x0=WC.x+sx*2.7; w=1.7; nx,nz=26,34; H=WC.z+3.3-0.4
        bm=bmesh.new(); G=[]
        for i in range(nx+1):
            row=[]
            for j in range(nz+1):
                u=i/nx; v=j/nz
                row.append(bm.verts.new((x0+sx*w*u,WALLY-0.55+(0.12+0.06*math.sin(u*7.3))*math.sin(u*math.pi*9+0.6*math.sin(u*13)),0.5+v*(H-0.5))))
            G.append(row)
        for i in range(nx):
            for j in range(nz): bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
        me=bpy.data.meshes.new("curtain"); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new("curtain",me)); me.materials.append(CURT)
        pins=[i*(nz+1)+nz for i in range(nx+1)]
        wallc=box("curtwall",(WC.x,WALLY-0.2,8),(14,0.1,16),WALLP,0.0); wallc.hide_render=True
        flo=box("curtfloor",(WC.x,4,0.12),(14,18,0.1),WALLP,0.0); flo.hide_render=True
        bake_cloth(o,[wallc,flo],frames=40,quality=5,mass=0.25,tension=15.0,bending=0.3,dist=0.03,pins=pins)
        thicken(o,0.03,1)
    box("curtainrod",(WC.x,WALLY-0.55,WC.z+3.35),(9.5,0.08,0.08),pro_metal("rod",(0.15,0.15,0.16),rough=0.4),0.03)
def israeli_window(morning=0.0):
    """aluminium sliding window (two glass sashes + a mosquito-net sash), the roller shutter (trisol) half down from the top,
       a marble sill, a split air conditioner on the wall"""
    FR=ALUW; z0,z1=WC.z-2.6,WC.z+2.6
    for (dx,dz,sx,sz) in ((0,2.5,5.2,0.2),(0,-2.5,5.2,0.2),(-2.5,0,0.2,5.2),(2.5,0,0.2,5.2)):
        box("wframe",tuple(WC+Vector((dx,0.45,dz))),(sx,0.5,sz),FR,0.03)
    for k,(cx,yy) in enumerate(((WC.x-1.2,WALLY+0.35),(WC.x+1.2,WALLY+0.55))):
        for (dx,dz,ax,az) in ((0,2.3,2.5,0.18),(0,-2.3,2.5,0.18),(-1.16,0,0.18,4.8),(1.16,0,0.18,4.8)):
            box("sash",(cx+dx,yy,WC.z+dz),(ax,0.10,az),FR,0.02)
        box("pane",(cx,yy,WC.z),(2.2,0.02,4.45),WGLASS,0.0)
    NET=net_mat(); box("netsash",(WC.x+1.05,WALLY+0.75,WC.z),(2.3,0.01,4.6),NET,0.0)
    for (dx,dz,ax,az) in ((0,2.3,2.4,0.1),(0,-2.3,2.4,0.1),(-1.15,0,0.1,4.7),(1.15,0,0.1,4.7)): box("netframe",(WC.x+1.05+dx,WALLY+0.76,WC.z+dz),(ax,0.04,az),simple("pro_netframe",(0.55,0.55,0.55),0.5,0.0,metal=0.6),0.01)
    box("handle",(WC.x-0.05,WALLY+0.25,WC.z),(0.06,0.10,0.5),pro_metal("handle",(0.7,0.7,0.72),rough=0.3),0.02)
    # roller shutter: slats seen behind the glass, lowered about a quarter
    SL=pro_paint("shutterslat",(0.78,0.74,0.66),rough=0.5,var=0.05)
    zl=z1-0.25-1.3*(1-morning*0.8)
    z=z1-0.15
    while z>zl:
        box("slat",(WC.x,WALLY+1.0,z),(5.1,0.06,0.17),SL,0.02); box("slatgap",(WC.x,WALLY+1.02,z-0.095),(5.1,0.04,0.02),simple("pro_slatgap",(0.05,0.05,0.05),0.8,0.0),0.0); z-=0.19
    box("slatbottom",(WC.x,WALLY+1.0,zl-0.05),(5.1,0.1,0.1),pro_metal("slatbar",(0.5,0.48,0.45),rough=0.4),0.02)
    box("shutterguide_l",(WC.x-2.55,WALLY+1.0,WC.z),(0.1,0.14,5.2),FR,0.01); box("shutterguide_r",(WC.x+2.55,WALLY+1.0,WC.z),(0.1,0.14,5.2),FR,0.01)
    box("shutterstrap",(WC.x+3.2,WALLY-0.06,WC.z-0.2),(0.12,0.02,4.0),pro_fabric("strap",(0.62,0.58,0.50),(0.66,0.62,0.54),scale=300.0),0.0)
    box("strapbox",(WC.x+3.2,WALLY-0.08,WC.z-2.6),(0.3,0.08,0.45),ALUW,0.04)
    box("wsill",tuple(WC+Vector((0,-0.15,-2.66))),(5.8,0.7,0.12),MARBLE,0.02)
    # split air conditioner above the bed, its little green standby light
    AC=pro_paint("acwhite",(0.88,0.88,0.86),rough=0.4,var=0.02)
    box("ac",(-4.6,WALLY-0.55,12.8),(5.0,1.0,1.5),AC,0.25)
    box("acvent",(-4.6,WALLY-1.06,12.3),(4.6,0.04,0.2),simple("pro_acvent",(0.25,0.25,0.26),0.6,0.0),0.02)
    for k in range(14): box("acfin",(-6.6+k*0.31,WALLY-1.04,12.26),(0.03,0.08,0.18),AC,0.0)
    sph(Vector((-2.6,WALLY-1.06,12.75)),0.035,simple("acled",(0.2,1,0.4),0.3,0.0,emit=(0.2,1.0,0.4),es=8.0),(1,0.4,1),10)
    curtains()
def net_mat():
    m,nt,b=NM("pro_net"); v=_coord(nt,"Object"); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
    wx=N(nt,"ShaderNodeTexWave",Scale=220.0); wx.bands_direction='X'; L(nt,v,wx.inputs["Vector"])
    wz=N(nt,"ShaderNodeTexWave",Scale=220.0); wz.bands_direction='Z'; L(nt,v,wz.inputs["Vector"])
    mx=math_(nt,'MAXIMUM',wx.outputs["Fac"],wz.outputs["Fac"]); th=math_(nt,'GREATER_THAN',mx,vb=0.86)
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ms=nt.nodes.new('ShaderNodeMixShader')
    b.inputs["Base Color"].default_value=(0.12,0.12,0.12,1); b.inputs["Roughness"].default_value=0.7
    L(nt,math_(nt,'MULTIPLY',th,vb=0.55),ms.inputs[0]); L(nt,tr.outputs[0],ms.inputs[1]); L(nt,b.outputs[0],ms.inputs[2]); L(nt,ms.outputs[0],out.inputs['Surface'])
    return m
def room_props(morning=0.0):
    """lived in: framed print, shelf with real books and a plant, light switch, slippers, a school bag"""
    rng=random.Random(7)
    box("posterframe",(-5.2,WALLY-0.04,8.6),(3.0,0.08,4.0),pro_paint("frame",(0.05,0.05,0.05),rough=0.5),0.03)
    box("passepartout",(-5.2,WALLY-0.09,8.6),(2.75,0.01,3.75),pro_paint("passe",(0.88,0.86,0.82),rough=0.9),0.0)
    PO=nmat("pro_posterart",[(0.2,(0.06,0.12,0.25)),(0.5,(0.55,0.26,0.14)),(0.8,(0.92,0.74,0.40))],scale=1.3,detail=4.0,rough=0.7,bump=0.0)
    box("poster",(-5.2,WALLY-0.10,8.6),(2.3,0.01,3.2),PO,0.0)
    box("shelf",(-5.2,WALLY-0.45,5.6),(3.8,0.9,0.12),OAK,0.02)
    for sx_ in (-1.5,1.5): box("bracket",(-5.2+sx_,WALLY-0.3,5.45),(0.06,0.5,0.25),pro_metal("bracket",(0.1,0.1,0.1),rough=0.5),0.0)
    x=-6.9
    for k in range(10):
        th=rng.uniform(0.13,0.24); hh=rng.uniform(0.72,1.02)
        col=rng.choice(((0.45,0.10,0.08),(0.10,0.22,0.40),(0.80,0.66,0.30),(0.15,0.33,0.20),(0.78,0.76,0.70),(0.20,0.20,0.22)))
        tilt=0.22 if k==9 else 0.0
        obox("bookspine",(x+th/2,WALLY-0.45,5.66+hh/2),(th,0.62,hh),pro_paint("spine%d"%k,col,rough=0.6,var=0.06),0.015,(0,tilt,0))
        obox("bookpage",(x+th/2,WALLY-0.75,5.66+hh/2),(th*0.8,0.02,hh*0.94),pro_paint("pageedge",(0.85,0.82,0.74),rough=0.9),0.0,(0,tilt,0))
        x+=th+0.012
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.22,depth=0.36,location=(-3.9,WALLY-0.45,5.84)); put(bpy.context.object,pro_paint("potclay",(0.55,0.28,0.16),rough=0.85))
    LEAF=simple("pro_leaf",(0.07,0.22,0.06),0.55,0.0)
    for k in range(14):
        a=k*2.4; ln=0.5+0.2*rng.random()
        P=[Vector((-3.9,WALLY-0.45,6.0)),Vector((-3.9+0.25*math.cos(a)*ln,WALLY-0.45+0.2*math.sin(a)*ln,6.25+0.25*ln)),Vector((-3.9+0.5*math.cos(a)*ln,WALLY-0.45+0.4*math.sin(a)*ln,6.15+0.3*ln))]
        sweep(P,0.06,0,6,False,"leaf",(LEAF,None),rfun=lambda j,k_: [0.3,1.0,0.25][min(j,2)])
    box("switch",(-3.0,WALLY-0.03,6.2),(0.36,0.05,0.36),pro_paint("switch",(0.9,0.9,0.88),rough=0.45),0.04)
    box("switchkey",(-3.0,WALLY-0.07,6.2),(0.22,0.04,0.22),pro_paint("switch",(0.9,0.9,0.88),rough=0.45),0.03)
    SL=pro_fabric("slipper",(0.30,0.31,0.34),(0.38,0.39,0.42),scale=50.0,sheen=0.9,weave=0.8)
    for k,(x_,y_,rz) in enumerate(((3.2,2.6,0.3),(3.8,2.3,-0.2))):
        o=obox("slipper",(x_,y_,0.24),(0.55,1.3,0.22),SL,0.1,(0,0,rz)); o.modifiers.new("ss","SUBSURF").levels=2
    BAG=pro_fabric("schoolbag",(0.08,0.12,0.22),(0.12,0.17,0.30),scale=60.0,sheen=0.4,weave=0.7)
    o=obox("bag",(-8.2,6.0,1.2),(1.9,1.0,2.3),BAG,0.35,(0,0,0.25)); o.modifiers.new("ss","SUBSURF").levels=2
    obox("bagpocket",(-8.05,5.5,0.9),(1.4,0.3,1.0),BAG,0.2,(0,0,0.25))
# ---------------- an Israeli neighbourhood at night (stone buildings, balconies, roller shutters, solar water heaters) ----------------
class Acc:
    """collects many boxes per material and builds one mesh per material (fast, light)"""
    def __init__(s): s.d={}
    def add(s,m,c,sz,rot=0.0):
        s.d.setdefault(m.name,(m,[]))[1].append((Vector(c),Vector(sz),rot))
    def build(s,name="acc"):
        for mn,(m,L_) in s.d.items():
            bm=bmesh.new()
            for c,sz,rz in L_:
                r=bmesh.ops.create_cube(bm,size=1.0); vs=r["verts"]
                for v_ in vs:
                    p=Vector((v_.co.x*sz.x,v_.co.y*sz.y,v_.co.z*sz.z))
                    if rz: p=Matrix.Rotation(rz,3,'Z')@p
                    v_.co=p+c
            me=bpy.data.meshes.new(name+mn); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name+mn,me)); me.materials.append(m)
def jstone(name,c1,c2):
    """Jerusalem stone facade: ashlar blocks with lighter joints, each block a touch different"""
    m,nt,b=NM("pro_"+name); v=_coord(nt,"Object")
    br=N(nt,"ShaderNodeTexBrick"); br.offset=0.5; br.inputs["Scale"].default_value=0.3; br.inputs["Mortar Size"].default_value=0.012
    br.inputs["Brick Width"].default_value=0.9; br.inputs["Row Height"].default_value=0.42
    br.inputs["Color1"].default_value=(*c1,1); br.inputs["Color2"].default_value=(*c2,1); br.inputs["Mortar"].default_value=(*(min(1,x*1.15) for x in c1),1); L(nt,v,br.inputs["Vector"])
    n=_noise(nt,v,1.2,8.0,0.65); st=_noise(nt,v,0.08,4.0,0.6)
    c=_mix(nt,0.45,br.outputs["Color"],_mix(nt,n.outputs["Fac"],(0.82,0.80,0.78),(1.08,1.06,1.04)),'MULTIPLY')
    c=_mix(nt,0.35,c,_mix(nt,st.outputs["Fac"],(0.78,0.76,0.74),(1.04,1.03,1.02)),'MULTIPLY')       # weathering streaks
    L(nt,c,b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.9; _bump(nt,b,math_(nt,'ADD',br.outputs["Fac"],math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.4)),-0.6,0.05)
    return m
def interior_mat(name,warm,es,curtain=0.0):
    """a lit room seen through a window: each window its own brightness and warmth, sometimes a curtain or blind"""
    m,nt,b=NM("pro_"+name); v=_coord(nt,"Object")
    vo=N(nt,"ShaderNodeTexVoronoi",Scale=0.12); L(nt,v,vo.inputs["Vector"])
    sep=N(nt,"ShaderNodeSeparateColor"); L(nt,vo.outputs["Color"],sep.inputs[0])
    col=_mix(nt,sep.outputs["Red"],tuple(x*0.45 for x in warm),warm)
    if curtain>0:
        cw=N(nt,"ShaderNodeTexWave",Scale=1.6,Distortion=0.6); cw.bands_direction='X'; L(nt,v,cw.inputs["Vector"])
        col=_mix(nt,curtain,col,_mix(nt,cw.outputs["Fac"],tuple(x*0.3 for x in warm),tuple(x*0.7 for x in warm)))
    b.inputs["Base Color"].default_value=(0.02,0.02,0.02,1); L(nt,col,b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=es
    b.inputs["Roughness"].default_value=0.1; b.inputs["Coat Weight"].default_value=1.0; return m
def building(acc,c,w,floors,rng,morning,depth=12.0):
    """one apartment block facing the room (-y). c, w, depth in metres (scaled by U here): stone facade, floor bands,
       windows with frames and shutter boxes, some shutters down, balconies with railings, AC units, roof with solar heaters"""
    K=U; fh=3.0; h=floors*fh+1.0
    ST=STONES_C[rng.randrange(len(STONES_C))]
    o=box("bldg",(c.x*K,(c.y+depth/2)*K,(c.z+h/2)*K),(w*K,depth*K,h*K),ST,0.0)
    cols=max(2,int(w/3.4)); cw=w/cols
    A=lambda m,p,sz: acc.add(m,(p[0]*K,p[1]*K,p[2]*K),(sz[0]*K,sz[1]*K,sz[2]*K))
    for f in range(floors):
        z=c.z+0.5+f*fh
        A(DARKSTONE,(c.x,c.y-0.04,z-0.02),(w+0.04,0.12,0.18))
        for k in range(cols):
            x=c.x-w/2+(k+0.5)*cw; ww=1.4; wh=1.35; zb=z+1.0
            if rng.random()<0.3:                                                   # balcony with a sliding door
                A(BALC,(x,c.y-0.8,z+0.06),(cw*0.92,1.6,0.16)); A(RAIL,(x,c.y-1.58,z+0.6),(cw*0.92,0.05,0.05))
                A(RAIL,(x,c.y-1.58,z+1.1),(cw*0.92,0.06,0.06))
                for j in range(int(cw*0.92/0.14)): A(RAILB,(x-cw*0.46+j*0.14,c.y-1.58,z+0.6),(0.025,0.025,1.0))
                if rng.random()<0.5: A(POT,(x+cw*0.3,c.y-1.2,z+0.35),(0.4,0.4,0.45))
                if rng.random()<0.3: A(CLOTH_LINE,(x,c.y-1.2,z+1.6),(cw*0.7,0.6,0.5))
                ww=2.2; wh=2.15; zb=z+0.15
            lit=rng.random()<0.45*(1-morning)
            m=INTW[rng.randrange(len(INTW))] if lit else WINDARK
            A(m,(x,c.y-0.01,zb+wh/2),(ww,0.04,wh))
            for sx_ in (-1,1): A(REVEAL,(x+sx_*(ww/2+0.07),c.y-0.13,zb+wh/2),(0.14,0.26,wh+0.14))
            A(REVEAL,(x,c.y-0.13,zb+wh+0.07),(ww+0.28,0.26,0.14)); A(REVEAL,(x,c.y-0.18,zb-0.05),(ww+0.36,0.36,0.1))
            for dz in (0.0,wh): A(FRAMEW,(x,c.y-0.04,zb+dz),(ww+0.08,0.06,0.06))
            for dx in (-ww/2,0.0,ww/2): A(FRAMEW,(x+dx,c.y-0.04,zb+wh/2),(0.06,0.06,wh))
            r_=rng.random()
            if r_<0.5:
                sh=wh if r_<0.15 else wh*(0.2+0.6*rng.random())
                A(SHUT,(x,c.y-0.07,zb+wh-sh/2),(ww,0.03,sh))
                for j in range(int(sh/0.12)): A(SHUTG,(x,c.y-0.09,zb+wh-0.06-j*0.12),(ww,0.01,0.012))
            A(SHBOX,(x,c.y-0.09,zb+wh+0.15),(ww+0.1,0.16,0.26))
            if rng.random()<0.35: A(ACU,(x+ww*0.75,c.y-0.35,zb-0.15),(0.8,0.3,0.55))
            if rng.random()<0.25: A(PIPE,(x+ww*0.75+0.3,c.y-0.08,z+1.5),(0.04,0.04,3.0))
    top=c.z+h
    A(DARKSTONE,(c.x,c.y+0.1,top+0.4),(w+0.1,0.25,0.8))
    for k in range(max(1,int(w/4.5))):                                         # solar water heaters (dud shemesh) on the roof
        x=c.x-w/2+2.2+k*4.5+rng.uniform(-0.4,0.4)
        A(PANEL,(x,c.y+3.0,top+1.0),(2.0,0.15,1.3)); A(TANK,(x,c.y+4.0,top+1.8),(1.8,0.6,0.6)); A(RAIL,(x,c.y+3.6,top+0.8),(0.05,1.2,1.4))
    if rng.random()<0.6: A(RAIL,(c.x+w*0.3,c.y+5,top+2.5),(0.06,0.06,4.0))
    A(TANK,(c.x-w*0.3,c.y+7,top+1.2),(1.3,1.3,1.8))
    return top
def city(morning=0.0):
    global REVEAL,DARKSTONE,BALC,RAIL,RAILB,POT,WINDARK,FRAMEW,SHUT,SHUTG,SHBOX,ACU,PANEL,TANK,INTW,STONES_C,CLOTH_LINE,PIPE
    STONES_C=[jstone("jstone%d"%i,c1,c2) for i,(c1,c2) in enumerate((((0.62,0.55,0.44),(0.57,0.50,0.40)),((0.66,0.60,0.50),(0.60,0.55,0.46)),((0.58,0.52,0.43),(0.53,0.47,0.39))))]
    DARKSTONE=pro_paint("darkstone",(0.42,0.37,0.30),rough=0.9); BALC=pro_paint("balc",(0.60,0.56,0.48),rough=0.9)
    RAIL=pro_metal("railm",(0.20,0.20,0.21),rough=0.5); RAILB=RAIL; POT=pro_paint("pot",(0.45,0.22,0.12),rough=0.85); PIPE=pro_paint("pipe",(0.55,0.55,0.53),rough=0.6)
    CLOTH_LINE=pro_fabric("laundry",(0.6,0.55,0.5),(0.7,0.65,0.6),scale=40.0)
    REVEAL=pro_paint("reveal",(0.66,0.60,0.50),rough=0.9,var=0.08,bscale=20.0,bump=0.2)
    WINDARK=simple("pro_windark",(0.01,0.012,0.02),0.06,0.0,coat=1.0); FRAMEW=pro_paint("framew",(0.72,0.71,0.68),rough=0.5)
    SHUT=pro_paint("shutters",(0.60,0.56,0.48),rough=0.6); SHUTG=simple("pro_shutgap",(0.08,0.07,0.06),0.8,0.0); SHBOX=pro_paint("shbox",(0.70,0.68,0.62),rough=0.6)
    ACU=pro_paint("acunit",(0.80,0.80,0.78),rough=0.5); PANEL=pro_paint("solarpanel",(0.04,0.05,0.09),rough=0.25); TANK=pro_paint("tank",(0.84,0.84,0.82),rough=0.5)
    INTW=[interior_mat("int%d"%i,c,es,cu) for i,(c,es,cu) in enumerate((((1.0,0.72,0.42),3.0,0.0),((1.0,0.80,0.55),2.4,0.6),((0.70,0.80,1.0),1.8,0.0),((1.0,0.62,0.35),2.0,0.8),((1.0,0.86,0.66),3.2,0.3)))]
    acc=Acc(); rng=random.Random(11)
    X0=WC.x/U; Y0=WALLY/U
    # the room is on the 3rd floor (street 9 m below the room floor). Across the street, a row behind, a far hillside
    rows=((Y0+28.0,-12.0,(14,22),(3,4),7.0),(Y0+65.0,-8.0,(12,22),(4,7),4.0),(Y0+110.0,-2.0,(10,20),(4,8),3.0),(Y0+175.0,6.0,(10,18),(3,6),2.0))
    for yy,z0,(wmin,wmax),(fmin,fmax),gap in rows:
        x=X0-60.0
        while x<X0+60.0:
            w=rng.uniform(wmin,wmax); fl=rng.randint(fmin,fmax)
            building(acc,Vector((x+w/2,yy+rng.uniform(-3,3),z0+rng.uniform(-1,1))),w,fl,rng,morning)
            x+=w+rng.uniform(gap,gap*2.2)
    acc.build("city")
    if morning>0.3:
        sun=light('SUN',(0,0,0),6.0*morning,(1.0,0.86,0.68),0.0); sun.data.angle=math.radians(1.0); sun.rotation_euler=(math.radians(66),0,math.radians(25))
    GR=pro_paint("asphalt",(0.05,0.05,0.055),rough=0.85); box("street",(WC.x,(Y0+16)*U,-12.05*U),(200*U,50*U,0.1*U),GR,0.0)
    box("ground",(WC.x,(Y0+120)*U,-8.0*U),(400*U,200*U,0.1*U),pro_paint("ground",(0.08,0.08,0.07),rough=0.9),0.0)
    LAMP=simple("pro_sodium",(1,0.7,0.35),0.4,0.0,emit=(1.0,0.62,0.28),es=40.0*(1-morning))
    for k in range(-4,5):                                                   # street lamps along our side
        p=Vector(((X0+k*12.0)*U,(Y0+8.0)*U,-12.0*U))
        sweep([p,p+Vector((0,0,8.0*U)),p+Vector((0,1.4*U,8.3*U))],0.08*U,0,8,False,"lamppole",(RAIL,None))
        sph(p+Vector((0,1.6*U,8.2*U)),0.25*U,LAMP,(1.4,1,0.45),12)
        if morning<0.5: halo(p+Vector((0,1.4*U,8.0*U)),2.6*U,(1.0,0.62,0.28),1.0,"lamphalo",0.45)
        lt=light('POINT',tuple(p+Vector((0,1.6*U,7.8*U))),480.0*(1-morning)*U*U,(1.0,0.62,0.28),0.5); lt.visible_glossy=True
    for yy,a in (((Y0+40)*U,0.16*(1-0.75*morning)),((Y0+80)*U,0.25*(1-0.7*morning)),((Y0+140)*U,0.35*(1-0.6*morning))):     # night air between the rows
        m,nt,b=NM("pro_haze%d"%int(yy)); out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
        tr=nt.nodes.new('ShaderNodeBsdfTransparent'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(lerp(Vector((0.05,0.07,0.14)),Vector((0.80,0.84,0.92)),morning)[:]+(1,)); em.inputs[1].default_value=1.0
        mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=a; L(nt,tr.outputs[0],mx.inputs[1]); L(nt,em.outputs[0],mx.inputs[2]); L(nt,mx.outputs[0],out.inputs['Surface'])
        o=box("haze",(WC.x,yy,40.0*U),(600.0*U,0.02,120.0*U),m,0.0); o.visible_shadow=False
    if morning<0.5:
        STAR=simple("pro_star",(1,1,1),0.4,0.0,emit=(0.9,0.93,1.0),es=8.0)
        for k in range(40): sph(Vector((WC.x+rng.uniform(-300,300)*U,(Y0+390)*U,rng.uniform(30,140)*U)),(0.25+0.2*rng.random())*U,STAR,(1,1,1),6)
def screen_glow(p,k=1.0,col=(0.55,0.68,1.0)):
    l=light('POINT',tuple(p+Vector((0,0,0.25))),7.0*k,col,0.12); l.visible_glossy=False; return l

def teen_sleep(R,pillow=True,duvet='sleep',under=None):
    """pillow (cloth with pressure) on the mattress (over the phone if under= its position), the boy asleep with his head on it, the duvet over him"""
    pc=Vector((R['bed'].x,R['bed'].y+R['L']-1.25,R['zm']+0.05)); P=None
    pcol=[R['mattress']]
    if under is not None:
        pb=box("phoneproxy",tuple(under+Vector((0,0,PH_D/2))),(PH_H*1.02,PH_W*1.02,PH_D*1.1),WALLP,0.0); pb.hide_render=True; pcol.append(pb)
    if pillow: P=pillow_cloth(pc,cols=pcol)
    feet=Vector((R['bed'].x,R['bed'].y+2.7,R['zm']+0.30))
    PE=human("boy",tuple(feet),yaw=0,s=U,frame=20,suffix="sleep",tilt=(-math.pi/2+0.06,0,0)); rig=rig_of(PE)
    bpy.context.view_layer.update(); h,up,fw,sd,Lh=head_frame(rig)
    cols=[R['mattress']]+([P] if P else [])
    R2=dict(R); R2['mattress']=R['mattress']
    o=duvet_on_cols(R,cols,PE,duvet)
    return PE,rig,h
def duvet_on_cols(R,cols,PE,mode):
    bx,by=R['bed'].x,R['bed'].y; L_,W_=R['L'],R['W']; zt=R['zm']
    cols=list(cols)
    if PE is not None: cols.append(body_colliders(PE))
    if mode=='sleep':
        y0,y1=by-0.4,by+L_-2.7
        o,_=grid_obj("duvet",(bx,(y0+y1)/2,zt+2.4),W_+1.8,y1-y0,58,66,DUVET)
        bake_cloth(o,cols,frames=60,mass=0.6,tension=10.0,bending=1.0,dist=0.08,friction=12.0)
    else:
        y0,y1=by-0.3,by+L_-2.9
        o,_=grid_obj("duvet",(bx,(y0+y1)/2,zt+1.2),W_+1.8,y1-y0,58,66,DUVET,shape=lambda x,y: 1.4*math.sin((x-bx)*1.3)*max(0.0,1-(y-by)/5.0)+0.8*math.sin((y-by)*2.1))
        bake_cloth(o,cols,frames=60,mass=0.6,tension=10.0,bending=1.0,dist=0.08,friction=12.0)
    thicken(o,0.18,1); return o

# ============================ inside the phone: the real battery ============================
def pouch_mat():
    """aluminium-laminate pouch: soft silver, crinkled foil, satin sheen"""
    m,nt,b=NM("pro_pouch"); v=_coord(nt,"Object")
    vo=N(nt,"ShaderNodeTexVoronoi",Scale=2.2); vo.feature='SMOOTH_F1'; L(nt,v,vo.inputs["Vector"])
    n1=_noise(nt,v,1.4,10.0,0.68,dist=1.5); n2=_noise(nt,v,9.0,6.0,0.6)
    b.inputs["Base Color"].default_value=(0.78,0.79,0.81,1); b.inputs["Metallic"].default_value=0.9
    _rough(nt,b,n2.outputs["Fac"],0.22,0.42)
    h=math_(nt,'ADD',vo.outputs["Distance"],math_(nt,'MULTIPLY',n1.outputs["Fac"],vb=0.8))
    _bump(nt,b,h,0.35,0.03); return m
def label_png(path):
    from PIL import Image, ImageDraw, ImageFont
    W_,H_=900,1300; im=Image.new('RGB',(W_,H_),(16,16,18)); d=ImageDraw.Draw(im)
    fl=os.path.join(here,'..','popcorn','rubik-la.ttf'); F=lambda s: ImageFont.truetype(fl,s)
    d.text((60,70),"Li-ion Polymer Battery",font=F(54),fill=(232,232,232))
    for k,t_ in enumerate(("Model: A2479   3.87V  4422mAh  17.11Wh","Rechargeable Li-ion Battery","Made in China   Assembled in China","Battery Cell: 616-00512")):
        d.text((60,170+k*52),t_,font=F(30),fill=(200,200,205))
    d.line((60,400,W_-60,400),fill=(170,170,175),width=3)
    for k,t_ in enumerate(("Do not puncture, crush or heat.","Do not short circuit or disassemble.","Dispose of properly. Keep away from fire.")):
        d.text((60,430+k*46),t_,font=F(26),fill=(180,180,185))
    import random as _r; rr=_r.Random(3); x=60
    while x<520:                                  # barcode
        w_=rr.choice((3,3,5,7)); d.rectangle((x,620,x+w_,760),fill=(225,225,225)); x+=w_+rr.choice((3,4,6))
    d.text((60,770),"C3X2134002DLV0KAJ",font=F(26),fill=(200,200,205))
    for i in range(21):                           # QR code
        for j in range(21):
            if rr.random()<0.5 or (i<7 and j<7) or (i<7 and j>13) or (i>13 and j<7):
                d.rectangle((600+i*11,615+j*11,610+i*11,625+j*11),fill=(225,225,225))
    for k in range(4):                            # recycling / no-fire / CE-like marks
        cx=110+k*150; d.rounded_rectangle((cx-50,900,cx+50,1000),radius=14,outline=(210,210,210),width=5)
    d.ellipse((60-0,1060,160,1160),outline=(210,210,210),width=5); d.line((70,1070,150,1150),fill=(210,210,210),width=6)
    d.text((220,1085),"Li-ion",font=F(40),fill=(210,210,210))
    im.save(path); return path
def label_mat():
    p=label_png(os.path.join(TMPD,"batlabel.png")); m,nt,b=NM("pro_batlabel"); tc=N(nt,"ShaderNodeTexCoord"); im=N(nt,"ShaderNodeTexImage"); im.image=bpy.data.images.load(p)
    L(nt,tc.outputs["UV"],im.inputs["Vector"]); L(nt,im.outputs["Color"],b.inputs["Base Color"])
    n=_noise(nt,_coord(nt,"Object"),30.0,4.0,0.6); _rough(nt,b,n.outputs["Fac"],0.45,0.62); _bump(nt,b,n.outputs["Fac"],0.05,0.01); return m
def pouch_cell(c,w,l,t,name="pouch"):
    """a pouch cell: pillowed top (soft rounded edges), crinkles near the edges, sealed flanges folded along the sides,
       the tab end with its seal, two nickel tabs and yellow Kapton tape"""
    PM=pouch_mat(); nx,ny=70,100; bm=bmesh.new(); G=[]
    for i in range(nx+1):
        row=[]
        for j in range(ny+1):
            u=i/nx; v=j/ny; x=c.x-w/2+w*u; y=c.y-l/2+l*v
            e=min(u,1-u)*w; f=min(v,1-v)*l; r=0.9
            prof=math.sqrt(max(0.0,1-max(0,1-min(e,r)/r)**2))*math.sqrt(max(0.0,1-max(0,1-min(f,r)/r)**2))
            cr_=0.06*noise.noise(Vector((x*2.2,y*2.2,1.3)))*(1-prof)**0.6+0.012*noise.noise(Vector((x*7,y*7,4.0)))
            row.append(bm.verts.new((x,y,c.z+t*prof+cr_)))
        G.append(row)
    uvl=bm.loops.layers.uv.new()
    for i in range(nx):
        for j in range(ny):
            f_=bm.faces.new((G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]))
            for lp,(a,b_) in zip(f_.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): lp[uvl].uv=(a/nx,b_/ny)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me)); me.materials.append(PM)
    for p in me.polygons: p.use_smooth=True
    so=o.modifiers.new("so","SOLIDIFY"); so.thickness=0.05; so.offset=-1
    # side flanges folded up against the cell walls, the sealed end with tabs
    for sx in (-1,1):
        bpy.ops.mesh.primitive_cube_add(location=(c.x+sx*(w/2+0.03),c.y,c.z+t*0.45)); f2=bpy.context.object; f2.scale=(0.03,l/2-0.25,t*0.42); put(f2,PM); bevel(f2,0.02,3)
    seal=box("seal",(c.x,c.y+l/2+0.35,c.z+0.08),(w-0.6,0.7,0.08),PM,0.03)
    NI=pro_metal("nickel",(0.70,0.70,0.68),rough=0.3,aniso=0.2)
    for sx in (-0.28,0.28): box("tab",(c.x+sx*w,c.y+l/2+0.85,c.z+0.10),(w*0.16,0.7,0.03),NI,0.01)
    KAP=simple("pro_kapton",(0.95,0.58,0.06),0.35,0.0,trans=0.35,coat=0.4)
    box("kapton",(c.x,c.y+l/2+0.45,c.z+0.13),(w*0.85,0.55,0.015),KAP,0.005)
    # printed label sticker conforming to the pillowed top
    lb,_=grid_obj("label",(c.x,c.y-l*0.06,c.z+t+0.2),w*0.86,l*0.74,30,40,label_mat())
    me=lb.data; uvl=me.uv_layers[0]
    for poly in me.polygons:
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv=((co.x-(c.x-w*0.43))/(w*0.86),(co.y-(c.y-l*0.06-l*0.37))/(l*0.74))
    sw=lb.modifiers.new("sw","SHRINKWRAP"); sw.target=o; sw.wrap_method='PROJECT'; sw.use_negative_direction=True; sw.use_positive_direction=True; sw.offset=0.012
    sw.use_project_z=True
    for p in me.polygons: p.use_smooth=True
    # black pull-tab adhesive strips at the bottom
    for sx in (-0.25,0.0,0.25): box("pulltab",(c.x+sx*w,c.y-l/2-0.5,c.z+0.06),(0.55,1.1,0.02),pro_paint("pulltab",(0.04,0.04,0.045),rough=0.55),0.01)
    return o
def screw(c,r=0.16,m=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=0.08,location=tuple(c)); put(bpy.context.object,m or STEELM); bevel(bpy.context.object,0.03,2)
    for a in (0,math.pi/2): box("slot",tuple(c+Vector((0,0,0.04))),(r*1.3,r*0.25,0.03),simple("pro_slot",(0.05,0.05,0.05),0.6,0.0),0.0).rotation_euler=(0,0,a+0.3)
def board_mat():
    m,nt,b=NM("pro_pcb"); v=_coord(nt,"Object"); n=_noise(nt,v,30.0,4.0,0.6)
    tr=N(nt,"ShaderNodeTexWave",Scale=18.0,Distortion=0.0); tr.bands_direction='X'; L(nt,v,tr.inputs["Vector"])
    trm=math_(nt,'GREATER_THAN',tr.outputs["Fac"],vb=0.93)
    L(nt,_mix(nt,trm,_mix(nt,n.outputs["Fac"],(0.02,0.06,0.05),(0.03,0.09,0.07)),(0.06,0.16,0.10)),b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.45; b.inputs["Coat Weight"].default_value=0.3; _bump(nt,b,trm,0.1,0.01); return m
def shield_mat():
    m,nt,b=NM("pro_shield"); v=_coord(nt,"Object"); vo=N(nt,"ShaderNodeTexVoronoi",Scale=10.0); vo.feature='F1'; L(nt,v,vo.inputs["Vector"])
    holes=math_(nt,'LESS_THAN',vo.outputs["Distance"],vb=0.12)
    b.inputs["Metallic"].default_value=1.0; L(nt,_mix(nt,holes,(0.66,0.67,0.69),(0.03,0.03,0.03)),b.inputs["Base Color"])
    n=_noise(nt,v,4.0,6.0,0.6); _rough(nt,b,n.outputs["Fac"],0.3,0.48); _bump(nt,b,holes,-0.3,0.01); return m
def phone_open(shift=-13.0):
    """an opened phone on a teardown mat: blasted-aluminium midframe, the battery pouch with its label, logic board under
       perforated shields, flex cables with gold connectors, camera module, Taptic engine, speaker, screws; the back glass beside it"""
    _b=set(bpy.data.objects)
    MID=pro_metal("midframe",(0.55,0.56,0.58),rough=0.42,aniso=0.0,brush=300.0)
    MAT=pro_paint("teardownmat",(0.07,0.20,0.32),rough=0.85,var=0.04,bscale=200.0,bump=0.06)
    box("mat",(4,10,0.04),(36,40,0.08),MAT,0.0)
    for k in range(-8,9): box("matgrid",(4+k*2.0,10,0.085),(0.02,40,0.002),simple("pro_matline",(0.25,0.45,0.6),0.8,0.0),0.0)
    for k in range(-10,11): box("matgrid",(4,10+k*2.0,0.085),(36,0.02,0.002),simple("pro_matline",(0.25,0.45,0.6),0.8,0.0),0.0)
    for sx in (-1,1): box("rail",(sx*5.55,11.5,0.65),(0.5,24.0,1.1),MID,0.2)
    for sy in (-1,1): box("railend",(0,11.5+sy*11.75,0.65),(11.6,0.5,1.1),MID,0.2)
    rprism("chassisfloor",10.9,23.3,1.3,0.1,0.35,pro_paint("chassisin",(0.13,0.13,0.14),rough=0.65),0.05,2).location=(0,11.5,0)
    pouch_cell(Vector((0.4,8.0,0.38)),9.4,14.2,0.62)
    PCB=board_mat(); SH=shield_mat(); CH=pro_paint("chip",(0.03,0.03,0.035),rough=0.5)
    box("pcb",(0,20.4,0.55),(10.2,5.8,0.14),PCB,0.08)
    box("soc_shield",(1.3,20.2,0.9),(3.4,3.0,0.5),SH,0.05); box("shield2",(-2.5,19.4,0.85),(2.4,1.8,0.45),SH,0.05); box("shield3",(3.9,21.8,0.82),(1.8,1.4,0.4),SH,0.05)
    rng=random.Random(4)
    for k in range(40):
        box("smd",(rng.uniform(-4.6,4.6),rng.uniform(17.8,23.0),0.66),(rng.choice((0.10,0.16,0.24)),rng.choice((0.06,0.10,0.16)),0.08),rng.choice((CH,simple("pro_capbrown",(0.42,0.28,0.16),0.6,0.0),pro_metal("smdmetal",(0.7,0.7,0.7),0.3))),0.01)
    GOLD=pro_metal("gold",(0.85,0.62,0.30),rough=0.25,aniso=0.1)
    FLEX=simple("pro_flex",(0.62,0.34,0.08),0.4,0.0,trans=0.15,coat=0.5)
    for (x,y,w_,l_) in ((3.2,16.3,1.4,2.0),(-1.4,16.0,1.2,1.6)):          # battery and display flex cables with their connectors
        box("flex",(x,y,0.66),(w_,l_,0.03),FLEX,0.01); box("conn",(x,y+l_/2+0.15,0.78),(w_*0.9,0.5,0.22),SH,0.03); box("bracket",(x,y+l_/2+0.15,0.92),(w_,0.7,0.04),MID,0.02)
        for k in range(8): box("pin",(x-w_*0.4+k*w_*0.11,y-l_/2+0.1,0.68),(0.05,0.2,0.005),GOLD,0.0)
    box("protpcb",(0.4,15.9,0.62),(6.2,0.7,0.12),PCB,0.03)
    for (cx,cy,r) in ((-3.4,22.1,0.75),(-3.4,20.3,0.62),(-1.8,21.2,0.62)):  # camera module
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=0.9,location=(cx,cy,0.95)); put(bpy.context.object,CH)
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r*0.82,depth=0.92,location=(cx,cy,0.96)); put(bpy.context.object,TI)
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r*0.55,depth=0.94,location=(cx,cy,0.97)); put(bpy.context.object,LENSG)
    box("taptic",(-2.6,0.9,0.75),(3.6,1.2,0.7),MID,0.12); box("speaker",(2.8,0.6,0.7),(3.2,1.0,0.6),CH,0.1)
    box("usbc",(0.2,-0.35,0.75),(1.5,0.6,0.55),STEELM,0.15)
    for p in ((-4.9,17.0),(4.9,17.0),(-4.9,23.2),(4.9,23.2),(0,15.3),(-4.6,0.3),(4.6,0.3),(1.3,23.4)): screw(Vector((p[0],p[1],0.7)),0.17)
    bg=rprism("backglass",11.4,23.8,1.6,0.05,0.27,BACKF,0.08,3); bg.location=(14.5,11.2,0)
    rprism("backplateau",4.6,4.8,1.1,0.27,0.45,BACKF,0.05,2).location=(14.5-3.2,11.2+8.8,0)
    SP=pro_paint("spudger",(0.10,0.30,0.75),rough=0.45)        # a spudger and a small screwdriver, like a real repair bench
    o=obox("spudger",(-9.5,6.0,0.25),(0.7,9.0,0.3),SP,0.15,(0,0,0.3))
    sweep([Vector((-9.0,16.0,0.4)),Vector((-8.6,21.5,0.4))],0.45,0,24,False,"sdhandle",(pro_paint("sdhandle",(0.85,0.18,0.12),rough=0.5),None))
    sweep([Vector((-8.6,21.5,0.4)),Vector((-8.35,25.0,0.4))],0.09,0,12,False,"sdshaft",(STEELM,None))
    E=bpy.data.objects.new("phoneopenroot",None); link(E); E.location=(0,shift,0)
    for o in bpy.data.objects:
        if o not in _b and o is not E and o.parent is None and o.type!='LIGHT': o.parent=E
    bpy.context.view_layer.update()

# ============================ a cut through the battery, much enlarged (like the electron-microscope pictures) ============================
def ico_into(bm,c,r,scale=(1,1,1),rot=None,sub=2):
    res=bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r); M=rot.to_matrix() if rot else Matrix.Identity(3)
    for v_ in res["verts"]:
        p=Vector((v_.co.x*scale[0],v_.co.y*scale[1],v_.co.z*scale[2])); v_.co=M@p+c
def battery_stack(q,stress=0.0,grey=0.0,jitter=0.0,seed=2):
    """layers stand side by side (x), the cut face looks at the camera (-y):
       aluminium foil | cathode (packed round particles) | separator (white, porous) | anode (graphite flakes) | copper foil | anode | separator | cathode ...
       lithium ions (small glowing beads) wait in the cathode and travel through the separator into the graphite while charging"""
    FA=pro_metal("foilal3",(0.78,0.79,0.81),rough=0.22,aniso=0.2); FC=pro_metal("foilcu3",(0.80,0.45,0.25),rough=0.22,aniso=0.2)
    CB=pro_paint("cathbind",(0.025,0.025,0.03),rough=0.8,var=0.05,bscale=40.0,bump=0.3)
    AB=pro_paint("anbind",(0.012,0.012,0.014),rough=0.7,var=0.05,bscale=40.0,bump=0.3)
    m,nt,b=NM("pro_cathpart"); n=_noise(nt,_coord(nt,"Object"),25.0,8.0,0.65)
    L(nt,_mix(nt,n.outputs["Fac"],(0.22,0.24,0.28),(0.42,0.44,0.48)),b.inputs["Base Color"]); b.inputs["Metallic"].default_value=0.35; _rough(nt,b,n.outputs["Fac"],0.35,0.6); _bump(nt,b,n.outputs["Fac"],0.4,0.01); CP=m
    m,nt,b=NM("pro_graphflake"); n=_noise(nt,_coord(nt,"Object"),30.0,6.0,0.6)
    L(nt,_mix(nt,n.outputs["Fac"],(0.04,0.04,0.045),(0.12,0.12,0.13)),b.inputs["Base Color"]); b.inputs["Metallic"].default_value=0.5; _rough(nt,b,n.outputs["Fac"],0.18,0.4)
    if stress>0: b.inputs["Emission Color"].default_value=(1.0,0.12,0.03,1); b.inputs["Emission Strength"].default_value=0.6*stress
    GP=m
    SE=pro_fabric("separator3",(0.82,0.83,0.84),(0.93,0.93,0.94),scale=60.0,sheen=0.3,weave=0.9)
    pat=[('al',0.12),('c',1.25),('s',0.22),('a',1.35),('cu',0.12),('a',1.35),('s',0.22),('c',1.25)]
    layers=[]; x=STK_X0-0.4; i=0
    while x<STK_X1+0.4:
        k,w=pat[i%len(pat)]; layers.append((k,x,x+w)); x+=w; i+=1
    swell=1.0+0.08*stress; rng=random.Random(seed); H=STK_H; FY=-3.0
    sk=hashlib.sha1(repr((seed,[(k,round(a,4),round(b_,4)) for k,a,b_ in layers],H,FY,STK_X0,STK_X1)).encode()).hexdigest()[:16]
    sf=os.path.join(PCACHE,"stack_"+sk+".blend"); rf=os.path.join(PCACHE,"stack_"+sk+".rng")
    hit=os.path.exists(sf) and os.path.exists(rf)
    bmC=bmesh.new(); bmA=bmesh.new(); bmG=bmesh.new()
    for li,(k,a,b_) in enumerate(layers):
        cx=(a+b_)/2; w=(b_-a)*(swell if k=='a' else 1.0)
        if k in ('al','cu'):
            box("foil",(cx,-0.04,H/2+0.3),(w,6.0+0.12,H+0.12),FA if k=='al' else FC,0.01)
        elif k=='s':
            box("sep",(cx,0.0,H/2+0.3),(w,6.0,H),SE,0.01)
        else:
            box("layer_"+k,(cx,0.1,H/2+0.3),(w,5.6,H),CB if k=='c' else AB,0.0)
            n=int((b_-a)*H*(34 if k=='c' else 30))      # count from the unswollen width, so the cached particles fit every frame
            if hit: continue
            for _ in range(n):
                z=rng.uniform(0.45,H+0.15); xx=rng.uniform(a+0.06,b_-0.06)
                if k=='c':
                    r=rng.choice((0.06,0.08,0.10,0.12,0.15)); ico_into(bmC,Vector((xx,FY+0.12+rng.uniform(-0.06,0.12),z)),r,sub=2)
                else:
                    r=rng.uniform(0.10,0.2); rot=Euler((rng.uniform(-0.3,0.3),rng.uniform(-0.25,0.25),rng.uniform(0,6.3)))
                    ico_into(bmA,Vector((xx,FY+0.12+rng.uniform(-0.05,0.12),z)),r,(0.26,1.0,1.0),rot,sub=1)
    if hit:
        with bpy.data.libraries.load(sf) as (src,dst): dst.meshes=["cathparticles_c","graphflakes_c"]
        mes=dst.meshes; rng.setstate(pickle.load(open(rf,"rb"))); bmC.free(); bmA.free()
    else:
        mes=[]
        for bm_,nm in ((bmC,"cathparticles_c"),(bmA,"graphflakes_c")):
            me=bpy.data.meshes.new(nm); bm_.to_mesh(me); bm_.free(); mes.append(me)
            for p in me.polygons: p.use_smooth=(nm=="cathparticles_c")
        bpy.data.libraries.write(sf,set(mes)); pickle.dump(rng.getstate(),open(rf,"wb"))
    for me,nm,mm in ((mes[0],"cathparticles",CP),(mes[1],"graphflakes",GP)):
        o=link(bpy.data.objects.new(nm,me)); me.materials.append(mm)
    # the pouch around the stack and the electrolyte-wet base
    PM=pouch_mat(); box("stackbase",(0,0,0.15),(12.6,6.4,0.3),PM,0.05)
    for sx in (-1,1): box("pouchwall",(sx*6.25,0,H/2+0.3),(0.12,6.2,H+0.4),PM,0.03)
    # lithium ions
    LI=simple("pro_lithium",(1.0,0.75,0.30),0.3,0.0,emit=(1.0,0.62,0.16),es=7.0); LIG=simple("pro_lithgrey",(0.35,0.34,0.33),0.5,0.0)
    bmL=bmesh.new(); bmLG=bmesh.new()
    for li,(k,a,b_) in enumerate(layers):
        if k!='c': continue
        if li+2<len(layers) and layers[li+1][0]=='s' and layers[li+2][0]=='a': an=layers[li+2]
        elif li-2>=0 and layers[li-1][0]=='s' and layers[li-2][0]=='a': an=layers[li-2]
        else: continue
        for n_ in range(70):
            z=rng.uniform(0.8,H-0.2)
            cp=Vector((rng.uniform(a+0.12,b_-0.12),FY-0.02,z)); ap=Vector((rng.uniform(an[1]+0.12,an[2]-0.12),FY-0.02,z+rng.uniform(-0.25,0.25)))
            t0=rng.uniform(0,0.82); u=sm((q-t0)/0.18)
            p=cp.lerp(ap,u)+Vector((0,-0.12*math.sin(math.pi*u),0.2*math.sin(math.pi*u)))
            if jitter>0 and u>0.99: p+=Vector((math.sin(T*90+n_*1.7),0,math.cos(T*80+n_)))*0.03*jitter
            ico_into(bmLG if (grey>0 and u>0.99 and rng.random()<0.18*grey) else bmL,p,0.075,sub=2)
    for bm_,nm,mm in ((bmL,"lithium",LI),(bmLG,"lithgrey",LIG)):
        me=bpy.data.meshes.new(nm); bm_.to_mesh(me); bm_.free(); o=link(bpy.data.objects.new(nm,me)); me.materials.append(mm)
        for p in me.polygons: p.use_smooth=True

# ============================ the Red Line carriage (Tel Aviv light rail), filling with different people ============================
def vary_person(PE,k,rng):
    """same base character, different person: new clothing colours, hair colour, body build"""
    TOPS=((0.10,0.18,0.42),(0.55,0.08,0.10),(0.12,0.30,0.18),(0.80,0.78,0.72),(0.95,0.60,0.15),(0.22,0.22,0.24),(0.45,0.55,0.70),(0.60,0.35,0.55),(0.75,0.70,0.40),(0.10,0.10,0.11))
    BOTS=((0.08,0.10,0.18),(0.25,0.22,0.18),(0.40,0.40,0.42),(0.06,0.06,0.07),(0.55,0.48,0.36),(0.18,0.24,0.38))
    HAIR=((0.02,0.015,0.01),(0.20,0.11,0.05),(0.55,0.40,0.20),(0.07,0.04,0.025),(0.40,0.16,0.07))
    top=TOPS[(k*3+1)%len(TOPS)]; bot=BOTS[(k*5+2)%len(BOTS)]; hair=HAIR[(k*2+1)%len(HAIR)]
    for o in PE.children_recursive:
        if o.type not in ('MESH','CURVES'): continue
        nm=o.name.lower(); tint=None
        if any(t in nm for t in ("casualsuit","sweater","t-shirt","shirt")): tint=top
        elif any(t in nm for t in ("pants","short02")): tint=bot
        elif "shoes" in nm: tint=tuple(c*0.7 for c in bot)
        elif "hair" in nm or "ponytail" in nm or "bob" in nm: tint=hair
        if tint is None: continue
        for sl in o.material_slots:
            if not sl.material: continue
            m=sl.material.copy(); sl.link='OBJECT'; sl.material=m
            nt=m.node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED' or n.type=='BSDF_HAIR_PRINCIPLED']
            for b in bs:
                if b.type=='BSDF_HAIR_PRINCIPLED':
                    try: b.parametrization='COLOR'; b.inputs["Color"].default_value=(*tint,1)
                    except Exception: pass
                    continue
                inp=b.inputs["Base Color"]
                if inp.is_linked:
                    src=inp.links[0].from_socket
                    hv=nt.nodes.new("ShaderNodeHueSaturation"); hv.inputs["Saturation"].default_value=0.0; L(nt,src,hv.inputs["Color"])
                    hv.inputs["Value"].default_value=0.75; mx=_mix(nt,1.0,hv.outputs["Color"],tuple(min(1.0,c*1.35) for c in tint),'MULTIPLY'); L(nt,mx,inp)
                else: inp.default_value=(*tint,1)
def train_car(n_people,squeeze=0.0):
    WH=pro_paint("trainwhite",(0.86,0.86,0.85),rough=0.45,var=0.03,bscale=300.0,bump=0.03)
    GRY=pro_paint("traingrey",(0.40,0.41,0.43),rough=0.5,var=0.04)
    RED=pro_paint("trainred",(0.62,0.05,0.06),rough=0.35,var=0.04,bscale=600.0,bump=0.02)
    FLOOR=pro_tiles("trainfloor",(0.32,0.33,0.35),(0.30,0.31,0.33),size=40.0,gw=0.0,rough=(0.5,0.75))
    SEAT=pro_fabric("seatmoquette",(0.06,0.10,0.30),(0.10,0.16,0.42),scale=70.0,sheen=0.5,weave=0.7,stripes=((0.65,0.08,0.10),0.35,0.08))
    # floor, walls with window bays, curved ceiling with LED strips
    box("tfloor",(0,2.5,0.15),(24,6.4,0.3),FLOOR,0.02)
    for k in range(-4,5): box("floorstrip",(k*2.6,0.3,0.31),(2.4,0.12,0.01),simple("pro_yellowstrip",(0.9,0.72,0.1),0.6,0.0),0.0) if k in (-2,0,2) else None
    box("tback_low",(0,5.6,2.0),(24,0.3,4.0),WH,0.05)
    box("tback_high",(0,5.6,9.4),(24,0.3,2.4),WH,0.05)
    for k in range(-5,6): box("tpillar",(k*2.4,5.55,6.2),(0.5,0.4,4.6),WH,0.1)
    TUN=pro_paint("tunnelwall",(0.10,0.10,0.11),rough=0.95,var=0.15,bscale=40.0,bump=0.4)
    box("tunnel",(0,9.5,8.0),(80,0.6,30),TUN,0.0)
    for k in range(-8,9): box("tunrib",(k*4.0,9.1,8.0),(0.4,0.3,30),pro_paint("tunrib",(0.14,0.14,0.15),rough=0.9),0.0)
    LMP=simple("pro_tunlamp",(1,0.9,0.7),0.4,0.0,emit=(1.0,0.85,0.6),es=8.0)
    for k in range(-6,7):
        x=k*4.4-((T*30)%4.4)
        box("tunlamp",(x,9.0,9.8),(1.6,0.12,0.14),LMP,0.03)
    box("cabletray",(0,9.0,6.8),(80,0.2,0.2),pro_metal("tray",(0.3,0.3,0.32),rough=0.5),0.0)
    for k in range(-5,5):
        x=k*2.4+1.2
        box("twinglass",(x,5.62,6.2),(1.9,0.03,4.4),WGLASS,0.0)
    o,_=grid_obj("ceiling",(0,2.5,10.0),24.0,6.8,4,24,WH,shape=lambda x,y: -0.9*((y-2.5)/3.4)**2)   # one curved ceiling panel
    thicken(o,0.08,1)
    LED=simple("pro_led",(1,1,1),0.3,0.0,emit=(1.0,0.98,0.95),es=6.0)
    for y in (1.2,3.8): box("ledstrip",(0,y,10.05),(22,0.35,0.05),LED,0.02)
    for sx in (-1,1): box("tend",(sx*12,2.5,5.5),(0.3,6.6,11),WH,0.05)
    box("enddoor",(11.8,2.5,4.0),(0.1,2.0,7.0),GRY,0.05)
    # seats (blue moquette with red accents), red poles and bars, red hanging handles
    for k in (-4,-2,2,4):
        x=k*2.4
        box("seatbase",(x,4.7,1.5),(2.2,1.3,1.4),GRY,0.08); s=box("seat",(x,4.6,2.3),(2.1,1.2,0.35),SEAT,0.12); s.modifiers.new("ss","SUBSURF").levels=1
        b=box("seatback",(x,5.25,3.4),(2.1,0.35,2.0),SEAT,0.12); b.modifiers.new("ss","SUBSURF").levels=1
        box("seatshell",(x,5.42,3.4),(2.2,0.08,2.1),GRY,0.04)
    for (x,y) in ((-7.2,1.6),(-3.6,2.0),(0.0,1.4),(3.6,2.0),(7.2,1.6),(-9.5,3.6),(9.5,3.6)):
        sweep([Vector((x,y,0.3)),Vector((x,y,10.0))],0.11,0,16,False,"redpole",(RED,None))
    for y in (1.0,4.0): sweep([Vector((-11,y,9.0)),Vector((11,y,9.0))],0.09,0,12,False,"redbar",(RED,None))
    for k in range(-10,11):
        for y in (1.0,4.0):
            x=k*1.05+(0.3 if y>2 else 0)
            sweep([Vector((x,y,9.0)),Vector((x,y,8.4))],0.04,0,6,False,"strap",(RED,None))
            bpy.ops.mesh.primitive_torus_add(major_radius=0.22,minor_radius=0.05,location=(x,y,8.15),rotation=(math.pi/2,0,0)); put(bpy.context.object,RED)
    # displays, route map, ads, door, signs
    for x in (-6.0,6.0):
        box("led",(x,4.2,9.6),(2.6,0.15,0.5),pro_paint("ledbox",(0.03,0.03,0.035),rough=0.4),0.05)
        txt(LEDT,(x,4.11,9.6),0.24*LEDS,simple("pro_ledamber",(1,0.55,0.1),0.4,0.0,emit=(1.0,0.5,0.08),es=5.0),rot=(math.pi/2,0,0),he=not os.environ.get("EN"))
    box("routemap",(0,5.38,8.3),(6.0,0.02,0.5),pro_paint("map",(0.94,0.94,0.92),rough=0.6),0.02)
    sweep([Vector((-2.7,5.36,8.3)),Vector((2.7,5.36,8.3))],0.04,0,8,False,"routeline",(RED,None))
    for k in range(14): sph(Vector((-2.7+k*0.415,5.35,8.3)),0.065,simple("pro_routedot",(0.98,0.98,0.98),0.4,0.0),(1,0.3,1),10)
    box("door",(-0.0,5.5,4.6),(2.6,0.12,8.0),GRY,0.04); box("doorglass",(0,5.43,6.0),(2.0,0.02,3.6),WGLASS,0.0)
    for sx in (-1,1): box("dooredge",(sx*1.3,5.42,4.6),(0.12,0.05,8.0),simple("pro_dooryel",(0.92,0.72,0.08),0.5,0.0),0.0)
    box("doorbtn",(1.7,5.40,4.2),(0.35,0.04,0.35),pro_paint("doorbtn",(0.1,0.55,0.25),rough=0.4),0.06)
    # people: up to ten, every one different (clothes, hair, height, pose); some hold the straps above
    r=random.Random(5)
    spots=[Vector(p) for p in ((0.2,2.3,0.3),(-2.0,2.7,0.3),(2.4,2.6,0.3),(-1.0,1.2,0.3),(1.3,1.0,0.3),(-4.3,1.9,0.3),(4.6,1.8,0.3),(-3.2,3.8,0.3),(3.3,3.8,0.3),(-0.6,3.9,0.3))]
    who=["man","woman","boy","girl","woman","man","girl","boy","man","woman"]
    poses=[("82_08",30),("79_36",300),("40_10",60),("82_08",200),("79_36",500),("40_10",200),("82_08",120),("79_38",250),("40_10",400),("82_08",400)]
    yaws=[0,25,-30,180,165,40,-45,15,-20,190]
    hold=[False,False,True,True,False,True,False,False,True,False]
    for k in range(min(n_people,len(spots))):
        p=spots[k]; b_,a_=poses[k]
        sc=U*r.uniform(0.94,1.05)*(1.06 if who[k] in ("boy","girl") else 1.0)
        PE=human(who[k],tuple(p),yaw=yaws[k]+r.uniform(-8,8),s=sc,bvh=b_,a=a_,frame=10+k*7,suffix="t%d"%k)
        PE.scale=(sc*r.uniform(0.96,1.08),sc*r.uniform(0.96,1.06),sc)
        vary_person(PE,k,r)
        if hold[k]:
            rig=rig_of(PE); bpy.context.view_layer.update()
            sh=rig.matrix_world@rig.pose.bones['upperarm_r'].head
            strap=Vector((sh.x+r.uniform(-0.3,0.3),1.0 if p.y<2.5 else 4.0,8.2))
            aim_local(rig,'r',sh.lerp(strap,0.5)+Vector((0.15,0,0.1)),strap,0,"strap%d"%k)

def lamp_night(R,k=1.0,morning=0.0):
    """moonlight through the window onto the bed (soft, cool), a faint cool bounce from the ceiling, morning sun when it comes"""
    l=light('AREA',(WC.x-1.0,WALLY+3.0,WC.z+1.5),6500*k*(1-morning),(0.55,0.66,1.0),5.0); aim(l,(0.5,6.0,2.5)); l.visible_glossy=False
    l=light('AREA',(3.0,5.0,16.0),380*k*(1-morning),(0.50,0.58,0.90),6.0); aim(l,(0.0,6.5,2.5)); l.visible_glossy=False
    aim(light('AREA',(-10,-8,13),110*k,(0.45,0.52,0.80),12),(1,7,2))
    if morning>0:
        aim(light('AREA',(WC.x-1.0,WALLY+3.0,WC.z+2.5),14000*morning,(1.0,0.78,0.52),4.0),(0.5,6.0,1.0))
        aim(light('AREA',(-10,-8,13),2200*morning,(0.85,0.85,0.95),12),(1,7,2))

# ============================ Red Line carriage, round 4b: a full car seen from inside, at real scale ============================
def hide_stage(world=(0.004,0.005,0.008),es=0.3):
    for o in STAGE_OBJS:
        o.hide_render=True
        if o.type=='LIGHT': o.data.energy=0.0
    bg=W.node_tree.nodes["Background"]; bg.inputs[0].default_value=(*world,1); bg.inputs[1].default_value=es
def sit_on(PE,rig,seat):
    """move a sitting character so his pelvis rests on the seat point"""
    bpy.context.view_layer.update(); pv=rig.matrix_world@rig.pose.bones['pelvis'].head
    PE.location+=seat-pv; bpy.context.view_layer.update()
def train_car(n_people,squeeze=0.0):
    """Tel Aviv Red Line (Alstom Citadis) car, 1 m = 5 units: 2.65 m wide, 2.3 m high. x runs along the car.
       White panels, curved ceiling with two LED strips, windows on both sides with the tunnel going by,
       blue moquette seats in facing pairs, red poles, red bars with hanging handles, double doors with yellow edges, displays."""
    hide_stage()
    WH=pro_paint("trainwhite",(0.86,0.86,0.85),rough=0.42,var=0.03,bscale=300.0,bump=0.03)
    GRY=pro_paint("traingrey",(0.36,0.37,0.39),rough=0.5,var=0.04)
    RED=pro_paint("trainred",(0.66,0.05,0.06),rough=0.32,var=0.04,bscale=600.0,bump=0.02)
    FLOOR=pro_tiles("trainfloor",(0.30,0.31,0.33),(0.29,0.30,0.32),size=60.0,gw=0.0,rough=(0.45,0.7))
    SEAT=pro_fabric("seatmoquette",(0.05,0.09,0.28),(0.09,0.15,0.40),scale=60.0,sheen=0.5,weave=0.7,stripes=((0.62,0.08,0.10),0.30,0.07))
    X0,X1,HW,WT=-36.0,36.0,6.6,9.8          # car ends, half width, wall top
    box("tfloor",(0,0,-0.15),(X1-X0,2*HW+0.6,0.3),FLOOR,0.0)
    for sy in (-1,1):
        y=sy*(HW+0.15)
        box("wall_low",(0,y,2.1),(X1-X0,0.3,4.2),WH,0.0)
        box("wall_top",(0,y,WT-0.4),(X1-X0,0.3,0.8),WH,0.0)
        box("sill",(0,y-sy*0.25,4.25),(X1-X0,0.5,0.12),GRY,0.03)
        x=X0+3.5
        while x<X1:
            box("pillar",(x,y-sy*0.05,6.75),(0.9,0.4,5.1),WH,0.08)
            box("winglass",(x+3.5,y,6.75),(6.2,0.03,5.0),WGLASS,0.0)
            x+=7.0
    # ceiling: one curved panel across the car, two LED strips, vents
    o,_=grid_obj("ceiling",(0,0,WT),X1-X0,2*HW+0.6,4,30,WH,shape=lambda x,y: 1.6*(1-(y/(HW+0.3))**2))
    o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); thicken(o,0.1,1)
    LED=simple("pro_led",(1,1,1),0.3,0.0,emit=(1.0,0.97,0.92),es=3.5)
    for sy in (-1,1):
        z=WT+1.6*(1-(2.9/(HW+0.3))**2)-0.06
        box("ledstrip",(0,sy*2.9,z),(X1-X0-2,0.5,0.06),LED,0.02)
    for k in range(-5,6): box("vent",(k*6.5,0,WT+1.55),(2.0,1.0,0.05),pro_paint("vent",(0.55,0.56,0.58),rough=0.5),0.02)
    # tunnel walls outside both sides, lights streaking by
    TUN=pro_paint("tunnelwall",(0.09,0.09,0.10),rough=0.95,var=0.18,bscale=30.0,bump=0.4)
    LMP=simple("pro_tunlamp",(1,0.9,0.7),0.4,0.0,emit=(1.0,0.82,0.55),es=9.0)
    for sy in (-1,1):
        box("tunnel",(0,sy*12.0,6.0),(200,0.6,30),TUN,0.0)
        for k in range(-12,13):
            x=k*8.0-((T*60)%8.0); box("tunlamp",(x,sy*11.6,8.5),(2.4,0.1,0.18),LMP,0.03)
        box("cable",(0,sy*11.6,4.5),(200,0.2,0.2),pro_metal("tcable",(0.2,0.2,0.21),rough=0.6),0.0)
    # end wall with the cab door
    box("endwall",(X1,0,6),(0.3,2*HW,12),WH,0.0); box("cabdoor",(X1-0.2,0,4.8),(0.1,3.6,9.4),GRY,0.05)
    box("endwin",(X1-0.25,0,7.0),(0.05,2.8,2.6),WGLASS,0.0)
    # doors on the +y side (double, yellow edges, glass)
    for dx in (-5.0,14.0):
        for s_ in (-1,1):
            box("doorleaf",(dx+s_*1.6,HW+0.05,4.9),(3.1,0.2,9.6),GRY,0.04)
            box("doorglass",(dx+s_*1.6,HW-0.06,6.3),(2.3,0.03,5.4),WGLASS,0.0)
            box("dooryel",(dx+s_*0.1,HW-0.08,4.9),(0.18,0.05,9.6),simple("pro_dooryel",(0.95,0.75,0.06),0.5,0.0),0.0)
        box("doorstrip",(dx,HW-1.0,0.02),(6.4,0.25,0.02),simple("pro_yellowstrip",(0.95,0.75,0.06),0.6,0.0),0.0)
        box("doorbtn",(dx+3.6,HW-0.1,5.0),(0.5,0.08,0.5),pro_paint("doorbtn",(0.1,0.55,0.25),rough=0.4),0.08)
    # seats in facing pairs (2 + 2), at both ends of the standing area
    def seat(x,y,face):
        box("seatbase",(x,y,1.1),(2.4,2.3,2.2),GRY,0.08)
        s=box("seat",(x+face*0.1,y,2.35),(2.4,2.2,0.45),SEAT,0.15); s.modifiers.new("ss","SUBSURF").levels=1
        b=box("seatback",(x-face*1.05,y,4.4),(0.45,2.2,3.6),SEAT,0.15); b.modifiers.new("ss","SUBSURF").levels=1
        box("seatshell",(x-face*1.32,y,4.4),(0.12,2.3,3.8),GRY,0.04)
        box("grab",(x-face*1.35,y,6.35),(0.25,1.2,0.25),RED,0.1)
    for (xa,xb) in ((-29.0,-21.5),(21.5,29.0)):
        for y in (-5.3,-2.95,2.95,5.3):
            seat(xa,y,1); seat(xb,y,-1)
    # red poles and bars with hanging handles
    poles=[(-19.0,-1.9),(-19.0,1.9),(-6.5,0.6),(0.0,-1.2),(6.0,1.0),(12.0,-0.6),(19.0,-1.9),(19.0,1.9)]
    for (x,y) in poles: sweep([Vector((x,y,0.0)),Vector((x,y,WT+1.4))],0.18,0,16,False,"redpole",(RED,None))
    for sy in (-1,1):
        sweep([Vector((X0+2,sy*2.3,9.2)),Vector((X1-2,sy*2.3,9.2))],0.15,0,12,False,"redbar",(RED,None))
        for k in range(-16,17):
            x=k*2.1+sy*0.5
            sweep([Vector((x,sy*2.3,9.2)),Vector((x,sy*2.3,8.5))],0.06,0,6,False,"strap",(RED,None))
            bpy.ops.mesh.primitive_torus_add(major_radius=0.33,minor_radius=0.08,location=(x,sy*2.3,8.15),rotation=(math.pi/2,0,math.pi/2)); put(bpy.context.object,RED)
    for x in (-12.0,12.0):
        box("ledbox",(x,0,WT+0.6),(0.3,4.2,0.9),pro_paint("ledbox",(0.03,0.03,0.035),rough=0.4),0.05)
        for sx in (-1,1): txt(LEDT,(x+sx*0.17,0,WT+0.6),0.42*LEDS,simple("pro_ledamber",(1,0.55,0.1),0.4,0.0,emit=(1.0,0.5,0.08),es=5.0),rot=(math.pi/2,0,sx*math.pi/2),he=not os.environ.get("EN"))
    box("routemap",(-5.0,HW-0.04,WT-0.4),(9.0,0.03,0.6),pro_paint("map",(0.94,0.94,0.92),rough=0.6),0.02)
    for sy in (-1,1):
        for k in range(-4,5): box("ad",(k*7.0+3.5,sy*(HW-0.02),WT-0.4),(5.0,0.02,0.6),nmat("pro_ad%d"%(k+5),[(0.2,((0.85,0.25,0.15),(0.15,0.35,0.70),(0.95,0.80,0.25),(0.20,0.60,0.35))[(k+5)%4]),(0.7,(0.95,0.95,0.92))],scale=2.0,detail=2.0,rough=0.6,bump=0.0),0.0)
    # lights inside the car
    for x in (-24.0,-12.0,0.0,12.0,24.0):
        l=light('AREA',(x,0,WT+1.2),520,(1.0,0.96,0.90),5.0); l.rotation_euler=(0,0,0)
    # passengers: two seated facing the camera, the rest standing in the aisle and by the doors, every one different
    r=random.Random(5)
    plan=[("woman",(-21.4,-4.1),-90,"sit",None),("man",(-21.4,4.1),-90,"sit",None),
          ("man",(-16.8,1.3),160,"79_36",300),("girl",(-15.8,3.4),-150,"82_08",30),("boy",(-15.0,-3.4),-30,"40_10",60),
          ("woman",(-13.6,1.4),-110,"79_36",500),("man",(-12.5,-1.7),40,"82_08",200),("girl",(-11.2,3.6),-60,"82_08",120),
          ("boy",(-10.2,0.2),170,"40_10",400),("woman",(-9.0,-3.2),-125,"79_38",250)]
    hold=[False,False,False,True,True,False,True,False,True,False]
    for k,(who,(x,y),yaw,pose,a_) in enumerate(plan[:max(2,n_people)]):
        for (px,py) in poles:                                      # keep clear of every pole
            d=Vector((x-px,y-py))
            if d.length<2.0: d=d.normalized() if d.length>0 else Vector((0,1)); x,y=px+d.x*2.0,py+d.y*2.0
        sc=U*r.uniform(0.95,1.04)*(1.04 if who in ("boy","girl") else 1.0)
        if pose=="sit":
            PE=human(who,(0,0,0),yaw=yaw,s=sc,bvh='13_01',a=1822,frame=20,suffix="t%d"%k); rig=rig_of(PE)
            sit_on(PE,rig,Vector((x,y,2.75)))
        else:
            PE=human(who,(x,y,0.0),yaw=yaw+r.uniform(-8,8),s=sc,bvh=pose,a=a_,frame=10+k*7,suffix="t%d"%k)
        PE.scale=(sc*r.uniform(0.97,1.07),sc*r.uniform(0.97,1.05),sc)
        vary_person(PE,k,r)
        if hold[k]:
            rig=rig_of(PE); bpy.context.view_layer.update()
            sh=rig.matrix_world@rig.pose.bones['upperarm_r'].head
            sy=1 if y>0 else -1; hx=round((sh.x-sy*0.5)/2.1)*2.1+sy*0.5
            strap=Vector((hx,sy*2.3,8.3))
            aim_local(rig,'r',sh.lerp(strap,0.5)+Vector((0,0,0.2)),strap,0,"strap%d"%k)

def cut_cell(c,w=9.4,l=14.2,t=1.5,n=16):
    """the same battery, with one corner cut away: the thin layers inside show on the cut faces
       (aluminium foil, dark cathode, white separator, black graphite, copper foil, ...)"""
    PM=pouch_mat()
    CA=pro_paint("cutcath",(0.10,0.11,0.13),rough=0.8,var=0.08,bscale=400.0,bump=0.3)
    AN=pro_paint("cutanode",(0.03,0.03,0.035),rough=0.5,var=0.06,bscale=400.0,bump=0.25)
    SE=pro_paint("cutsep",(0.90,0.90,0.91),rough=0.8,var=0.03)
    AL=pro_metal("cutal",(0.80,0.81,0.83),rough=0.5,aniso=0.1); CU=pro_metal("cutcu",(0.85,0.45,0.24),rough=0.45,aniso=0.1)
    seq=[AL,CA,SE,AN,CU,AN,SE,CA]
    x0,x1,y0,y1=c.x-w/2,c.x+w/2,c.y-l/2,c.y+l/2; xc,yc=c.x+w*0.12,c.y+l*0.08
    def L_(z,h,m,name):
        box(name,((x0+xc)/2,c.y,z),(xc-x0,l,h),m,0.0)
        box(name,((xc+x1)/2,(y0+yc)/2,z),(x1-xc,yc-y0,h),m,0.0)
    dz=t/n
    for k in range(n): L_(c.z+0.04+dz*(k+0.5),dz*0.98,seq[k%len(seq)],"cutlayer")
    L_(c.z+0.02,0.04,PM,"pouchbot"); L_(c.z+t+0.06,0.05,PM,"pouchtop")
    for sx in (-0.28,0.28): box("tab",(c.x+sx*w,y1+0.5,c.z+0.3),(w*0.16,1.0,0.03),pro_metal("nickel",(0.70,0.70,0.68),rough=0.3,aniso=0.2),0.01)
def label_overlay(path,items):
    """Hebrew labels on a still (the film gets the same labels in pcompose): items = [(text, x, y, size, arrow_to or None)] in 0..1 frame coords"""
    from PIL import Image, ImageDraw, ImageFont
    im=Image.open(path).convert('RGB'); W_,H_=im.size; d=ImageDraw.Draw(im)
    fh=os.path.join(here,'..','popcorn','rubik-he.ttf')
    for t_,x,y,sz,arr in items:
        f=ImageFont.truetype(fh,int(sz*W_)); s_=t_[::-1]
        bb=d.textbbox((0,0),s_,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]; px,py=x*W_-tw/2,y*H_-th/2
        d.rounded_rectangle((px-0.025*W_,py-0.012*H_,px+tw+0.025*W_,py+th+0.02*H_),radius=int(0.02*W_),fill=(18,18,22))
        d.text((px,py-bb[1]),s_,font=f,fill=(255,255,255))
        if arr:
            ax,ay=arr[0]*W_,arr[1]*H_; d.line((x*W_,py+th+0.02*H_,ax,ay),fill=(255,255,255),width=max(2,int(0.004*W_))); d.ellipse((ax-6,ay-6,ax+6,ay+6),outline=(255,210,120),width=3)
    im.save(path)
