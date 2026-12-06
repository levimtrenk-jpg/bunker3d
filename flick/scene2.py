import os
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"scene.py"),encoding="utf-8").read().split("# ---- scenes")[0]
exec(compile(_src,"scene_helpers","exec"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mathutils import Matrix
TMP=os.environ.get("TMPD","/tmp")
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(sz,b=False):
    try: return ImageFont.truetype(FB if b else FR,sz)
    except Exception: return ImageFont.load_default()
from PIL import features as _ft
_RAQM=_ft.check("raqm")
def heb(s): return s if _RAQM else s[::-1]
# ---------------------------------------------------------------- phone UI textures
def ui_img(kind,kn=0.7,path=None):
    W,H=1080,2340
    yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(0,1,W)[None,:]
    def blob(cx,cy,s): return np.exp(-(((xx-cx)**2)*1.0+((yy-cy)**2)*0.45)/s)
    r=0.05+0.30*blob(0.75,0.22,0.10)+0.10*blob(0.2,0.8,0.15)
    g=0.07+0.14*blob(0.75,0.22,0.10)+0.10*blob(0.3,0.9,0.12)
    b=0.20+0.55*blob(0.25,0.18,0.14)+0.25*blob(0.8,0.85,0.20)
    wp=(np.stack([r,g,b],-1).clip(0,1)*255).astype("uint8")
    im=Image.fromarray(wp).convert("RGB")
    if kind=="cam":
        a=np.random.RandomState(2).rand(H,W)*18+14
        im=Image.fromarray(np.stack([a*0.8,a*0.9,a*1.3],-1).clip(0,255).astype("uint8")).convert("RGB")
    d=ImageDraw.Draw(im,"RGBA")
    def status(col=(255,255,255,255)):
        d.text((70,52),"21:47",font=F(46,True),fill=col)
        for i in range(4): d.rounded_rectangle((830+i*18,86-8*i-6,840+i*18,86),radius=3,fill=col)
        d.rounded_rectangle((935,58,1010,92),radius=9,outline=col,width=4); d.rounded_rectangle((941,64,985,86),radius=4,fill=col); d.rectangle((1012,68,1016,82),fill=col)
        for rr in (28,18,8): d.arc((780-rr,95-rr,780+rr,95+rr),225,315,fill=col,width=4)
    if kind=="slider":
        ov=Image.new("RGBA",(W,H),(18,24,44,150)); im=Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB"); d=ImageDraw.Draw(im,"RGBA")
        status()
        d.text((80,170),"21:47",font=F(150,True),fill=(255,255,255,255)); d.text((88,350),"Sun, Dec 6",font=F(48),fill=(200,210,235,255))
        names=["Wi-Fi","בלוטות'","פנס","סיבוב","חיסכון","מטוס"]; cols=[(120,170,255),(255,255,255),(255,255,255),(255,255,255),(255,200,90),(255,255,255)]
        for i in range(6):
            cx=70+(i%2)*480; cy=470+(i//2)*190; on=i in (0,4)
            d.rounded_rectangle((cx,cy,cx+450,cy+160),radius=80,fill=(120,170,255,255) if on else (255,255,255,38))
            d.ellipse((cx+22,cy+22,cx+138,cy+138),fill=(255,255,255,60 if not on else 90))
            d.ellipse((cx+54,cy+54,cx+106,cy+106),outline=(255,255,255,235) if not on else (20,30,60,255),width=7)
            t=names[i]; tt=heb(t) if any("֐"<=c<="׿" for c in t) else t
            d.text((cx+170,cy+56),tt,font=F(44,True),fill=(20,30,60,255) if on else (240,244,255,255))
        sy=1400; d.rounded_rectangle((70,sy,1010,sy+150),radius=75,fill=(255,255,255,46))
        fw=int(940*(0.04+0.96*kn)); fw=max(fw,150)
        d.rounded_rectangle((70,sy,70+fw,sy+150),radius=75,fill=(226,232,246,255))
        ic=(40,50,80,255) if kn>0.08 else (255,255,255,255); cx,cy=145,sy+75
        d.ellipse((cx-24,cy-24,cx+24,cy+24),fill=ic)
        for k in range(8):
            a=k*math.pi/4; d.line((cx+34*math.cos(a),cy+34*math.sin(a),cx+48*math.cos(a),cy+48*math.sin(a)),fill=ic,width=7)
        d.rounded_rectangle((70,1620,1010,1900),radius=60,fill=(255,255,255,40)); d.ellipse((110,1660,330,1860),fill=(90,120,200,255))
        d.text((370,1690),heb("מוזיקה לשינה"),font=F(54,True),fill=(255,255,255,255)); d.text((370,1770),heb("רשימת השמעה"),font=F(40),fill=(200,210,235,255))
        d.rounded_rectangle((70,1940,1010,2200),radius=60,fill=(255,255,255,30)); d.text((120,1980),heb("הודעה חדשה"),font=F(48,True),fill=(255,255,255,235)); d.text((120,2060),heb("מה קורה? אתה ער?"),font=F(42),fill=(190,200,225,255))
        d.rounded_rectangle((420,2270,660,2284),radius=7,fill=(255,255,255,200))
    elif kind=="home":
        status(); d.text((90,330),"21:47",font=F(220,True),fill=(255,255,255,255)); d.text((98,570),heb("יום ראשון, 6 בדצמבר"),font=F(52),fill=(220,226,245,255))
        pal=[(66,133,244),(52,168,83),(251,188,5),(234,67,53),(171,71,188),(0,172,193),(255,112,67),(124,179,66),(236,64,122),(92,107,192),(0,150,136),(255,167,38),(66,66,66),(141,110,99),(3,169,244),(205,220,57)]
        for i,c in enumerate(pal):
            cx=95+(i%4)*235; cy=800+(i//4)*290
            d.rounded_rectangle((cx,cy,cx+175,cy+175),radius=52,fill=(*c,255)); d.ellipse((cx+52,cy+52,cx+123,cy+123),fill=(255,255,255,225))
            d.rounded_rectangle((cx+20,cy+196,cx+155,cy+212),radius=8,fill=(255,255,255,170))
        d.rounded_rectangle((60,2020,1020,2230),radius=90,fill=(255,255,255,50))
        for i in range(4):
            cx=110+i*235; d.rounded_rectangle((cx,2038,cx+175,2213),radius=52,fill=(*pal[i+4],255))
    elif kind=="cam":
        status(); d.ellipse((80,150,120,190),fill=(255,40,40,255)); d.text((140,148),"00:07",font=F(48,True),fill=(255,255,255,255))
        for k in (1,2):
            d.line((W*k/3,260,W*k/3,2000),fill=(255,255,255,50),width=3); d.line((0,260+(2000-260)*k/3,W,260+(2000-260)*k/3),fill=(255,255,255,50),width=3)
        d.rounded_rectangle((380,900,700,1220),radius=26,outline=(255,220,60,255),width=7)
        d.ellipse((470,2080,610,2220),fill=(255,60,60,255)); d.ellipse((450,2060,630,2240),outline=(255,255,255,255),width=9)
    else:
        status()
    im=im.convert("RGB"); p=path or f"{TMP}/ui_{kind}.png"; im.save(p); return p
# ---------------------------------------------------------------- materials
def skin_mat(n,col=(0.80,0.56,0.45),scale=1000,st=1.0,sss=0.3,rough=0.48,tint=False,wrinkle=0.0,lines=0.0):
    x=mat(n,col,rough,spec=0.45); t=x.node_tree; b=t.nodes["Principled BSDF"]
    try:
        b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(1.0,0.35,0.2); b.inputs["Subsurface Scale"].default_value=0.004
    except Exception as e: print("sss",e)
    tc=t.nodes.new("ShaderNodeTexCoord")
    vo=t.nodes.new("ShaderNodeTexVoronoi"); vo.feature='DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value=scale
    nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=scale*0.25; nz.inputs["Detail"].default_value=7
    ml=t.nodes.new("ShaderNodeMath"); ml.operation='MULTIPLY_ADD'; ml.inputs[1].default_value=0.6
    t.links.new(tc.outputs["Object"],vo.inputs["Vector"]); t.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    t.links.new(vo.outputs["Distance"],ml.inputs[0]); t.links.new(nz.outputs["Fac"],ml.inputs[2])
    bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=st; bp.inputs["Distance"].default_value=0.0008
    hout=ml.outputs[0]
    if lines>0:
        n3=t.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value=scale*0.22; n3.inputs["Detail"].default_value=3; n3.inputs["Distortion"].default_value=0.6
        t.links.new(tc.outputs["Object"],n3.inputs["Vector"])
        sb=t.nodes.new("ShaderNodeMath"); sb.operation='SUBTRACT'; sb.inputs[1].default_value=0.5; t.links.new(n3.outputs["Fac"],sb.inputs[0])
        ab=t.nodes.new("ShaderNodeMath"); ab.operation='ABSOLUTE'; t.links.new(sb.outputs[0],ab.inputs[0])
        lt=t.nodes.new("ShaderNodeMath"); lt.operation='LESS_THAN'; lt.inputs[1].default_value=0.0022; t.links.new(ab.outputs[0],lt.inputs[0])
        LM=lt
        ms=t.nodes.new("ShaderNodeMath"); ms.operation='MULTIPLY'; ms.inputs[1].default_value=lines*1.6; t.links.new(lt.outputs[0],ms.inputs[0])
        hs=t.nodes.new("ShaderNodeMath"); hs.operation='SUBTRACT'; t.links.new(ml.outputs[0],hs.inputs[0]); t.links.new(ms.outputs[0],hs.inputs[1]); hout=hs.outputs[0]
    t.links.new(hout,bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    # redness mottling
    n2=t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=40; n2.inputs["Detail"].default_value=4; t.links.new(tc.outputs["Object"],n2.inputs["Vector"])
    mx=t.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["A"].default_value=(*col,1); mx.inputs["B"].default_value=(col[0]*1.05,col[1]*0.78,col[2]*0.74,1)
    t.links.new(n2.outputs["Fac"],mx.inputs["Factor"]); colout=mx.outputs[2]
    if lines>0:
        dk=t.nodes.new("ShaderNodeMix"); dk.data_type='RGBA'; dk.inputs["B"].default_value=(col[0]*0.45,col[1]*0.30,col[2]*0.28,1)
        t.links.new(LM.outputs[0],dk.inputs["Factor"]); t.links.new(colout,dk.inputs["A"]); colout=dk.outputs[2]
    if tint:
        at=t.nodes.new("ShaderNodeAttribute"); at.attribute_name="tint"
        mm=t.nodes.new("ShaderNodeMix"); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs["Factor"].default_value=1.0
        t.links.new(colout,mm.inputs["A"]); t.links.new(at.outputs["Color"],mm.inputs["B"]); colout=mm.outputs[2]
    t.links.new(colout,b.inputs["Base Color"])
    if wrinkle>0:
        sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0])
        wv=t.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='Z'; wv.inputs["Scale"].default_value=70; wv.inputs["Distortion"].default_value=5; wv.inputs["Detail"].default_value=2
        t.links.new(tc.outputs["Object"],wv.inputs["Vector"])
        bp2=t.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value=wrinkle; bp2.inputs["Distance"].default_value=0.0006
        t.links.new(wv.outputs["Fac"],bp2.inputs["Height"]); t.links.new(bp.outputs["Normal"],bp2.inputs["Normal"]); t.links.new(bp2.outputs["Normal"],b.inputs["Normal"])
    return x
SKIN=skin_mat("skinA")
SKINF=skin_mat("skinF",(0.52,0.32,0.23),scale=1000,st=0.55,sss=0.15,lines=0.10)
SKINH=skin_mat("skinH",(0.80,0.57,0.46),scale=900,st=0.8,sss=0.35,tint=True,wrinkle=0.0)
HAIRM=mat("hair",(0.035,0.022,0.015),0.45,spec=0.6)
_hb=HAIRM.node_tree.nodes["Principled BSDF"]; _tc=HAIRM.node_tree.nodes.new("ShaderNodeTexCoord"); _nz=HAIRM.node_tree.nodes.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value=900; _nz.inputs["Detail"].default_value=3
_bp=HAIRM.node_tree.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value=0.5; _bp.inputs["Distance"].default_value=0.0006
HAIRM.node_tree.links.new(_tc.outputs["Object"],_nz.inputs["Vector"]); HAIRM.node_tree.links.new(_nz.outputs["Fac"],_bp.inputs["Height"]); HAIRM.node_tree.links.new(_bp.outputs["Normal"],_hb.inputs["Normal"])
METAL=mat("fmetal",(0.14,0.15,0.18),0.28,m=1.0)
GLASSB=mat("gblk",(0.004,0.004,0.006),0.04,coat=1.0,spec=0.8)
BACKG=mat("bckg",(0.025,0.04,0.09),0.22,coat=0.6)
def desk_mat(col=(0.07,0.045,0.032)):
    x=mat("desk",col,0.42,coat=0.25); noise_bump(x,14,0.25,0.001,"wood"); return x
def screen_mat2(path,bright,bands=0.0,scroll=0.0):
    x=bpy.data.materials.new("scr2"); x.use_nodes=True; t=x.node_tree
    for nd in list(t.nodes): t.nodes.remove(nd)
    tc=t.nodes.new("ShaderNodeTexCoord")
    it=t.nodes.new("ShaderNodeTexImage"); it.image=bpy.data.images.load(path); it.interpolation='Cubic'; it.extension='EXTEND'; t.links.new(tc.outputs["UV"],it.inputs["Vector"])
    col=it.outputs["Color"]
    if bands>0:
        w=t.nodes.new("ShaderNodeTexWave"); w.wave_type='BANDS'; w.bands_direction='Z'; w.inputs["Scale"].default_value=45; w.inputs["Distortion"].default_value=0.0; w.inputs["Phase Offset"].default_value=scroll
        t.links.new(tc.outputs["Object"],w.inputs["Vector"])
        cr=t.nodes.new("ShaderNodeMapRange"); cr.inputs[1].default_value=0.55; cr.inputs[2].default_value=0.62; cr.inputs[3].default_value=1.0; cr.inputs[4].default_value=1.0-bands
        t.links.new(w.outputs["Fac"],cr.inputs[0]); cm=t.nodes.new("ShaderNodeCombineColor"); [t.links.new(cr.outputs[0],cm.inputs[i]) for i in range(3)]
        mu=t.nodes.new("ShaderNodeMix"); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs["Factor"].default_value=1.0
        t.links.new(col,mu.inputs["A"]); t.links.new(cm.outputs[0],mu.inputs["B"]); col=mu.outputs[2]
    em=t.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value=bright; t.links.new(col,em.inputs["Color"])
    o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(em.outputs[0],o.inputs["Surface"]); return x
def glass_refl():
    x=bpy.data.materials.new("grefl"); x.use_nodes=True; t=x.node_tree
    for nd in list(t.nodes): t.nodes.remove(nd)
    gl=t.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value=0.03
    tr=t.nodes.new("ShaderNodeBsdfTransparent"); mx=t.nodes.new("ShaderNodeMixShader"); mx.inputs["Fac"].default_value=0.10
    o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs["Surface"]); return x
def quad_screen(w,h,y,m):
    bm=bmesh.new(); uvl=bm.loops.layers.uv.new("uv")
    vs=[bm.verts.new(p) for p in ((-w/2,y,-h/2),(w/2,y,-h/2),(w/2,y,h/2),(-w/2,y,h/2))]
    f=bm.faces.new(vs)
    for lp,uv in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): lp[uvl].uv=uv
    me=bpy.data.meshes.new("scrq"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("scrq",me); link(o); me.materials.append(m); return o
def phone2(loc,rot=(0,0,0),ui="home",kn=0.7,bright=1.6,bands=0.0,scroll=0.0,island=True):
    pb=bpy.data.objects.new("ph",None); link(pb); pb.location=loc; pb.rotation_euler=rot; P=[]
    P.append(box("body",(0,0,0),(0.0735,0.0078,0.1555),METAL,0.0052,8))
    P.append(box("back",(0,0.0030,0),(0.0705,0.0030,0.1525),BACKG,0.004,6))
    P.append(box("glass",(0,-0.00385,0),(0.0705,0.0009,0.1525),GLASSB,0.0034,6))
    sp=ui_img(ui,kn)
    P.append(quad_screen(0.0680,0.1495,-0.00440,screen_mat2(sp,bright,bands,scroll)))
    P.append(quad_screen(0.0690,0.1505,-0.00465,glass_refl()))
    P.append(cyl("punch",(0,-0.0046,0.0705),(0,-0.0049,0.0705),0.0017,GLASSB,24))
    for nm,z,h in (("vol",0.032,0.020),("pwr",0.003,0.013)): P.append(box(nm,(0.0371,0,z),(0.0010,0.0032,h),METAL,0.0004,2))
    P.append(box("usb",(0,0.0,-0.0777),(0.0095,0.0034,0.0012),mat("usbk",(0.002,0.002,0.003),0.6),0.0004,2))
    for k in range(6): P.append(cyl("spk%d"%k,(0.018+k*0.0038-0.003,0,-0.0776),(0.018+k*0.0038-0.003,0,-0.0784),0.0009,mat("spk",(0.002,0.002,0.003),0.6),12))
    if island:
        P.append(box("isl",(-0.012,0.0049,0.058),(0.030,0.0016,0.036),mat("isl",(0.01,0.012,0.02),0.12,coat=0.8),0.006,5))
        for i,(dx,dz) in enumerate([(-0.018,0.066),(-0.018,0.052),(-0.006,0.059)]):
            P.append(cyl("rg%d"%i,(dx,0.0058,dz),(dx,0.0066,dz),0.0062,METAL,32)); P.append(cyl("ln%d"%i,(dx,0.0066,dz),(dx,0.0070,dz),0.0046,mat("lens%d"%i,(0.015,0.02,0.06),0.05,m=0.2,coat=1.0),32))
        P.append(cyl("flash",(-0.006,0.0058,0.067),(-0.006,0.0062,0.067),0.0020,mat("fl",(0.9,0.85,0.6),0.3),16))
    for p in P: p.parent=pb
    return pb
# ---------------------------------------------------------------- realistic finger / digit
def finger_obj(name,p0,p1,r0=0.0092,r1=0.0080,up=(0,0,1),nail=True,curl=0.0,crease=1.0,mt=None):
    mt=mt or SKIN
    p0=Vector(p0); p1=Vector(p1); T=p1-p0; L=T.length; T.normalize(); upv=Vector(up).normalized(); B=T.cross(upv).normalized(); N=B.cross(T).normalized()
    rnd=random.Random(__import__('zlib').crc32(name.encode())&0xffff)
    joints=[(0.0185,0.0016),(0.0445,0.0020),(0.0865,0.0016)]
    sub=[(-0.0034,0.25),(-0.0016,0.5),(0.0,1.0),(0.0017,0.55),(0.0033,0.35),(0.0050,0.22)]
    cdat=[]
    for sj,dj in joints:
        for off,fa in sub: cdat.append((sj+off+rnd.uniform(-0.0004,0.0004),dj*fa*rnd.uniform(0.7,1.2)*crease))
    for _k in range(9): cdat.append((rnd.uniform(0.006,0.095),0.0005*rnd.uniform(0.6,1.4)*crease))
    RT=0.0074
    def surf(s,ang,extra=0.0):
        t=1.0-s/L; base=r0+(r1-r0)*t
        base*=1.0-0.10*math.exp(-(s/0.0095)**2)  # slight narrowing toward tip
        base*=1.0+0.08*math.exp(-((s-0.0185)/0.0052)**2)+0.11*math.exp(-((s-0.0445)/0.0062)**2)+0.09*math.exp(-((s-0.0865)/0.0062)**2)  # knuckles wider
        base*=1.0-0.03*math.exp(-((s-0.031)/0.0050)**2)-0.03*math.exp(-((s-0.065)/0.0080)**2)  # shafts slimmer
        if s<RT: sc=math.sqrt(max(0.0,1-((RT-s)/RT)**2))
        else: sc=1.0
        sn=math.sin(ang); w=max(0.0,sn)**0.8
        cr=0.0
        for sj,d in cdat: cr+=d*math.exp(-((s-sj)/0.00075)**2)
        # skin fold around nail
        phi=ang-math.pi/2
        nf=0.0
        if 0.0016<s<0.0128: nf=0.00032*math.exp(-((abs(phi)-0.60)/0.09)**2)
        cut=0.00050*math.exp(-((s-0.0131)/0.0007)**2)*math.exp(-(phi/0.5)**4)
        rr=(base-cr*w+cut-nf+extra)*sc
        wd=rr; hg=rr*(0.86 if sn>0 else 0.92)
        c=p0+T*(L-s)+N*(curl*math.sin(math.pi*t))
        return c+B*math.cos(ang)*wd+N*sn*hg
    M=56; ns=int(L/0.00045)
    bm=bmesh.new(); rings=[]
    uv=bm.loops.layers.uv.new("uv")
    for i in range(ns+1):
        s=L*(1-i/ns); rings.append([bm.verts.new(surf(s,2*math.pi*a/M)) for a in range(M)])
    for i in range(ns):
        for a in range(M):
            f=bm.faces.new((rings[i][a],rings[i][(a+1)%M],rings[i+1][(a+1)%M],rings[i+1][a]))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); link(o)
    for pg in me.polygons: pg.use_smooth=True
    me.materials.append(mt); out=[o]
    if nail:
        nl,nj=24,16; bm=bmesh.new(); uvl=bm.loops.layers.uv.new("uv"); g=[]
        for i in range(nl+1):
            row=[]
            for j in range(nj+1):
                s=0.0009+(0.0138-0.0009)*i/nl; ph=(j/nj-0.5)*2*0.62
                row.append(bm.verts.new(surf(s,math.pi/2+ph,0.00030)))
            g.append(row)
        for i in range(nl):
            for j in range(nj):
                f=bm.faces.new((g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]))
                for lp,(ii,jj) in zip(f.loops,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): lp[uvl].uv=(jj/nj,ii/nl)
        nme=bpy.data.meshes.new(name+"n"); bm.to_mesh(nme); bm.free(); no=bpy.data.objects.new(name+"n",nme); link(no)
        for pg in nme.polygons: pg.use_smooth=True
        sd=no.modifiers.new("s","SOLIDIFY"); sd.thickness=0.00022; sd.offset=-1
        NM=mat("nail"+name,(0.93,0.70,0.68),0.10,coat=1.0,spec=0.9); t=NM.node_tree; b=t.nodes["Principled BSDF"]
        tc=t.nodes.new("ShaderNodeTexCoord"); sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["UV"],sp.inputs[0])
        cr=t.nodes.new("ShaderNodeValToRGB"); el=cr.color_ramp.elements; el[0].position=0.0; el[0].color=(0.97,0.90,0.88,1); el[1].position=1.0; el[1].color=(0.80,0.52,0.45,1)
        e2=el.new(0.10); e2.color=(0.95,0.68,0.66,1); e3=el.new(0.78); e3.color=(0.95,0.66,0.64,1); e4=el.new(0.88); e4.color=(0.99,0.92,0.90,1)
        t.links.new(sp.outputs[1],cr.inputs["Fac"]); t.links.new(cr.outputs["Color"],b.inputs["Base Color"])
        wv=t.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='X'; wv.inputs["Scale"].default_value=34; wv.inputs["Distortion"].default_value=2.0
        t.links.new(tc.outputs["UV"],wv.inputs["Vector"]); bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.12; bp.inputs["Distance"].default_value=0.0001
        t.links.new(wv.outputs["Fac"],bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"])
        nme.materials.append(NM if not os.environ.get('DBGN') else gmat('dbg',(0,1,0),3,1.0)); out.append(no)
    return out
# ---------------------------------------------------------------- head (single smooth surface)
RX,RY,RZ=0.079,0.095,0.108
def sg(x,z,cx,cz,sx,sz): return math.exp(-(((x-cx)/sx)**2+((z-cz)/sz)**2)/2)
def face_disp(x,z,squint=1.0):
    ax=abs(x); d=0.0
    d+=0.017*sg(ax,z,0.0,0.014,0.0052,0.024)         # nose bridge
    d+=0.021*sg(ax,z,0.0,-0.021,0.0095,0.0085)       # nose ball
    d+=0.007*sg(ax,z,0.0125,-0.026,0.0065,0.0065)    # nostril wings
    d+=0.0105*sg(ax,z,0.033,0.052,0.024,0.0085)     # brow ridge
    d-=0.0065*sg(ax,z,0.0335,0.030,0.0155,0.0115)    # eye socket
    d+=(0.0030+0.0020*squint)*sg(ax,z,0.0335,0.0415,0.014,0.0042)   # upper lid
    d+=(0.0020+0.0020*squint)*sg(ax,z,0.0335,0.0185,0.013,0.0036)   # lower lid
    d+=0.0090*sg(ax,z,0.050,-0.008,0.022,0.019)      # cheekbone
    d+=0.0065*sg(ax,z,0.0,-0.0465,0.0145,0.0050)     # upper lip
    d+=0.0075*sg(ax,z,0.0,-0.0625,0.0160,0.0062)     # lower lip
    d-=0.0080*sg(ax,z,0.0,-0.0555,0.0165,0.0013)     # mouth line
    d+=0.0110*sg(ax,z,0.0,-0.098,0.0165,0.0120)      # chin
    d-=0.0035*sg(ax,z,0.0265,-0.038,0.0055,0.017)    # nasolabial fold
    d+=0.0050*sg(ax,z,0.0,0.080,0.040,0.025)         # forehead
    d-=0.0030*sg(ax,z,0.0335,0.0125,0.012,0.004)     # under-eye
    d-=0.0045*sg(ax,z,0.0,0.040,0.006,0.004)         # glabella
    return d
def head_pos(dv,squint=1.0):
    x,y,z=dv.x*RX,dv.y*RY,dv.z*RZ
    if z<-0.02:
        k=sm((-0.02-z)/0.09); x*=1-0.30*k; y*=1-0.08*k
    wf=sm((-dv.y-0.15)/0.45)
    if wf>0: y-=face_disp(x,z,squint)*wf
    return Vector((x,y,z))
def make_head(hx,hy,hz,squint=1.0):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=200,v_segments=128,radius=1.0)
    dirs=[v.co.copy() for v in bm.verts]
    for v,dv in zip(bm.verts,dirs): v.co=head_pos(dv,squint)+Vector((hx,hy,hz))
    me=bpy.data.meshes.new("head"); bm.to_mesh(me); bm.free(); ho=bpy.data.objects.new("head",me); link(ho)
    for pg in me.polygons: pg.use_smooth=True
    me.materials.append(SKINH)
    ca=me.color_attributes.new("tint",'FLOAT_COLOR','POINT')
    for vi,dv in enumerate(dirs):
        p=head_pos(dv,squint); x,z=p.x,p.z; ax=abs(x)
        wf=sm((-dv.y-0.15)/0.45)
        def G(cx,cz,sx,sz): return sg(ax,z,cx,cz,sx,sz)*wf
        r,g_,b_=1.0,1.0,1.0
        def mixc(c,w):
            nonlocal r,g_,b_
            r=r*(1-w)+c[0]*w; g_=g_*(1-w)+c[1]*w; b_=b_*(1-w)+c[2]*w
        mixc((1.0,0.84,0.80),0.8*G(0.050,-0.015,0.024,0.022))
        mixc((1.0,0.86,0.82),0.7*G(0.0,-0.020,0.012,0.010))
        mixc((0.78,0.50,0.50),0.95*G(0.0,-0.0465,0.014,0.0048)); mixc((0.80,0.52,0.52),0.95*G(0.0,-0.0625,0.015,0.0060))
        mixc((0.80,0.70,0.74),0.8*G(0.0335,0.0125,0.015,0.0060)); mixc((0.86,0.76,0.78),0.6*G(0.0335,0.034,0.016,0.008))
        if z<-0.045 and dv.y<0: mixc((0.90,0.84,0.82),0.5*sm((-0.045-z)/0.04)*wf)
        ca.data[vi].color=(r,g_,b_,1.0)
    # hair shell
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=100,v_segments=64,radius=1.0)
    keep=[]
    for f in bm.faces:
        c=f.calc_center_median()
        if c.z>0.62-0.25*max(0.0,-c.y) or (c.y>0.10 and c.z>-0.40) : keep.append(f)
    out=[f for f in bm.faces if f not in keep]; bmesh.ops.delete(bm,geom=out,context='FACES')
    for v in bm.verts:
        x,y,z=v.co.x*RX*1.06,v.co.y*RY*1.07,v.co.z*RZ*1.05
        if z<-0.02: k=sm((-0.02-z)/0.09); x*=1-0.30*k
        v.co=Vector((hx+x,hy+y+0.004,hz+z+0.004))
    hme=bpy.data.meshes.new("hair"); bm.to_mesh(hme); bm.free(); hobj=bpy.data.objects.new("hair",hme); link(hobj)
    for pg in hme.polygons: pg.use_smooth=True
    hme.materials.append(HAIRM)
    return ho,hobj
