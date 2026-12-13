# How the phone's fingerprint BUTTON reads your finger (capacitive sensor). Everything sits on the signature table (common/stage.py).
# SCN picks the shot (1..12), CT (0..1) its time. 1 unit = 1 cm real (phone 15 cm, button 1 cm, fingertip 1.6 cm), same as the stage props
# (pencil 15, coin 2.3). Magnified things (skin fly-over, cross-section model, the electrical map) are intentional diagram elements.
# MOTION LAW: every shot has something that moves besides the camera (finger, light wave, charge dots, map rows, points, lock, paper).
import bpy, bmesh, math, os, random, re
import numpy as np
from mathutils import Vector, Matrix, noise
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
exec(_o.split("# ============================ materials ============================")[0])
for _n in ("simple","post"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0).replace("p*0.42","p*0.72").replace("max(0,p-170)*0.9","max(0,p-BT_)*BK_"))
BT_=170; BK_=0.9
T=CT
if SCN==103: os.environ.setdefault('PADC','0.7'); os.environ.setdefault('PADB','0.05')
exec(open(os.path.join(here,"..","common","stage.py")).read())
TMP=os.environ.get("TMPD","/tmp"); os.makedirs(TMP,exist_ok=True)
R=random.Random(5)
if os.environ.get("THR"): S.render.threads_mode='FIXED'; S.render.threads=int(os.environ["THR"])

def sm2(a,b,x): return sm((x-a)/max(1e-6,b-a))
def pop(x):
    """0..1 with a small overshoot (things pop in): ease-out-back"""
    x=max(0.0,min(1.0,x)); c1=1.4; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2

# ============================ the fingerprint field (one pattern used everywhere) ============================
FR=random.Random(21); CORE=(0.04,0.12); KD=50.0
def _pick(n=12):
    pts=[]
    while len(pts)<n:
        u=FR.uniform(-0.8,0.8); v=FR.uniform(-1.0,1.0)
        if (u/0.85)**2+(v/1.08)**2>1: continue
        if math.hypot(u-CORE[0],v-CORE[1])<0.28: continue
        if any(math.hypot(u-a,v-b)<0.3 for a,b,_ in pts): continue
        pts.append((u,v,FR.choice((-1,1))))
    return pts
MINU=_pick()                       # each phase singularity is a real minutia: a ridge ends or splits exactly there
def fphase(u,v):
    du=u-CORE[0]; dv=(v-CORE[1])*0.86; d=np.sqrt(du*du+dv*dv)
    w=0.05*np.sin(2.6*u+0.7)*np.cos(1.9*v)+0.035*np.sin(4.1*v-0.3)
    ph=KD*(d+w)
    for (a,b,s) in MINU: ph=ph+s*np.arctan2(v-b,u-a)
    return ph
def fridge(u,v): return 0.5+0.5*np.cos(fphase(u,v))
if SCN>=100:
    # optical film: a REAL ridge pattern (loop) grown by oriented filtering, with true ridge endings and splits found on the thinned
    # ridges; the minutiae dots sit exactly on them. Same pattern in every shot (pad, photo, card, map, dots).
    exec(open(os.path.join(here,"fpgen.py")).read())
    _GC={}
    def _grid(kind,seed):
        k=(kind,seed)
        if k not in _GC: _GC[k]=gen(kind,seed)
        return _GC[k]
    GRID=_grid("loop",21)
    def _samp(G,u,v):
        u=np.asarray(u,float); v=np.asarray(v,float); A=G["ridge"]; nv,nu=A.shape
        x=np.clip((u+1)/2*(nu-1),0,nu-1.001); y=np.clip((v+1.25)/2.5*(nv-1),0,nv-1.001)
        x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
        return (A[y0,x0]*(1-fx)*(1-fy)+A[y0,x0+1]*fx*(1-fy)+A[y0+1,x0]*(1-fx)*fy+A[y0+1,x0+1]*fx*fy)
    def fridge(u,v): return _samp(GRID,u,v)
    def fphase(u,v): return np.arccos(np.clip(2*fridge(u,v)-1,-1,1))
    def _pick_minu(c,n=10):
        def d(m): return math.hypot(m[0]-0.0,m[1]-0.05)
        c=[m for m in c if (m[0]/0.95)**2+(m[1]/1.2)**2<0.62 and math.hypot(m[0]-0.05,m[1]-0.28)>0.38 and math.hypot(m[0]-0.62,m[1]+0.52)>0.30]   # not in the loop's core or delta, where lines bend and a kid can't see the end/split
        c=sorted(c,key=d)
        e=[m for m in c if m[2]<0]; sp=[m for m in c if m[2]>0]
        first=None
        for a_ in e[:6]:
            for b_ in sp[:6]:
                if 0.30<math.hypot(a_[0]-b_[0],a_[1]-b_[1])<0.75: first=(a_,b_); break
            if first: break
        out=list(first) if first else []
        for m in c:
            if len(out)>=n: break
            if all(math.hypot(m[0]-o[0],m[1]-o[1])>0.26 for o in out): out.append(m)
        return [(float(u),float(v),int(s_)) for u,v,s_ in out]
    MINU=_pick_minu(GRID["minu"])
def fmask(u,v,soft=0.06):
    e=np.sqrt((np.asarray(u)/0.95)**2+(np.asarray(v)/1.2)**2); return np.clip((1-e)/soft,0,1)
def fp_image(name,n=1024,ink=False):
    """the pattern baked into an image (u -1..1 across, v -1.25..1.25 along); ink=True: dark printed ridges on paper"""
    u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1.25,1.25,n))
    r=fridge(u,v)*fmask(u,v)
    if ink:
        c=1.0-0.88*r**1.2; rgb=np.stack([c*0.80,c*0.77,c*0.70],-1)
    else:
        rgb=np.stack([r,r,r],-1)
    a=np.concatenate([rgb,np.ones(r.shape+(1,))],-1).astype(np.float32)
    im=bpy.data.images.new(name,n,n,float_buffer=True); im.pixels.foreach_set(a.ravel()); im.pack(); return im