# ---------------------------------------------------------------- eye macro (patch with alpha opening + lid margin + lashes)
def eyeball2(loc,sc=1.0):
    ey=bpy.data.objects.new("eye",None); link(ey); ey.location=loc; ey.scale=(sc,sc,sc); P=[]
    scl=mat("scl",(0.92,0.87,0.82),0.28,spec=0.5)
    t=scl.node_tree; b=t.nodes["Principled BSDF"]; tc=t.nodes.new("ShaderNodeTexCoord")
    sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0])
    nz0=t.nodes.new("ShaderNodeTexNoise"); nz0.inputs["Scale"].default_value=70; nz0.inputs["Detail"].default_value=6
    t.links.new(tc.outputs["Object"],nz0.inputs["Vector"]); ra=t.nodes.new("ShaderNodeMapRange"); ra.inputs[1].default_value=0.60; ra.inputs[2].default_value=0.80
    t.links.new(nz0.outputs["Fac"],ra.inputs[0]); mx0=t.nodes.new("ShaderNodeMix"); mx0.data_type='RGBA'; mx0.inputs["A"].default_value=(0.93,0.89,0.85,1); mx0.inputs["B"].default_value=(0.85,0.50,0.46,1)
    t.links.new(ra.outputs[0],mx0.inputs["Factor"])
    # radial coordinate on the front of the ball
    at=t.nodes.new("ShaderNodeMath"); at.operation='ARCTAN2'; t.links.new(sp.outputs[2],at.inputs[0]); t.links.new(sp.outputs[0],at.inputs[1])
    am=t.nodes.new("ShaderNodeMath"); am.operation='MULTIPLY'; am.inputs[1].default_value=14.0; t.links.new(at.outputs[0],am.inputs[0])
    cx=t.nodes.new("ShaderNodeCombineXYZ"); t.links.new(sp.outputs[0],cx.inputs[0]); t.links.new(sp.outputs[2],cx.inputs[2])
    ln=t.nodes.new("ShaderNodeVectorMath"); ln.operation='LENGTH'; t.links.new(cx.outputs[0],ln.inputs[0])
    rm=t.nodes.new("ShaderNodeMath"); rm.operation='MULTIPLY'; rm.inputs[1].default_value=140.0; t.links.new(ln.outputs["Value"],rm.inputs[0])
    nv=t.nodes.new("ShaderNodeCombineXYZ"); t.links.new(am.outputs[0],nv.inputs[0]); t.links.new(rm.outputs[0],nv.inputs[1])
    nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.0; nz.inputs["Detail"].default_value=6; nz.inputs["Roughness"].default_value=0.7
    t.links.new(nv.outputs[0],nz.inputs["Vector"])
    rp=t.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=(0.07,0.035,0.012,1); rp.color_ramp.elements[1].color=(0.80,0.48,0.16,1); t.links.new(nz.outputs["Fac"],rp.inputs["Fac"])
    lm=t.nodes.new("ShaderNodeMapRange"); lm.inputs[1].default_value=0.0024; lm.inputs[2].default_value=0.0033; t.links.new(ln.outputs["Value"],lm.inputs[0])
    mx=t.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["B"].default_value=(0.02,0.012,0.008,1)
    t.links.new(lm.outputs[0],mx.inputs["Factor"]); t.links.new(rp.outputs["Color"],mx.inputs["A"])
    isir=t.nodes.new("ShaderNodeMath"); isir.operation='LESS_THAN'; isir.inputs[1].default_value=0.0034; t.links.new(ln.outputs["Value"],isir.inputs[0])
    m1=t.nodes.new("ShaderNodeMix"); m1.data_type='RGBA'; t.links.new(isir.outputs[0],m1.inputs["Factor"]); t.links.new(mx0.outputs[2],m1.inputs["A"]); t.links.new(mx.outputs[2],m1.inputs["B"])
    ispu=t.nodes.new("ShaderNodeMath"); ispu.operation='LESS_THAN'; ispu.inputs[1].default_value=0.0014; t.links.new(ln.outputs["Value"],ispu.inputs[0])
    m2=t.nodes.new("ShaderNodeMix"); m2.data_type='RGBA'; m2.inputs["B"].default_value=(0.0,0.0,0.0,1); t.links.new(ispu.outputs[0],m2.inputs["Factor"]); t.links.new(m1.outputs[2],m2.inputs["A"])
    es=t.nodes.new("ShaderNodeMapRange"); es.inputs[1].default_value=0.0049; es.inputs[2].default_value=0.0088; t.links.new(ln.outputs["Value"],es.inputs[0])
    m3=t.nodes.new("ShaderNodeMix"); m3.data_type='RGBA'; m3.inputs["B"].default_value=(0.42,0.27,0.25,1); t.links.new(es.outputs[0],m3.inputs["Factor"]); t.links.new(m2.outputs[2],m3.inputs["A"])
    zs=t.nodes.new("ShaderNodeMapRange"); zs.inputs[1].default_value=0.0013; zs.inputs[2].default_value=0.0090; zs.inputs[4].default_value=0.0; zs.inputs[3].default_value=0.0
    t.links.new(sp.outputs[2],zs.inputs[0])
    zs.inputs[4].default_value=0.80
    m4=t.nodes.new("ShaderNodeMix"); m4.data_type='RGBA'; m4.inputs["B"].default_value=(0.05,0.03,0.03,1); t.links.new(zs.outputs[0],m4.inputs["Factor"]); t.links.new(m3.outputs[2],m4.inputs["A"])
    t.links.new(m4.outputs[2],b.inputs["Base Color"])
    P.append(sph("sclera",(0,0,0),0.0108,scl))
    _cm=glass_refl(); _cm.node_tree.nodes["Mix Shader"].inputs["Fac"].default_value=0.10
    P.append(sph("cornea",(0,-0.0092,0),0.0037,_cm,(1,0.62,1)))
    for p in P: p.parent=ey
    return ey
def eye_patch(gap=0.0165,y0=-0.0112):
    AX=0.0150; hu=gap*0.60; hl=gap*0.40
    def edge_z(xn,up):
        u=max(0.0,1-xn*xn); h=(hu if up else hl)*(u**0.85)*(1+0.10*xn)
        return -0.0010*xn+(h if up else -h)
    def sdist(x,z):
        xn=x/AX; off=-0.0010*xn; zz=z-off; up=zz>=0
        u=max(0.0,1-xn*xn); h=(hu if up else hl)*(u**0.85)*(1+0.10*xn)
        e=abs(zz)-h
        if abs(xn)>1: e=max(e,(abs(xn)-1)*AX)
        return e
    cols=[]; msk=[]
    nx,nz=300,360; X0,X1,Z0,Z1=-0.085,0.085,-0.11,0.11
    bm=bmesh.new(); g=[]
    for j in range(nz+1):
        z=Z0+(Z1-Z0)*j/nz; row=[]
        for i in range(nx+1):
            x=X0+(X1-X0)*i/nx
            d=0.0
            xo=-x   # outer side positive
            # --- skull / soft-tissue relief (broad, soft shapes)
            bz=0.036+0.07*x-2.2*x*x                                              # arched brow ridge
            d+=0.0095*math.exp(-((z-bz)/0.0100)**2)*math.exp(-(x/0.036)**2)       # supraorbital ridge
            d+=0.0030*sg(x,z,0,0.072,0.050,0.026)                                # forehead
            d-=0.0042*math.exp(-((z-0.0275)/0.0050)**2)*math.exp(-(x/0.026)**2)  # upper lid sulcus (groove under brow)
            d+=0.0022*sg(x,z,0,0.0115,0.022,0.0075)                              # upper lid dome over globe
            d+=0.0050*sg(x,z,0,-0.0125,0.021,0.0055)                             # lower lid / globe roll
            d+=0.0095*sg(x,z,-0.016,-0.048,0.038,0.020)                   # cheekbone (outer)
            d+=0.0045*sg(x,z,0.005,-0.048,0.045,0.018)                           # cheek
            d-=0.0030*math.exp(-((z-(-0.0285+8.0*x*x))/0.0032)**2)*math.exp(-(x/0.030)**2)  # tear trough
            d+=0.0016*sg(x,z,0,-0.0205+5.0*x*x,0.022,0.0045)                     # eye bag
            d+=0.0170*sg(x,z,0.046,0.0,0.014,0.045)                              # nose bridge side
            d-=0.0030*sg(x,z,0.027,0.012,0.010,0.016)                            # inner canthus pit
            d-=0.0040*(1/(1+math.exp(-(-x-0.020)/0.010)))                        # temple recedes
            d-=0.0060*sg(x,z,0.0,0.004,0.028,0.026)   # orbit recess
            # crow's feet (outer corner)
            ox_=-(x+0.0185); oz_=z-0.001; rr_=math.hypot(ox_,oz_)
            if ox_>0.0 and 0.003<rr_<0.022:
                aa=math.atan2(oz_,ox_); env=math.sin(math.pi*min(1.0,(rr_-0.003)/0.019))
                for ak in (-0.50,-0.20,0.10,0.38):
                    d-=0.0005*env*math.exp(-((aa-ak)/0.045)**2)
            d-=0.0100*(1-math.exp(-(x/0.012)**2))*math.exp(-(x/0.045)**2)*math.exp(-(z/0.020)**2)   # lids wrap around the globe
            e=sdist(x,z); d+=0.0013*math.exp(-(max(e,0.0)/0.0016)**2)*(1.0 if e>-0.0004 else 0.0)   # lid thickness
            msk.append(e)
            ao=math.exp(-max(e,0.0)/0.0030); w=0.62*ao
            cr_,cg_,cb_=1.0,1.0,1.0
            cr_=cr_*(1-w)+0.66*w; cg_=cg_*(1-w)+0.45*w; cb_=cb_*(1-w)+0.41*w
            wr=0.22*math.exp(-(max(e,0.0)/0.0009)**2); cr_=cr_*(1-wr)+1.0*wr; cg_=cg_*(1-wr)+0.70*wr; cb_=cb_*(1-wr)+0.68*wr
            k_=0.22*math.exp(-((z-0.0275)/0.006)**2)*math.exp(-(x/0.028)**2); cr_*=1-0.5*k_; cg_*=1-0.6*k_; cb_*=1-0.6*k_     # sulcus shadow
            k_=0.12*math.exp(-((z-0.016)/0.009)**2)*math.exp(-(x/0.026)**2); cr_*=1-0.5*k_; cg_*=1-0.7*k_; cb_*=1-0.7*k_            # lid tone
            k_=0.28*math.exp(-((z+0.028)/0.006)**2)*math.exp(-(x/0.026)**2); cr_*=1-0.5*k_; cg_*=1-k_*1.1; cb_*=1-0.3*k_         # under-eye
            k_=0.30*sg(x,z,0.030,0.006,0.010,0.018); cr_*=1-0.3*k_; cg_*=1-k_; cb_*=1-k_                                        # inner corner shade
            ao2=0.50*math.exp(-(max(0.0,math.hypot(x/0.034,(z-0.004)/0.040)-0.45)/0.55)**2)*(1.0 if True else 0.0); ao2=min(0.55,ao2)*(0.5+0.5*math.tanh((0.012-z)/-0.02+0.3))
            ao3=0.40*math.exp(-(math.hypot((x-0.02)/0.016,(z-0.004)/0.030))**2)
            kk=1-min(0.6,ao2+ao3); cr_*=kk**0.92; cg_*=kk**1.05; cb_*=kk**1.02
            cols.append((cr_,cg_,cb_,1.0))
            row.append(bm.verts.new((x,y0-d,z)))
        g.append(row)
    for j in range(nz):
        for i in range(nx): bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
    me=bpy.data.meshes.new("patch"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("patch",me); link(o)
    for pg in me.polygons: pg.use_smooth=True
    _t=me.color_attributes.new("tint",'FLOAT_COLOR','POINT'); _m=me.color_attributes.new("msk",'FLOAT_COLOR','POINT')
    for vi in range(len(cols)): _t.data[vi].color=cols[vi]; _m.data[vi].color=(msk[vi]*1000.0,0,0,1)
    x=skin_mat("skinP",(0.80,0.56,0.45),scale=1500,st=0.22,sss=0.35,tint=True)
    t=x.node_tree; b=t.nodes["Principled BSDF"]
    tc=t.nodes.new("ShaderNodeTexCoord"); sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0])
    def mathn(op,a=None,b_=None,v=None):
        n=t.nodes.new("ShaderNodeMath"); n.operation=op
        if a is not None: t.links.new(a,n.inputs[0])
        if b_ is not None: t.links.new(b_,n.inputs[1])
        if v is not None: n.inputs[1].default_value=v
        return n
    at2=t.nodes.new("ShaderNodeAttribute"); at2.attribute_name="msk"; sc_=t.nodes.new("ShaderNodeSeparateColor"); t.links.new(at2.outputs["Color"],sc_.inputs[0])
    al=mathn('LESS_THAN',sc_.outputs[0],None,0.0)
    tr=t.nodes.new("ShaderNodeBsdfTransparent"); mx=t.nodes.new("ShaderNodeMixShader"); mx.inputs["Fac"].default_value=0.10
    o=t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs["Surface"]); return x