# ============================ materials ============================
def brushed(name,col=(0.74,0.75,0.77),rough=0.16,axis=(1.0,60.0,60.0)):
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=axis
    L(nt,tc.outputs["Object"],mp.inputs["Vector"]); n=N(nt,"ShaderNodeTexNoise",Scale=8.0,Detail=6.0); L(nt,mp.outputs[0],n.inputs["Vector"])
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=1.0
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=rough*0.6; rr.inputs["To Max"].default_value=rough*1.5; L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    bm=N(nt,"ShaderNodeBump",Strength=0.06,Distance=0.002); L(nt,n.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def anodised(name,col=(0.55,0.43,0.33)):
    """anodised aluminium frame: satin metal, fine blasted grain, faint machining lines"""
    m=brushed(name,col,0.30,(1.0,1.0,40.0)); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value=0.25; b.inputs["Coat Roughness"].default_value=0.2
    return m
def front_glass(name):
    """black cover glass: glossy, faint smudges in the roughness"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    n=N(nt,"ShaderNodeTexNoise",Scale=1.3,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    b.inputs["Base Color"].default_value=(0.006,0.0065,0.008,1)
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["From Min"].default_value=0.45; rr.inputs["From Max"].default_value=0.7; rr.inputs["To Min"].default_value=0.03; rr.inputs["To Max"].default_value=0.16
    L(nt,n.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value=1.0; b.inputs["Coat Roughness"].default_value=0.02; b.inputs["Specular IOR Level"].default_value=0.6
    return m
def display(name,wake):
    """screen: glossy black glass over a warm wallpaper whose light rises with wake"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Generated"],sp.inputs[0])
    nz=N(nt,"ShaderNodeTexNoise",Scale=2.4,Detail=3.0,Distortion=0.6); L(nt,tc.outputs["Generated"],nz.inputs["Vector"])
    mx=math_(nt,'ADD',sp.outputs["Y"],math_(nt,'MULTIPLY',nz.outputs["Fac"],vb=0.35))
    cr=ramp(nt,[(0.10,(0.06,0.02,0.08)),(0.42,(0.30,0.06,0.08)),(0.70,(0.48,0.15,0.04)),(0.98,(0.56,0.27,0.08))]); L(nt,mx,cr.inputs["Fac"])
    L(nt,cr.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=0.75*wake
    b.inputs["Base Color"].default_value=(0.004,0.004,0.005,1); b.inputs["Roughness"].default_value=0.05; b.inputs["Coat Weight"].default_value=1.0; b.inputs["Coat Roughness"].default_value=0.02
    return m
RIDGEGLOW=0.0; RGPOS=0.0
PADC=float(os.environ.get('PADC','0.0')); PADB=float(os.environ.get('PADB','0.004'))
def skin_mat(name,img=None,pad=None,tipred=True):
    """real skin: subsurface with a reddish radius, mottled warm tone, pores, knuckle creases, redder tip.
       Per-vertex attributes from the finger builder: fsc = cm along the finger (tip ~6.3), fsin = +1 back of finger / -1 pad."""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); ob=tc.outputs["Object"]
    a_s=N(nt,"ShaderNodeAttribute"); a_s.attribute_name="fsc"; a_t=N(nt,"ShaderNodeAttribute"); a_t.attribute_name="fsin"
    fsc=a_s.outputs["Fac"]; fsin=a_t.outputs["Fac"]
    # --- colour: two-tone mottling + large yellow/red blotches + redder fingertip and knuckles
    mo=N(nt,"ShaderNodeTexNoise",Scale=5.0,Detail=6.0); L(nt,ob,mo.inputs["Vector"])
    cr=ramp(nt,[(0.32,(0.50,0.255,0.175)),(0.68,(0.62,0.35,0.245))]); L(nt,mo.outputs["Fac"],cr.inputs["Fac"])
    bl=N(nt,"ShaderNodeTexNoise",Scale=0.9,Detail=3.0); L(nt,ob,bl.inputs["Vector"])
    bmx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,math_(nt,'MULTIPLY',bl.outputs["Fac"],vb=0.55),bmx.inputs[0]); L(nt,cr.outputs["Color"],bmx.inputs[6]); bmx.inputs[7].default_value=(0.60,0.30,0.22,1)
    col=bmx.outputs[2]
    if tipred:
        tip=N(nt,"ShaderNodeMapRange"); tip.inputs["From Min"].default_value=4.6; tip.inputs["From Max"].default_value=6.2; L(nt,fsc,tip.inputs["Value"])
        kn=math_(nt,'ADD',math_(nt,'EXPONENT',math_(nt,'MULTIPLY',math_(nt,'POWER',math_(nt,'SUBTRACT',fsc,vb=1.4),vb=2.0),vb=-3.0)),
                 math_(nt,'EXPONENT',math_(nt,'MULTIPLY',math_(nt,'POWER',math_(nt,'SUBTRACT',fsc,vb=4.0),vb=2.0),vb=-5.0)))
        knd=math_(nt,'MULTIPLY',kn,math_(nt,'MAXIMUM',fsin,vb=0.0))
        red=math_(nt,'MINIMUM',math_(nt,'ADD',math_(nt,'MULTIPLY',tip.outputs["Result"],vb=0.75),math_(nt,'MULTIPLY',knd,vb=0.45)),vb=1.0)
        rmx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,red,rmx.inputs[0]); L(nt,col,rmx.inputs[6]); rmx.inputs[7].default_value=(0.62,0.22,0.17,1)
        col=rmx.outputs[2]
    # --- micro relief: pores (voronoi dimples), fine cross-hatch, knuckle wrinkles, palmar creases
    vo=N(nt,"ShaderNodeTexVoronoi",Scale=34.0); L(nt,ob,vo.inputs["Vector"])
    pr=N(nt,"ShaderNodeMapRange"); pr.inputs["From Min"].default_value=0.0; pr.inputs["From Max"].default_value=0.16; pr.inputs["To Min"].default_value=-1.0; pr.inputs["To Max"].default_value=0.0; L(nt,vo.outputs["Distance"],pr.inputs["Value"])
    pore=pr.outputs["Result"]
    hx=N(nt,"ShaderNodeTexWave",Scale=55.0,Distortion=4.0,Detail=3.0); hx.bands_direction='DIAGONAL'; L(nt,ob,hx.inputs["Vector"])
    fn=N(nt,"ShaderNodeTexNoise",Scale=140.0,Detail=6.0,Roughness=0.5); L(nt,ob,fn.inputs["Vector"])
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',pore,vb=0.35),math_(nt,'ADD',math_(nt,'MULTIPLY',hx.outputs["Fac"],vb=0.12),math_(nt,'MULTIPLY',fn.outputs["Fac"],vb=0.18)))
    if tipred:
        wn=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=2.0); L(nt,ob,wn.inputs["Vector"])
        ph=math_(nt,'ADD',math_(nt,'MULTIPLY',fsc,vb=2*math.pi/0.16),math_(nt,'MULTIPLY',wn.outputs["Fac"],vb=5.0))
        ln=N(nt,"ShaderNodeMapRange"); ln.inputs["From Min"].default_value=0.55; ln.inputs["From Max"].default_value=1.0; L(nt,math_(nt,'COSINE',ph),ln.inputs["Value"])
        wr=math_(nt,'MULTIPLY',ln.outputs["Result"],math_(nt,'MULTIPLY',kn,math_(nt,'MAXIMUM',math_(nt,'SUBTRACT',fsin,vb=0.15),vb=0.0)))
        pc=math_(nt,'ADD',math_(nt,'EXPONENT',math_(nt,'MULTIPLY',math_(nt,'POWER',math_(nt,'SUBTRACT',fsc,vb=1.4),vb=2.0),vb=-200.0)),
                 math_(nt,'EXPONENT',math_(nt,'MULTIPLY',math_(nt,'POWER',math_(nt,'SUBTRACT',fsc,vb=4.0),vb=2.0),vb=-260.0)))
        pcr=math_(nt,'MULTIPLY',pc,math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',fsin,vb=-1.0),vb=0.0))
        h=math_(nt,'SUBTRACT',h,math_(nt,'ADD',math_(nt,'MULTIPLY',wr,vb=0.9),math_(nt,'MULTIPLY',pcr,vb=1.4)))
        # darken the crease lines a touch so they read
        dk=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'MINIMUM',math_(nt,'ADD',math_(nt,'MULTIPLY',wr,vb=0.35),math_(nt,'MULTIPLY',pcr,vb=0.5)),vb=1.0),dk.inputs[0]); L(nt,col,dk.inputs[6]); dk.inputs[7].default_value=(0.55,0.42,0.38,1)
        col=dk.outputs[2]
    pk=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'MULTIPLY',pore,vb=-0.35),pk.inputs[0]); L(nt,col,pk.inputs[6]); pk.inputs[7].default_value=(0.62,0.48,0.44,1)
    L(nt,pk.outputs[2],b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value=0.40; b.inputs["Subsurface Radius"].default_value=(1.0,0.30,0.16); b.inputs["Subsurface Scale"].default_value=0.14
    rr_=N(nt,"ShaderNodeMapRange"); rr_.inputs["To Min"].default_value=0.36; rr_.inputs["To Max"].default_value=0.55; L(nt,bl.outputs["Fac"],rr_.inputs["Value"]); L(nt,rr_.outputs["Result"],b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value=0.10; b.inputs["Coat Roughness"].default_value=0.30; b.inputs["Specular IOR Level"].default_value=0.42
    b.inputs["Sheen Weight"].default_value=0.15; b.inputs["Sheen Roughness"].default_value=0.4
    if img is not None:
        c,side,dv=pad                              # pad centre, across-finger and along-finger directions (object = phone-local coords)
        sb=N(nt,"ShaderNodeVectorMath",operation='SUBTRACT'); L(nt,ob,sb.inputs[0]); sb.inputs[1].default_value=tuple(c)
        du=N(nt,"ShaderNodeVectorMath",operation='DOT_PRODUCT'); L(nt,sb.outputs[0],du.inputs[0]); du.inputs[1].default_value=tuple(side/1.6)
        dvv=N(nt,"ShaderNodeVectorMath",operation='DOT_PRODUCT'); L(nt,sb.outputs[0],dvv.inputs[0]); dvv.inputs[1].default_value=tuple(dv/2.0)
        cb=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'ADD',du.outputs["Value"],vb=0.5),cb.inputs[0]); L(nt,math_(nt,'ADD',dvv.outputs["Value"],vb=0.5),cb.inputs[1])
        it=N(nt,"ShaderNodeTexImage"); it.image=img; it.extension='CLIP'; L(nt,cb.outputs[0],it.inputs["Vector"])
        dn=math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',fsin,vb=-1.4),vb=0.0)        # only on the pad side
        dn=math_(nt,'MINIMUM',dn,vb=1.0)
        h=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',it.outputs["Color"],dn),vb=1.0),math_(nt,'MULTIPLY',h,vb=0.6))
        if RIDGEGLOW>0.005:                         # the lines light up one band at a time as a warm glow sweeps across the pad
            bw=N(nt,"ShaderNodeRGBToBW"); L(nt,it.outputs["Color"],bw.inputs[0])
            dd=math_(nt,'DIVIDE',math_(nt,'SUBTRACT',du.outputs["Value"],vb=RGPOS),vb=0.16)
            band=math_(nt,'EXPONENT',math_(nt,'MULTIPLY',math_(nt,'POWER',dd,vb=2.0),vb=-1.0))
            rid=math_(nt,'POWER',bw.outputs[0],vb=3.0)
            b.inputs["Emission Color"].default_value=(1.0,0.50,0.14,1)
            L(nt,math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',band,rid),dn),vb=RIDGEGLOW*float(os.environ.get("RGE","2.2"))),b.inputs["Emission Strength"])
        if PADC>0:                                    # optical film macro: the furrows between the lines read a little darker
            dc=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=N(nt,"ShaderNodeRGBToBW").outputs[0]),dn),vb=PADC),dc.inputs[0])
            L(nt,it.outputs["Color"],[n_ for n_ in nt.nodes if n_.bl_idname=="ShaderNodeRGBToBW"][-1].inputs[0]); L(nt,b.inputs["Base Color"].links[0].from_socket,dc.inputs[6]); dc.inputs[7].default_value=(0.45,0.22,0.17,1)
            L(nt,dc.outputs[2],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.30,Distance=PADB if img is not None else 0.004); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def nail_mat(name):
    """nail plate: pink bed, white lunula half-moon at the base, ivory free edge, faint lengthwise ridges, glossy"""
    m,nt,b=NM(name); au=N(nt,"ShaderNodeAttribute"); au.attribute_name="nu"; av=N(nt,"ShaderNodeAttribute"); av.attribute_name="nv"
    u=au.outputs["Fac"]; v=av.outputs["Fac"]
    # lunula: inside an ellipse at the base
    lu=math_(nt,'ADD',math_(nt,'POWER',math_(nt,'MULTIPLY',math_(nt,'ADD',u,vb=1.0),vb=1/0.42),vb=2.0),math_(nt,'POWER',math_(nt,'MULTIPLY',v,vb=1/0.62),vb=2.0))
    lm=N(nt,"ShaderNodeMapRange"); lm.inputs["From Min"].default_value=1.0; lm.inputs["From Max"].default_value=0.75; L(nt,lu,lm.inputs["Value"])
    fe=N(nt,"ShaderNodeMapRange"); fe.inputs["From Min"].default_value=0.70; fe.inputs["From Max"].default_value=0.80; L(nt,u,fe.inputs["Value"])
    c1=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,lm.outputs["Result"],c1.inputs[0]); c1.inputs[6].default_value=(0.74,0.30,0.30,1); c1.inputs[7].default_value=(0.92,0.74,0.70,1)
    c2=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,fe.outputs["Result"],c2.inputs[0]); L(nt,c1.outputs[2],c2.inputs[6]); c2.inputs[7].default_value=(0.95,0.91,0.82,1)
    L(nt,c2.outputs[2],b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value=0.25; b.inputs["Subsurface Radius"].default_value=(1.0,0.4,0.3); b.inputs["Subsurface Scale"].default_value=0.05
    b.inputs["Roughness"].default_value=0.16; b.inputs["Coat Weight"].default_value=1.0; b.inputs["Coat Roughness"].default_value=0.05
    rg=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=4.0); cb=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'MULTIPLY',v,vb=40.0),cb.inputs[0]); L(nt,math_(nt,'MULTIPLY',u,vb=2.0),cb.inputs[1]); L(nt,cb.outputs[0],rg.inputs["Vector"])
    bm=N(nt,"ShaderNodeBump",Strength=0.12,Distance=0.002); L(nt,rg.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def glow_mat(name,col,es=3.0,base=(0.02,0.025,0.03),attr="glow",rough=0.25,floor=0.0,see=0.0):
    """dark glossy tile/dot whose light comes from the per-vertex 'glow' attribute (one mesh, thousands of cells)"""
    m,nt,b=NM(name); at=N(nt,"ShaderNodeAttribute"); at.attribute_name=attr
    b.inputs["Base Color"].default_value=(*base,1); b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=0.6
    b.inputs["Emission Color"].default_value=(*col,1)
    s=math_(nt,'ADD',math_(nt,'MULTIPLY',at.outputs["Fac"],vb=es),vb=floor); L(nt,s,b.inputs["Emission Strength"])
    if see>0:                                          # unlit cells fade into air: projected light, not printed tiles
        out_=nt.nodes.get("Material Output"); tr=N(nt,"ShaderNodeBsdfTransparent"); mx=N(nt,"ShaderNodeMixShader")
        L(nt,math_(nt,'MINIMUM',math_(nt,'ADD',math_(nt,'MULTIPLY',at.outputs["Fac"],vb=2.5),vb=see),vb=1.0),mx.inputs[0])
        L(nt,tr.outputs[0],mx.inputs[1]); L(nt,b.outputs[0],mx.inputs[2]); L(nt,mx.outputs[0],out_.inputs["Surface"])
    return m
def beam_mat(name,col,k):
    """projection light: additive glow, fades toward the far end (generated z)"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["UV"],sp.inputs[0])
    f=math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=sp.outputs["Y"]),vb=k)
    em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(*col,1); L(nt,f,em.inputs["Strength"])
    tr=N(nt,"ShaderNodeBsdfTransparent"); ad=N(nt,"ShaderNodeAddShader"); L(nt,tr.outputs[0],ad.inputs[0]); L(nt,em.outputs[0],ad.inputs[1])
    o=N(nt,"ShaderNodeOutputMaterial"); L(nt,ad.outputs[0],o.inputs["Surface"])
    return m
def chip_die(name):
    """dark silicon die: fine circuit cells + faint blue-violet sheen"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    br=N(nt,"ShaderNodeTexBrick",Scale=60.0); br.inputs["Mortar Size"].default_value=0.04; L(nt,tc.outputs["Object"],br.inputs["Vector"])
    br.inputs["Color1"].default_value=(0.020,0.022,0.035,1); br.inputs["Color2"].default_value=(0.028,0.026,0.05,1); br.inputs["Mortar"].default_value=(0.06,0.05,0.04,1)
    L(nt,br.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.22; b.inputs["Metallic"].default_value=0.4; b.inputs["Coat Weight"].default_value=0.5
    bm=N(nt,"ShaderNodeBump",Strength=0.15,Distance=0.001); L(nt,br.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def paper_mat(name,img):
    """photo paper: warm off-white with fibre mottling, a dull sheen and fine tooth; the printed fingerprint in dark ink"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); it=N(nt,"ShaderNodeTexImage"); it.image=img; it.extension='EXTEND'
    mp=N(nt,"ShaderNodeMapping"); L(nt,tc.outputs["UV"],mp.inputs["Vector"]); L(nt,mp.outputs[0],it.inputs["Vector"])
    fb=N(nt,"ShaderNodeTexNoise",Scale=35.0,Detail=10.0,Roughness=0.6); L(nt,tc.outputs["Object"],fb.inputs["Vector"])
    st=N(nt,"ShaderNodeMapping"); st.inputs["Scale"].default_value=(1.0,9.0,1.0); L(nt,tc.outputs["Object"],st.inputs["Vector"])
    fi=N(nt,"ShaderNodeTexNoise",Scale=70.0,Detail=6.0); L(nt,st.outputs[0],fi.inputs["Vector"])
    mo=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mo.inputs[0].default_value=1.0; L(nt,it.outputs["Color"],mo.inputs[6])
    tint=ramp(nt,[(0.35,(0.86,0.83,0.76)),(0.65,(0.97,0.95,0.89))]); L(nt,fb.outputs["Fac"],tint.inputs["Fac"]); L(nt,tint.outputs["Color"],mo.inputs[7])
    L(nt,mo.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.72; b.inputs["Specular IOR Level"].default_value=0.35
    b.inputs["Sheen Weight"].default_value=0.3; b.inputs["Subsurface Weight"].default_value=0.1; b.inputs["Subsurface Scale"].default_value=0.02
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',fb.outputs["Fac"],vb=0.6),math_(nt,'MULTIPLY',fi.outputs["Fac"],vb=0.4))
    bm=N(nt,"ShaderNodeBump",Strength=0.10,Distance=0.003); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def cut_face(name,col):
    """cut-away section face, painted like a museum cutaway model: satin, faint brush marks"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexNoise",Scale=14.0,Detail=6.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    cr=ramp(nt,[(0.3,tuple(c*0.86 for c in col)),(0.7,col)]); L(nt,w.outputs["Fac"],cr.inputs["Fac"]); L(nt,cr.outputs["Color"],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.42; b.inputs["Coat Weight"].default_value=0.3; b.inputs["Coat Roughness"].default_value=0.25
    bm=N(nt,"ShaderNodeBump",Strength=0.05,Distance=0.01); L(nt,w.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m

FRAME=anodised("frame"); BACK=simple("back",(0.05,0.04,0.035),0.55,0.25,bscale=300.0,coat=0.1)
GLASS=front_glass("glass"); BTNM=simple("btn",(0.012,0.014,0.02),0.12,0.05,bscale=400.0,coat=1.0)
RINGM=brushed("ringm",(0.80,0.66,0.50),0.18,(60.0,60.0,1.0)); GOLD=simple("gold",(0.95,0.66,0.30),0.2,0.05,metal=1.0,coat=0.2)
NAILM=simple("nail",(0.78,0.55,0.48),0.25,0.08,bscale=60.0,coat=0.6); NAILM.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value=0.2
SPK=simple("spk",(0.01,0.01,0.012),0.6,0.0); LENS=simple("lens",(0.004,0.006,0.012),0.05,0.0,coat=1.0)
CHARGE=simple("charge",(0.1,0.35,1.0),0.2,0.0,emit=(0.15,0.45,1.0),es=4.0)
WATER=simple("water",(0.95,0.97,1.0),0.02,0.0,trans=1.0,ior=1.33,coat=0.0)
BEAD=simple("bead",(1.0,0.93,0.86),0.03,0.0,trans=0.85,ior=1.33,coat=1.0)
GLASSC=simple("glassc",(0.86,0.92,0.95),0.04,0.0,trans=1.0,ior=1.5)
TICKM=simple("tick",(0.04,0.55,0.12),0.25,0.0,coat=0.8,emit=(0.06,1.0,0.18),es=1.0)
XM=simple("xm",(0.70,0.02,0.015),0.25,0.0,coat=0.8,emit=(1.0,0.04,0.02),es=0.9)
LOCKB=simple("lockb",(0.92,0.62,0.26),0.22,0.04,metal=1.0,coat=0.3); STEEL=brushed("steel",(0.82,0.82,0.85),0.12)
DARKM=simple("darkm",(0.006,0.006,0.008),0.5,0.0)
PCB=simple("pcb",(0.02,0.12,0.07),0.35,0.15,bscale=200.0,coat=0.5)
FLEX=simple("flex",(0.70,0.38,0.06),0.3,0.05,coat=0.7)
FPIMG=fp_image("fpimg",768); INKIMG=fp_image("inkimg",1024,True)

# ============================ geometry helpers ============================
def link(o): bpy.context.collection.objects.link(o); return o
def mesh_obj(name,V,F,mats,smooth_=True,attrs=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V] if not isinstance(V,np.ndarray) else V.tolist(),[],F)
    for m_ in mats: me.materials.append(m_)
    if smooth_: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    if attrs:
        for k,arr in attrs.items():
            a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set("value",np.asarray(arr,dtype=np.float32))
    me.update(); return link(bpy.data.objects.new(name,me))
def bevel(o,w,seg=3,ang=40):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=seg; md.limit_method='ANGLE'; md.angle_limit=math.radians(ang); md.harden_normals=False; return o
def rrect(w,h,r,n=10):
    """rounded rectangle outline (ccw)"""
    pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return pts
def prism(outline,z0,z1,name,m,bw=0.0,seg=3,loc=(0,0,0)):
    n=len(outline); V=[(x,y,z0) for x,y in outline]+[(x,y,z1) for x,y in outline]
    F=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=mesh_obj(name,V,F,[m],smooth_=False); o.location=loc
    if bw: bevel(o,bw,seg)
    for p in o.data.polygons: p.use_smooth=True
    return o
def cyl(r,z0,z1,m,loc=(0,0,0),v=48,name="cyl",bw=0.0):
    return prism([(r*math.cos(2*math.pi*i/v),r*math.sin(2*math.pi*i/v)) for i in range(v)],z0,z1,name,m,bw,3,loc)
def torus(R_,r,loc,m,rot=(0,0,0),name="tor",scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=R_,minor_radius=r,major_segments=64,minor_segments=16); o=bpy.context.object; o.name=name; o.scale=scale
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
def tube(pts,rad,m,name="tube",res=4):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=res; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new(name,cu); link(o); cu.materials.append(m); return o
def catmull(ctrl,n=10):
    P=[Vector(c) for c in ctrl]; P=[P[0]]+P+[P[-1]]; out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(P[-2]); return out
def sph(loc,r,m,scale=(1,1,1),seg=24,name="sph"):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,radius=r,segments=seg,ring_count=max(8,seg//2)); o=bpy.context.object; o.scale=scale; o.name=name
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(m); return o
# --- batched instances: one mesh, many pieces, each with its own 'glow' value (cells, electrodes, charge dots, points)
def _tpl_cube():
    V=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float)*0.5
    F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; return V,F
def _tpl_ico(sub=2):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0)
    V=np.array([v.co[:] for v in bm.verts]); F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V,F
TPL_CUBE=_tpl_cube(); TPL_ICO=_tpl_ico(2)
def batch(name,tpl,locs,scales,glows,m,rots=None,bw=0.0,smooth_=False):
    V0,F0=tpl; n=len(locs)
    if n==0: return None
    locs=np.asarray(locs,float); sc=np.asarray(scales,float)
    if sc.ndim==1: sc=np.repeat(sc[:,None],3,1)
    P=V0[None,:,:]*sc[:,None,:]
    if rots is not None: P=np.einsum('nij,nvj->nvi',np.asarray(rots,float),P)
    P=P+locs[:,None,:]; nv=len(V0)
    F=[tuple(i*nv+k for k in f) for i in range(n) for f in F0]
    g=np.repeat(np.asarray(glows,float),nv)
    o=mesh_obj(name,P.reshape(-1,3),F,[m],smooth_,{"glow":g})
    if bw: bevel(o,bw,2,30)
    return o
def rotm(ax,ay,az): return np.array(Matrix.Rotation(az,3,'Z')@Matrix.Rotation(ay,3,'Y')@Matrix.Rotation(ax,3,'X'))

# ============================ the phone (local frame: long axis Y, front glass up, origin at the middle on the table) ============================
PW,PHH,PT=7.2,15.0,0.80                 # width, height, thickness (cm)
TOPZ=PT+0.01                            # glass top
BY=-6.25                                # button centre (local y)
OPT=SCN>=100                            # 101..113: the in-display optical sensor film (no button; the sensor sits under the lower screen)
if OPT: BY=float(os.environ.get('SENSY','-4.2'))
BR=0.50                                 # button radius (1 cm button)
BL=Vector((0,BY,TOPZ))
PH=bpy.data.objects.new("PH",None); link(PH)
DYP=-6.0                                # phone sits nearer the front edge so the table (not the backdrop) fills the frame behind it
PH.location=(1.0,3.0+DYP,0.0); PH.rotation_euler=(0,0,math.radians(7.0))
def P(o):
    o.parent=PH; return o
def phone(wake=0.0,ring=0.0,ringcol=(0.55,0.85,1.0),icons=0.0,btn_hole=False):
    body=P(prism(rrect(PW,PHH,0.95,12),0.0,PT-0.06,"body",FRAME,0.22,5))
    bk=P(prism(rrect(PW-0.5,PHH-0.5,0.75,12),-0.004,0.02,"back",BACK))
    gl=P(prism(rrect(PW-0.16,PHH-0.16,0.86,12),PT-0.08,TOPZ-0.002,"glass",GLASS,0.05,3))
    dm=display("disp",wake)
    ds=P(prism(rrect(PW-0.62,PHH-2.9,0.55,10),TOPZ-0.0015,TOPZ+0.0005,"screen",dm)); ds.location.y=0.55
    # earpiece slot, front camera, sensors
    P(prism(rrect(1.3,0.12,0.06,6),TOPZ-0.001,TOPZ+0.0008,"spk",SPK)).location.y=PHH/2-0.62
    P(cyl(0.13,TOPZ-0.001,TOPZ+0.0012,LENS,(-1.15,PHH/2-0.62,0),32,"fcam"))
    # side keys (volume, power) on the frame
    for (y0,l) in ((3.6,1.5),(1.6,1.2)):
        P(prism(rrect(0.14,l,0.06,6),0.22,0.55,"key",FRAME,0.03)).location=(-PW/2-0.04,y0,0)
    P(prism(rrect(0.14,1.6,0.06,6),0.22,0.55,"key",FRAME,0.03)).location=(PW/2+0.04,2.6,0)
    # bottom edge: USB-C port and speaker holes
    u_=P(prism(rrect(0.9,0.28,0.13,6),0.0,0.02,"usb",DARKM)); u_.rotation_euler=(math.pi/2,0,0); u_.location=(0,-PHH/2+0.005,0.40)
    for k in range(6):
        o=P(cyl(0.05,0,0.03,DARKM,(1.1+0.22*k,-PHH/2+0.012,0.40),12,"hole")); o.rotation_euler=(math.pi/2,0,0)
    # the round fingerprint button: steel ring + dark sapphire cap, a soft light ring around it
    if OPT:
        pass                                     # under-display sensor: nothing on the glass, only light when it reads
    elif True: P(torus(BR+0.045,0.045,(0,BY,TOPZ-0.012),RINGM,name="bring"))
    if OPT: pass
    elif not btn_hole:
        cap=P(cyl(BR,TOPZ-0.06,TOPZ-0.012,BTNM,(0,BY,0),64,"bcap",0.02))
    else:
        P(cyl(BR,TOPZ-0.30,TOPZ-0.012,DARKM,(0,BY,0),64,"bhole"))
    if OPT and ring>0.01:                      # the screen lights a bright patch under the finger: that light is what the hidden camera uses
        sm_=simple("spot",(0.9,1.0,0.92),0.3,0.0,emit=(0.80,1.0,0.86),es=float(os.environ.get("SPOTE","6.0"))*ring)
        P(cyl(0.78,TOPZ-0.0010,TOPZ+0.0006,sm_,(0,BY,0),64,"spot"))
        P(torus(0.82,0.05,(0,BY,TOPZ+0.001),beam_mat("halo3",(0.75,1.0,0.85),0.0),name="halo",scale=(1,1,0.03)))
    if ring>0.01 and not OPT:
        lm=simple("lring",ringcol,0.3,0.0,emit=ringcol,es=2.2*ring)
        P(torus(BR+0.15,0.016,(0,BY,TOPZ+0.002),lm,name="lring",scale=(1,1,0.35)))
        P(torus(BR+0.16,0.07,(0,BY,TOPZ+0.001),beam_mat("halo2",ringcol,0.0),name="halo",scale=(1,1,0.03)))
        hm=bpy.data.materials["halo2"].node_tree; [n_ for n_ in hm.nodes if n_.bl_idname=="ShaderNodeEmission"][0].inputs["Strength"].default_value=0.6*ring
        for l_ in list(hm.links):
            if l_.to_node.bl_idname=="ShaderNodeEmission" and l_.to_socket.name=="Strength": hm.links.remove(l_)
    # lock-screen glyph (a padlock drawn in light) and app icons when unlocked
    if wake>0.02:
        u=max(0.0,1.0-icons*1.6)
        if u>0.01:
            gm=simple("glyph",(1.0,0.9,0.8),0.3,0.0,emit=(1.0,0.86,0.70),es=2.0*wake*u)
            _g=float(os.environ.get("GLYS","1.9"))
            P(prism(rrect(0.70*_g,0.55*_g,0.10*_g,6),TOPZ,TOPZ+0.006,"glyphb",gm)).location=(0,3.3,0)
            P(torus(0.22*_g,0.045*_g,(0,3.3+0.27*_g+0.10*_g*icons*1.6,TOPZ+0.003),gm,rot=(0,0,0),name="glyphs",scale=(1,1.25,0.12)))
        if icons>0.01:
            cols=[(0.95,0.45,0.15),(0.25,0.65,0.95),(0.95,0.75,0.25),(0.35,0.85,0.45),(0.85,0.30,0.55),(0.95,0.95,0.90),(0.45,0.40,0.95),(0.95,0.55,0.35)]
            k=0
            for row in range(5):
                for col in range(4):
                    a=pop((icons-0.05*(row+col*0.5))/0.55)
                    if a<=0.01: k+=1; continue
                    c=cols[(row*4+col)%len(cols)]
                    a=min(1.0,a)
                    im_=simple("ic%d"%k,tuple(0.02+(x-0.02)*a for x in c),0.25,0.0,coat=1.0,emit=c,es=0.8*a)       # icons fade in at full size (scaling them in left streaks)
                    o=P(prism(rrect(1.05,1.05,0.28,6),TOPZ,TOPZ+0.012,"icon",im_)); o.location=(-2.25+1.5*col,5.1-1.55*row,0); k+=1
def W_(v):
    """phone-local -> world"""
    PH_m=Matrix.Translation(PH.location)@PH.rotation_euler.to_matrix().to_4x4(); return PH_m@Vector(v)

# ============================ the finger (built in the phone frame, pad on the button) ============================
FR_=0.80                                    # fingertip radius: 1.6 cm wide
F_DIP,F_PIP,F_MCP=4.0,1.4,-2.9              # joint positions along the finger (cm, tip at Lf/2+Rf = 6.3)
def fsurf(s,th,Lf,Rf):
    t=(s+Lf/2)/(Lf+Rf); st=math.sin(th)
    r=Rf*(1.16-0.18*t)
    for sj,dep,bul in ((F_PIP,0.045,0.05),(F_DIP,0.035,0.035)):          # palmar creases dip, back of the joints bulges
        g=math.exp(-((s-sj)/(Rf*0.22))**2)
        r*=1-dep*g*max(0.0,-st)+bul*math.exp(-((s-sj)/(Rf*0.55))**2)*max(0.0,st)
    if s>Lf/2: r*=math.sqrt(max(0,1-((s-Lf/2)/Rf)**2))
    pad=0.0
    if st<0: pad=0.10*Rf*math.exp(-((s-Lf*0.42)/(Rf*0.9))**2)*(-st)
    return Vector((s,r*math.cos(th)*0.96,r*st*0.86-pad))
def hand_mesh(Mr,off,m):
    """the rest of the hand as one smooth skin: knuckles, a loose fist (three curled fingers), the thumb and the wrist leaving frame.
       Built from metaball capsules in finger-local space (x toward the tip, +y thumb side, +z back of hand)."""
    mb=bpy.data.metaballs.new("handmb"); mb.resolution=0.10; mb.render_resolution=0.10; mb.threshold=0.6
    ob=bpy.data.objects.new("handmb",mb); bpy.context.collection.objects.link(ob)
    K=1/0.574
    def cap(a,b_,q,st=2.0):
        a=Vector(a); b_=Vector(b_); e=mb.elements.new(type='CAPSULE'); e.co=(a+b_)/2; e.radius=q*K; e.size_x=max(0.01,(b_-a).length/2); e.stiffness=st
        e.rotation=Vector((1,0,0)).rotation_difference((b_-a).normalized())
    def ell(c,ax,q=1.0,st=2.0):
        e=mb.elements.new(type='ELLIPSOID'); e.co=c; e.radius=K; e.size_x,e.size_y,e.size_z=ax; e.stiffness=st
    ell((-7.2,-3.1,-0.35),(4.2,4.0,1.35))                      # palm / back of hand
    ell((-4.2,-2.9,0.05),(1.6,3.6,1.05))                       # knuckle row
    cap((-4.4,0.0,0.0),(-2.4,0.0,0.0),0.86)                    # index proximal base (blends into the finger)
    for y,q,L1,L2 in ((-2.15,0.84,4.2,2.6),(-4.0,0.80,3.9,2.4),(-5.7,0.70,3.2,2.0)):        # middle, ring, little: curled under
        k0=Vector((-3.3,y,0.25)); k1=k0+Vector((0.5,0,-L1)); k2=k1+Vector((-L2,0,-0.2)); k3=k2+Vector((-0.9,0,1.3))
        ell(tuple(k0),(0.9,0.9,0.85)); cap(k0,k1,q); cap(k1,k2,q*0.95); cap(k2,k3,q*0.85)
    cap((-9.0,1.4,-1.0),(-5.6,2.0,-1.9),1.05)                  # thumb: metacarpal, proximal, distal resting on the middle finger
    cap((-5.6,2.0,-1.9),(-3.5,1.4,-3.0),0.92); cap((-3.5,1.4,-3.0),(-2.0,0.2,-3.7),0.82)
    ell((-12.5,-3.2,0.1),(2.6,3.3,1.75)); cap((-13.0,-3.2,0.2),(-26.0,-3.6,0.6),2.25)          # wrist and forearm (out of frame)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    for v in me.vertices: v.co=Mr@v.co+off
    me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.materials.append(m)
    o=P(link(bpy.data.objects.new("hand",me)))
    sm_=o.modifiers.new("sm",'SMOOTH'); sm_.factor=0.8; sm_.iterations=12
    sd_=o.modifiers.new("sd",'SUBSURF'); sd_.levels=1; sd_.render_levels=1
    return o
def finger(contact,pitch=32.0,yaw=180.0,lift=0.0,Lf=11.0,Rf=FR_,press=0.0):
    """finger lying along -X toward the button (yaw 180: it comes from +X), pad down; its lowest point lands on 'contact' (+lift).
       When touching, the pad flattens on the glass and bulges a little sideways."""
    vs=[];fs=[];at_s=[];at_t=[]; n=130; ring=56; s0=-Lf/2; s1=Lf/2+Rf
    for i in range(n+1):
        s=s0+(s1-s0)*(1-(1-i/n)**1.4)
        for j in range(ring):
            th=2*math.pi*j/ring; vs.append(fsurf(s,th,Lf,Rf)); at_s.append(s); at_t.append(math.sin(th))
    for i in range(n):
        for j in range(ring):
            a=i*ring+j;b=i*ring+(j+1)%ring; fs.append((a,b,b+ring,a+ring))
    tip=len(vs); vs.append(Vector((s1,0,0))); at_s.append(s1); at_t.append(0.0)
    for j in range(ring): fs.append((n*ring+j,n*ring+(j+1)%ring,tip))
    fs.append(tuple(range(ring-1,-1,-1)))
    Mr=Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(pitch),3,'Y')
    W=[Mr@v for v in vs]
    lo=min(W[int(n*0.55)*ring:],key=lambda p:p.z)
    sq=0.09*max(0.0,1.0-lift/0.25)               # how far the pad squashes (0 when the finger is in the air)
    off=Vector(contact)-lo+Vector((0,0,lift-press-sq))
    W=[p+off for p in W]
    if sq>0:
        plane=contact[2]+0.004; cxy=Vector((contact[0],contact[1],0))
        for k,p in enumerate(W):
            if p.z<plane:
                dz=plane-p.z; hv=Vector((p.x,p.y,0))-cxy
                if hv.length>1e-6: hv.normalize(); p.x+=hv.x*dz*0.7; p.y+=hv.y*dz*0.7
                p.z=plane
    # nail plate following the surface: rounded-rectangle outline, u -1 base .. +1 free edge
    nv=[];nf=[];nu_=[];nvv=[]; NU,NV=28,18; sN=Lf/2-0.16*Rf; lN=0.62*Rf
    for i in range(NU+1):
        u=-1+2*i/NU; w=(1-abs(u)**5)**0.2 if u<0 else (1-u**2.2)**0.45
        w=max(0.18,w)
        for j in range(NV+1):
            vv=(-1+2*j/NV); v=vv*w; th=math.pi/2+v*0.88
            p=fsurf(sN+u*lN,th,Lf,Rf); nrm=Vector((0,math.cos(th),math.sin(th)))
            lift_=0.016+0.018*(1-v*v)+0.012*max(0.0,u-0.6)/0.4
            nv.append(Mr@(p+nrm*lift_)+off); nu_.append(u); nvv.append(vv)
    for i in range(NU):
        for j in range(NV):
            a=i*(NV+1)+j; nf.append((a,a+1,a+NV+2,a+NV+1))
    c=Vector(contact)+Vector((0,0,lift)); d=(Mr@Vector((1,0,0))); d.z=0; d.normalize(); side=Vector((-d.y,d.x,0))
    sk=skin_mat("skin",FPIMG,(c,side,d))
    o=P(mesh_obj("finger",W,fs,[sk],True,{"fsc":at_s,"fsin":at_t})); s_=o.modifiers.new("s","SUBSURF"); s_.levels=1; s_.render_levels=1
    nl=P(mesh_obj("nail",nv,nf,[nail_mat("nailm")],True,{"nu":nu_,"nv":nvv})); sd=nl.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.028; sd.offset=-1
    # cuticle / proximal nail fold: a soft skin roll over the base of the nail plate
    cu=[]
    for j in range(15):
        v=-0.95+1.9*j/14; th=math.pi/2+v*0.88; p=fsurf(sN-lN*0.98,th,Lf,Rf); nrm=Vector((0,math.cos(th),math.sin(th)))
        cu.append(tuple(Mr@(p+nrm*0.012+Vector((-0.04,0,0)))+off))
    cmat=skin_mat("cuticle",None,None,False); tube(cu,0.026,cmat,"cuticle",4).parent=PH
    for sgn in (-1,1):                          # lateral nail folds: the skin rolls up along both sides of the plate
        lf=[]
        for i in range(16):
            u=-0.95+1.55*i/15; w=(1-abs(u)**5)**0.2 if u<0 else (1-u**2.2)**0.45; v=sgn*max(0.18,w)*1.02; th=math.pi/2+v*0.88
            p=fsurf(sN+u*lN,th,Lf,Rf); nrm=Vector((0,math.cos(th),math.sin(th))); lf.append(tuple(Mr@(p+nrm*0.006)+off))
        tube(lf,0.022,cmat,"nailfold",3).parent=PH
    hand_mesh(Mr,off,skin_mat("handskin",None,None,False))
    return o

# ============================ the electrical map hologram (projected above the screen from the button) ============================
NU_,NV_=72,90
PANC=Vector((0,BY+4.6,TOPZ+5.6)); PSZ=2.5            # panel centre (local), half-width in cm (u=-1..1 -> x)
TL=math.radians(45.0)                                # the hologram leans back so a high camera sees it face-on with the table behind
PROT=Matrix.Rotation(-TL,3,'X'); PROTN=np.array(PROT); PNRM=PROT@Vector((0,-1,0))
def PR(x,y,z): return PROT@Vector((x,y,z))
def pan(u,v,sc=1.0,c=None):
    c=PANC if c is None else c
    return c+PROT@Vector((u*PSZ*sc,0.0,v*PSZ*sc))
_ug=np.linspace(-1+1/NU_,1-1/NU_,NU_); _vg=np.linspace(-1.25+1.25/NV_,1.25-1.25/NV_,NV_)
CU,CV=np.meshgrid(_ug,_vg)                        # rows: v index
CRID=fridge(CU,CV); CMSK=fmask(CU,CV,0.02)>0.5
CRND=np.random.RandomState(3).rand(*CU.shape,4)
def cmap(rows=1.0,lit=1.0,fade=0.0,spread=0.0,shrink=1.0,c=None,dark=False,scanbar=True,name="cells",tile=10):
    """the fingerprint as a grid of cells: rows (0..1) built top->bottom, lit cells where a ridge touches.
       spread>0: the map breaks into flat square tiles (each a dark glass chip carrying its cells) that drift apart and turn."""
    c=PANC if c is None else c
    locs=[];scs=[];gl=[];rots=[]; tl_l=[];tl_r=[];tl_s=[]
    cell=2*PSZ*shrink/NU_; t=cell*0.80; nrow=rows*NV_
    TR=np.random.RandomState(7); tiles={}
    def tinfo(ti,tj):
        if (ti,tj) not in tiles:
            r=TR.rand(6); uc=(-1+(ti+0.5)*tile*2/NU_); vc=(-1.25+(tj+0.5)*tile*2.5/NV_)
            ctr=Vector((uc*PSZ*shrink,0,vc*PSZ*shrink))
            d=Vector((uc,0,vc*0.8)); d=d.normalized() if d.length>1e-3 else Vector((0,0,1))
            disp=(d*(0.6+1.0*r[0])*PSZ*0.55+Vector((0,-1,0))*(0.4+2.8*r[1])+Vector((r[2]-0.5,0,r[3]-0.5))*0.6)*spread
            Rt=rotm(spread*(r[3]-0.5)*1.5,spread*(r[4]-0.5)*1.2,spread*(r[5]-0.5)*1.5)
            tiles[(ti,tj)]=[ctr,disp,Rt,False]
        return tiles[(ti,tj)]
    for iv in range(NV_):
        rr=NV_-1-iv                                # build from the top row
        if rr>nrow: continue
        for iu in range(NU_):
            if not CMSK[iv,iu]: continue
            on=CRID[iv,iu]>0.52
            g=(1.0 if on else 0.0)*lit
            if rows<1.0:
                fresh=max(0.0,1.0-(nrow-rr)/3.0)       # the newest rows flash while the scan runs
                g=g+fresh*0.8*(0.4 if not on else 1.0)
            if dark: g=0.0
            s=1.0-fade
            if s<=0.02: continue
            q=Vector((CU[iv,iu]*PSZ*shrink,0,CV[iv,iu]*PSZ*shrink))
            if spread>0:
                ti=iu//tile; tj=iv//tile; ctr,disp,Rt,_=tinfo(ti,tj); tiles[(ti,tj)][3]=True
                q=ctr+disp+Matrix(Rt.tolist())@(q-ctr); rots.append(PROTN@Rt)
            else: rots.append(PROTN)
            locs.append(tuple(c+PROT@q)); scs.append((t*s,0.02*shrink*s,t*s)); gl.append(g*(1.0-fade))
    m=glow_mat("cellm",(0.25,0.75,1.0),2.6,(0.02,0.035,0.05),floor=0.04 if not dark else 0.0,see=0.10 if dark else float(os.environ.get("SEE","0.12")))
    if not dark and lit>0.3 and not os.environ.get("NOMAPL"):                                       # the projection throws real blue light on phone and finger
        _ml=light('AREA',tuple(c+PR(0,-0.6,0)),float(os.environ.get("MAPL","160"))*lit*(1.0-fade)*shrink*shrink,(0.35,0.70,1.0),2*PSZ*shrink)
        aim(_ml,tuple(c+PR(0,-5.0,0))); _ml.visible_camera=False; _ml.visible_glossy=True
    o=batch(name,TPL_ICO if not os.environ.get("SQCELL") else TPL_CUBE,locs,[(a_*0.62,b_,c_*0.62) for a_,b_,c_ in scs],gl,m,rots,bw=0.0,smooth_=True)
    if o: P(o)
    if spread>0:
        tw=tile*2*PSZ*shrink/NU_; th_=tile*2.5*PSZ*shrink/NV_*(NV_/NU_)*NU_/NV_
        for (ti,tj),(ctr,disp,Rt,used) in tiles.items():
            if not used: continue
            tl_l.append(tuple(c+PROT@(ctr+disp+Matrix(Rt.tolist())@Vector((0,0.035*shrink,0))))); tl_r.append(PROTN@Rt); tl_s.append((tw*0.97,0.04*shrink,tw*0.97))
        tm=glow_mat("tilem",(0.10,0.35,0.70),0.0,(0.015,0.04,0.075),rough=0.12,floor=0.25)
        tm.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=1.0
        to=batch("tiles",TPL_CUBE,tl_l,tl_s,[0.0]*len(tl_l),tm,tl_r,bw=0.0) if os.environ.get("TILES") else None
        if to: P(to)
    if scanbar and rows<1.0:
        zb=pan(0,1.25-2.5*rows,shrink,c)
        bm_=simple("scanb",(0.6,0.9,1.0),0.2,0.0,emit=(0.55,0.88,1.0),es=6.0)
        o2=P(prism(rrect(2*PSZ*shrink*0.98,0.05,0.024,4),-0.02,0.02,"scan",bm_)); o2.rotation_euler=(math.pi/2-TL,0,0); o2.location=zb
    return o
def panel_frame(sc=1.0,c=None,alpha=1.0):
    """thin glass plate the map lives on + soft projection beam from the button"""
    c=PANC if c is None else c
    pm=simple("plate",(0.75,0.88,1.0),0.05,0.0,trans=1.0,ior=1.2)
    if os.environ.get("PLATE"):
        o=P(prism(rrect(2*PSZ*sc*1.08,2*PSZ*1.25*sc*1.06,0.35*sc,10),-0.012*sc,0.012*sc,"plate",pm,0.008)); o.rotation_euler=(math.pi/2-TL,0,0); o.location=c+PR(0,0.03,0)
    beam(sc,c,alpha)
def beam(sc=1.0,c=None,alpha=1.0,col=(0.35,0.75,1.0)):
    c=PANC if c is None else c
    n=48; V=[];F=[]; UV=[]
    for i in range(n):
        a=2*math.pi*i/n
        V.append((BR*0.95*math.cos(a),BY+BR*0.95*math.sin(a),TOPZ+0.01))
        V.append(tuple(c+PR(PSZ*sc*0.98*math.cos(a),0.0,PSZ*1.22*sc*math.sin(a))))
    for i in range(n):
        j=(i+1)%n; F.append((2*i,2*j,2*j+1,2*i+1))
    o=P(mesh_obj("beam",V,F,[beam_mat("beamm",col,0.055*alpha)],True))
    uvl=o.data.uv_layers.new(name="UV")
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            vi=o.data.loops[li].vertex_index; uvl.data[li].uv=(0.0,float(vi%2))
    o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    return o
def minu_pos(sc=1.0,c=None,rot=0.0,shift=(0,0)):
    out=[]
    for (u,v,s) in MINU:
        uu=u*math.cos(rot)-v*math.sin(rot)+shift[0]; vv=u*math.sin(rot)+v*math.cos(rot)+shift[1]
        out.append(pan(uu,vv,sc,c))
    return out
def points(ps,size,glows,col=(1.0,0.42,0.05),name="pts",rings=True,es=1.3):
    m=glow_mat(name+"m",col,es,tuple(0.55*x for x in col),rough=0.2)
    keep=[(p,g) for p,g in zip(ps,glows) if g>0.01]
    if not keep: return None
    o=P(batch(name,TPL_ICO,[tuple(p) for p,g in keep],[size*min(1.2,g) for p,g in keep],[min(1.0,g) for p,g in keep],m,smooth_=True)); o.visible_glossy=False
    if rings:
        rm=simple(name+"r",col,0.3,0.0,emit=col,es=es*1.1)
        for p,g in zip(ps,glows):
            if g>0.05:
                r_=P(torus(size*2.1,size*0.24,tuple(p+PR(0,-0.01,0)),rm,rot=(math.pi/2-TL,0,0),name=name+"ring",scale=(g,g,g))); r_.visible_glossy=False
    return o

# ============================ macro pieces ============================
def chip_stack(lift=1.0,wave=0.5,amb=0.0):
    """exploded button: sapphire cap + steel ring float up, the sensor die below with a dense electrode grid lit by a wave"""
    z0=TOPZ+0.25+0.35*lift                        # die top
    die=P(prism(rrect(1.10,1.10,0.08,6),z0-0.10,z0,"die",chip_die("diem"),0.01)); die.location=(0,BY,0)
    sub=P(prism(rrect(1.30,1.30,0.12,6),z0-0.16,z0-0.10,"sub",PCB,0.01)); sub.location=(0,BY,0)
    # bond pads along the die edge
    for k in range(9):
        for sx in (-1,1):
            P(prism(rrect(0.05,0.03,0.008,4),z0-0.101,z0-0.096,"pad",GOLD)).location=(sx*0.60,BY-0.4+0.1*k,0)
    # electrode grid: 40 x 40 tiny squares; a wave of charge runs across it
    n=26; pitch=0.95/n; locs=[];scs=[];gl=[]
    for i in range(n):
        for j in range(n):
            x=-0.475+pitch*(i+0.5); y=-0.475+pitch*(j+0.5)
            if x*x+y*y>0.50**2: continue
            ph=(x*0.8+y*0.6)/0.62                 # -1..1 across the diagonal
            g=math.exp(-((ph-(wave*2.6-1.3))/0.17)**2)
            g=max(g,amb*(0.25+0.75*float(fridge(x/0.5,y/0.5*1.25))))
            locs.append((x,BY+y,z0+0.006+0.012*g)); scs.append((pitch*0.70,pitch*0.70,0.014)); gl.append(g)
    em=glow_mat("elm",(0.10,0.42,1.0),0.75,(0.80,0.55,0.28),rough=0.22,floor=0.0); em.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=0.85
    P(batch("electrodes",TPL_CUBE,locs,scs,gl,em,bw=0.0015))
    # flex ribbon from the die down into the button hole (it is connected, not floating)
    fl=[Vector((0.55,BY,z0-0.13)),Vector((0.75,BY,z0-0.25)),Vector((0.62,BY,TOPZ+0.06)),Vector((0.30,BY,TOPZ-0.10))]
    pts=catmull(fl,8); bm=bmesh.new(); prev=None
    for p in pts:
        a=bm.verts.new(p+Vector((0,-0.22,0))); b=bm.verts.new(p+Vector((0,0.22,0)))
        if prev: bm.faces.new((prev[0],prev[1],b,a))
        prev=(a,b)
    me=bpy.data.meshes.new("flex"); bm.to_mesh(me); bm.free(); fo=P(link(bpy.data.objects.new("flex",me))); me.materials.append(FLEX)
    sd=fo.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.012
    # the cap and ring above
    zc=z0+0.40+0.60*lift; yc=BY+0.70*lift
    capm=simple("capg",(0.10,0.12,0.16),0.10,0.0,trans=0.6,ior=1.76,coat=0.4)
    P(cyl(BR,zc-0.05,zc,capm,(0,yc,0),64,"capx",0.012))
    P(torus(BR+0.045,0.045,(0,yc,zc-0.025),simple("ringd",(0.55,0.47,0.38),0.35,0.1,metal=1.0),name="ringx"))
    return z0
def tissue(name,col,cells=0.0,fib=0.0,sc=6.0):
    """painted section face of living tissue: cell walls (voronoi) or fibres (stretched noise), satin"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    w=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=6.0); L(nt,tc.outputs["Object"],w.inputs["Vector"])
    cr=ramp(nt,[(0.3,tuple(c*0.82 for c in col)),(0.7,tuple(min(1,c*1.08) for c in col))]); L(nt,w.outputs["Fac"],cr.inputs["Fac"])
    out=cr.outputs["Color"]; h=w.outputs["Fac"]
    if cells>0:
        vo=N(nt,"ShaderNodeTexVoronoi",Scale=sc); vo.feature='DISTANCE_TO_EDGE'; L(nt,tc.outputs["Object"],vo.inputs["Vector"])
        e=N(nt,"ShaderNodeMapRange"); e.inputs["From Min"].default_value=0.0; e.inputs["From Max"].default_value=0.06; L(nt,vo.outputs["Distance"],e.inputs["Value"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'SUBTRACT',va=1.0,b=e.outputs["Result"]),mx.inputs[0]); L(nt,out,mx.inputs[6]); mx.inputs[7].default_value=(1-cells*0.45,1-cells*0.5,1-cells*0.5,1)
        out=mx.outputs[2]; h=e.outputs["Result"]
    if fib>0:
        mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.0,7.0); mp.inputs["Rotation"].default_value=(0,0.5,0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
        f=N(nt,"ShaderNodeTexNoise",Scale=sc,Detail=8.0,Distortion=1.5); L(nt,mp.outputs[0],f.inputs["Vector"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=fib; L(nt,out,mx.inputs[6]); L(nt,f.outputs["Color"],mx.inputs[7])
        out=mx.outputs[2]; h=f.outputs["Fac"]
    L(nt,out,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.40; b.inputs["Coat Weight"].default_value=0.35; b.inputs["Coat Roughness"].default_value=0.22
    b.inputs["Subsurface Weight"].default_value=0.15; b.inputs["Subsurface Scale"].default_value=0.05
    bm=N(nt,"ShaderNodeBump",Strength=0.08,Distance=0.01); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def skin_face(name,col=(0.86,0.58,0.48)):
    """the side of the fingertip in the cross-section: real skin, not a smooth pink blob: pores, fine creases, blotchy tone, subsurface"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); ob=tc.outputs["Object"]
    bl=N(nt,"ShaderNodeTexNoise",Scale=float(os.environ.get("SKB","1.4")),Detail=6.0,Roughness=0.55); L(nt,ob,bl.inputs["Vector"])
    cr=ramp(nt,[(0.30,(col[0]*0.86,col[1]*0.74,col[2]*0.74)),(0.55,col),(0.80,(min(1,col[0]*1.04),col[1]*1.06,col[2]*1.02))]); L(nt,bl.outputs["Fac"],cr.inputs["Fac"])
    po=N(nt,"ShaderNodeTexVoronoi",Scale=float(os.environ.get("SKP","38.0"))); L(nt,ob,po.inputs["Vector"])
    pr=N(nt,"ShaderNodeMapRange"); pr.inputs["From Min"].default_value=0.0; pr.inputs["From Max"].default_value=0.16; L(nt,po.outputs["Distance"],pr.inputs["Value"])
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.0,3.5); mp.inputs["Rotation"].default_value=(0.0,0.35,0.0); L(nt,ob,mp.inputs["Vector"])
    wv=N(nt,"ShaderNodeTexWave",Scale=float(os.environ.get("SKW","5.5")),Distortion=6.0,Detail=4.0); L(nt,mp.outputs[0],wv.inputs["Vector"])
    cl=N(nt,"ShaderNodeMapRange"); cl.inputs["From Min"].default_value=0.86; cl.inputs["From Max"].default_value=0.98; L(nt,wv.outputs["Fac"],cl.inputs["Value"])
    dk=math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=pr.outputs["Result"]),vb=0.35),math_(nt,'MULTIPLY',cl.outputs["Result"],vb=0.30))
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,dk,mx.inputs[0]); L(nt,cr.outputs["Color"],mx.inputs[6]); mx.inputs[7].default_value=(col[0]*0.62,col[1]*0.42,col[2]*0.40,1)
    L(nt,mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.48
    b.inputs["Coat Weight"].default_value=0.18; b.inputs["Coat Roughness"].default_value=0.25
    b.inputs["Subsurface Weight"].default_value=0.35; b.inputs["Subsurface Radius"].default_value=(1.0,0.45,0.25); b.inputs["Subsurface Scale"].default_value=0.12
    h=math_(nt,'ADD',math_(nt,'MULTIPLY',pr.outputs["Result"],vb=0.6),math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=cl.outputs["Result"]),vb=0.5))
    bm=N(nt,"ShaderNodeBump",Strength=float(os.environ.get("SKBUMP","0.35")),Distance=0.01); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def wet_tissue(name,col,kind="derm",sc=6.0):
    """real cut tissue: wet glossy coat, subsurface, marbling/lobules in colour AND relief (no painted outlines)"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); ob=tc.outputs["Object"]
    w=N(nt,"ShaderNodeTexNoise",Scale=2.2,Detail=8.0,Roughness=0.6); L(nt,ob,w.inputs["Vector"])
    cr=ramp(nt,[(0.25,tuple(c*0.70 for c in col)),(0.55,col),(0.85,tuple(min(1,c*1.15) for c in col))]); L(nt,w.outputs["Fac"],cr.inputs["Fac"])
    out=cr.outputs["Color"]; h=math_(nt,'MULTIPLY',w.outputs["Fac"],vb=0.3)
    if kind=="derm":                                   # collagen marbling: pale streaks through red
        mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.0,4.0); mp.inputs["Rotation"].default_value=(0.3,0.2,0); L(nt,ob,mp.inputs["Vector"])
        wv=N(nt,"ShaderNodeTexWave",Scale=sc,Distortion=9.0,Detail=6.0,Detail_Roughness=0.7) if False else N(nt,"ShaderNodeTexWave",Scale=sc,Distortion=9.0,Detail=6.0); L(nt,mp.outputs[0],wv.inputs["Vector"])
        st=N(nt,"ShaderNodeMapRange"); st.inputs["From Min"].default_value=0.80; st.inputs["From Max"].default_value=0.97; L(nt,wv.outputs["Fac"],st.inputs["Value"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,math_(nt,'MULTIPLY',st.outputs["Result"],vb=0.45),mx.inputs[0]); L(nt,out,mx.inputs[6]); mx.inputs[7].default_value=(0.62,0.22,0.20,1)
        out=mx.outputs[2]; h=math_(nt,'ADD',h,math_(nt,'MULTIPLY',st.outputs["Result"],vb=1.2))
    elif kind=="epi":                                  # tightly packed cells, felt only as relief and faint tone
        vo=N(nt,"ShaderNodeTexVoronoi",Scale=sc); vo.feature='DISTANCE_TO_EDGE'; L(nt,ob,vo.inputs["Vector"])
        e=N(nt,"ShaderNodeMapRange"); e.inputs["From Min"].default_value=0.0; e.inputs["From Max"].default_value=0.12; L(nt,vo.outputs["Distance"],e.inputs["Value"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'SUBTRACT',va=1.0,b=e.outputs["Result"]),mx.inputs[0]); L(nt,out,mx.inputs[6]); mx.inputs[7].default_value=(0.90,0.84,0.82,1)
        out=mx.outputs[2]; h=math_(nt,'ADD',h,math_(nt,'MULTIPLY',e.outputs["Result"],vb=0.5))
    elif kind=="fat":
        vo=N(nt,"ShaderNodeTexVoronoi",Scale=sc); vo.feature='DISTANCE_TO_EDGE'; L(nt,ob,vo.inputs["Vector"])
        e=N(nt,"ShaderNodeMapRange"); e.inputs["From Min"].default_value=0.0; e.inputs["From Max"].default_value=0.25; L(nt,vo.outputs["Distance"],e.inputs["Value"])
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,math_(nt,'SUBTRACT',va=1.0,b=e.outputs["Result"]),mx.inputs[0]); L(nt,out,mx.inputs[6]); mx.inputs[7].default_value=(0.70,0.30,0.18,1)
        out=mx.outputs[2]; h=math_(nt,'ADD',h,math_(nt,'MULTIPLY',e.outputs["Result"],vb=1.0))
    L(nt,out,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.32
    b.inputs["Coat Weight"].default_value=0.85; b.inputs["Coat Roughness"].default_value=0.06; b.inputs["Coat IOR"].default_value=1.38
    b.inputs["Subsurface Weight"].default_value=0.25; b.inputs["Subsurface Radius"].default_value=(1.0,0.45,0.15); b.inputs["Subsurface Scale"].default_value=0.05
    fn=N(nt,"ShaderNodeTexNoise",Scale=14.0,Detail=5.0); L(nt,ob,fn.inputs["Vector"])
    h=math_(nt,'ADD',h,math_(nt,'MULTIPLY',fn.outputs["Fac"],vb=0.5))
    bm=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.02); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def section_model(touch=1.0,dots=1.0,ph=0.0):
    """museum-style cross-section on the table: sensor chip + cover glass below, a magnified slice of fingertip skin above.
       Ridges touch the glass, valleys leave air; charge dots pile higher under ridges."""
    X0=-15.5; Y0=-1.0                             # world (table) position, not phone frame
    Wd=11.0; Dp=3.0; pitch=0.47; nel=int(Wd/pitch)
    zchip=1.4; zgl=zchip+0.9; yf=Y0-Dp/2
    base=prism(rrect(Wd+1.0,Dp+0.8,0.3,6),0.0,0.35,"plinth",simple("plinthm",(0.04,0.035,0.03),0.45,0.15,bscale=60.0,coat=0.3),0.06); base.location=(X0,Y0,0)
    ch=prism(rrect(Wd,Dp,0.05,4),0.35,zchip,"chipblk",chip_die("dieb"),0.03); ch.location=(X0,Y0,0)
    def slab(prof,y0,y1,name,m,loc=(X0,Y0,0)):
        nn=len(prof); V=[(x,y0,z) for x,z in prof]+[(x,y1,z) for x,z in prof]
        F=[tuple(range(nn)),tuple(range(2*nn-1,nn-1,-1))]+[(i,(i+1)%nn,nn+(i+1)%nn,nn+i) for i in range(nn)]
        o=mesh_obj(name,V,F,[m],smooth_=False); o.location=loc; return o
    FY0,FY1=-Dp/2-0.012,-Dp/2-0.002             # painted section skins sit a hair in front of the solids
    slab([(-Wd/2,0.36),(Wd/2,0.36),(Wd/2,zchip),(-Wd/2,zchip)],FY0,FY1,"chipface",chip_die("chipc"))
    slab([(-Wd/2,zchip-0.12),(Wd/2,zchip-0.12),(Wd/2,zchip),(-Wd/2,zchip)],FY0-0.002,FY1,"metal1",cut_face("m1",(0.30,0.32,0.36)))
    gl=prism(rrect(Wd,Dp,0.04,4),zchip+0.10,zgl,"cover",GLASSC,0.02); gl.location=(X0,Y0,0)
    gf=simple("glassface",(0.45,0.62,0.72),0.22,0.0,trans=0.55,ior=1.5,coat=0.6)
    em=simple("el",(0.95,0.62,0.36),0.22,0.15,bscale=300.0,metal=1.0)
    locs=[];scs=[];gl_=[]
    per=1.41
    ridgex=lambda x: 0.5+0.5*math.cos(2*math.pi*x/per)
    for k in range(nel):
        x=-Wd/2+pitch*(k+0.5)
        e=prism(rrect(pitch*0.80,Dp*0.92,0.03,4),zchip-0.01,zchip+0.10,"elec",em,0.01); e.location=(X0+x,Y0,0)
        slab([(x-pitch*0.4,zchip-0.01),(x+pitch*0.4,zchip-0.01),(x+pitch*0.4,zchip+0.10),(x-pitch*0.4,zchip+0.10)],FY0-0.004,FY1,"elecf",em)
        q=ridgex(x)**2                              # 1 under a ridge, 0 under a valley
        nmax=1+int(round(3*q)); nshow=nmax*dots
        for d in range(nmax):
            gg=min(1.0,max(0.0,nshow-d))
            if gg<=0: break
            _jr=random.Random(k*10+d); locs.append((X0+x+_jr.uniform(-0.08,0.08),yf-0.10+_jr.uniform(-0.05,0.05),zchip+0.18+0.15*d+_jr.uniform(-0.03,0.03))); scs.append(0.055*pop(gg)); gl_.append(gg)
    if locs: batch("charges",TPL_ICO,locs,scs,gl_,glow_mat("chm",(0.06,0.30,1.0),2.4,(0.02,0.08,0.40)),smooth_=True)
    # dark smoked-glass backing behind the model so the air gaps read as dark air, not the studio wall
    bk=None if True else prism(rrect(Wd+1.0,0.12,0.05,4),0.35,zgl+5.0,"backing",simple("backm",(0.012,0.016,0.022),0.25,0.05,bscale=80.0,coat=0.6),0.03)
    # skin slice: ridged underside, layered section face, rising out of frame
    gap=0.6*(1-touch)
    zb=lambda x: zgl+gap+0.40*(1-ridgex(x))**1.3    # skin bottom: ridges on the glass, valleys 0.40 up (air)
    n=260; xs=[-Wd/2+Wd*i/n for i in range(n+1)]
    top=zgl+16.0
    sk=slab([(x,zb(x)) for x in xs]+[(Wd/2,top),(-Wd/2,top)],-Dp/2,Dp/2,"skinslab",skin_mat("skins"))
    # epidermis (cells) with dermal papillae as a finer wavy lower boundary, dermis (fibres), deeper fat
    pap=lambda x: zb(x)+0.95+0.16*math.cos(2*math.pi*x/per*2.0)+0.10*(1-ridgex(x))
    def band(f0,f1,m,name):
        return slab([(x,f0(x)) for x in xs]+[(x,f1(x)) for x in reversed(xs)],FY0,FY1,name,m)
    band(lambda x: zb(x),lambda x: zb(x)+0.10,wet_tissue("strat",(0.70,0.52,0.42),"none"),"stratum")
    band(lambda x: zb(x)+0.10,pap,wet_tissue("epi",(0.82,0.60,0.50),"epi",9.0),"epi")
    band(pap,lambda x: zb(x)+3.6,wet_tissue("derm",(0.36,0.015,0.02),"derm",7.0),"derm")
    slab([(x,zb(x)+3.6) for x in xs]+[(Wd/2,top),(-Wd/2,top)],FY0,FY1,"fat",wet_tissue("fatm",(0.66,0.22,0.04),"fat",2.6))
    # real fat lobules bulging out of the cut face (glossy, varied size), packed in rows
    fm=wet_tissue("lob",(0.88,0.36,0.05),"none"); rr_=random.Random(4)
    for i in range(420):
        x=rr_.uniform(-Wd/2+0.2,Wd/2-0.2); z=zb(0)+3.75+rr_.uniform(0.0,4.5); r=rr_.uniform(0.12,0.30)
        sph((X0+x,yf+r*0.25,z+r*0.3),r,fm,(rr_.uniform(0.85,1.15),rr_.uniform(0.7,0.95),rr_.uniform(0.75,1.1)),16,"lobule")
    # larger vessels in the lower dermis: artery (red) and vein (blue-purple), half sunk into the face
    for (zz,cc,rad) in ((zb(0)+2.75,(0.45,0.01,0.02),0.10),(zb(0)+3.2,(0.16,0.07,0.22),0.13)):
        vm2=wet_tissue("ves%d"%int(zz*100),cc,"none"); pts=[(X0+x,yf+rad*0.35,zz+0.18*math.sin(x*0.9+zz)) for x in [-Wd/2+0.1+Wd*i/40 for i in range(41)]]
        tube(pts,rad,vm2,"vessel",12)
    # sweat ducts: coiled tubes rising through each ridge to a pore at its crest
    dm=wet_tissue("duct",(0.62,0.40,0.32),"none")
    for k in range(-4,5):
        x0=k*per
        if abs(x0)>Wd/2-0.4: continue
        pts=[]
        for i in range(60):
            t=i/59; z=zb(x0)+0.02+t*2.6; r=0.07*(1-t*0.3)*(1 if t>0.15 else t/0.15)
            pts.append((X0+x0+r*math.sin(t*28),yf-0.03,z))
        tube(pts,0.03,dm,"duct",6)
    # capillary loops in the papillae
    vm=wet_tissue("vess",(0.40,0.01,0.015),"none")
    for k in range(-8,9):
        x0=k*per/2.0+per/4
        if abs(x0)>Wd/2-0.3: continue
        z0=pap(x0)+0.05
        _rc=random.Random(int(x0*100)+7)                       # capillary loop: irregular, thin, like a real section (no textbook "U")
        _pts=[]
        for _k in range(14):
            _t=_k/13; _side=-1 if _t<0.5 else 1; _u=abs(_t-0.5)*2
            _pts.append((X0+x0+_side*0.06*(_u**0.5)+_rc.uniform(-0.015,0.015),yf-0.02,z0-0.04+0.55*_u+_rc.uniform(-0.02,0.02)))
        tube(_pts,0.014,vm,"cap",5)
    _rd=random.Random(11); _cm=wet_tissue("cutcap",(0.30,0.005,0.01),"none")
    for _k in range(110):
        _x=_rd.uniform(-Wd/2+0.2,Wd/2-0.2); _z=pap(_x)+_rd.uniform(0.05,2.4)
        sph((X0+_x,yf+0.005,_z),_rd.uniform(0.018,0.045),_cm,(1,0.4,1),10,"cutcap")
    return Vector((X0,yf,zgl))
def DOME(u,v): return 1.6*(1-(u/2.6)**2-(v/3.4)**2)
def skin_patch():
    """magnified fingertip pad as a landscape: ridges = mountain ranges, valleys between, pores on the crests"""
    S0=7.0; Z0=60.0; nu,nv=600,860
    u=np.linspace(-1.8,2.0,nu); v=np.linspace(-1.5,3.4,nv); U,V=np.meshgrid(u,v)
    rg=fridge(U,V); dome=DOME(U,V)
    _w=np.mod(fphase(U,V)+np.pi,2*np.pi)-np.pi; tri=1.0-np.abs(_w)/np.pi        # triangle wave: 1 on the crest line
    vary=0.80+0.4*(0.5+0.5*np.sin(U*23.0+np.cos(V*17.0)*2.0)*np.cos(V*11.0-U*5.0))
    Z=Z0+dome+0.46*(0.5*tri**0.85+0.5*rg**0.5)*vary
    X=U*S0; Y=V*S0
    Vt=np.stack([X,Y,Z],-1).reshape(-1,3)
    F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    m=skin_landscape_mat()
    o=mesh_obj("skinland",Vt,F,[m],True,{"rg":rg.ravel()})
    return o,(S0,Z0)
def skin_landscape_mat():
    m,nt,b=NM("skinl"); tc=N(nt,"ShaderNodeTexCoord"); ob=tc.outputs["Object"]; at=N(nt,"ShaderNodeAttribute"); at.attribute_name="rg"; rg=at.outputs["Fac"]
    mo=N(nt,"ShaderNodeTexNoise",Scale=1.4,Detail=8.0); L(nt,ob,mo.inputs["Vector"])
    bl=N(nt,"ShaderNodeTexNoise",Scale=0.55,Detail=3.0); L(nt,ob,bl.inputs["Vector"])
    cr=ramp(nt,[(0.0,(0.30,0.05,0.04)),(0.30,(0.58,0.20,0.14)),(0.75,(0.82,0.47,0.36)),(1.0,(0.90,0.64,0.50))]); L(nt,rg,cr.inputs["Fac"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=0.45; L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,mo.outputs["Color"],mx.inputs[7])
    rd=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,math_(nt,'POWER',bl.outputs["Fac"],vb=1.6),rd.inputs[0]); L(nt,mx.outputs[2],rd.inputs[6]); rd.inputs[7].default_value=(0.70,0.32,0.26,1)
    col=rd.outputs[2]
    # pores: 2D voronoi dots, only on the ridge crests (sweat-gland openings ~ every half ridge period)
    sxy=N(nt,"ShaderNodeSeparateXYZ"); L(nt,ob,sxy.inputs[0]); cxy=N(nt,"ShaderNodeCombineXYZ"); L(nt,sxy.outputs[0],cxy.inputs[0]); L(nt,sxy.outputs[1],cxy.inputs[1])
    vo=N(nt,"ShaderNodeTexVoronoi",Scale=1.9); vo.voronoi_dimensions='2D'; L(nt,cxy.outputs[0],vo.inputs["Vector"])
    pr=N(nt,"ShaderNodeMapRange"); pr.inputs["From Min"].default_value=0.055; pr.inputs["From Max"].default_value=0.10; pr.inputs["To Min"].default_value=1.0; pr.inputs["To Max"].default_value=0.0; L(nt,vo.outputs["Distance"],pr.inputs["Value"])
    cm=N(nt,"ShaderNodeMapRange"); cm.inputs["From Min"].default_value=0.80; cm.inputs["From Max"].default_value=0.95; L(nt,rg,cm.inputs["Value"])
    pore=math_(nt,'MULTIPLY',pr.outputs["Result"],cm.outputs["Result"])
    pc=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,math_(nt,'MULTIPLY',pore,vb=0.9),pc.inputs[0]); L(nt,col,pc.inputs[6]); pc.inputs[7].default_value=(0.16,0.05,0.04,1)
    L(nt,pc.outputs[2],b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value=0.42; b.inputs["Subsurface Radius"].default_value=(1.0,0.32,0.18); b.inputs["Subsurface Scale"].default_value=0.30
    # sweat sheen: wet, glossy patches over the crests
    wt=N(nt,"ShaderNodeTexNoise",Scale=0.8,Detail=4.0); L(nt,ob,wt.inputs["Vector"])
    wm=N(nt,"ShaderNodeMapRange"); wm.inputs["From Min"].default_value=0.45; wm.inputs["From Max"].default_value=0.65; L(nt,wt.outputs["Fac"],wm.inputs["Value"])
    wet=math_(nt,'MULTIPLY',wm.outputs["Result"],math_(nt,'ADD',math_(nt,'MULTIPLY',rg,vb=0.7),vb=0.3))
    rgh=N(nt,"ShaderNodeMapRange"); rgh.inputs["To Min"].default_value=0.58; rgh.inputs["To Max"].default_value=0.32; L(nt,wet,rgh.inputs["Value"]); L(nt,rgh.outputs["Result"],b.inputs["Roughness"])
    L(nt,math_(nt,'MULTIPLY',wet,vb=0.30),b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value=0.08
    fn=N(nt,"ShaderNodeTexNoise",Scale=60.0,Detail=10.0,Roughness=0.6); L(nt,ob,fn.inputs["Vector"])
    cz=N(nt,"ShaderNodeTexWave",Scale=1.6,Distortion=6.0,Detail=4.0); L(nt,ob,cz.inputs["Vector"])
    mc=N(nt,"ShaderNodeTexVoronoi",Scale=16.0,Randomness=1.0); mc.voronoi_dimensions="3D"; mc.inputs["Detail"].default_value=3.0 if "Detail" in mc.inputs else 0; mc.feature='DISTANCE_TO_EDGE'; L(nt,ob,mc.inputs["Vector"])
    me_=N(nt,"ShaderNodeMapRange"); me_.inputs["From Min"].default_value=0.0; me_.inputs["From Max"].default_value=0.08; L(nt,mc.outputs["Distance"],me_.inputs["Value"])
    fl=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',va=1.0,b=me_.outputs["Result"]),vb=0.12),fl.inputs[0]); L(nt,pc.outputs[2],fl.inputs[6]); fl.inputs[7].default_value=(0.92,0.80,0.72,1)
    L(nt,fl.outputs[2],b.inputs["Base Color"])
    h=math_(nt,'SUBTRACT',math_(nt,'ADD',math_(nt,'MULTIPLY',fn.outputs["Fac"],vb=0.20),math_(nt,'ADD',math_(nt,'MULTIPLY',cz.outputs["Fac"],vb=0.04),math_(nt,'MULTIPLY',me_.outputs["Result"],vb=0.09))),math_(nt,'MULTIPLY',pore,vb=0.9))
    bm=N(nt,"ShaderNodeBump",Strength=1.0,Distance=0.05); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    return m
def padlock(loc,s=1.0,closed=1.0,name="lock",rot=0.0):
    """3D padlock: gold body with keyhole, steel shackle that drops in when it locks"""
    x,y,z=loc; Mrot=Matrix.Rotation(rot,4,'Z')
    objs=[]
    b=prism(rrect(1.0*s,0.55*s,0.14*s,8),0,0.82*s,name+"b",LOCKB,0.05*s); objs.append(b)
    kh=cyl(0.075*s,0,0.03*s,DARKM,(0,0,0),24,name+"kh"); kh.rotation_euler=(math.pi/2,0,0); kh.location=(0,-0.28*s,0.50*s); objs.append(kh)
    kb=prism(rrect(0.06*s,0.20*s,0.02*s,4),0,0.03*s,name+"kb",DARKM); kb.rotation_euler=(math.pi/2,0,0); kb.location=(0,-0.28*s,0.36*s); objs.append(kb)
    up=(1-closed)*0.38*s
    sh=tube([(-0.30*s,0,0.62*s+up)]+[(0.30*s*math.cos(math.pi*(1-i/16)),0,(1.02+0.30*math.sin(math.pi*i/16))*s+up) for i in range(17)]+[(0.30*s,0,0.62*s+up)],0.085*s,STEEL,name+"sh",4); objs.append(sh)
    for o in objs:
        o.matrix_world=Matrix.Translation(Vector(loc))@Mrot@o.matrix_basis
    return objs
def secure_chip(loc,glow=0.0,closed=1.0):
    """small processor on the table (secure enclave): black package, gold pins, a padlock standing on it"""
    x,y,z=loc
    pk=prism(rrect(3.0,3.0,0.18,6),0.0,0.36,"pkg",chip_die("pkgm"),0.05); pk.location=loc
    pm=simple("pinm",(0.95,0.70,0.35),0.2,0.05,metal=1.0)
    for k in range(10):
        t=(-1.0+2.0*k/9)*1.2
        for (dx,dy,rz) in ((1.62,t,0),(-1.62,t,0),(t,1.62,math.pi/2),(t,-1.62,math.pi/2)):
            o=prism(rrect(0.30,0.09,0.03,3),0.0,0.05,"pin",pm,0.01); o.location=(x+dx,y+dy,0.0); o.rotation_euler=(0,0,rz)
    gm=simple("dieglow",(0.60,0.30,0.08),0.2,0.0,emit=(1.0,0.45,0.08),es=1.8*glow)
    d=prism(rrect(2.1,2.1,0.12,6),0.36,0.375,"pkgwin",gm); d.location=loc
    return padlock((x,y,0.375),1.55,closed,"lk",0.0)
def paper_sheet(press=1.0):
    """photo paper with a printed fingerprint, pressed onto the button (bends over it)"""
    w,h=4.6,5.4; nu,nv=46,54; V=[];F=[];UV=[]
    for j in range(nv+1):
        for i in range(nu+1):
            x=-w/2+w*i/nu; y=-h/2+h*j/nv
            r=math.hypot(x,y)
            curl=0.09*max(0.0,abs(x)-1.3)**2*(1.25 if x>0 else 0.8)+0.07*max(0.0,y-1.7)**2+0.05*max(0.0,-y-1.9)**2
            crease=0.035*math.exp(-((0.72*x-0.69*y-0.55)/0.10)**2)
            z=TOPZ+0.025+curl+crease*(0.6+0.4*press)+0.25*(1-press)*(1+0.3*math.sin(x))
            V.append((x,BY+y+0.9,z)); UV.append((i/nu,j/nv))
    for j in range(nv):
        for i in range(nu):
            a=j*(nu+1)+i; F.append((a,a+1,a+nu+2,a+nu+1))
    o=P(mesh_obj("paper",V,F,[paper_mat("paperm",INKIMG)]))
    uvl=o.data.uv_layers.new(name="UV")
    for poly in o.data.polygons:
        for li in poly.loop_indices: uvl.data[li].uv=UV[o.data.loops[li].vertex_index]
    # print area: fingerprint occupies the middle (uv mapping)
    mp=[n_ for n_ in o.data.materials[0].node_tree.nodes if n_.bl_idname=="ShaderNodeMapping"][0]
    mp.inputs["Scale"].default_value=(1.53,1.5,1); mp.inputs["Location"].default_value=(-0.267,0.0,0)
    sd=o.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.02
    return o
def tick(loc,s,a):
    pts=[Vector((-0.55,0,0.05)),Vector((-0.18,0,-0.38)),Vector((0.62,0,0.55))]
    pp=[]
    for k in range(25):
        t=k/24*min(1.0,a*1.0)*2
        if t<=1: pp.append(pts[0].lerp(pts[1],t))
        else: pp.append(pts[1].lerp(pts[2],t-1))
    pp=[tuple(Vector(loc)+PROT@(p*s)) for p in pp]
    return P(tube(pp,0.11*s,TICKM,"tick",6))
def xmark(loc,s,a):
    g=pop(a); o=[]
    for d in (1,-1):
        o.append(P(tube([tuple(Vector(loc)+PROT@(Vector((-0.5*d,0,-0.5))*s*g)),tuple(Vector(loc)+PROT@(Vector((0.5*d,0,0.5))*s*g))],0.11*s*g,XM,"xbar",6)))
    return o
def cable():
    """a white charging cable lying on the table near the phone (prop)"""
    pts=catmull([(x-5.0,y+DYP+2.0,z) for x,y,z in ((-24.0,8.0,0.22),(-19.5,12.5,0.22),(-14.0,15.0,0.22),(-8.5,17.6,0.22),(-5.2,16.4,0.22),(-3.6,14.2,0.22))],10)
    tube([tuple(p) for p in pts],0.20,simple("cab",(0.85,0.84,0.80),0.45,0.08,bscale=80.0),"cable",4)
    e=pts[-1]; d=(pts[-1]-pts[-2]).normalized(); ang=math.atan2(d.y,d.x)
    o=prism(rrect(1.6,0.7,0.2,6),0.02,0.48,"plug",simple("plg",(0.88,0.87,0.84),0.35,0.05)); o.location=(e.x+d.x*0.8,e.y+d.y*0.8,0); o.rotation_euler=(0,0,ang)
    o=prism(rrect(0.8,0.28,0.12,4),0.12,0.36,"plugm",STEEL); o.location=(e.x+d.x*1.9,e.y+d.y*1.9,0); o.rotation_euler=(0,0,ang)
def key_prop():
    KX,KY=5.5,DYP-3.0
    k=torus(0.9,0.16,(16.5+KX,-2.0+KY,0.16),STEEL,name="keyring",scale=(1,1,1))
    b=prism(rrect(2.4,1.6,0.5,8),0.0,0.24,"keyhead",simple("keyh",(0.80,0.60,0.30),0.25,0.05,metal=1.0),0.05); b.location=(13.8+KX,-1.2+KY,0)
    s=prism(rrect(3.2,0.55,0.06,4),0.0,0.14,"keyblade",simple("keyb",(0.82,0.64,0.34),0.22,0.05,metal=1.0),0.02); s.location=(11.2+KX,-0.6+KY,0); s.rotation_euler=(0,0,math.radians(-12))


# ============================ optical-sensor pieces (in-display sensor film, SCN 101..113) ============================
def fp_image_var(name,seed,n=768,ink=True,kd=50.0,core=(0.04,0.12)):
    """a DIFFERENT person's fingerprint: same maths, other minutiae, other core and spacing"""
    global MINU,CORE,KD,FR
    sv=(MINU,CORE,KD,FR); FR=random.Random(seed); MINU=_pick(); CORE=core; KD=kd
    try: return fp_image(name,n,ink)
    finally: MINU,CORE,KD,FR=sv