def quad_screen(w,h,y,m):
    bm=bmesh.new(); uvl=bm.loops.layers.uv.new("uv")
    vs=[bm.verts.new(p) for p in ((-w/2,y,-h/2),(w/2,y,-h/2),(w/2,y,h/2),(-w/2,y,h/2))]
    f=bm.faces.new(vs)
    for lp,uv in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): lp[uvl].uv=uv
    me=bpy.data.meshes.new("scrq"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("scrq",me); link(o); me.materials.append(m); return o
def phone2(loc,rot=(0,0,0),ui="home",kn=0.7,bright=1.6,bands=0.0,scroll=0.0,island=True):
    pb=bpy.data.objects.new("ph",None); link(pb); pb.location=loc; pb.rotation_euler=rot; P=[]
    P.append(box("body",(0,0,0),(0.0735,0.0078,0.1555),METAL,0.0052,8))
    P.append(box("back",(0,0.0030,0),(0.0705,0.0030,0.1525),BACKG,0.004,6))
    P.append(box("glass",(0,-0.00385,0),(0.0705,0.0009,0.1525),GLASSB,0.0034,6))
    sp=ui_img(ui,kn)
    P.append(quad_screen(0.0680,0.1495,-0.00440,screen_mat2(sp,bright,bands,scroll)))
    P.append(quad_screen(0.0690,0.1505,-0.00465,glass_refl()))
    P.append(cyl("punch",(0,-0.0046,0.0705),(0,-0.0049,0.0705),0.0017,GLASSB,24))
    for nm,z,h in (("vol",0.032,0.020),("pwr",0.003,0.013)): P.append(box(nm,(0.0371,0,z),(0.0010,0.0032,h),METAL,0.0004,2))
    P.append(box("usb",(0,0.0,-0.0777),(0.0095,0.0034,0.0012),mat("usbk",(0.002,0.002,0.003),0.6),0.0004,2))
    for k in range(6): P.append(cyl("spk%d"%k,(0.018+k*0.0038-0.003,0,-0.0776),(0.018+k*0.0038-0.003,0,-0.0784),0.0009,mat("spk",(0.002,0.002,0.003),0.6),12))
    if island:
        P.append(box("isl",(-0.012,0.0049,0.058),(0.030,0.0016,0.036),mat("isl",(0.01,0.012,0.02),0.12,coat=0.8),0.006,5))
        for i,(dx,dz) in enumerate([(-0.018,0.066),(-0.018,0.052),(-0.006,0.059)]):
            P.append(cyl("rg%d"%i,(dx,0.0058,dz),(dx,0.0066,dz),0.0062,METAL,32)); P.append(cyl("ln%d"%i,(dx,0.0066,dz),(dx,0.0070,dz),0.0046,mat("lens%d"%i,(0.015,0.02,0.06),0.05,m=0.2,coat=1.0),32))
        P.append(cyl("flash",(-0.006,0.0058,0.067),(-0.006,0.0062,0.067),0.0020,mat("fl",(0.9,0.85,0.6),0.3),16))
    for p in P: p.parent=pb
    return pb
# ---------------------------------------------------------------- realistic finger / digit
def finger_obj(name,p0,p1,r0=0.0092,r1=0.0080,up=(0,0,1),nail=True,curl=0.0,crease=1.0,mt=None):
    mt=mt or SKIN
    p0=Vector(p0); p1=Vector(p1); T=p1-p0; L=T.length; T.normalize(); upv=Vector(up).normalized(); B=T.cross(upv).normalized(); N=B.cross(T).normalized()
    rnd=random.Random(__import__('zlib').crc32(name.encode())&0xffff)
    joints=[(0.0185,0.0016),(0.0445,0.0020),(0.0865,0.0016)]
    sub=[(-0.0034,0.25),(-0.0016,0.5),(0.0,1.0),(0.0017,0.55),(0.0033,0.35),(0.0050,0.22)]
    cdat=[]
    for sj,dj in joints:
        for off,fa in sub: cdat.append((sj+off+rnd.uniform(-0.0004,0.0004),dj*fa*rnd.uniform(0.7,1.2)*crease))
    for _k in range(9): cdat.append((rnd.uniform(0.006,0.095),0.0005*rnd.uniform(0.6,1.4)*crease))
    RT=0.0074
    def surf(s,ang,extra=0.0):
        t=1.0-s/L; base=r0+(r1-r0)*t
        base*=1.0-0.10*math.exp(-(s/0.0095)**2)  # slight narrowing toward tip
        base*=1.0+0.08*math.exp(-((s-0.0185)/0.0052)**2)+0.11*math.exp(-((s-0.0445)/0.0062)**2)+0.09*math.exp(-((s-0.0865)/0.0062)**2)  # knuckles wider
        base*=1.0-0.03*math.exp(-((s-0.031)/0.0050)**2)-0.03*math.exp(-((s-0.065)/0.0080)**2)  # shafts slimmer
        if s<RT: sc=math.sqrt(max(0.0,1-((RT-s)/RT)**2))
        else: sc=1.0
        sn=math.sin(ang); w=max(0.0,sn)**0.8
        cr=0.0
        for sj,d in cdat: cr+=d*math.exp(-((s-sj)/0.00075)**2)
        # skin fold around nail
        phi=ang-math.pi/2
        nf=0.0
        if 0.0016<s<0.0128: nf=0.00032*math.exp(-((abs(phi)-0.60)/0.09)**2)
        cut=0.00050*math.exp(-((s-0.0131)/0.0007)**2)*math.exp(-(phi/0.5)**4)
        rr=(base-cr*w+cut-nf+extra)*sc
        wd=rr; hg=rr*(0.86 if sn>0 else 0.92)
        c=p0+T*(L-s)+N*(curl*math.sin(math.pi*t))
        return c+B*math.cos(ang)*wd+N*sn*hg
    M=56; ns=int(L/0.00045)
    bm=bmesh.new(); rings=[]
    uv=bm.loops.layers.uv.new("uv")
    for i in range(ns+1):
        s=L*(1-i/ns); rings.append([bm.verts.new(surf(s,2*math.pi*a/M)) for a in range(M)])
    for i in range(ns):
        for a in range(M):
            f=bm.faces.new((rings[i][a],rings[i][(a+1)%M],rings[i+1][(a+1)%M],rings[i+1][a]))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); link(o)
    for pg in me.polygons: pg.use_smooth=True
    me.materials.append(mt); out=[o]
    if nail:
        nl,nj=24,16; bm=bmesh.new(); uvl=bm.loops.layers.uv.new("uv"); g=[]
        for i in range(nl+1):
            row=[]
            for j in range(nj+1):
                s=0.0009+(0.0138-0.0009)*i/nl; ph=(j/nj-0.5)*2*0.62
                row.append(bm.verts.new(surf(s,math.pi/2+ph,0.00030)))
            g.append(row)
        for i in range(nl):
            for j in range(nj):
                f=bm.faces.new((g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]))
                for lp,(ii,jj) in zip(f.loops,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): lp[uvl].uv=(jj/nj,ii/nl)
        nme=bpy.data.meshes.new(name+"n"); bm.to_mesh(nme); bm.free(); no=bpy.data.objects.new(name+"n",nme); link(no)
        for pg in nme.polygons: pg.use_smooth=True
        sd=no.modifiers.new("s","SOLIDIFY"); sd.thickness=0.00022; sd.offset=-1
        NM=mat("nail"+name,(0.93,0.70,0.68),0.10,coat=1.0,spec=0.9); t=NM.node_tree; b=t.nodes["Principled BSDF"]
        tc=t.nodes.new("ShaderNodeTexCoord"); sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["UV"],sp.inputs[0])
        cr=t.nodes.new("ShaderNodeValToRGB"); el=cr.color_ramp.elements; el[0].position=0.0; el[0].color=(0.97,0.90,0.88,1); el[1].position=1.0; el[1].color=(0.80,0.52,0.45,1)
        e2=el.new(0.10); e2.color=(0.95,0.68,0.66,1); e3=el.new(0.78); e3.color=(0.95,0.66,0.64,1); e4=el.new(0.88); e4.color=(0.99,0.92,0.90,1)
        t.links.new(sp.outputs[1],cr.inputs["Fac"]); t.links.new(cr.outputs["Color"],b.inputs["Base Color"])
        wv=t.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='X'; wv.inputs["Scale"].default_value=34; wv.inputs["Distortion"].default_value=2.0
        t.links.new(tc.outputs["UV"],wv.inputs["Vector"]); bp=t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.12; bp.inputs["Distance"].default_value=0.0001
        t.links.new(wv.outputs["Fac"],bp.inputs["Height"]); t.links.new(bp.outputs["Normal"],b.inputs["Normal"])
        nme.materials.append(NM if not os.environ.get('DBGN') else gmat('dbg',(0,1,0),3,1.0)); out.append(no)
    return out
# ---------------------------------------------------------------- head (single smooth surface)
RX,RY,RZ=0.079,0.095,0.108
def sg(x,z,cx,cz,sx,sz): return math.exp(-(((x-cx)/sx)**2+((z-cz)/sz)**2)/2)
def face_disp(x,z,squint=1.0):
    ax=abs(x); d=0.0
    d+=0.017*sg(ax,z,0.0,0.014,0.0052,0.024)         # nose bridge
    d+=0.021*sg(ax,z,0.0,-0.021,0.0095,0.0085)       # nose ball
    d+=0.007*sg(ax,z,0.0125,-0.026,0.0065,0.0065)    # nostril wings
    d+=0.0105*sg(ax,z,0.033,0.052,0.024,0.0085)     # brow ridge
    d-=0.0065*sg(ax,z,0.0335,0.030,0.0155,0.0115)    # eye socket
    d+=(0.0030+0.0020*squint)*sg(ax,z,0.0335,0.0415,0.014,0.0042)   # upper lid
    d+=(0.0020+0.0020*squint)*sg(ax,z,0.0335,0.0185,0.013,0.0036)   # lower lid
    d+=0.0090*sg(ax,z,0.050,-0.008,0.022,0.019)      # cheekbone
    d+=0.0065*sg(ax,z,0.0,-0.0465,0.0145,0.0050)     # upper lip
    d+=0.0075*sg(ax,z,0.0,-0.0625,0.0160,0.0062)     # lower lip
    d-=0.0080*sg(ax,z,0.0,-0.0555,0.0165,0.0013)     # mouth line
    d+=0.0110*sg(ax,z,0.0,-0.098,0.0165,0.0120)      # chin
    d-=0.0035*sg(ax,z,0.0265,-0.038,0.0055,0.017)    # nasolabial fold
    d+=0.0050*sg(ax,z,0.0,0.080,0.040,0.025)         # forehead
    d-=0.0030*sg(ax,z,0.0335,0.0125,0.012,0.004)     # under-eye
    d-=0.0045*sg(ax,z,0.0,0.040,0.006,0.004)         # glabella
    return d
def head_pos(dv,squint=1.0):
    x,y,z=dv.x*RX,dv.y*RY,dv.z*RZ
    if z<-0.02:
        k=sm((-0.02-z)/0.09); x*=1-0.30*k; y*=1-0.08*k
    wf=sm((-dv.y-0.15)/0.45)
    if wf>0: y-=face_disp(x,z,squint)*wf
    return Vector((x,y,z))
def make_head(hx,hy,hz,squint=1.0):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=200,v_segments=128,radius=1.0)
    dirs=[v.co.copy() for v in bm.verts]
    for v,dv in zip(bm.verts,dirs): v.co=head_pos(dv,squint)+Vector((hx,hy,hz))
    me=bpy.data.meshes.new("head"); bm.to_mesh(me); bm.free(); ho=bpy.data.objects.new("head",me); link(ho)
    for pg in me.polygons: pg.use_smooth=True
    me.materials.append(SKINH)
    ca=me.color_attributes.new("tint",'FLOAT_COLOR','POINT')
    for vi,dv in enumerate(dirs):
        p=head_pos(dv,squint); x,z=p.x,p.z; ax=abs(x)
        wf=sm((-dv.y-0.15)/0.45)
        def G(cx,cz,sx,sz): return sg(ax,z,cx,cz,sx,sz)*wf
        r,g_,b_=1.0,1.0,1.0
        def mixc(c,w):
            nonlocal r,g_,b_
            r=r*(1-w)+c[0]*w; g_=g_*(1-w)+c[1]*w; b_=b_*(1-w)+c[2]*w
        mixc((1.0,0.84,0.80),0.8*G(0.050,-0.015,0.024,0.022))
        mixc((1.0,0.86,0.82),0.7*G(0.0,-0.020,0.012,0.010))
        mixc((0.78,0.50,0.50),0.95*G(0.0,-0.0465,0.014,0.0048)); mixc((0.80,0.52,0.52),0.95*G(0.0,-0.0625,0.015,0.0060))
        mixc((0.80,0.70,0.74),0.8*G(0.0335,0.0125,0.015,0.0060)); mixc((0.86,0.76,0.78),0.6*G(0.0335,0.034,0.016,0.008))
        if z<-0.045 and dv.y<0: mixc((0.90,0.84,0.82),0.5*sm((-0.045-z)/0.04)*wf)
        ca.data[vi].color=(r,g_,b_,1.0)
    # hair shell
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=100,v_segments=64,radius=1.0)
    keep=[]
    for f in bm.faces:
        c=f.calc_center_median()
        if c.z>0.62-0.25*max(0.0,-c.y) or (c.y>0.10 and c.z>-0.40) : keep.append(f)
    out=[f for f in bm.faces if f not in keep]; bmesh.ops.delete(bm,geom=out,context='FACES')
    for v in bm.verts:
        x,y,z=v.co.x*RX*1.06,v.co.y*RY*1.07,v.co.z*RZ*1.05
        if z<-0.02: k=sm((-0.02-z)/0.09); x*=1-0.30*k
        v.co=Vector((hx+x,hy+y+0.004,hz+z+0.004))
    hme=bpy.data.meshes.new("hair"); bm.to_mesh(hme); bm.free(); hobj=bpy.data.objects.new("hair",hme); link(hobj)
    for pg in hme.polygons: pg.use_smooth=True
    hme.materials.append(HAIRM)
    return ho,hobj