if SCN>=100:
    def fp_image_var(name,seed,n=768,ink=True,kd=50.0,core=(0.04,0.12)):
        """another person's print: a different pattern type (yours = loop, then a whorl and a loop the other way)"""
        global GRID
        sv=GRID; GRID=_grid({21:"loop",77:"whorl",133:"loopL"}.get(seed,"loop"),seed)
        try: return fp_image(name,n,ink)
        finally: GRID=sv
def ink_card(loc,img,glow=0.0,rot=0.0,name="card"):
    """a white card lying on the table with one fingerprint printed on it; glow lights its lines orange"""
    w,h=4.4,5.4
    bpy.ops.mesh.primitive_plane_add(size=1.0); o=bpy.context.object; o.name=name; o.scale=(w,h,1); bpy.ops.object.transform_apply(scale=True)
    o.location=loc; o.rotation_euler=(0,0,rot)
    m=paper_mat(name+"m",img); nt=m.node_tree; mp=[n_ for n_ in nt.nodes if n_.bl_idname=="ShaderNodeMapping"][0]
    mp.inputs["Scale"].default_value=(1.3,1.06,1); mp.inputs["Location"].default_value=(-0.15,-0.03,0)
    if glow>0:
        b=nt.nodes["Principled BSDF"]; it=[n_ for n_ in nt.nodes if n_.bl_idname=="ShaderNodeTexImage"][0]
        inv=math_(nt,'SUBTRACT',va=1.0,b=N(nt,"ShaderNodeRGBToBW").outputs[0]); L(nt,it.outputs["Color"],[n_ for n_ in nt.nodes if n_.bl_idname=="ShaderNodeRGBToBW"][0].inputs[0])
        b.inputs["Emission Color"].default_value=(1.0,0.38,0.04,1); L(nt,math_(nt,'MULTIPLY',math_(nt,'POWER',inv,vb=2.0),vb=float(os.environ.get("CARDE","0.22"))*glow),b.inputs["Emission Strength"])
        oc=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MIX'); L(nt,math_(nt,'MULTIPLY',math_(nt,'POWER',inv,vb=1.5),vb=glow),oc.inputs[0])
        L(nt,b.inputs["Base Color"].links[0].from_socket,oc.inputs[6]); oc.inputs[7].default_value=(0.42,0.07,0.0,1); L(nt,oc.outputs[2],b.inputs["Base Color"])
    o.data.materials.append(m); sd=o.modifiers.new("sd","SOLIDIFY"); sd.thickness=0.03
    bv=o.modifiers.new("bv","BEVEL"); bv.width=0.01
    return o
def print_plane(rows=1.0,fade=0.0,c=None,sc=1.0,alpha=1.0,name="pimg",img=None):
    """the photo the hidden camera takes, shown as a glowing plate: ridges DARK, the air between them BRIGHT.
       rows 0..1 builds it top to bottom with a bright scan line; fade dims it away."""
    c=PANC if c is None else c
    bpy.ops.mesh.primitive_plane_add(size=2.0); o=bpy.context.object; o.name=name
    o.scale=(PSZ*sc,PSZ*1.25*sc,1); o.rotation_euler=(math.pi/2-TL,0,0); o.location=c
    m,nt,b=NM(name+"m"); tc=N(nt,"ShaderNodeTexCoord"); it=N(nt,"ShaderNodeTexImage"); it.image=img or FPIMG; it.extension='CLIP'
    L(nt,tc.outputs["UV"],it.inputs["Vector"])
    sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["UV"],sp.inputs[0])
    bw=N(nt,"ShaderNodeRGBToBW"); L(nt,it.outputs["Color"],bw.inputs[0])
    # inside the print area: valleys (bw low) bright, ridges dark; outside: transparent
    u_=math_(nt,'SUBTRACT',sp.outputs["X"],vb=0.5); v_=math_(nt,'SUBTRACT',sp.outputs["Y"],vb=0.5)
    e=math_(nt,'ADD',math_(nt,'POWER',math_(nt,'DIVIDE',u_,vb=0.475),vb=2.0),math_(nt,'POWER',math_(nt,'DIVIDE',v_,vb=0.48),vb=2.0))
    ins=N(nt,"ShaderNodeMapRange"); ins.inputs["From Min"].default_value=1.0; ins.inputs["From Max"].default_value=0.9; L(nt,e,ins.inputs["Value"])
    shown=N(nt,"ShaderNodeMapRange"); shown.inputs["From Min"].default_value=1.0-rows-0.004; shown.inputs["From Max"].default_value=1.0-rows+0.004; L(nt,sp.outputs["Y"],shown.inputs["Value"])
    val=math_(nt,'SUBTRACT',va=1.0,b=bw.outputs[0])
    k=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',ins.outputs["Result"],shown.outputs["Result"]),vb=(1.0-fade)*alpha)
    b.inputs["Base Color"].default_value=(0.01,0.012,0.016,1); b.inputs["Emission Color"].default_value=(0.80,1.0,0.88,1)
    L(nt,math_(nt,'MULTIPLY',math_(nt,'POWER',val,vb=1.3),math_(nt,'MULTIPLY',k,vb=float(os.environ.get("PIE","3.2")))),b.inputs["Emission Strength"])
    if rows<0.999:                                   # bright scan line at the build edge
        sl=N(nt,"ShaderNodeMapRange"); sl.inputs["From Min"].default_value=0.012; sl.inputs["From Max"].default_value=0.0; L(nt,math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',sp.outputs["Y"],vb=1.0-rows)),sl.inputs["Value"])
        L(nt,math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'POWER',val,vb=1.3),math_(nt,'MULTIPLY',k,vb=3.2)),math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',sl.outputs["Result"],ins.outputs["Result"]),vb=8.0)),b.inputs["Emission Strength"])
    out_=nt.nodes.get("Material Output"); tr=N(nt,"ShaderNodeBsdfTransparent"); mx=N(nt,"ShaderNodeMixShader")
    L(nt,math_(nt,'MINIMUM',math_(nt,'MULTIPLY',k,vb=0.92),vb=1.0),mx.inputs[0]); L(nt,tr.outputs[0],mx.inputs[1]); L(nt,b.outputs[0],mx.inputs[2]); L(nt,mx.outputs[0],out_.inputs["Surface"])
    o.data.materials.append(m); o.visible_shadow=False; P(o)
    return o