# ---------------------------------------------------------------- eye macro (patch with alpha opening + lid margin + lashes)
def eyeball2(loc,sc=1.0):
    ey=bpy.data.objects.new("eye",None); link(ey); ey.location=loc; ey.scale=(sc,sc,sc); P=[]
    scl=mat("scl",(0.92,0.87,0.82),0.28,spec=0.5)
    t=scl.node_tree; b=t.nodes["Principled BSDF"]; tc=t.nodes.new("ShaderNodeTexCoord")
    sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0])
    nz0=t.nodes.new("ShaderNodeTexNoise"); nz0.inputs["Scale"].default_value=70; nz0.inputs["Detail"].default_value=6
    t.links.new(tc.outputs["Object"],nz0.inputs["Vector"]); ra=t.nodes.new("ShaderNodeMapRange"); ra.inputs[1].default_value=0.60; ra.inputs[2].default_value=0.80
    t.links.new(nz0.outputs["Fac"],ra.inputs[0]); mx0=t.nodes.new("ShaderNodeMix"); mx0.data_type='RGBA'; mx0.inputs["A"].default_value=(0.93,0.89,0.85,1); mx0.inputs["B"].default_value=(0.85,0.50,0.46,1)
    t.links.new(ra.outputs[0],mx0.inputs["Factor"])
    # radial coordinate on the front of the ball
    at=t.nodes.new("ShaderNodeMath"); at.operation='ARCTAN2'; t.links.new(sp.outputs[2],at.inputs[0]); t.links.new(sp.outputs[0],at.inputs[1])
    am=t.nodes.new("ShaderNodeMath"); am.operation='MULTIPLY'; am.inputs[1].default_value=14.0; t.links.new(at.outputs[0],am.inputs[0])
    cx=t.nodes.new("ShaderNodeCombineXYZ"); t.links.new(sp.outputs[0],cx.inputs[0]); t.links.new(sp.outputs[2],cx.inputs[2])
    ln=t.nodes.new("ShaderNodeVectorMath"); ln.operation='LENGTH'; t.links.new(cx.outputs[0],ln.inputs[0])
    rm=t.nodes.new("ShaderNodeMath"); rm.operation='MULTIPLY'; rm.inputs[1].default_value=140.0; t.links.new(ln.outputs["Value"],rm.inputs[0])
    nv=t.nodes.new("ShaderNodeCombineXYZ"); t.links.new(am.outputs[0],nv.inputs[0]); t.links.new(rm.outputs[0],nv.inputs[1])
    nz=t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.0; nz.inputs["Detail"].default_value=6; nz.inputs["Roughness"].default_value=0.7
    t.links.new(nv.outputs[0],nz.inputs["Vector"])
    rp=t.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=(0.07,0.035,0.012,1); rp.color_ramp.elements[1].color=(0.80,0.48,0.16,1); t.links.new(nz.outputs["Fac"],rp.inputs["Fac"])
    lm=t.nodes.new("ShaderNodeMapRange"); lm.inputs[1].default_value=0.0024; lm.inputs[2].default_value=0.0033; t.links.new(ln.outputs["Value"],lm.inputs[0])
    mx=t.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs["B"].default_value=(0.02,0.012,0.008,1)
    t.links.new(lm.outputs[0],mx.inputs["Factor"]); t.links.new(rp.outputs["Color"],mx.inputs["A"])
    isir=t.nodes.new("ShaderNodeMath"); isir.operation='LESS_THAN'; isir.inputs[1].default_value=0.0034; t.links.new(ln.outputs["Value"],isir.inputs[0])
    m1=t.nodes.new("ShaderNodeMix"); m1.data_type='RGBA'; t.links.new(isir.outputs[0],m1.inputs["Factor"]); t.links.new(mx0.outputs[2],m1.inputs["A"]); t.links.new(mx.outputs[2],m1.inputs["B"])
    ispu=t.nodes.new("ShaderNodeMath"); ispu.operation='LESS_THAN'; ispu.inputs[1].default_value=0.0014; t.links.new(ln.outputs["Value"],ispu.inputs[0])
    m2=t.nodes.new("ShaderNodeMix"); m2.data_type='RGBA'; m2.inputs["B"].default_value=(0.0,0.0,0.0,1); t.links.new(ispu.outputs[0],m2.inputs["Factor"]); t.links.new(m1.outputs[2],m2.inputs["A"])
    es=t.nodes.new("ShaderNodeMapRange"); es.inputs[1].default_value=0.0049; es.inputs[2].default_value=0.0088; t.links.new(ln.outputs["Value"],es.inputs[0])
    m3=t.nodes.new("ShaderNodeMix"); m3.data_type='RGBA'; m3.inputs["B"].default_value=(0.42,0.27,0.25,1); t.links.new(es.outputs[0],m3.inputs["Factor"]); t.links.new(m2.outputs[2],m3.inputs["A"])
    zs=t.nodes.new("ShaderNodeMapRange"); zs.inputs[1].default_value=0.0013; zs.inputs[2].default_value=0.0090; zs.inputs[4].default_value=0.0; zs.inputs[3].default_value=0.0
    t.links.new(sp.outputs[2],zs.inputs[0])
    zs.inputs[4].default_value=0.80
    m4=t.nodes.new("ShaderNodeMix"); m4.data_type='RGBA'; m4.inputs["B"].default_value=(0.05,0.03,0.03,1); t.links.new(zs.outputs[0],m4.inputs["Factor"]); t.links.new(m3.outputs[2],m4.inputs["A"])
    t.links.new(m4.outputs[2],b.inputs["Base Color"])
    P.append(sph("sclera",(0,0,0),0.0108,scl))
    _cm=glass_refl(); _cm.node_tree.nodes["Mix Shader"].inputs["Fac"].default_value=0.10
    P.append(sph("cornea",(0,-0.0092,0),0.0037,_cm,(1,0.62,1)))
    for p in P: p.parent=ey
    return ey
def eye_patch(gap=0.0165,y0=-0.0112):
    AX=0.0150; hu=gap*0.60; hl=gap*0.40
    def edge_z(xn,up):
        u=max(0.0,1-xn*xn); h=(hu if up else hl)*(u**0.85)*(1+0.10*xn)
        return -0.0010*xn+(h if up else -h)
    def sdist(x,z):
        xn=x/AX; off=-0.0010*xn; zz=z-off; up=zz>=0
        u=max(0.0,1-xn*xn); h=(hu if up else hl)*(u**0.85)*(1+0.10*xn)
        e=abs(zz)-h
        if abs(xn)>1: e=max(e,(abs(xn)-1)*AX)
        return e
    def relief(x,z):
        d=0.0
        xo=-x   # outer side positive
        # --- skull / soft-tissue relief (broad, soft shapes)
        bz=0.036+0.07*x-2.2*x*x                                              # arched brow ridge
        d+=0.0095*math.exp(-((z-bz)/0.0100)**2)*math.exp(-(x/0.036)**2)       # supraorbital ridge
        d+=0.0030*sg(x,z,0,0.072,0.050,0.026)                                # forehead
        d-=0.0042*math.exp(-((z-0.0275)/0.0050)**2)*math.exp(-(x/0.026)**2)  # upper lid sulcus (groove under brow)
        d+=0.0022*sg(x,z,0,0.0115,0.022,0.0075)                              # upper lid dome over globe
        d+=0.0050*sg(x,z,0,-0.0125,0.021,0.0055)                             # lower lid / globe roll
        d+=0.0095*sg(x,z,-0.016,-0.048,0.038,0.020)                   # cheekbone (outer)
        d+=0.0045*sg(x,z,0.005,-0.048,0.045,0.018)                           # cheek
        d-=0.0030*math.exp(-((z-(-0.0285+8.0*x*x))/0.0032)**2)*math.exp(-(x/0.030)**2)  # tear trough
        d+=0.0016*sg(x,z,0,-0.0205+5.0*x*x,0.022,0.0045)                     # eye bag
        d+=0.0170*sg(x,z,0.046,0.0,0.014,0.045)                              # nose bridge side
        d-=0.0030*sg(x,z,0.027,0.012,0.010,0.016)                            # inner canthus pit
        d-=0.0040*(1/(1+math.exp(-(-x-0.020)/0.010)))                        # temple recedes
        # crow's feet (outer corner)
        ox_=-(x+0.0185); oz_=z-0.001; rr_=math.hypot(ox_,oz_)
        if ox_>0.0 and 0.003<rr_<0.022:
            aa=math.atan2(oz_,ox_); env=math.sin(math.pi*min(1.0,(rr_-0.003)/0.019))
            for ak in (-0.50,-0.20,0.10,0.38):
                d-=0.0005*env*math.exp(-((aa-ak)/0.045)**2)
        d-=0.0100*(1-math.exp(-(x/0.012)**2))*math.exp(-(x/0.045)**2)*math.exp(-(z/0.020)**2)   # lids wrap around the globe
        e=sdist(x,z); d+=0.0013*math.exp(-(max(e,0.0)/0.0016)**2)*(1.0 if e>-0.0004 else 0.0)   # lid thickness
        return d,e
    cols=[]; msk=[]
    nx,nz=300,360; X0,X1,Z0,Z1=-0.085,0.085,-0.11,0.11
    bm=bmesh.new(); g=[]
    for j in range(nz+1):
        z=Z0+(Z1-Z0)*j/nz; row=[]
        for i in range(nx+1):
            x=X0+(X1-X0)*i/nx
            d,e=relief(x,z)
            msk.append(e)
            ao=math.exp(-max(e,0.0)/0.0030); w=0.62*ao
            cr_,cg_,cb_=1.0,1.0,1.0
            cr_=cr_*(1-w)+0.66*w; cg_=cg_*(1-w)+0.45*w; cb_=cb_*(1-w)+0.41*w
            wr=0.22*math.exp(-(max(e,0.0)/0.0009)**2); cr_=cr_*(1-wr)+1.0*wr; cg_=cg_*(1-wr)+0.70*wr; cb_=cb_*(1-wr)+0.68*wr
            k_=0.22*math.exp(-((z-0.0275)/0.006)**2)*math.exp(-(x/0.028)**2); cr_*=1-0.5*k_; cg_*=1-0.6*k_; cb_*=1-0.6*k_     # sulcus shadow
            k_=0.12*math.exp(-((z-0.016)/0.009)**2)*math.exp(-(x/0.026)**2); cr_*=1-0.5*k_; cg_*=1-0.7*k_; cb_*=1-0.7*k_            # lid tone
            k_=0.28*math.exp(-((z+0.028)/0.006)**2)*math.exp(-(x/0.026)**2); cr_*=1-0.5*k_; cg_*=1-k_*1.1; cb_*=1-0.3*k_         # under-eye
            k_=0.30*sg(x,z,0.030,0.006,0.010,0.018); cr_*=1-0.3*k_; cg_*=1-k_; cb_*=1-k_                                        # inner corner shade
            ao2=0.50*math.exp(-(max(0.0,math.hypot(x/0.034,(z-0.004)/0.040)-0.45)/0.55)**2)*(1.0 if True else 0.0); ao2=min(0.55,ao2)*(0.5+0.5*math.tanh((0.012-z)/-0.02+0.3))
            ao3=0.40*math.exp(-(math.hypot((x-0.02)/0.016,(z-0.004)/0.030))**2)
            kk=1-min(0.6,ao2+ao3); cr_*=kk**0.92; cg_*=kk**1.05; cb_*=kk**1.02
            cols.append((cr_,cg_,cb_,1.0))
            row.append(bm.verts.new((x,y0-d,z)))
        g.append(row)
    for j in range(nz):
        for i in range(nx): bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
    me=bpy.data.meshes.new("patch"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("patch",me); link(o)
    for pg in me.polygons: pg.use_smooth=True
    _t=me.color_attributes.new("tint",'FLOAT_COLOR','POINT'); _m=me.color_attributes.new("msk",'FLOAT_COLOR','POINT')
    for vi in range(len(cols)): _t.data[vi].color=cols[vi]; _m.data[vi].color=(msk[vi]*1000.0,0,0,1)
    x=skin_mat("skinP",(0.80,0.56,0.45),scale=1500,st=0.22,sss=0.35,tint=True)
    t=x.node_tree; b=t.nodes["Principled BSDF"]
    tc=t.nodes.new("ShaderNodeTexCoord"); sp=t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Object"],sp.inputs[0])
    def mathn(op,a=None,b_=None,v=None):
        n=t.nodes.new("ShaderNodeMath"); n.operation=op
        if a is not None: t.links.new(a,n.inputs[0])
        if b_ is not None: t.links.new(b_,n.inputs[1])
        if v is not None: n.inputs[1].default_value=v
        return n
    x2=mathn('MULTIPLY',sp.outputs[0],None,1/AX); x2b=mathn('MULTIPLY',x2.outputs[0],x2.outputs[0])
    gt=mathn('GREATER_THAN',sp.outputs[2],None,0.0)
    hz=mathn('MULTIPLY',gt.outputs[0],None,(hu-hl)); hz2=mathn('ADD',hz.outputs[0],None,hl)
    zz=mathn('DIVIDE',sp.outputs[2],hz2.outputs[0]); zzb=mathn('MULTIPLY',zz.outputs[0],zz.outputs[0])
    q=mathn('ADD',x2b.outputs[0],zzb.outputs[0]); al=mathn('GREATER_THAN',q.outputs[0],None,1.0)
    tr=t.nodes.new("ShaderNodeBsdfTransparent"); mxs=t.nodes.new("ShaderNodeMixShader"); outn=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]
    t.links.new(al.outputs[0],mxs.inputs["Fac"]); t.links.new(tr.outputs[0],mxs.inputs[1]); t.links.new(b.outputs["BSDF"],mxs.inputs[2]); t.links.new(mxs.outputs[0],outn.inputs["Surface"])
    me.materials.append(x)
    # lid margin tube
    def ring(z_s,y_off,rad,name,mt,inset=0.0):
        cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=4; cu.use_fill_caps=False
        sp_=cu.splines.new('POLY'); N=96; sp_.points.add(N-1)
        for k in range(N):
            a=2*math.pi*k/N; xn=math.cos(a); zz_=edge_z(xn,math.sin(a)>0)
            sp_.points[k].co=(AX*xn*(1-inset*0.02),y0-relief(AX*xn,zz_)[0]-y_off,zz_*(1-inset),1)
        sp_.use_cyclic_u=True; ob=bpy.data.objects.new(name,cu); link(ob); cu.materials.append(mt); return ob
    ring(0,0.0003,0.00038,"margin",mat("lidm",(0.42,0.25,0.23),0.35,spec=0.4))
    # lashes
    lm=mat("lash",(0.015,0.010,0.008),0.45); rr=random.Random(5)
    def lash(a,up,L,curl):
        xn=math.cos(a); px,pz=AX*xn,edge_z(xn,up); sgz=1.0 if up else -1.0
        e_=1e-3; m_=(edge_z(min(0.999,xn+e_),up)-edge_z(max(-0.999,xn-e_),up))/((2*e_)*AX)
        nx_,nz_=-m_*sgz,sgz; nl=math.hypot(nx_,nz_); nx_/=nl; nz_/=nl
        ox_=-1.0 if xn<0.2 else 0.0
        vx,vz=nx_+0.95*xn-0.20+rr.uniform(-0.12,0.12),nz_; vl=math.hypot(vx,vz); vx/=vl; vz/=vl
        cu=bpy.data.curves.new("ls","CURVE"); cu.dimensions='3D'; cu.bevel_depth=0.00019; cu.bevel_resolution=2
        sp_=cu.splines.new('POLY'); sp_.points.add(7)
        x_,z_,y_=px,pz,y0-relief(px,pz)[0]-0.0003
        for k in range(8):
            u=k/7
            sp_.points[k].co=(x_,y_,z_,1); sp_.points[k].radius=max(0.10,1.0-0.9*u**1.4)
            step=L/7; vz2=vz+sgz*curl*u*0.9; vx2=vx*(1-0.3*u); n_=math.hypot(vx2,vz2)
            x_+=vx2/n_*step; z_+=vz2/n_*step; y_-=0.0004+0.0010*u
        ob=bpy.data.objects.new("lsh",cu); link(ob); cu.materials.append(lm)
    for k in range(44):
        t_=k/43; a=math.pi*(0.05+0.90*t_)+rr.uniform(-0.03,0.03)
        prof=0.40+0.60*math.sin(math.pi*min(1.0,t_*1.02))**0.7
        lash(a,True,0.0070*prof*rr.uniform(0.75,1.2),rr.uniform(1.6,2.6))
    for k in range(22):
        t_=k/21; a=-math.pi*(0.10+0.80*t_)+rr.uniform(-0.03,0.03)
        lash(a,False,0.0030*(0.6+0.4*math.sin(math.pi*t_))*rr.uniform(0.7,1.2),0.35)
    return o