def ray(pts,col,es,r=0.018,name="ray"):
    m=simple(name+"%d"%len(bpy.data.materials),col,0.3,0.0,emit=col,es=es)
    o=tube([tuple(p) for p in pts],r,m,name,4); o.visible_shadow=False; o.visible_diffuse=False
    return o
def soft_beam(p0,p1,w0,w1,col,k,y,name="sbeam"):
    """light drawn as a soft glowing band in the cut plane (not a solid stick): brightest at p0, fading to nothing at p1"""
    p0=Vector(p0); p1=Vector(p1); d=(p1-p0); d.y=0
    if d.length<1e-4: return None
    n_=Vector((-d.z,0,d.x)).normalized()
    V=[(p0+n_*w0/2).to_tuple(),(p0-n_*w0/2).to_tuple(),(p1-n_*w1/2).to_tuple(),(p1+n_*w1/2).to_tuple()]
    V=[(v[0],y,v[2]) for v in V]
    o=mesh_obj(name,V,[(0,1,2,3)],[beam_mat(name+"m%d"%len(bpy.data.materials),col,k)],False)
    uv=o.data.uv_layers.new(name="UVMap")
    for li,(uu,vv) in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[li].uv=(uu,vv)
    o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    return o
LABA=None
def optical_section(touch=1.0,up=1.0,down=1.0,img=1.0,ph=0.0):
    """museum cross-section of the phone under a fingertip (magnified diagram, on the table):
       finger skin with ridges on top of the cover glass, the glowing screen pixels under the glass, a black layer with
       small holes, and the tiny camera (lens + image sensor) underneath. Light goes up from the pixels; where a ridge
       touches the glass the light goes INTO the skin (dark), where there is air it bounces back down to the camera (bright)."""
    X0=-15.5; Y0=float(os.environ.get('SECY','8.0')); Wd=11.0; Dp=3.0; per=1.41
    z_pl=0.35; z_cam0=0.62; z_cam1=2.45; z_bk0=3.05; z_bk1=3.25; z_px1=3.45; z_gl1=4.35
    yf=Y0-Dp/2
    base=prism(rrect(Wd+1.0,Dp+0.8,0.3,6),0.0,z_pl,"plinth",simple("plinthm",(0.035,0.03,0.026),0.45,0.15,bscale=60.0,coat=0.3),0.06); base.location=(X0,Y0,0)
    def slab(prof,y0,y1,name,m):
        nn=len(prof); V=[(X0+x,Y0+y0,z) for x,z in prof]+[(X0+x,Y0+y1,z) for x,z in prof]
        F=[tuple(range(nn)),tuple(range(2*nn-1,nn-1,-1))]+[(i,(i+1)%nn,nn+(i+1)%nn,nn+i) for i in range(nn)]
        return mesh_obj(name,V,F,[m],smooth_=False)
    D0,D1=-Dp/2,Dp/2
    # circuit board (green, gold pads) the camera sits on
    pcb=simple("pcb",(0.02,0.16,0.06),0.35,0.25,bscale=90.0,coat=0.6)
    pb=prism(rrect(5.4,Dp-0.5,0.08,4),z_pl+0.02,z_pl+0.20,"pcb",pcb,0.02); pb.location=(X0,Y0,0)
    gp=simple("gpad",(0.95,0.68,0.30),0.2,0.05,metal=1.0)
    for k in range(6):
        for sx in (-2.35,2.35): o=prism(rrect(0.22,0.12,0.03,3),z_pl+0.20,z_pl+0.23,"pad",gp); o.location=(X0+sx,Y0-0.9+0.36*k,0)
    # camera housing: black, open at the front (cut) so the image sensor inside is seen
    hm=simple("camhous",(0.012,0.012,0.014),0.3,0.15,bscale=90.0,coat=0.5)
    zt1=z_cam1-0.48
    cb=prism(rrect(2.6,Dp-0.7,0.30,8),z_pl+0.20,zt1,"cambody",hm,0.10); cb.location=(X0,Y0,0)
    # lens barrel: stepped black tube, a thin silver ring, the lens = dark glass dome with a bright reflection
    cyl(0.70,zt1,zt1+0.10,simple("barrelst",(0.70,0.71,0.75),0.22,0.0,metal=1.0),(X0,Y0,0),48,"barrelring")
    cyl(0.60,zt1+0.10,z_cam1,simple("barrel",(0.015,0.015,0.018),0.28,0.1,metal=0.5,coat=0.6),(X0,Y0,0),48,"barrel")
    torus(0.60,0.045,(X0,Y0,z_cam1),simple("lensring",(0.80,0.81,0.84),0.18,0.0,metal=1.0),name="lensring")
    sph((X0,Y0,z_cam1),0.55,simple("lensg",(0.010,0.014,0.022),0.02,0.0,coat=1.0),(1,1,0.42),40,"lens")
    sph((X0-0.20,Y0-0.30,z_cam1+0.17),0.10,simple("lenshl",(1,1,1),0.1,0.0,emit=(1.0,1.0,1.0),es=6.0),(1.7,0.6,0.45),16,"lenshl")
    # image sensor chip on the board inside the housing, with the photo forming on it (bright where the air was, dark under ridges)
    die=prism(rrect(2.2,1.6,0.06,4),z_pl+0.20,z_cam0,"isens",chip_die("isd"),0.02); die.location=(X0,Y0,0)
    n=24; locs=[];scs=[];gl=[]
    for i in range(n):
        x=-1.0+2.0*(i+0.5)/n; xs=-x*Wd/2.0*0.42
        q=0.5+0.5*math.cos(2*math.pi*xs/per); bright=(1-q)**1.5
        for j in range(8):
            y=-0.70+1.4*(j+0.5)/8
            locs.append((X0+x,Y0+y,z_cam0+0.015)); scs.append((2.0/n*0.42,1.4/8*0.42,0.012)); gl.append(bright*img)
    batch("ipix",TPL_CUBE,locs,scs,gl,glow_mat("ipm",(0.80,1.0,0.86),3.0,(0.02,0.025,0.03)),bw=0.002)
    # display: black layer with a window above the camera, a row of glowing pixels, then the thick clear cover glass
    bkm=simple("bkm",(0.02,0.02,0.024),0.4,0.1,bscale=100.0)
    for xa,xb in ((-Wd/2,-1.3),(1.3,Wd/2)): slab([(xa,z_bk0),(xb,z_bk0),(xb,z_bk1),(xa,z_bk1)],D0,D1,"backing",bkm)
    holes=[0.0]
    ppitch=0.30; pxl=[];pxs=[];pxg=[]
    for k in range(int(Wd/ppitch)):
        x=-Wd/2+ppitch*(k+0.5)
        pxl.append((X0+x,Y0,z_bk1+0.11)); pxs.append((ppitch*0.38,Dp*0.45,0.09)); pxg.append(max(0.25,up))
    pm=glow_mat("pxm",(1.0,0.72,0.35),float(os.environ.get("PXE","9.0")),(0.03,0.03,0.03),floor=0.15)
    batch("pixels",TPL_CUBE,pxl,pxs,pxg,pm,bw=0.01)
    gl_=prism(rrect(Wd,Dp,0.03,4),z_px1,z_gl1,"cover",simple("coverg",(0.80,0.93,0.97),0.02,0.0,trans=1.0,ior=1.5,coat=1.0),0.02); gl_.location=(X0,Y0,0)
    edm=simple("gledge",(0.8,0.95,1.0),0.2,0.0,emit=(0.70,0.90,1.0),es=float(os.environ.get("GEDGE","1.2")))
    for z_ in (z_px1+0.01,z_gl1-0.01): tube([(X0-Wd/2+0.03,Y0+D0+0.01,z_),(X0+Wd/2-0.03,Y0+D0+0.01,z_)],0.018,edm,"gledge",4)
    for x_ in (-Wd/2+0.02,Wd/2-0.02): tube([(X0+x_,Y0+D0+0.01,z_px1+0.01),(X0+x_,Y0+D0+0.01,z_gl1-0.01)],0.018,edm,"gledge",4)
    # the fingertip in profile: a rounded finger pressing down on the glass (a kid reads it as "a finger"), flattened where it
    # touches; the ridges sit ON the glass in the contact patch, valleys leave little pockets of air
    gap=0.6*(1-touch)
    ridgex=lambda x: 0.5+0.5*math.cos(2*math.pi*x/per)
    # a real fingertip in profile: a capsule (rounded tip + the finger running up and out of frame to the right), nail on its back,
    # flattened where it presses on the glass; the ridges sit ON the glass in the contact patch, valleys leave pockets of air
    FR=float(os.environ.get("FRAD","2.9")); TH_=math.radians(float(os.environ.get("FANG","38"))); LF=16.0
    FPR=float(os.environ.get("FPRESS","0.40")); xc=float(os.environ.get("FXC","0.0")); zc=z_gl1+FR-FPR
    ax_=Vector((math.cos(TH_),math.sin(TH_)))
    def caps(x,lo=True):
        best=None
        for i in range(161):
            t=LF*i/160; cx=xc+t*ax_.x; cz=zc+t*ax_.y; dx=x-cx
            if abs(dx)>=FR: continue
            h=math.sqrt(FR*FR-dx*dx); z_=cz-h if lo else cz+h
            if best is None or (lo and z_<best) or ((not lo) and z_>best): best=z_
        return best
    def zb(x):                                   # underside of the skin at x
        lo=caps(x)
        if lo is None: return z_gl1+30.0
        flat=z_gl1+gap
        rid=float(os.environ.get("RIDD","0.30"))*max(0.0,(1-ridgex(x))**1.3-0.06*touch)/(1-0.06*touch)
        w=1.0 if lo<=flat+0.02 else max(0.0,1.0-(lo-flat)/0.5)
        return max(lo,flat)+rid*w
    xL=xc-FR+1e-3; xR=xc+LF*ax_.x+FR*math.sin(TH_)-1e-3
    xs=[xL+(xR-xL)*i/520 for i in range(521)]
    lower=[(x,zb(x)) for x in xs if caps(x) is not None]
    upper=[(x,caps(x,False)) for x in xs[::-1] if caps(x,False) is not None]
    prof=lower+upper
    slab(prof,D0,D1,"skinslab",skin_mat("skins",None,None,False))
    FY0,FY1=D0-0.012,D0-0.002
    slab(prof,FY0,FY1,"skincut",skin_face("skinc"))
    tube([(X0+x,Y0+FY0-0.006,z+0.01) for x,z in lower[::3]],0.022,wet_tissue("strat",(0.55,0.30,0.24),"none"),"skinedge",4)
    tube([(X0+x,Y0+FY0-0.006,z-0.01) for x,z in upper[::3]],0.022,wet_tissue("strat2",(0.55,0.30,0.24),"none"),"skinedge",4)
    # the nail on the back of the fingertip: a glossy pale plate along the upper edge, from the tip back toward the knuckle
    nx0=xc-FR*0.30; nx1=xc+FR*0.55+3.6*ax_.x
    nup=[(x,caps(x,False)) for x in xs if nx0<=x<=nx1 and caps(x,False) is not None]
    if len(nup)>4:
        th=lambda x: 0.30*min(1.0,(x-nx0)/0.6,(nx1-x)/0.4)
        nprof=[(x,z-0.03) for x,z in nup]+[(x,z+th(x)) for x,z in nup[::-1]]
        slab(nprof,D0-0.02,D1,"nail",simple("nailm",(0.93,0.74,0.68),0.12,0.05,coat=1.0))
        tube([(X0+x,Y0+D0-0.035,z+th(x)) for x,z in nup],0.02,simple("nailedge",(1.0,0.92,0.88),0.15,0.0,coat=1.0),"nailedge",4)
    FC=zc
    global LABA
    LABA=[("אצבע",(X0+xc+3.4*ax_.x+0.6,Y0+D0,zc+3.4*ax_.y),"l"),("זכוכית",(X0+Wd/2-0.2,Y0+D0,(z_px1+z_gl1)/2),"l"),
          ("מסך",(X0+Wd/2-0.2,Y0+D0,z_bk1+0.11),"l"),("מצלמה קטנטנה",(X0+1.35,Y0+D0,(z_pl+z_cam1)/2-0.2),"l")]
    # the phone body around the section is closed: back wall, side walls and back cover (nothing behind shows through)
    inner=simple("inner",(0.045,0.05,0.055),0.5,0.2,bscale=120.0,coat=0.2)
    slab([(-Wd/2-0.5,z_pl),(Wd/2+0.5,z_pl),(Wd/2+0.5,z_gl1),(-Wd/2-0.5,z_gl1)],D1,D1+0.25,"backwall",inner)
    for xa,xb in ((-Wd/2-0.5,-Wd/2),(Wd/2,Wd/2+0.5)): slab([(xa,0.0),(xb,0.0),(xb,z_gl1),(xa,z_gl1)],D0,D1+0.25,"sidewall",FRAME)
    slab([(-Wd/2-0.5,0.0),(Wd/2+0.5,0.0),(Wd/2+0.5,z_pl),(-Wd/2-0.5,z_pl)],D0,D1+0.25,"backcover",FRAME)
    slab([(-Wd/2,z_pl),(Wd/2,z_pl),(Wd/2,z_pl+0.02),(-Wd/2,z_pl+0.02)],D0,D1,"floorin",inner)
    # light: warm light goes UP from the screen pixels; where a ridge touches the glass it goes INTO the skin and dies (nothing
    # comes back); where there is air it bounces off the glass and cool light goes back DOWN to the camera. Small arrowheads
    # ride on every band so the direction is read at a glance (the camera never seems to shine).
    yr=Y0+D0-0.05; L_UP=(1.0,0.55,0.12); L_DN=(0.35,0.75,1.0)
    zs=z_bk1+0.20; lens_top=Vector((X0,yr,z_cam1+0.20))
    def heads(p0,p1,col,k,n,ph,size=0.16,y=yr-0.02):
        p0=Vector(p0); p1=Vector(p1); d=p1-p0; L_=d.length
        if L_<0.2: return
        d.normalize(); nn=Vector((-d.z,0,d.x))
        for j in range(n):
            f=((j+ph)%n)/n
            c=p0+d*(L_*f); tip=c+d*size*0.9
            V=[(tip.x,y,tip.z),((c+nn*size*0.55).x,y,(c+nn*size*0.55).z),((c-nn*size*0.55).x,y,(c-nn*size*0.55).z)]
            o=mesh_obj("ahead",V,[(0,1,2)],[simple("ahm%d"%len(bpy.data.materials),col,0.3,0.0,emit=col,es=k*(0.35+0.65*math.sin(math.pi*f)))],False)
            o.visible_shadow=False
    SEC107=(SC==107)
    for k in range(-3,4):
        for half in (0,1):
            xg=k*per+half*per/2
            if abs(xg)>float(os.environ.get("BEAMX","1.45")): continue
            if SEC107 and not (-0.1<xg<0.8): continue
            zt=zb(xg) if half==0 else z_gl1
            if up>0.02:
                f=min(1.0,up); p0=Vector((X0+xg,yr,zs)); p1=p0.lerp(Vector((X0+xg,yr,zt)),f)
                soft_beam(p1,p0,0.20,0.20,L_UP,float(os.environ.get("RUPE","0.9"))*up,yr,"lup")
                heads(p0,p1,L_UP,3.0*up,2,T*2.0+0.3*k)
                if half==0 and f>0.98:            # into the skin: the light is swallowed, a short warm glow that dies out
                    soft_beam((X0+xg,yr,zt),(X0+xg,yr,zt+0.55),0.24,0.10,(1.0,0.35,0.15),1.2*up,yr,"lin")
            if half==1 and down>0.02 and abs(xg)<1.45:
                a_=Vector((X0+xg,yr,z_gl1-0.02))
                end=Vector((X0+xg,yr,z_cam0+0.03)) if SEC107 else lens_top
                b_=a_.lerp(end,min(1.0,down))
                soft_beam(a_,b_,0.16,0.10,L_DN,float(os.environ.get("RDNE","2.2"))*min(1.0,down*1.4),yr-0.01,"ldn")    # brightest at the glass, where it bounces
                heads(a_,b_,L_DN,3.5*min(1.0,down*1.4),3,T*2.0+0.2*k)
                sph((X0+xg,yr-0.02,z_gl1-0.02),0.06,simple("bnc%d"%k,(0.8,0.95,1.0),0.2,0.0,emit=(0.70,0.92,1.0),es=6.0*min(1.0,down*2)),(1.6,1.0,0.7),16,"bounce")
    if SEC107:                                   # side by side on the image sensor: under the ridge a DARK square, under the air a BRIGHT one
        for o in list(bpy.data.objects):
            if o.name.split('.')[0] in ("cambody","barrelring","barrel","lensring","lens","lenshl","ipix"): o.hide_render=True
        pl_=prism(rrect(2.6,1.6,0.06,4),z_cam0-0.005,z_cam0+0.008,"splate",simple("splatem",(0.50,0.52,0.55),0.4,0.1)); pl_.location=(X0+per/4,Y0,0)
        LABA=[("כהה",(X0+0.0,Y0+D0,z_cam0-0.25),"c"),("בהיר",(X0+per/2,Y0+D0,z_cam0-0.25),"c"),("קו",(X0+0.0-0.05,Y0+D0,z_gl1+0.75),"r"),("אוויר",(X0+per/2+0.05,Y0+D0,z_gl1+0.75),"l")]
        for xg,br in ((0.0,0.0),(per/2,1.0)):
            t_=prism(rrect(0.52,1.2,0.04,4),z_cam0-0.06,z_cam0+0.02,"stile",simple("stile%d"%int(br),(0.02,0.022,0.03) if br<0.5 else (0.7,0.9,1.0),0.3,0.0,emit=(0.75,0.95,1.0),es=6.0*br*min(1.0,down*1.5)),0.02)
            t_.location=(X0+xg,Y0,0)
    return Vector((X0,yf,z_gl1)),dict(zcam=(z_cam0,z_cam1),zgl=z_gl1,per=per,zb=zb)