def eye_interior():
    # dark socket + caruncle behind the opening
    sph("socket",(0,0.017,0),0.022,mat("sock",(0.30,0.12,0.10),0.6),(1.2,0.7,1.0))
    sph("caruncle",(0.0120,-0.0030,-0.0010),0.0030,mat("car",(0.70,0.30,0.28),0.25,coat=0.5),(1.0,0.8,1.2))
# ---------------------------------------------------------------- scenes
CTT=CT
def ang_cam(c,t,lens,fs): return camera(c,t,lens=lens,fstop=fs)
if SCN==1:
    # top-down: finger drags the brightness slider
    T10=CT*10.0 if os.environ.get("CLIP10") else None
    kn=(0.88-0.60*sm(min(1.0,T10/7.0))) if T10 is not None else 0.88-0.62*sm(CTT)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.6
    box("desk",(0,0,-0.01),(1.2,1.2,0.02),desk_mat(),0.003,2)
    br=0.10+0.32*kn
    if T10 is not None and T10>7.4 and (int((T10-7.4)*24)//2)%2==1: br*=0.55   # flicker hint: not really dimmer
    phone2((0,0,0.0039),(math.radians(-90),0,0),ui="slider",kn=kn,bright=br)
    sx=-0.034+0.0680*(70+max(int(940*(0.04+0.96*kn)),150))/1080.0   # slider fill end on screen (local x)
    tipx=-0.034+0.068*((70+max(int(940*(0.04+0.96*kn)),150)-60)/1080.0)
    sy=(0.5-(1400+75)/2340.0)*0.1495
    tip=Vector((tipx,sy-0.0012,0.0054)); dirv=Vector((-0.14,0.90,-0.40)).normalized()
    for ob in finger_obj("idx",tip-dirv*0.115,tip,r0=0.0136,r1=0.0122,up=(0.05,0.40,0.92),curl=0.008,mt=SKINF): pass
    area("key",(-0.22,-0.02,0.10),(0,-0.04,0.004),0.55,0.08,(1.0,0.90,0.80)); area("rimb",(0.20,0.15,0.20),(0,0,0),0.8,0.2,(0.5,0.6,1.0)); area("warm",(0.05,-0.25,0.15),(0,-0.03,0),0.10,0.3,(1.0,0.7,0.5))
    if T10 is not None:
        _u=T10/10.0; _c=camera(lerp((0.0,-0.05,0.27),(0.014,-0.062,0.205),_u*_u*(3-2*_u)),(0.0,-0.05,0.0),lens=70,fstop=16.0); _c.rotation_euler=(math.radians(5-2*_u),0,math.radians(-6+3*_u))
    else:
        _c=camera((0.0,-0.05,0.26),(0.0,-0.05,0.0),lens=70,fstop=16.0); _c.rotation_euler=(math.radians(5),0,math.radians(-6))
elif SCN==11:
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.6
    box("desk",(0,0,-0.01),(1.2,1.2,0.02),desk_mat(),0.003,2)
    tip=Vector((0,0,0.0054)); dirv=Vector((-0.16,0.80,-0.52)).normalized()
    finger_obj("idx",tip-dirv*0.105,tip,r0=0.0095,r1=0.0082,up=(0.10,0.45,0.89),curl=0.010)
    area("key",(0.12,0.08,0.20),(0,0,0),1.2,0.12,(0.9,0.88,0.85)); area("warm",(-0.20,-0.20,0.15),(0,0,0),0.8,0.3,(1.0,0.7,0.5))
    _c=camera((0.0,-0.045,0.130),(0.0,-0.012,0.004),lens=85,fstop=32.0)
elif SCN==2:
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.5
    wood=mat("wd",(0.22,0.12,0.06),0.5,coat=0.2); lin=mat("lin",(0.28,0.31,0.46),0.9); blk_=mat("blkt",(0.07,0.11,0.26),0.85); wall=mat("wall",(0.05,0.07,0.13),0.8)
    bg_floor((0.02,0.025,0.05),sz=4)
    box("wall",(0,0.60,0.10),(2.6,0.02,1.2),wall,0.01,2); box("headboard",(0,0.52,0.05),(1.0,0.05,0.6),wood,0.02,3)
    box("mattress",(0,0.18,-0.28),(1.3,0.80,0.14),lin,0.04,3)
    sph("pillow",(0,0.40,-0.04),0.22,mat("pil",(0.55,0.58,0.72),0.9),(1.3,0.5,0.75)); sph("pillow2",(0.30,0.42,-0.10),0.18,mat("pil2",(0.42,0.46,0.66),0.9),(1.2,0.45,0.7))
    sph("blanket",(0,-0.10,-0.14),0.55,blk_,(1.2,0.8,0.28))
    box("night",(0.82,0.38,-0.20),(0.30,0.28,0.45),wood,0.01,3); cyl("glassw",(0.82,0.34,0.04),(0.82,0.34,0.10),0.025,mat("gl2",(0.7,0.8,1.0),0.05,spec=1.0),32)
    box("book",(0.80,0.42,0.035),(0.14,0.10,0.025),mat("bk",(0.5,0.1,0.1),0.7),0.004,2); cyl("clk",(0.9,0.30,0.035),(0.9,0.30,0.075),0.03,emi("clkm",(1.0,0.2,0.1),2.0),24)
    box("window",(-0.9,0.58,0.15),(0.5,0.01,0.7),emi("win",(0.15,0.25,0.6),0.9),0.005,2)
    hx,hy,hz=0.0,0.36,0.25
    ho,hair=make_head(hx,hy,hz,2.4)
    cyl("neck",(hx,hy+0.010,hz-0.075),(hx,hy+0.03,hz-0.20),0.047,SKIN,40)
    sph("torso",(hx,0.42,hz-0.30),0.17,mat("tsh",(0.16,0.17,0.24),0.85),(1.6,0.75,0.9))
    for sg_ in (-1,1):
        yb=head_pos(Vector((0,0,0)),1.0).y
        sx_=RX*0.995; sph("ear%d"%sg_,(hx+sg_*sx_,hy+0.004,hz-0.012),0.022,SKIN,(0.35,0.85,1.3))
    for sg_ in (-1,1):
        ex=0.0335; zq=0.0300
        yfront=-RY*math.sqrt(max(0.0,1-(ex/RX)**2-(zq/RZ)**2))-face_disp(ex,zq,2.4)*1.0
        e=eyeball2((hx+sg_*ex,hy+yfront+0.0095,hz+zq),1.22); e.rotation_euler=(0.36,0,0)
        ye=hy+yfront+0.0095
        sph("lidU%d"%sg_,(hx+sg_*ex,ye-0.0050,hz+zq+0.0112),0.0150,SKIN,(1.15,1.0,0.36)); sph("lidL%d"%sg_,(hx+sg_*ex,ye-0.0050,hz+zq-0.0105),0.0145,SKIN,(1.10,1.0,0.26))
        sph("lash%d"%sg_,(hx+sg_*ex,ye-0.0172,hz+zq+0.0050),0.0118,mat("lsh3",(0.03,0.02,0.015),0.5),(1.0,0.05,0.022))
        box("brow%d"%sg_,(hx+sg_*ex*1.05,ye-0.0165,hz+zq+0.0255),(0.036,0.0068,0.0050),HAIRM,0.0025,2,rot=(0,math.radians(sg_*5),0))
    phone2((0,0.07,0.0),(math.radians(-12),0,math.radians(180)),ui="home",kn=0.7,bright=5.0)
    # fingers wrapped around the back (nails toward camera)
    ends=[0.034,0.030,0.032,0.037]
    for sg_ in (-1,1):
        for k,zz in enumerate([0.041,0.014,-0.013,-0.040]):
            finger_obj("f%d_%d"%(sg_,k),(sg_*0.078,0.069,zz-0.003*k),(sg_*ends[k],0.058,zz+0.004),r0=0.0079,r1=0.0069,up=(0,-1,0.2),curl=-0.004,crease=1.5,mt=SKINF)
        sph("palm%d"%sg_,(sg_*0.093,0.078,-0.002),0.036,SKIN,(0.65,1.0,1.55)); cyl("arm%d"%sg_,(sg_*0.100,0.080,-0.05),(sg_*0.18,0.17,-0.34),0.027,SKIN,40)
    area("moon",(-0.9,0.45,0.30),(0,0.3,0.1),6,0.6,(0.25,0.35,0.7)); area("warm",(0.0,-0.5,0.10),(0,0.3,0.2),2.0,0.5,(1.0,0.7,0.5)); area("under",(0,0.0,-0.10),(0,0.34,0.22),9,0.15,(0.5,0.65,1.0))
    a=math.radians(-22+44*sm(CTT)); R=0.95
    camera((R*math.sin(a),0.30-R*math.cos(a),0.30+0.03*sm(CTT)),(0,0.30,0.32),lens=70,fstop=9.0)
elif SCN in (3,4):
    nx,ny,p=34,46,0.0016; housing(nx,ny,p)
    if SCN==3: pixels(nx,ny,p,st=0.9)
    else:
        _ph=CTT*70.0; pixels(nx,ny,p,lambda i,j:((j*0.55-_ph)%9.0)<5.2,seed=1,st=0.9)
    area("amb",(0,-0.2,0.1),(0,0,0),0.15,0.3,(0.3,0.4,0.9))
    z=lerp((0.0,-0.075,0.045),(0.012,-0.025,0.012),sm(CTT)) if SCN==3 else lerp((0.01,-0.06,0.03),(0.0,-0.03,0.0),CTT)
    camera(z,(0.0,0,0.0),lens=50,fstop=9.0)
elif SCN in (5,12,14):
    box("floor",(0,0,-0.55),(3,3,0.01),mat("fl",(0.01,0.02,0.05),0.35,m=0.0,coat=0.3),0.002)
    CY=(0.15,0.85,1.0)
    def wave(zc,amp,duty,P,x0,x1,off,th=0.006,hh=9):
        segs=[]
        k=-2
        while True:
            xs=x0-off+k*P; k+=1
            if xs>x1: break
            on=P*duty; xe=xs+on
            for (a_,b_,z_,tag) in ((xs,xe,amp,"h"),(xe,xs+P,-amp,"l")):
                lo=max(a_,x0); hi=min(b_,x1)
                if hi-lo>0.0008: box("w%s%d"%(tag,k),((lo+hi)/2,0.018,zc+z_),(hi-lo,0.004,th),emi("wv"+tag,CY,hh),0.001,2)
            for xv,zl,zh in ((xs,-amp,amp),(xe,-amp,amp)):
                if x0<=xv<=x1: box("v%d_%d"%(k,int(xv*1000)),(xv,0.018,zc),(th,0.004,2*amp),emi("wvv",CY,hh),0.001,2)
    def slider(x,knob):
        box("sl",(x,0.02,0),(0.012,0.006,0.44),emi("slt",(0.2,0.3,0.5),1.2),0.004,2)
        box("slf",(x,0.021,-0.22+0.22*knob),(0.012,0.006,0.44*knob),emi("slf",(0.3,0.6,1.0),3.5),0.004,2)
        box("slk",(x,0.016,-0.22+0.44*knob),(0.045,0.010,0.022),emi("slk",(1,1,1),5),0.008,2)
    box("panel",(0,0.03,0),(0.62,0.01,0.80),mat("pn",(0.01,0.02,0.05),0.3,coat=0.4),0.01,3)
    for kk in range(-4,5): box("gh%d"%kk,(0,0.022,kk*0.09),(0.58,0.0008,0.0012),emi("gl",(0.1,0.25,0.5),0.6),0)
    if SCN==5:
        kn_=1.0-0.78*sm(CTT); duty=0.30+0.55*kn_
        wave(0.0,0.14,duty,0.16,-0.25,0.19,CTT*0.16); slider(0.27,kn_)
    elif SCN==12:
        kn_=1.0-0.75*sm(CTT); duty=0.30+0.60*kn_
        NS=7; sp=0.075+0.03*(1-kn_)
        _s=CTT*21.0; _act=int(_s)%NS; _fr=_s-int(_s)
        for k in range(NS):
            x=(k-(NS-1)/2)*sp; lit=(k==_act and _fr<duty)
            box("sq%d"%k,(x,0.018,0.06),(0.050,0.006,0.050),emi("sqm%d"%lit,(1,1,1),(14 if lit else 0.05)),0.008,3)
        box("sl",(0,0.02,-0.16),(0.40,0.006,0.012),emi("slt",(0.2,0.3,0.5),1.2),0.004,2)
        box("slf",(-0.20+0.20*kn_,0.021,-0.16),(0.40*kn_,0.006,0.012),emi("slf",(0.3,0.6,1.0),3.5),0.004,2)
        box("slk",(-0.20+0.40*kn_,0.016,-0.16),(0.022,0.010,0.045),emi("slk",(1,1,1),5),0.008,2)
    else:
        wave(0.14,0.07,0.38,0.14,-0.20,0.28,CTT*0.28,hh=9)
        box("flat",(0.04,0.018,-0.14),(0.48,0.004,0.006),emi("flatm",CY,9),0.001,2)
        cyl("rd",(-0.27,0.012,0.14),(-0.27,0.024,0.14),0.030,emi("rdm",(1,0.08,0.04),6),40); cyl("gd",(-0.27,0.012,-0.14),(-0.27,0.024,-0.14),0.030,emi("gdm",(0.05,1,0.15),6),40)
    area("amb",(0.3,-0.6,0.5),(0,0,0),8,1.0,(0.3,0.4,0.9))
    camera(lerp((-0.12,-1.5,0.10),(0.0,-1.3,0.04),CTT),(0,0,0),lens=40,fstop=4.5)
elif SCN in (6,7):
    gap=0.0108 if SCN==6 else 0.0108+0.0030*sm(CTT)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.10
    eye_patch(gap); eyeball2((0,0.0097,0),1.75); eye_interior()
    _a=area("scr",(-0.09,-0.12,-0.05),(0,0,0),0.09,0.04,(0.8,0.85,1.0)); _a.data.shape="DISK"
    _f=area("fill",(0.10,-0.12,-0.02),(0,0,0),0.025,0.10,(1.0,0.82,0.70)); _f.data.shape="DISK"; _f.data.size=0.03; _f.data.energy=0.012; _b=area("hi",(-0.05,-0.10,0.06),(0,0,0),0.030,0.011,(1,1,1)); _b.data.shape="DISK"; _c=area("top",(-0.07,-0.06,0.12),(0,0,0),0.55,0.04,(1.0,0.9,0.85)); _c.data.shape="DISK"
    if SCN==6: camera(lerp((0.0,-0.098,0.0),(0.0,-0.084,0.0),sm(CTT)),(0,0,0.004),lens=50,fstop=16.0)
    else: camera(lerp((0.0,-0.086,0.0),(0.0,-0.074,0.0),CTT),(0,-0.008,0.002),lens=50,fstop=18.0)
elif SCN==8:
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.5
    box("desk",(0,0,-0.0785),(0.9,0.5,0.01),desk_mat(),0.002,2)
    for sx_,bd,bn,ui_,rz in ((-0.055,1.5,0.85,"home",0.03),(0.055,1.8,0.0,"home",-0.03)):
        phone2((sx_,0,0),(0,0,rz),ui=ui_,kn=0.7,bright=bd,bands=bn,scroll=0.0,island=False)
        box("stand",(sx_,0.018,-0.0775),(0.060,0.030,0.004),METAL,0.0015,3); box("lip",(sx_,-0.002,-0.0735),(0.058,0.004,0.008),METAL,0.0015,3)
    cyl("rr",(-0.055,0.002,0.098),(-0.055,0.0035,0.098),0.011,emi("rr",(1,0.08,0.04),3.5),40); cyl("gr",(0.055,0.002,0.098),(0.055,0.0035,0.098),0.011,emi("gr",(0.05,1,0.15),3.5),40)
    area("rim",(0.0,0.3,0.3),(0,0,0),20,0.5,(0.2,0.4,1.0))
    camera(lerp((0.0,-0.55,0.02),(0.0,-0.46,0.01),CTT),(0,0,0.01),lens=45,fstop=5.0)
elif SCN==9:
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.5
    box("desk",(0,0,-0.0785),(0.9,0.5,0.01),desk_mat(),0.002,2)
    phone2((0,0,0),(0,0,0),ui="home",bright=2.4,bands=0.8,scroll=CTT*5,island=False); box("stand",(0,0.018,-0.0775),(0.060,0.030,0.004),METAL,0.0015,3); box("lip",(0,-0.002,-0.0735),(0.058,0.004,0.008),METAL,0.0015,3)
    phone2((0.066,-0.085,-0.080+0.075),(math.radians(-6),0,math.radians(10)),ui="cam",bright=0.9,island=False)
    for k,zz in enumerate((0.032,0.004,-0.024)): finger_obj("h%d"%k,(0.150,-0.085,0.0+zz-0.062),(0.098,-0.092,zz-0.0),r0=0.0086,r1=0.0076,up=(0,-1,0.1))
    area("rim",(0.25,0.3,0.25),(0,0,0),25,0.4,(0.2,0.4,1.0))
    camera(lerp((0.01,-0.42,0.0),(0.0,-0.34,0.0),CTT),(0,0,0.0),lens=50,fstop=4.5)
else:
    bg_floor((0.06,0.04,0.035),r=0.5)
    box("table",(0,0,-0.082),(1.5,0.6,0.012),desk_mat((0.30,0.16,0.07)),0.004,3)
    phone2((0.0,-0.02,-0.0755),(math.radians(-90),0,math.radians(12)),ui="home",bright=1.0,island=True)
    cyl("lb",(0.14,0.04,-0.076),(0.14,0.04,-0.05),0.035,mat("lbm",(0.5,0.35,0.2),0.3,m=0.6),40); cyl("ls",(0.14,0.04,-0.05),(0.14,0.04,0.045),0.007,mat("lsm",(0.6,0.5,0.3),0.3,m=0.9),24)
    cyl("sh",(0.14,0.04,0.02),(0.14,0.04,0.075),0.05,gmat("shd",(1.0,0.6,0.25),6),48)
    pt=bpy.data.lights.new("lamp",'POINT'); pt.energy=40*(0.3+0.7*sm(CTT)); pt.color=(1.0,0.65,0.35); pt.shadow_soft_size=0.02; o=bpy.data.objects.new("lamp",pt); link(o); o.location=(0.14,0.0,0.05)
    box("book",(-0.15,0.10,-0.070),(0.10,0.14,0.018),mat("bk2",(0.15,0.2,0.4),0.7),0.003,3); cyl("mug",(-0.10,-0.06,-0.076),(-0.10,-0.06,-0.045),0.022,mat("mug",(0.8,0.78,0.7),0.3,coat=0.5),40)
    area("rim",(-0.3,0.3,0.2),(0,0,0),3,0.5,(0.2,0.3,0.7))
    camera(lerp((0.0,-0.58,0.05),(0.05,-0.48,0.03),CTT),(0.04,0.0,-0.02),lens=40,fstop=3.2)
S.render.filepath=OUT; S.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