def room_backdrop(cam,tgt):
    """a warm room far behind the subject along the view (wall, shelf with books, a lamp, a plant, small lights),
       only ever seen soft and blurred, so close shots have a real place behind them instead of a flat colour"""
    cam=Vector(cam); tgt=Vector(tgt); f=(tgt-cam).normalized(); r=f.cross(Vector((0,0,1))); r=r.normalized() if r.length>1e-3 else Vector((1,0,0)); u=r.cross(f).normalized()
    D=float(os.environ.get("RMD","75.0")); c=tgt+f*D
    def plate(cen,w,h,m,th=1.0,name="rm"):
        bpy.ops.mesh.primitive_cube_add(location=cen); o=bpy.context.object; o.name=name; o.scale=(w/2,th/2,h/2)
        o.rotation_euler=f.to_track_quat('Y','Z').to_euler(); o.data.materials.append(m); return o
    wall=simple("rwall",(0.50,0.36,0.25),0.8,0.4,bscale=8.0); wb=wall.node_tree.nodes["Principled BSDF"]; wb.inputs["Emission Color"].default_value=(0.55,0.38,0.24,1); wb.inputs["Emission Strength"].default_value=float(os.environ.get("RMW","0.35"))
    plate(c+f*2.0,300,300,wall,1.0,"rmwall")
    wood=simple("rwood",(0.32,0.17,0.08),0.5,0.3,bscale=40.0)
    for k,dz in enumerate((-18.0,12.0)):
        plate(c+u*dz+r*12.0,70,2.2,wood,10.0,"rmshelf")
        rr=random.Random(5+k); x=-26.0
        while x<30.0:
            w=rr.uniform(2.2,4.2); h=rr.uniform(14,22); col=rr.choice([(0.45,0.08,0.05),(0.05,0.18,0.12),(0.70,0.55,0.25),(0.12,0.16,0.30),(0.60,0.58,0.52)])
            plate(c+u*(dz+1.1+h/2)+r*(12.0+x),w,h,simple("rbook%d"%len(bpy.data.materials),col,0.6,0.2),12.0,"rmbook"); x+=w+0.3
    lamp=simple("rlamp",(1,0.9,0.7),0.3,0.0,emit=(1.0,0.78,0.45),es=float(os.environ.get("RML","18.0")))
    sph(c-f*6.0-r*22.0+u*4.0,3.2,lamp,(1,1,1),24,"rmbulb")
    pl=simple("rplant",(0.04,0.28,0.12),0.5,0.3)
    for k in range(9):
        a=k*0.7; sph(c-f*8.0+r*(-30.0+3.5*math.cos(a))+u*(-30.0+3.0*k*0.6),3.4,pl,(1,0.8,1.2),16,"rmleaf")
    rr=random.Random(3)
    for k in range(14):
        sph(c-f*3.0+r*rr.uniform(-45,45)+u*rr.uniform(22,40),0.6,lamp,(1,1,1),12,"rmled")

# ============================ SCENES ============================
SC=SCN; C=None; ROLL=0.0; PUSH=0.10; ORB=3.0; EXPO=0.0; FSTOP=float(os.environ.get("FST","8.0")); CARDK=1.0
LOC_=True                       # camera given in phone-local coordinates
CON=BL                          # button centre = finger contact point
def lerpC(A,Bc,u):
    return (tuple(Vector(A[0]).lerp(Vector(Bc[0]),u)),tuple(Vector(A[1]).lerp(Vector(Bc[1]),u)),A[2]+(Bc[2]-A[2])*u)
HERO=((4.6,-13.6,16.8),(0.2,-3.6,1.0),34)
FYAW=float(os.environ.get("FYAW","140"))           # finger comes in from the front-right so knuckles and the hand enter the frame
def camP(tg,pitch,dist,lens,az=0.0):
    """camera on a sphere around tg: pitch above the table, az to the right of straight-on"""
    p_=math.radians(pitch); a_=math.radians(az); tg=Vector(tg)
    return (tuple(tg+Vector((math.sin(a_)*math.cos(p_),-math.cos(a_)*math.cos(p_),math.sin(p_)))*dist),tuple(tg),lens)            # three-quarter view: button low, screen receding, finger from the right
if SC==111: SC=8                 # optical film reuses: dots flying into the locked chip
if SC==113: SC=12                # final unlock, pull-out
OHERO=((4.4,-14.4,15.0),(0.0,-2.7,0.6),34)     # shot 1 / 9 / 13: the phone on the table, high 3/4, phone-local
if SC>=100:
    PUSH=0.0; ORB=0.0
    if SC==101:     # finger lands on the screen, the screen lights a patch under it, the phone opens (static camera: the action is the hook)
        lift=6.0*(1-sm2(0.0,0.20,T))**1.6; ring=sm2(0.19,0.26,T)*(1-sm2(0.55,0.75,T)); wake=sm2(0.22,0.32,T); icons=sm2(0.45,0.85,T)
        phone(wake,ring,(0.75,1.0,0.85),icons); finger(CON,30.0,FYAW,lift)
        C=lerpC(OHERO,((3.6,-12.6,13.6),(0.0,-2.5,0.6),34),sm2(0.30,1.0,T))       # after the unlock: one slow push toward the finger the question is about
    elif SC==102:   # low, at screen level: the finger pressed on the glass; one slow push-in to the contact
        phone(0.25,1.0,(0.75,1.0,0.85),0.0); finger(CON,30.0,FYAW,0.0,press=0.03)
        C=lerpC(((-0.8,BY-7.6,2.7),(0.0,BY,0.80),50),((-0.6,BY-5.4,2.1),(0.0,BY,0.85),55),sm(T))     # a little above the screen so the bright patch IN the display under the finger is seen; FSTOP=float(os.environ.get("FSTR","1.0"))
    elif SC==103:   # macro of the pad, finger lifted; a light sweeps across and the lines glow in a travelling band; one slow push-in
        RIDGEGLOW=sm2(0.05,0.25,T); RGPOS=-0.75+1.5*sm2(0.05,0.95,T)
        phone(0.0,0.0); finger(CON,24.0,FYAW,2.2)
        sx=-1.2+2.4*sm(T)
        _sl=light('AREA',(sx,BY-1.3,TOPZ+1.0),float(os.environ.get("SWE","5")),(1.0,0.90,0.75),0.25); aim(_sl,(0.0,BY,TOPZ+2.2)); _sl.parent=PH
        _tx=float(os.environ.get("T3X","-0.26")); _t3=Vector((_tx,BY+0.05,TOPZ+2.25)); _p3=Vector((0.05+_tx,BY-0.95,TOPZ+0.22)); _p3=_t3+(_p3-_t3)*(1.0-0.16*sm(T))       # push in only (pulling back put the lens under the glass: black frames)
        C=(tuple(_p3),tuple(_t3),float(os.environ.get("L3","30"))); FSTOP=float(os.environ.get("FSTR","1.0"))
    elif SC==104:   # the three cards: yours glows, two others differ; one pull-out reveals the comparison
        LOC_=False
        cx,cy=8.6,-12.0                 # a column of three cards (the tall frame): yours in the middle, two other people's above and below
        ink_card((cx,cy,0.02),fp_image_var("fpA",21,kd=50.0),glow=sm2(0.0,0.35,T),name="cardA")
        ink_card((cx+0.2,cy+6.3,0.02),fp_image_var("fpB",77,kd=44.0,core=(-0.10,0.0)),rot=0.05,name="cardB")
        ink_card((cx-0.2,cy-6.3,0.02),fp_image_var("fpC",133,kd=56.0,core=(0.12,0.25)),rot=-0.04,name="cardC")
        u=sm2(0.20,0.85,T); tg=Vector((cx,cy,0.0)); d=7.0+15.0*u
        C=(tuple(tg+Vector((0.0,-0.22,0.97)).normalized()*d),tuple(tg),40); HIDEBOX=(cx-3.5,cy-10.0,cx+3.5,cy+10.0)
    elif SC in (105,106,107):   # the cross-section: light up (105), down to the hidden camera (106), close on ridge vs air (107)
        phone(0.0,0.0); LOC_=False
        if SC==105: fc,inf=optical_section(1.0,sm2(0.05,0.75,T),0.0,0.0)
        elif SC==106: fc,inf=optical_section(1.0,1.0,sm2(0.10,0.80,T),sm2(0.55,0.95,T))
        else: fc,inf=optical_section(1.0,1.0,sm2(0.05,0.85,T),1.0)
        fc=Vector(fc); fwd=Vector((0.10,-1.0,0.12)).normalized()
        if SC==105: tg=fc+Vector((0.0,0.0,float(os.environ.get("Z5","1.6")))); C=(tuple(tg+fwd*float(os.environ.get("D5","21.0"))),tuple(tg),45)
        elif SC==106:      # crane down with the returning light, from the glass to the camera under it
            z=inf["zgl"]-0.2-(inf["zgl"]-inf["zcam"][0]-1.3)*sm2(0.05,0.85,T); tg=Vector((fc.x,fc.y,z)); C=(tuple(tg+fwd*14.0),tuple(tg),45)
        else:
            zm=(inf["zgl"]+inf["zcam"][0])/2; tg=Vector((fc.x+0.35,fc.y,zm)); C=(tuple(tg+Vector((0.06,-1.0,0.10)).normalized()*(float(os.environ.get("D7","6.2"))*(1.10-0.22*sm(T)))),tuple(tg),45)
        EXPO=float(os.environ.get("E5","-0.4")); CARDK=0.3; BT_=float(os.environ.get("BT","120")); BK_=float(os.environ.get("BK","1.3"))
    elif SC==108:   # the photo appears line by line above the phone, thrown up from the sensor spot
        phone(0.0,0.6,(0.75,1.0,0.85)); finger(CON,30.0,FYAW,0.0)
        beam(1.0,None,0.7,(0.75,1.0,0.85)); print_plane(rows=sm2(0.05,0.90,T))
        u=sm2(0.70,1.0,T); C=lerpC(camP(PANC,57,12.5,42,6),camP(PANC+Vector((0.0,-0.4,-0.6)),58,16.0,42,6),u)
    elif SC==109:   # back to the known place: the phone on the table, open; one slow push-in
        phone(0.22,0.0,(0.75,1.0,0.85),0.0); finger(CON,30.0,FYAW,9.0)
        C=lerpC(OHERO,((3.2,-10.0,11.6),(0.0,-1.0,0.6),36),sm(T))
    elif SC==110:   # the photo fades; dots mark where a line ends and where a line splits; push to each as it is named
        phone(0.0,0.0)
        kd=sm2(0.06,0.34,T); print_plane(rows=1.0,fade=kd*float(os.environ.get("KEEPF","0.72")))
        if os.environ.get("FRAG") and 0.01<kd<0.99:          # the photo breaks into small pieces that drift away and fade: "the phone does not keep the picture"
            G=GRID; sk=G["sk"]; uu=G["u"]; vv=G["v"]; ys_,xs__=np.nonzero(sk); rr=random.Random(4)
            idx=rr.sample(range(len(ys_)),min(900,len(ys_))); fl=[];fs=[];fg=[]
            for j in idx:
                p=pan(float(uu[xs__[j]]),float(vv[ys_[j]])); a1=rr.uniform(-1,1); a2=rr.uniform(0.4,1.0); a3=rr.uniform(-1,1)
                fl.append(tuple(p+PR(0.9*a1*kd,-2.4*a2*kd,0.9*a3*kd+0.6*kd))); fs.append((0.05,0.05,0.05)); fg.append((1-kd)*rr.uniform(0.6,1.0))
            P(batch("frag",TPL_ICO,fl,fs,fg,glow_mat("fragm",(0.80,1.0,0.88),2.6,(0.02,0.025,0.03),see=0.0),smooth_=True))
        ps=minu_pos(); gl=[pop((T-0.05-0.02*i)/0.16) for i in range(len(ps))]      # the special points stay on their lines while the photo fades calmly
        ie=[i for i,(u,v,sg) in enumerate(MINU) if sg<0][0]; ib=[i for i,(u,v,sg) in enumerate(MINU) if sg>0][0]
        _f=ie if T<0.62 else ib; _dim=1.0-0.6*(sm2(0.40,0.50,T))
        points([p+PR(0,-0.06,0) for p in ps],0.10,[g if i==_f else g*_dim for i,g in enumerate(gl)])
        # the named minutia: its own ridge lights up (orange) around the dot, so "a line ENDS here" / "a line SPLITS here" is seen, not told
        _k=ie if T<0.62 else ib; mu,mv,_=MINU[_k]; G=GRID; sk=G["sk"]; uu=G["u"]; vv=G["v"]
        hl=sm2(0.42,0.50,T)*(1-sm2(0.60,0.64,T))+sm2(0.68,0.76,T)
        # trace ONLY the line that holds this minutia: walk the thinned ridge from the minutia outward (an ending: one line that stops; a split: a Y)
        nv_,nu_=sk.shape; cx_=int(round((mu+1)/2*(nu_-1))); cy_=int(round((mv+1.25)/2.5*(nv_-1)))
        ys,xs_=np.nonzero(sk); j0=int(np.argmin((ys-cy_)**2+(xs_-cx_)**2)); st=[(int(ys[j0]),int(xs_[j0]))]; seen=set(st); R2=(float(os.environ.get("TRR","0.30"))/2*(nu_-1))**2
        while st:
            y,x=st.pop()
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    q=(y+dy,x+dx)
                    if q in seen or not (0<=q[0]<nv_ and 0<=q[1]<nu_) or not sk[q]: continue
                    if (q[0]-cy_)**2+(q[1]-cx_)**2>R2: continue
                    seen.add(q); st.append(q)
        if hl>0.02 and seen:
            pts_=[pan(float(uu[x]),float(vv[y]))+PR(0,-0.04,0) for y,x in seen]
            hm=glow_mat("ridgehl",(1.0,0.45,0.06),2.6*hl,(0.6,0.25,0.04),rough=0.3)
            P(batch("ridgehl",TPL_ICO,[tuple(p) for p in pts_],[(0.06,0.06,0.06)]*len(pts_),[1.0]*len(pts_),hm,smooth_=True))
        foc=ps[ie] if T<0.62 else ps[ib]; base=camP(PANC,58,15.5,42,6)
        near=camP(foc,58,float(os.environ.get("NEAR10","3.2")),42,6); u=sm2(0.40,0.56,T)*(1-sm2(0.60,0.66,T))+sm2(0.66,0.85,T)
        C=lerpC(base,near,u)
    elif SC==112:   # a new touch: the finger lifts, its fresh points sit ON the screen where it touched and snap onto the saved ones (camera still: comparing needs a still picture)
        ok=sm2(0.62,0.80,T)
        TL=math.pi/2; PROT=Matrix.Rotation(-TL,3,'X'); PROTN=np.array(PROT); PNRM=PROT@Vector((0,-1,0))
        PANC=Vector((0,BY,TOPZ+0.03)); PSZ=float(os.environ.get("P12SZ","1.15"))
        phone(0.0,0.0)
        finger(CON,30.0,FYAW,float(os.environ.get("LIFT12","2.2"))*sm2(0.20,0.42,T)); print_plane(rows=1.0,alpha=0.35,name="ghost")
        sp=minu_pos(); npnt=minu_pos(1.0,None,math.radians(4.0),(0.03,-0.02))
        sn=sm2(0.20,0.55,T)
        cur=[b.lerp(a,sn) for a,b in zip(sp,npnt)]
        points([p+PR(0,-0.05,0) for p in sp],0.09,[1.0]*len(sp),(1.0,0.42,0.05),"stored",False)
        points([p+PR(0,-0.09,0) for p in cur],0.07,[pop((T-0.25-0.02*i)/0.2) for i in range(len(sp))],(0.30,0.80,1.0),"newp",True)
        if ok>0.01: tick(PANC+Vector((1.9,0.0,0.6)),1.1*pop(ok),ok)
        C=camP(PANC+Vector((0.0,0.3,0.0)),62,float(os.environ.get("D12","12.5")),42,12)
    else:
        raise SystemExit("no scene %d"%SC)
elif SC in (1,12):
    if SC==1:
        lift=6.0*(1-sm2(0.0,0.42,T))**1.6; ring=sm2(0.42,0.55,T); wake=sm2(0.50,0.66,T); icons=sm2(0.70,0.98,T)
        C=lerpC(((6.0,-16.8,19.8),(0.3,-3.0,1.0),34),HERO,sm(T)); PUSH=0.0; ORB=5.0
    else:
        lift=0.0; ring=sm2(0.05,0.25,T); wake=sm2(0.22,0.42,T); icons=sm2(0.50,0.85,T)
        C=lerpC(HERO,((6.0,-16.8,19.8),(0.3,-3.0,1.0),34),sm2(0.3,1.0,T)); PUSH=0.0; ORB=4.0
        if SCN==113: C=lerpC(OHERO,((5.8,-18.5,18.5),(0.0,-1.9,0.6),34),sm2(0.45,1.0,T)); ORB=0.0; lift=45.0*sm2(0.40,0.75,T)
    phone(wake,ring,(0.30,0.72,1.0),icons)
    finger(CON,30.0,FYAW,lift)
elif SC==2:
    o,(S0,Z0)=skin_patch(); LOC_=False
    # sweat beads rising out of pores on a few crests (they grow)
    rr=random.Random(9); k=0; tries=0
    while k<55 and tries<20000:
        tries+=1
        u=rr.uniform(0.25,0.85); v=rr.uniform(-0.45,0.35)
        r_=float(fridge(np.array(u),np.array(v)))
        if r_<0.99: continue
        g=sm2(rr.uniform(-0.4,0.6),rr.uniform(0.8,1.3),T)
        if g>0.02:
            vary=0.80+0.4*(0.5+0.5*math.sin(u*23.0+math.cos(v*17.0)*2.0)*math.cos(v*11.0-u*5.0))
            z=Z0+DOME(u,v)+0.42*vary
            sph((u*S0,v*S0,z-0.02),rr.uniform(0.09,0.16)*g,BEAD,(1,1,0.6),24,"sweat")
        k+=1
    _u,_v=0.40,-0.22+0.20*T; _z=Z0+DOME(_u,_v)
    tg=Vector((_u*S0,_v*S0,_z)); cp=tg+Vector((-1.0,-2.5,4.6))
    C=(tuple(cp),tuple(tg),24); PUSH=0.0; ORB=8.0; FSTOP=float(os.environ.get("FST","4.0"))
    os.environ.setdefault("KEY","-8.0,4.5,3.0"); os.environ.setdefault("LGLOSS","1"); os.environ.setdefault("KEYE","1500")
elif SC==3:
    phone(0.0,0.0,(0.45,0.70,0.95),0.0,btn_hole=True)
    z0=chip_stack(sm2(0.0,0.6,T)*0.6+0.4,T,0.0)
    C=((0.70,BY-1.05,TOPZ+3.40),(0,BY+0.10,z0+0.05),56); PUSH=0.10; ORB=10.0; FSTOP=float(os.environ.get("FST","5.6")); CARDK=0.35
elif SC==4:
    phone(0.0,0.0); LOC_=False
    tch=sm2(0.0,0.25,T); dts=sm2(0.18,0.72,T)
    fc=section_model(tch,dts)
    tg=fc+Vector((0.3,0.0,1.35)); C=(tuple(tg+Vector(tuple(float(v) for v in os.environ.get("C4","-9.0,-5.0,5.0").split(",")))),tuple(tg),float(os.environ.get("C4L","52"))); PUSH=0.10; ORB=4.0; FSTOP=float(os.environ.get("FST","6.0")); EXPO=float(os.environ.get("E4","-0.7")); CARDK=float(os.environ.get("CK4","0.2"))
elif SC==5:
    phone(0.0,0.7)
    finger(CON,30.0,FYAW,0.0)
    panel_frame(); cmap(rows=min(1.0,T*1.05),lit=1.0)
    C=camP(PANC+Vector((0.3,-1.2,-1.5)),58,19.5,42,12); PUSH=0.08; ORB=4.0
elif SC==6:
    phone(0.0,0.3)
    sp_=sm2(0.15,1.0,T)
    if sp_<0.03: panel_frame(1.0,None,1.0)
    else: beam(1.0,None,1.0-0.8*sp_)
    cmap(rows=1.0,spread=sp_*1.0,tile=int(os.environ.get("T6","1")))
    C=lerpC(camP(PANC,56,11.0,42,6),camP(PANC+Vector((0.2,-0.8,-1.2)),60,20.0,42,14),sm(T)); PUSH=0.0; ORB=3.0
elif SC==7:
    phone(0.0,0.2)
    fd=sm2(0.25,0.85,T)
    if fd<0.98: cmap(rows=1.0,fade=fd*0.85,lit=1.0-fd)
    beam(1.0,None,0.5*(1-fd))
    ps=minu_pos(); gl=[pop((T-0.08-0.05*i)/0.28) for i in range(len(ps))]
    points([p+PR(0,-0.06,0) for p in ps],0.17,gl)
    C=camP(PANC+Vector((0.2,-0.8,-1.0)),59,17.0,42,10); PUSH=0.10; ORB=4.0
elif SC==8 and SCN==111:
    _o0=set(bpy.data.objects); phone(0.0,0.0)
    ghost=bpy.data.materials.new("ghostph"); ghost.use_nodes=True; gnt=ghost.node_tree
    for n_ in list(gnt.nodes): gnt.nodes.remove(n_)
    _tr=gnt.nodes.new("ShaderNodeBsdfTransparent"); _em=gnt.nodes.new("ShaderNodeEmission"); _em.inputs["Color"].default_value=(0.55,0.85,1.0,1); _em.inputs["Strength"].default_value=float(os.environ.get("GHE","0.8"))
    _lw=gnt.nodes.new("ShaderNodeLayerWeight"); _lw.inputs["Blend"].default_value=0.5; _pw=gnt.nodes.new("ShaderNodeMath"); _pw.operation='POWER'; _pw.inputs[1].default_value=3.0; gnt.links.new(_lw.outputs["Facing"],_pw.inputs[0])
    _mx=gnt.nodes.new("ShaderNodeMixShader"); gnt.links.new(_pw.outputs[0],_mx.inputs[0]); gnt.links.new(_tr.outputs[0],_mx.inputs[1]); gnt.links.new(_em.outputs[0],_mx.inputs[2])
    _out=gnt.nodes.new("ShaderNodeOutputMaterial"); gnt.links.new(_mx.outputs[0],_out.inputs["Surface"])
    for o in set(bpy.data.objects)-_o0:
        if o.type=='MESH':
            for i in range(len(o.data.materials)): o.data.materials[i]=ghost
    # inside: the main board, a few parts, and the secure chip with a small padlock on it
    P(prism(rrect(PW-1.3,PHH-3.6,0.4,8),0.06,0.12,"board",simple("pcb2",(0.02,0.15,0.06),0.35,0.25,bscale=90.0,coat=0.6),0.02)).location.y=0.3
    for (x,y,w,h,c) in ((-1.6,4.2,1.6,1.2,(0.03,0.03,0.035)),(1.5,4.6,1.0,1.4,(0.55,0.55,0.58)),(-1.7,-1.0,1.0,0.7,(0.03,0.03,0.035)),(1.6,-4.6,1.2,0.8,(0.65,0.45,0.15))):
        P(prism(rrect(w,h,0.06,4),0.12,0.24,"part",simple("part%d"%int(x*10+y),c,0.35,0.1,metal=0.3),0.02)).location=(x,y,0)
    chipL=Vector((0.6,1.0,0.12))
    P(prism(rrect(1.7,1.7,0.10,6),0.12,0.30,"spkg",chip_die("spkgm"),0.03)).location=(chipL.x,chipL.y,0)
    _pm=simple("spin",(0.95,0.70,0.35),0.2,0.05,metal=1.0)
    for k in range(8):
        t=(-1.0+2.0*k/7)*0.68
        for (dx,dy,rz) in ((0.92,t,0),(-0.92,t,0),(t,0.92,math.pi/2),(t,-0.92,math.pi/2)):
            o=P(prism(rrect(0.16,0.05,0.02,3),0.12,0.15,"spin",_pm,0.005)); o.location=(chipL.x+dx,chipL.y+dy,0); o.rotation_euler=(0,0,rz)
    cls=sm2(0.70,0.88,T); _gw=sm2(0.35,0.8,T)
    P(prism(rrect(1.2,1.2,0.08,6),0.30,0.31,"swin",simple("swinm",(0.60,0.30,0.08),0.2,0.0,emit=(1.0,0.45,0.08),es=1.8*_gw))).location=(chipL.x,chipL.y,0)
    _o1=set(bpy.data.objects); padlock((0,0,0),float(os.environ.get("LKS","2.3")),cls,"slk",0.0)
    _Mw=Matrix.Translation(W_(Vector((chipL.x,chipL.y,0.31))))@PH.rotation_euler.to_matrix().to_4x4()
    for o in set(bpy.data.objects)-_o1: o.matrix_world=_Mw@o.matrix_world
    # the special points fly from above the screen down through the glass into the chip
    src=minu_pos(); ps=[];gl=[]
    for i,p0 in enumerate(src):
        u=sm2(0.05+0.05*i,0.55+0.05*i,T)
        if u<0.995:
            q=Vector(p0).lerp(Vector((chipL.x,chipL.y,0.55)),u*u*(3-2*u)); ps.append(q); gl.append(1.0)
    if ps: points(ps,0.10,gl,(1.0,0.35,0.02),"flyp",False,es=4.0)
    _d12=float(os.environ.get("C12D0","21.0"))+(float(os.environ.get("C12D","10.0"))-float(os.environ.get("C12D0","21.0")))*sm2(0.35,0.95,T)     # from the whole see-through phone in to the locked chip
    C=camP(Vector((chipL.x*sm2(0.35,0.95,T),(chipL.y-0.5)*sm2(0.35,0.95,T),1.2)),float(os.environ.get('C12P','58')),_d12,40,float(os.environ.get('C12A','8')))
elif SC==8:
    phone(0.0,0.0)
    chipL=Vector((-8.6,2.5,0.0)); cw=W_(chipL)
    cls=sm2(0.70,0.88,T)
    for o in secure_chip(tuple(cw),sm2(0.35,0.8,T),cls): pass
    # a flat copper trace on a thin flex strip from the phone's edge into the chip (the data path is a real wire, nothing floats)
    tr_=[chipL+Vector((1.15,0.0,0.06)),chipL+Vector((2.6,-0.5,0.06)),chipL+Vector((3.9,-0.3,0.06)),chipL+Vector((5.0,0.0,0.06))]
    trp=catmull([tuple(v) for v in tr_],12)
    P(tube([tuple(p) for p in trp],0.16,simple("flexs",(0.30,0.11,0.015),0.30,0.1,coat=0.7),"flexstrip",2))
    P(tube([tuple(Vector(p)+Vector((0,0,0.12))) for p in trp],0.035,simple("cutr",(0.95,0.55,0.30),0.18,0.1,metal=1.0),"trace",6))
    ps=[];gl=[]
    for i in range(9):
        u=sm2(0.02+0.06*i,0.30+0.06*i,T)
        if 0.0<u<0.995:
            k=(1-u)*(len(trp)-1); a_=int(k); f_=k-a_; b_=min(a_+1,len(trp)-1)
            q=Vector(trp[a_]).lerp(Vector(trp[b_]),f_)+Vector((0,0,0.24)); ps.append(q); gl.append(1.0)
    if ps:
        o_=points([Vector(p) for p in ps],0.19,gl,(1.0,0.30,0.01),rings=False,es=4.0)
    C=camP(chipL+Vector(tuple(float(x) for x in os.environ.get('C8T','1.2,-0.4,0.8').split(','))),float(os.environ.get('C8P','54')),float(os.environ.get('C8D','12.5')),40,float(os.environ.get('C8A','-16'))); PUSH=0.10; ORB=-4.0
elif SC==9:
    ok=sm2(0.62,0.80,T)
    phone(0.0,0.6+0.4*ok,(0.55,0.85,1.0) if ok<0.5 else (0.35,1.0,0.45))
    finger(CON,30.0,FYAW,0.0)
    beam(1.0,None,0.6)
    cmap(rows=1.0,lit=0.22,scanbar=False,name="ghost")
    sp=minu_pos(); npnt=minu_pos(1.0,None,math.radians(4.0),(0.03,-0.02))
    gi=[pop((T-0.02*i)/0.2) for i in range(len(sp))]
    points([p+PR(0,-0.05,0) for p in sp],0.22,gi,(1.0,0.42,0.05),"stored",False)
    gn=[pop((T-0.10-0.03*i)/0.2) for i in range(len(sp))]
    points([p+PR(0,-0.10,0) for p in npnt],0.16,gn,(0.30,0.80,1.0),"newp",True)
    lm=simple("lnk",(0.5,0.9,1.0),0.3,0.0,emit=(0.6,0.95,1.0),es=1.6)
    for i,(a,b) in enumerate(zip(sp,npnt)):
        u=sm2(0.20+0.025*i,0.42+0.025*i,T)
        if u>0.02:
            d=b-a
            ext=a+(b-a)*u
            P(tube([tuple(a+PR(0,-0.06,0)),tuple(ext+PR(0,-0.06,0))],0.07,lm,"link",3))
    if ok>0.01: tick(PANC+PR(0,-1.2,0.2),2.4*pop(ok),ok)
    C=camP(PANC+Vector((0.2,-1.0,-1.4)),58,18.5,42,10); PUSH=0.10; ORB=4.0
elif SC==10:
    pr=sm2(0.0,0.35,T)
    phone(0.0,0.0)
    paper_sheet(pr)
    finger(CON+Vector((0,0,0.06)),30.0,FYAW,1.8*(1-pr))
    panel_frame(1.0,None,0.25); cmap(rows=1.0,dark=True)
    xa=sm2(0.50,0.72,T)
    if xa>0.01: xmark(PANC+PR(0,-1.2,0.0),2.6,xa)
    C=camP(PANC+Vector((0.3,-1.6,-2.2)),58,19.0,40,12); PUSH=0.10; ORB=4.0
elif SC==11:
    s=1.0-sm2(0.0,0.80,T)
    lift=4.5*sm2(0.60,1.0,T)
    phone(0.18*sm2(0.3,1.0,T),0.4+0.6*s)
    finger(CON,30.0,FYAW,lift)
    if s>0.02:
        c=BL.lerp(PANC,s)+Vector((0,0,0.0))
        cmap(rows=1.0,shrink=s,c=c,scanbar=False)
        beam(s,c,1.0)
    C=camP(BL.lerp(PANC,0.50-0.35*sm(T))+Vector((0.6,0,0)),46,13.0-3.0*sm(T),40,14); PUSH=0.0; ORB=4.0
else:
    raise SystemExit("no scene %d"%SC)
if SC in (4,5,6,7,8,9,10,11): BT_=float(os.environ.get("BT","120")); BK_=float(os.environ.get("BK","1.3"))
if SC!=2 and SCN not in (105,106,107,111):
    cable(); key_prop()
if SC==3:
    _dm=simple("ringdim",(0.30,0.26,0.22),0.45,0.1,metal=1.0)
    for o in bpy.data.objects:
        if o.name.startswith("bring"): o.data.materials[0]=_dm
if LOC_:
    C=(tuple(W_(C[0])),tuple(W_(C[1])),C[2])
if SCN in (102,103,105,106,107) and not os.environ.get("NOROOM"): room_backdrop(C[0],C[1])
# slow push-in + slight orbit (camera always moves)
_p=Vector(C[0]); _t=Vector(C[1]); _v=(_p-_t)*(1-PUSH*T); _v.rotate(Matrix.Rotation(math.radians(ORB*(T-0.5)),3,'Z')); C=(tuple(_t+_v),C[1],C[2])

if os.environ.get("CAMOV"):                                    # debug: camera override "x,y,z;tx,ty,tz;lens" in phone-local coords
    _a,_b,_c=os.environ["CAMOV"].split(";"); C=(tuple(W_(Vector([float(x) for x in _a.split(",")]))),tuple(W_(Vector([float(x) for x in _b.split(",")]))),float(_c))
# ---------------- stage, light, camera ----------------
_l0=set(o for o in bpy.data.objects if o.type=='LIGHT'); _o0=set(bpy.data.objects)
build_stage(W,S,mat,put,light)
for _m in bpy.data.materials:                                    # wood: the 2500-scale pore bump at strength 1.6 turns full-res planks dark grey; soften it
    if _m.use_nodes and _m.node_tree:
        for _n in _m.node_tree.nodes:
            if _n.type=='BUMP' and abs(_n.inputs["Strength"].default_value-1.6)<1e-3: _n.inputs["Strength"].default_value=float(os.environ.get("WBUMP","0.7"))
            if _n.type=='TEX_NOISE' and abs(_n.inputs["Scale"].default_value-2500)<1: _n.inputs["Scale"].default_value=900
            if _n.type=='TEX_WAVE' and _n.inputs["Scale"].default_value in (7.0,55.0): _n.inputs["Scale"].default_value*=float(os.environ.get("WGRAIN","0.5"))
        _rp=[n for n in _m.node_tree.nodes if n.type=='VALTORGB']; _wv=[n for n in _m.node_tree.nodes if n.type=='TEX_WAVE']
        if len(_wv)==2 and _rp and _rp[0].inputs[0].is_linked and not _m.get("wfix"):        # grain sum runs 0..1.9 and saturated the ramp: rescale so the stripes show
            _l=_rp[0].inputs[0].links[0]; _src=_l.from_socket; _m.node_tree.links.remove(_l)
            _mm=_m.node_tree.nodes.new("ShaderNodeMath"); _mm.operation='MULTIPLY'; _mm.inputs[1].default_value=float(os.environ.get("WRS","0.6"))
            _m.node_tree.links.new(_src,_mm.inputs[0]); _m.node_tree.links.new(_mm.outputs[0],_rp[0].inputs[0]); _m["wfix"]=1
if SCN==111:
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ("pen","wd"): o.hide_render=True
if globals().get("HIDEBOX"):                                     # clear table props off the cards
    _hb=HIDEBOX
    for o in bpy.data.objects:
        if o.type in ('MESH','CURVE') and not o.name.startswith("card") and max(o.dimensions)<20.0:
            _p=o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8.0)
            if _hb[0]-2<_p.x<_hb[2]+2 and _hb[1]-2<_p.y<_hb[3]+2: o.hide_render=True
if not os.environ.get('PROPREFL'):                               # table props must not show as crisp stickers in the black phone glass
    for o in bpy.data.objects:
        if o.type=='MESH' and (o not in _o0 and max(o.dimensions)<20.0 or o.name.startswith(('key','cable'))): o.visible_glossy=False
for o in bpy.data.objects:
    if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.45'))
    if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("stain") and o.name.startswith("Torus"): o.hide_render=True
    if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("rub"):
        _b=o.data.materials[0].node_tree.nodes.get("Principled BSDF")
        if _b: _b.inputs["Base Color"].default_value=(0.42,0.13,0.06,1); _b.inputs["Roughness"].default_value=0.75
FC=Vector(C[1])
if SC==2:
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name.startswith('pool'): o.data.energy=0.0
_kx,_ky,_kz=(float(v) for v in os.environ.get("KEY","-7.5,-2.5,6.5").split(","))
aim(light('AREA',(FC.x+_kx,FC.y+_ky,FC.z+_kz),float(os.environ.get("KEYE","1500")),(1.0,0.84,0.62),5.0),FC)          # warm key, high and to the left
aim(light('AREA',(FC.x+6.0,FC.y+5.0,FC.z+3.0),float(os.environ.get("RIM","900")),(1.0,0.72,0.45),9.0),FC)           # warm rim, back-right
aim(light('AREA',(FC.x+7.0,FC.y-4.0,FC.z+1.0),float(os.environ.get("FIL","220")),(0.70,0.85,1.0),6.0),FC)            # weak cool fill, right
_cp=Vector(C[0]); _cd=(_cp-FC).length
_up=Vector((0,0,1)); _sd0=_up.cross((_cp-FC).normalized()).normalized()
aim(light('AREA',tuple(FC+(_cp-FC)*0.9+_up*_cd*0.55-_sd0*_cd*0.55),float(os.environ.get("LF","1.6"))*_cd*_cd,(1.0,0.96,0.90),max(0.5,_cd*0.5)),FC)   # soft fill from above-left of the lens
def card(pos,tgt,sx,sy,strength,col=(1,1,1)):
    """studio reflector: an emissive panel seen only in reflections, so glass and metal get clean highlights"""
    bpy.ops.mesh.primitive_plane_add(location=pos); o=bpy.context.object; o.scale=(sx,sy,1); o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('Z','Y').to_euler()
    m=simple("card%d"%len(bpy.data.materials),(0,0,0),1.0,0.0,emit=col,es=strength); o.data.materials.append(m)
    o.visible_camera=False; o.visible_diffuse=False; o.visible_shadow=False; o.visible_volume_scatter=False; o.visible_transmission=False
    return o
_cv=(_cp-FC).normalized(); _sd=Vector((0,0,1)).cross(_cv).normalized()
card(tuple(FC+_cv*_cd*0.8+Vector((0,0,_cd*0.9))-_sd*_cd*0.4),FC,_cd*0.45,_cd*0.16,1.1*CARDK)
card(tuple(FC-_cv*_cd*0.3+_sd*_cd*1.0+Vector((0,0,_cd*0.3))),FC,_cd*0.08,_cd*0.8,1.6*CARDK)
card(tuple(FC+_cv*_cd*0.2-_sd*_cd*1.1+Vector((0,0,_cd*0.1))),FC,_cd*0.06,_cd*0.6,0.8*CARDK,(0.85,0.92,1.0))
for o in bpy.data.objects:
    if o.type=='LIGHT':
        o.visible_camera=False; o.visible_transmission=False
        if os.environ.get("LGLOSS","0")!="1": o.visible_glossy=False
_cam=camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=FSTOP)
if ROLL:
    bpy.context.view_layer.update(); _cam.matrix_world=_cam.matrix_world@Matrix.Rotation(math.radians(ROLL),4,'Z')
S.camera.data.clip_start=0.005
S.cycles.transparent_max_bounces=32; S.cycles.transmission_bounces=16; S.cycles.max_bounces=16
S.cycles.sample_clamp_indirect=float(os.environ.get("CLAMP","6"))
S.view_settings.exposure=float(os.environ.get("EXP","-0.65"))+EXPO
if os.environ.get("LOOK","Medium High Contrast")!="none":
    try: S.view_settings.look="AgX - "+os.environ.get("LOOK","Medium High Contrast")
    except Exception as e: print("look",e)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o.name.startswith('pool'): o.visible_glossy=False
for o in bpy.data.objects:
    if os.environ.get("HIDE") and o.name.startswith(os.environ["HIDE"]): o.hide_render=True
if os.environ.get("CHK"): exec(open(os.environ["CHK"]).read())
if os.environ.get("CROP"):
    _x0,_y0,_x1,_y1=(float(v) for v in os.environ["CROP"].split(",")); S.render.use_border=True; S.render.use_crop_to_border=True
    S.render.border_min_x,S.render.border_min_y,S.render.border_max_x,S.render.border_max_y=_x0,_y0,_x1,_y1
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    bpy.ops.render.render(write_still=True); post()
    if globals().get("LABA") and SCN in (105,106,107):
        from bpy_extras.object_utils import world_to_camera_view
        import json as _js
        rx=S.render.resolution_x*S.render.resolution_percentage/100; ry=S.render.resolution_y*S.render.resolution_percentage/100; out_=[]
        for t_,p_,al in LABA:
            q=world_to_camera_view(S,S.camera,Vector(p_)); out_.append([t_,q.x,1-q.y,al])
        _js.dump(out_,open(os.path.splitext(os.environ.get("OUT","/tmp/r.png"))[0]+"_lab.json","w"),ensure_ascii=False)
