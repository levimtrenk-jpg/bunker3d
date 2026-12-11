# Why only popcorn pops. Everything sits tiny on the signature giant table (common/stage.py).
# SCN picks the scene, CT (0..1) its time. 1 unit ~ 1.7 cm real (kernel 0.36 long ~ 6 mm).
import bpy, bmesh, math, os, random, re
from mathutils import Vector, Matrix, noise
here=os.path.dirname(os.path.abspath(__file__))
_o=open(os.path.join(here,'..','onion','oscene3.py')).read()
exec(_o.split("# ============================ materials ============================")[0])
for _n in ("simple","wood_mat","post"):
    exec(re.search(r"^def %s\(.*?(?=^\S)"%_n,_o,re.S|re.M).group(0).replace("p*0.42","p*0.72"))
T=CT
exec(open(os.path.join(here,"..","common","stage.py")).read())
from PIL import Image, ImageDraw, ImageFont
FP="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(FP,s)
TMP=os.environ.get("TMPD","/tmp"); os.makedirs(TMP,exist_ok=True)
R=random.Random(5)
PX,PY=2.0,2.0              # burner + pan centre on the table
ZP=1.55                    # pan base height
ZB=ZP+0.17                 # inner bottom of the pan
KS=0.17                    # kernel half length
UNITCM=0.60                # one real centimetre in scene units (kernel 6 mm = 0.36)

# ============================ materials ============================
def img_tex(nt,path):
    t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(path); return t
def attr(nt,name):
    a=nt.nodes.new("ShaderNodeAttribute"); a.attribute_name=name
    s=nt.nodes.new("ShaderNodeSeparateColor"); L(nt,a.outputs["Color"],s.inputs[0]); return s
def hull_mat(name,dent=False,burn=0.0):
    """corn pericarp: glossy amber, translucent, fine lengthwise streaks; R=germ G=tip cap B=scorch (vertex colour 'm')"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    mp=N(nt,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(9.0,0.8,9.0); L(nt,tc.outputs["Object"],mp.inputs["Vector"])
    st=N(nt,"ShaderNodeTexNoise",Scale=6.0,Detail=6.0,Distortion=0.4); L(nt,mp.outputs[0],st.inputs["Vector"])
    n2=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=5.0); L(nt,tc.outputs["Object"],n2.inputs["Vector"])
    v=math_(nt,'ADD',math_(nt,'MULTIPLY',st.outputs["Fac"],vb=0.6),math_(nt,'MULTIPLY',n2.outputs["Fac"],vb=0.4))
    if dent: cr=ramp(nt,[(0.30,(0.55,0.26,0.01)),(0.50,(0.80,0.46,0.03)),(0.70,(0.90,0.60,0.08))])
    else:    cr=ramp(nt,[(0.30,(0.36,0.07,0.005)),(0.48,(0.62,0.18,0.01)),(0.66,(0.82,0.34,0.03))])
    L(nt,v,cr.inputs["Fac"]); s=attr(nt,"m")
    g=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,s.outputs["Red"],g.inputs[0]); L(nt,cr.outputs["Color"],g.inputs[6]); g.inputs[7].default_value=((0.62,0.34,0.07,1) if not dent else (0.85,0.66,0.26,1))
    t=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,s.outputs["Green"],t.inputs[0]); L(nt,g.outputs[2],t.inputs[6]); t.inputs[7].default_value=(0.30,0.17,0.07,1)
    k=N(nt,"ShaderNodeMix",data_type='RGBA'); bb=math_(nt,'ADD',s.outputs["Blue"],vb=burn); L(nt,math_(nt,'MINIMUM',bb,vb=1.0),k.inputs[0]); L(nt,t.outputs[2],k.inputs[6]); k.inputs[7].default_value=(0.06,0.02,0.005,1)
    L(nt,k.outputs[2],b.inputs["Base Color"])
    bm=N(nt,"ShaderNodeBump",Strength=0.35,Distance=0.004); L(nt,st.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.32 if dent else 0.22; b.inputs["Coat Weight"].default_value=0.6 if dent else 1.0; b.inputs["Coat Roughness"].default_value=0.12
    b.inputs["Subsurface Weight"].default_value=0.25 if dent else 0.45; b.inputs["Subsurface Radius"].default_value=(0.9,0.45,0.12); b.inputs["Subsurface Scale"].default_value=0.03
    return m
def section_mat(name,dent=False,steam=0.0):
    """longitudinal cut face like a macro photo of a sliced kernel. vertex colour 's': R=depth from the hull (0 edge..1 core), G=floury core, B=germ
    thin dark pericarp, pale aleurone line, glassy golden horny endosperm with radial cell streaks, small chalky floury core, cream germ with a scutellum rim"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); s=attr(nt,"s")
    n=N(nt,"ShaderNodeTexNoise",Scale=40.0,Detail=8.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    nb=N(nt,"ShaderNodeTexNoise",Scale=9.0,Detail=4.0); L(nt,tc.outputs["Object"],nb.inputs["Vector"])
    vo=N(nt,"ShaderNodeTexVoronoi",Scale=140.0); L(nt,tc.outputs["Object"],vo.inputs["Vector"])
    gr=N(nt,"ShaderNodeTexVoronoi",Scale=420.0); L(nt,tc.outputs["Object"],gr.inputs["Vector"])
    # radial streaks: noise stretched along the depth direction (cells of the horny endosperm radiate from the core)
    cx=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'MULTIPLY',s.outputs["Red"],vb=1.5),cx.inputs[0])
    sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
    an=N(nt,"ShaderNodeMath"); an.operation='ARCTAN2'; L(nt,sp.outputs["Z"],an.inputs[0]); L(nt,math_(nt,'SUBTRACT',sp.outputs["Y"],vb=0.15),an.inputs[1])
    L(nt,math_(nt,'MULTIPLY',an.outputs[0],vb=14.0),cx.inputs[1])
    rs=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=6.0); L(nt,cx.outputs[0],rs.inputs["Vector"])
    d=math_(nt,'ADD',s.outputs["Red"],math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',n.outputs["Fac"],vb=0.5),vb=0.012))
    # v2b: the hull must read as a distinct hard shell (the narration says so), so the pericarp band is ~4.5% deep, darker and glossier
    if dent: cr=ramp(nt,[(0.0,(0.26,0.11,0.008)),(0.006,(0.38,0.17,0.02)),(0.040,(0.44,0.21,0.03)),(0.046,(0.32,0.14,0.016)),(0.051,(0.70,0.56,0.26)),(0.060,(0.62,0.42,0.09)),(0.35,(0.74,0.56,0.18))])
    else:    cr=ramp(nt,[(0.0,(0.13,0.035,0.004)),(0.006,(0.22,0.065,0.009)),(0.040,(0.29,0.095,0.014)),(0.046,(0.20,0.060,0.008)),(0.051,(0.50,0.30,0.08)),(0.058,(0.47,0.24,0.04)),(0.066,(0.44,0.19,0.025)),(0.30,(0.46,0.20,0.025)),(0.85,(0.60,0.32,0.06))])
    L(nt,d,cr.inputs["Fac"])
    hk=ramp(nt,[(0.0,(1,1,1)),(0.041,(1,1,1)),(0.048,(0,0,0))]); L(nt,d,hk.inputs["Fac"])   # hull mask
    # hull fibres run along the shell (tangential), not across it
    cx2=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'MULTIPLY',s.outputs["Red"],vb=260.0),cx2.inputs[0]); L(nt,math_(nt,'MULTIPLY',an.outputs[0],vb=2.5),cx2.inputs[1])
    hf=N(nt,"ShaderNodeTexNoise",Scale=2.0,Detail=6.0); L(nt,cx2.outputs[0],hf.inputs["Vector"])
    hcm=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'MULTIPLY',hk.outputs["Color"],math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',hf.outputs["Fac"],vb=0.30),vb=0.9)),hcm.inputs[0]); L(nt,cr.outputs["Color"],hcm.inputs[6]); hcm.inputs[7].default_value=(0.62,0.45,0.35,1); cr=hcm
    # streak tint on the glassy part
    st=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',rs.outputs["Fac"],vb=0.32),vb=0.65),math_(nt,'SUBTRACT',va=1.0,b=hk.outputs["Color"])),st.inputs[0]); L(nt,cr.outputs[2] if hasattr(cr,'blend_type') else cr.outputs["Color"],st.inputs[6]); st.inputs[7].default_value=(0.74,0.60,0.48,1)
    # floury core: chalky white, irregular edge
    fm=math_(nt,'MULTIPLY',s.outputs["Green"],math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',nb.outputs["Fac"],vb=0.5),vb=1.2),va=1.0))
    fk=ramp(nt,[(0.0,(0,0,0)),(0.06,(0,0,0)),(0.35,(0.45,0.45,0.45)),(0.70,(0.90,0.90,0.90))]); L(nt,fm,fk.inputs["Fac"])
    fc=ramp(nt,[(0.0,(0.70,0.64,0.50)),(0.25,(0.90,0.87,0.78))]); L(nt,vo.outputs["Distance"],fc.inputs["Fac"])
    fl=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,fk.outputs["Color"],fl.inputs[0]); L(nt,st.outputs[2],fl.inputs[6]); L(nt,fc.outputs["Color"],fl.inputs[7])
    gk=ramp(nt,[(0.0,(0,0,0)),(0.10,(0,0,0)),(0.65,(0.88,0.88,0.88))]); L(nt,s.outputs["Blue"],gk.inputs["Fac"])
    ge=N(nt,"ShaderNodeMix",data_type='RGBA'); L(nt,gk.outputs["Color"],ge.inputs[0]); L(nt,fl.outputs[2],ge.inputs[6]); ge.inputs[7].default_value=(0.76,0.58,0.27,1)
    gt=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'MULTIPLY',gk.outputs["Color"],math_(nt,'MULTIPLY',n.outputs["Fac"],vb=0.5)),gt.inputs[0]); L(nt,ge.outputs[2],gt.inputs[6]); gt.inputs[7].default_value=(0.80,0.68,0.50,1); ge=gt
    rk=ramp(nt,[(0.0,(0,0,0)),(0.08,(0,0,0)),(0.20,(1,1,1)),(0.34,(0,0,0))]); L(nt,s.outputs["Blue"],rk.inputs["Fac"])
    rim=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'MULTIPLY',rk.outputs["Color"],vb=0.35),rim.inputs[0]); L(nt,ge.outputs[2],rim.inputs[6]); rim.inputs[7].default_value=(0.50,0.30,0.10,1)
    # embryo axis inside the germ: a slender darker shape
    ex=math_(nt,'ADD',math_(nt,'POWER',math_(nt,'DIVIDE',math_(nt,'ADD',sp.outputs["Y"],vb=0.47),vb=0.24),vb=2.0),math_(nt,'POWER',math_(nt,'DIVIDE',math_(nt,'SUBTRACT',sp.outputs["Z"],vb=0.30),vb=0.055),vb=2.0))
    ek=ramp(nt,[(0.0,(0.55,0.55,0.55)),(0.8,(0.35,0.35,0.35)),(1.0,(0,0,0))]); L(nt,ex,ek.inputs["Fac"])
    em_=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'MULTIPLY',ek.outputs["Color"],gk.outputs["Color"]),em_.inputs[0]); L(nt,rim.outputs[2],em_.inputs[6]); em_.inputs[7].default_value=(0.70,0.50,0.22,1)
    L(nt,em_.outputs[2],b.inputs["Base Color"])
    # glassy horny endosperm: glossy and translucent; floury core and germ: matte
    mat_=math_(nt,'MAXIMUM',fk.outputs["Color"],gk.outputs["Color"])
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.16; rr.inputs["To Max"].default_value=0.80; L(nt,mat_,rr.inputs["Value"])
    ro=math_(nt,'SUBTRACT',rr.outputs["Result"],math_(nt,'MULTIPLY',hk.outputs["Color"],vb=0.06)); L(nt,ro,b.inputs["Roughness"])   # the hull is a touch glossier
    ss=N(nt,"ShaderNodeMapRange"); ss.inputs["To Min"].default_value=0.12; ss.inputs["To Max"].default_value=0.02; L(nt,mat_,ss.inputs["Value"]); L(nt,ss.outputs["Result"],b.inputs["Subsurface Weight"])
    b.inputs["Subsurface Radius"].default_value=(1.0,0.7,0.25); b.inputs["Subsurface Scale"].default_value=0.012
    bh=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',vo.outputs["Distance"],mat_),vb=1.0),math_(nt,'ADD',math_(nt,'MULTIPLY',gr.outputs["Distance"],vb=0.15),math_(nt,'MULTIPLY',rs.outputs["Fac"],vb=0.08)))
    bh=math_(nt,'ADD',bh,math_(nt,'MULTIPLY',hk.outputs["Color"],math_(nt,'ADD',math_(nt,'MULTIPLY',hf.outputs["Fac"],vb=0.10),vb=0.06)))   # hull sits a hair proud, fibrous
    bm=N(nt,"ShaderNodeBump",Strength=0.35,Distance=0.002); L(nt,bh,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value=0.2; b.inputs["Coat Roughness"].default_value=0.1
    return m
def foam_mat(name,toast=0.0):
    """expanded starch: creamy white, bubbly cells, darker crevices"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord")
    vo=N(nt,"ShaderNodeTexVoronoi",Scale=55.0); L(nt,tc.outputs["Object"],vo.inputs["Vector"])
    v2=N(nt,"ShaderNodeTexVoronoi",Scale=160.0); L(nt,tc.outputs["Object"],v2.inputs["Vector"])
    n=N(nt,"ShaderNodeTexNoise",Scale=8.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
    cr=ramp(nt,[(0.35,(0.66,0.56,0.36)),(0.55,(0.80,0.74,0.58)),(0.75,(0.86,0.82,0.70))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
    ao=N(nt,"ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=0.08; L(nt,cr.outputs["Color"],ao.inputs["Color"])
    aoc=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); L(nt,math_(nt,'SUBTRACT',va=1.0,b=ao.outputs["AO"]),aoc.inputs[0]); L(nt,cr.outputs["Color"],aoc.inputs[6]); aoc.inputs[7].default_value=(0.45,0.28,0.08,1)
    tt=N(nt,"ShaderNodeMix",data_type='RGBA'); tt.inputs[0].default_value=toast; L(nt,aoc.outputs[2],tt.inputs[6]); tt.inputs[7].default_value=(0.75,0.52,0.24,1)
    L(nt,tt.outputs[2],b.inputs["Base Color"])
    h=math_(nt,'ADD',vo.outputs["Distance"],math_(nt,'MULTIPLY',v2.outputs["Distance"],vb=0.5))
    bm=N(nt,"ShaderNodeBump",Strength=0.45,Distance=0.003); L(nt,h,bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Roughness"].default_value=0.55; b.inputs["Coat Weight"].default_value=0.15; b.inputs["Subsurface Weight"].default_value=0.3; b.inputs["Subsurface Radius"].default_value=(1.0,0.85,0.6); b.inputs["Subsurface Scale"].default_value=0.02
    return m
def steam_mat(name,a=0.35,e=0.6):
    """fake soft vapour without volumes: transparent at grazing angles, faint white in the middle"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    lw=N(nt,"ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.5
    tc=N(nt,"ShaderNodeTexCoord"); nz=N(nt,"ShaderNodeTexNoise",Scale=3.0,Detail=6.0); L(nt,tc.outputs["Object"],nz.inputs["Vector"])
    f=math_(nt,'MULTIPLY',math_(nt,'POWER',lw.outputs["Facing"],vb=5.0),math_(nt,'MULTIPLY',nz.outputs["Fac"],vb=a*1.8))
    tr=N(nt,"ShaderNodeBsdfTransparent"); em=N(nt,"ShaderNodeEmission"); em.inputs["Color"].default_value=(0.95,0.93,0.88,1); em.inputs["Strength"].default_value=e
    tl_=N(nt,"ShaderNodeBsdfTranslucent"); tl_.inputs["Color"].default_value=(0.9,0.9,0.88,1)
    ad=N(nt,"ShaderNodeAddShader"); L(nt,em.outputs[0],ad.inputs[0]); L(nt,tl_.outputs[0],ad.inputs[1])
    mx=N(nt,"ShaderNodeMixShader"); L(nt,math_(nt,'MINIMUM',f,vb=1.0),mx.inputs[0]); L(nt,tr.outputs[0],mx.inputs[1]); L(nt,ad.outputs[0],mx.inputs[2])
    L(nt,mx.outputs[0],nt.nodes["Material Output"].inputs["Surface"]); return m
def steel_ring_mat(name,tint=True):
    """stainless pan: radial machining rings + heat tint (gold/blue oxide) at the hot centre"""
    m,nt,b=NM(name); tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
    r=math_(nt,'SQRT',math_(nt,'ADD',math_(nt,'MULTIPLY',sp.outputs["X"],sp.outputs["X"]),math_(nt,'MULTIPLY',sp.outputs["Y"],sp.outputs["Y"])))
    rings=N(nt,"ShaderNodeTexNoise",Scale=1.0,Detail=2.0); cx=N(nt,"ShaderNodeCombineXYZ"); L(nt,math_(nt,'MULTIPLY',r,vb=140.0),cx.inputs[0]); L(nt,cx.outputs[0],rings.inputs["Vector"])
    if tint: cr=ramp(nt,[(0.0,(0.30,0.22,0.12)),(0.12,(0.32,0.18,0.28)),(0.22,(0.16,0.22,0.42)),(0.34,(0.50,0.46,0.38)),(0.5,(0.58,0.58,0.60))])
    else: cr=ramp(nt,[(0.0,(0.58,0.58,0.60)),(1.0,(0.58,0.58,0.60))])
    L(nt,math_(nt,'DIVIDE',r,vb=4.6),cr.inputs["Fac"])
    sm_=N(nt,"ShaderNodeTexNoise",Scale=30.0,Detail=6.0); L(nt,tc.outputs["Object"],sm_.inputs["Vector"])
    mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=0.35; L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,sm_.outputs["Color"],mx.inputs[7]); L(nt,mx.outputs[2],b.inputs["Base Color"])
    b.inputs["Metallic"].default_value=1.0
    rr=N(nt,"ShaderNodeMapRange"); rr.inputs["To Min"].default_value=0.26; rr.inputs["To Max"].default_value=0.44; L(nt,rings.outputs["Fac"],rr.inputs["Value"]); L(nt,rr.outputs["Result"],b.inputs["Roughness"])
    bm=N(nt,"ShaderNodeBump",Strength=0.08,Distance=0.002); L(nt,rings.outputs["Fac"],bm.inputs["Height"]); L(nt,bm.outputs["Normal"],b.inputs["Normal"]); return m
def flame_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc=N(nt,"ShaderNodeTexCoord"); sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Generated"],sp.inputs[0])
    cr=ramp(nt,[(0.0,(0.08,0.30,1.0)),(0.30,(0.03,0.14,1.0)),(0.75,(0.02,0.07,0.85)),(1.0,(0.02,0.03,0.5))]); L(nt,sp.outputs["Z"],cr.inputs["Fac"])
    em=N(nt,"ShaderNodeEmission"); L(nt,cr.outputs["Color"],em.inputs["Color"]); em.inputs["Strength"].default_value=3.2
    tr=N(nt,"ShaderNodeBsdfTransparent"); mx=N(nt,"ShaderNodeMixShader"); lw=N(nt,"ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.5
    tf=math_(nt,'MAXIMUM',math_(nt,'POWER',sp.outputs["Z"],vb=0.9),math_(nt,'POWER',lw.outputs["Facing"],vb=0.6))
    L(nt,math_(nt,'ADD',math_(nt,'MULTIPLY',tf,vb=0.62),vb=0.38),mx.inputs[0])   # see-through body, soft edges, fading tip
    L(nt,em.outputs[0],mx.inputs[1]); L(nt,tr.outputs[0],mx.inputs[2])
    L(nt,mx.outputs[0],nt.nodes["Material Output"].inputs["Surface"]); return m

HULL=hull_mat("hull"); HULLB=hull_mat("hullb",burn=0.55); DENT=hull_mat("dent",dent=True); DENTB=hull_mat("dentb",dent=True,burn=0.45)
SEC=section_mat("sec"); SECD=section_mat("secd",dent=True)
FOAM=foam_mat("foam"); FOAMT=foam_mat("foamt",0.25); STEAM=steam_mat("steam"); STEAMW=steam_mat("steamw",0.22,0.35)
PANM=steel_ring_mat("pan"); PANO=steel_ring_mat("pano",False)
FLAME=flame_mat("flame")
WOODH=wood_mat("handle",(0.05,0.02,0.01),(0.20,0.09,0.04),(0.36,0.17,0.07))
BLACK=simple("black",(0.012,0.012,0.014),0.35,0.15,80,coat=0.5); IRON=simple("iron",(0.06,0.06,0.065),0.4,0.3,150,metal=0.9)
STEEL=simple("steel",(0.62,0.63,0.66),0.22,0.1,300,metal=1.0); BRASS=simple("brass",(0.80,0.52,0.16),0.20,0.025,1400,metal=1.0)
REDP=simple("redp",(0.55,0.03,0.02),0.28,0.2,60,coat=0.7); RUBB=simple("rubber",(0.03,0.03,0.035),0.65,0.4,120)
GLASS=simple("glass",(0.95,0.97,1.0),0.02,0.0,trans=1.0,ior=1.45); WATER=simple("water",(0.75,0.9,1.0),0.02,0.0,trans=1.0,ior=1.33,emit=(0.25,0.55,0.9),es=0.6)
OIL=simple("oil",(0.35,0.24,0.04),0.05,0.0,trans=0.8,ior=1.47,coat=1.0)
VELVET=simple("velvet",(0.16,0.01,0.03),0.95,0.6,300); PLAQ=simple("plaq",(0.6,0.42,0.12),0.3,0.1,metal=1.0)
COBM=simple("cob",(0.30,0.18,0.09),0.85,0.9,300)

# ============================ geometry helpers ============================
def mesh_obj(bm,name,mats,sub=1,smooth_=True):
    if smooth_:
        for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    for m_ in mats: me.materials.append(m_)
    if sub: s=o.modifiers.new("s","SUBSURF"); s.levels=sub; s.render_levels=sub
    return o
def cyl(loc,r,h,m,rot=(0,0,0),v=48,bw=0.0):
    bpy.ops.mesh.primitive_cylinder_add(location=loc,radius=r,depth=h,vertices=v,rotation=rot); o=bpy.context.object
    if bw: bevel(o,bw,3)
    else:
        for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def sphere(loc,r,m,scale=(1,1,1),seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,radius=r,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=scale
    for p in o.data.polygons: p.use_smooth=True
    return put(o,m)
def tube(pts,rad,m,res=6):
    cu=bpy.data.curves.new("t","CURVE"); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=res; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1)
    o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def catmull(ctrl,n=10):
    P=[Vector(c) for c in ctrl]; P=[P[0]]+P+[P[-1]]; out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(P[-2]); return out

# ============================ the kernel ============================
def kshape(x,y,z,dent=False,seed=0):
    """unit sphere point -> kernel surface. length axis y (tip at -y), thickness z, germ on +z"""
    if dent:
        f=0.62+0.38*(y+1)/2; X=x*f*0.95; Z=z*f*0.55; Y=y*(1.0 if y>0 else 1.15)
        Y-=0.22*max(0,y)**2*math.exp(-(x*x+z*z)/0.25)                                  # the dent on the crown
        X*=1.0+0.12*max(0,y);
    else:
        f=0.36+0.64*((y+1)/2)**0.62; X=x*f*0.80; Z=z*f*0.74; Y=y*(1.0 if y>0 else 1.30)
        if y<-0.55: k=(-0.55-y)/0.45; X*=1-0.45*k*k; Z*=1-0.45*k*k
    nv=noise.noise(Vector((x*2.2+seed,y*2.2,z*2.2)))*0.035
    return Vector((X,Y,Z))*(1+nv)
def kmask(p,dent=False):
    x,y,z=p; germ=0.0
    if z>0:
        d=(x/0.34)**2+((y+0.32)/0.52)**2; germ=max(0.0,min(1.0,(1.0-d)*4.0))*min(1.0,z*8)
    tip=max(0.0,min(1.0,(-y-0.98)*6.0)); return germ,tip
def kernel(loc,rot=(0,0,0),s=KS,dent=False,seed=0,burn=False,cut=False,hole=None,squash=1.0):
    """whole kernel (or the -x half with a section cap when cut=True). hole=(centre unit vector, radius) tears the hull open"""
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=32,radius=1.0)
    col=bm.loops.layers.color.new("m")
    for v in bm.verts: v.co=kshape(*v.co,dent=dent,seed=seed)
    if hole is not None:
        hc,hr=Vector(hole[0]).normalized(),hole[1]; dead=[]
        for f in bm.faces:
            c=f.calc_center_median().normalized()
            jag=hr*(1+0.40*noise.noise(c*6.0+Vector((seed,0,0)))+(0.08 if hr<1.0 else 0.0)*noise.noise(c*19.0+Vector((0,seed,3))))
            if (c-hc).length<jag: dead.append(f)
        # keep only the one torn opening (flood from the face nearest the centre), no pin-holes around it
        ds=set(dead); st_=min(dead,key=lambda f:(f.calc_center_median().normalized()-hc).length) if dead else None; keep=set()
        stack=[st_] if st_ else []
        while stack:
            f=stack.pop()
            if f in keep: continue
            keep.add(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g in ds and g not in keep: stack.append(g)
        bmesh.ops.delete(bm,geom=list(keep),context='FACES')
    if cut:
        dead=[v for v in bm.verts if v.co.x>0.0]; bmesh.ops.delete(bm,geom=dead,context='VERTS')
        for v in bm.verts:
            if v.co.x>-0.03: v.co.x=0.0
    for f in bm.faces:
        for l in f.loops:
            g,t=kmask(l.vert.co,dent); sc=0.0
            if burn: sc=max(0.0,min(1.0,0.4+0.6*noise.noise(l.vert.co*3.0+Vector((seed,1,2)))))
            l[col]=(g,t,sc,1.0)
    for v in bm.verts: v.co.z*=squash
    o=mesh_obj(bm,"kernel",[(DENTB if burn else DENT) if dent else (HULLB if burn else HULL)],sub=1)
    if hole is not None:
        so=o.modifiers.new("th","SOLIDIFY"); so.thickness=0.05; so.offset=-1.0; o.modifiers.move(1,0)
    o.location=loc; o.rotation_euler=rot; o.scale=(s,s,s)
    if cut: section_cap(o,dent,seed,squash)
    return o
SPEC=Matrix(((0,0,1),(-1,0,0),(0,1,0))).to_euler()
def specimen(q,dent=False,seed=7,s_=KS):
    """half kernel on a brass specimen pin, standing upright, cut face toward -y"""
    cyl((q.x,q.y,0.025),0.16,0.05,BRASS,bw=0.012); cyl((q.x,q.y,0.06),0.09,0.03,BRASS,bw=0.008)
    h=s_*1.32+0.10; tube([(q.x,q.y+0.03,0.06),(q.x,q.y+0.03,0.13)],0.012,BRASS)
    k=kernel((q.x,q.y,h),SPEC,s_,dent=dent,cut=True,seed=seed); return k,h
def section_cap(par,dent,seed,squash):
    """flat cut face on x=0 as a dense grid carrying depth / floury / germ masks"""
    out=[]
    for i in range(240):
        a=2*math.pi*i/240; p=kshape(0.0,math.cos(a),math.sin(a),dent=dent,seed=seed); out.append((p.y,p.z*squash))
    ys=[p[0] for p in out]; zs=[p[1] for p in out]; y0,y1,z0,z1=min(ys),max(ys),min(zs),max(zs)
    def inside(y,z):
        c=False; n=len(out)
        for i in range(n):
            (ya,za),(yb,zb)=out[i],out[(i+1)%n]
            if (za>z)!=(zb>z) and y<(yb-ya)*(z-za)/(zb-za+1e-12)+ya: c=not c
        return c
    def nearest(y,z):
        best=None; bd=9
        for (ya,za) in out:
            d=(ya-y)**2+(za-z)**2
            if d<bd: bd=d; best=(ya,za)
        return best,math.sqrt(bd)
    NY,NZ=90,60; gy=[y0+(y1-y0)*i/NY for i in range(NY+1)]; gz=[z0+(z1-z0)*j/NZ for j in range(NZ+1)]
    bm=bmesh.new(); col=bm.loops.layers.color.new("s"); V={}; D={}
    maxd=0.0
    for i,y in enumerate(gy):
        for j,z in enumerate(gz):
            ins=inside(y,z); (ny,nz),d=nearest(y,z)
            if not ins: y_,z_,d=ny,nz,0.0
            else: y_,z_=y,z
            V[(i,j)]=bm.verts.new((0.0005,y_,z_)); D[(i,j)]=(d if ins else 0.0,y_,z_); maxd=max(maxd,d if ins else 0)
    for i in range(NY):
        for j in range(NZ):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if not any(inside(gy[a],gz[b]) for a,b in q): continue
            try: f=bm.faces.new([V[k] for k in q])
            except ValueError: continue
            for l,k in zip(f.loops,q):
                d,y_,z_=D[k]; dd=min(1.0,d/(maxd*0.9))
                if dent: fl=max(0.0,min(1.0,(1.0-((y_-0.05)/0.75)**2-((z_*1.6)/0.42)**2)*3.0))
                else: fl=max(0.0,min(1.0,(1.0-((y_-0.30)/0.36)**2-((z_+0.02)/0.19)**2)*1.5))
                ge=0.0
                if z_>-0.05: ge=max(0.0,min(1.0,(1.0-((y_+0.45)/0.40)**2-((z_-0.28*squash)/0.24)**2)*1.4))
                if dd<0.035: fl=0.0; ge=0.0
                l[col]=(dd,fl,ge,1.0)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    o=mesh_obj(bm,"cap",[SECD if dent else SEC],sub=0); o.parent=par; o.scale=(1,1.025,1.025)
    return o

# ============================ popped flake ============================
def flake(loc,r=0.33,seed=1,rot=(0,0,0),open_=1.0,hullbits=True,toast=False,leg=None,cup=True):
    """popped kernel: a lumpy starch foam 'butterfly' grown from many blobs, remeshed into one surface"""
    rr=random.Random(seed); bm=bmesh.new()
    bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=1.0,matrix=Matrix.Diagonal((0.62,0.55,0.5,1)))
    nw=int(4+3*open_)
    for k in range(nw):
        a=2*math.pi*k/nw+rr.uniform(-0.3,0.3); e=rr.uniform(-0.35,0.8); d=rr.uniform(0.42,0.6)*open_
        dirv=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))
        q=dirv.to_track_quat('Z','Y').to_matrix().to_4x4()
        for j in range(4):   # each wing: four thin petals that fold over each other, leaving deep creases
            off=dirv*d*(0.70+0.22*j)+Vector((rr.uniform(-1,1),rr.uniform(-1,1),rr.uniform(-1,1)))*0.10
            sz=rr.uniform(0.40,0.58)*(1-0.13*j)
            mt=Matrix.Translation(off)@q@Matrix.Rotation(rr.uniform(-0.7,0.7),4,'X')@Matrix.Rotation(rr.uniform(-0.4,0.4),4,'Y')@Matrix.Diagonal((sz,sz*rr.uniform(0.75,1.05),sz*0.27,1))
            bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1.0,matrix=mt)
    if leg:   # starch leg pushed down onto the pan
        for k in range(6):
            t=k/5; bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=1.0,matrix=Matrix.Translation(Vector((0.05*t,0,-0.4-leg*0.9*t)))@Matrix.Diagonal((0.32+0.18*t,0.32+0.12*t,0.3,1)))
    o=mesh_obj(bm,"flake",[FOAMT if toast else FOAM],sub=0)
    rm=o.modifiers.new("r","REMESH"); rm.mode='VOXEL'; rm.voxel_size=0.019; rm.adaptivity=0.0
    tx=bpy.data.textures.new("fl%d"%seed,'CLOUDS'); tx.noise_scale=0.38; tx.noise_depth=2
    dp=o.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=0.085; dp.mid_level=0.5; dp.texture_coords='LOCAL'
    tx2=bpy.data.textures.new("fl2%d"%seed,'VORONOI'); tx2.noise_scale=0.08
    dp2=o.modifiers.new("d2","DISPLACE"); dp2.texture=tx2; dp2.strength=-0.012; dp2.texture_coords='LOCAL'
    tx3=bpy.data.textures.new("fl3%d"%seed,'CLOUDS'); tx3.noise_scale=0.07; tx3.noise_depth=2
    dp3=o.modifiers.new("d3","DISPLACE"); dp3.texture=tx3; dp3.strength=0.014; dp3.texture_coords='LOCAL'
    sb=o.modifiers.new("s","SUBSURF"); sb.levels=1; sb.render_levels=1
    o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons))
    o.location=loc; o.rotation_euler=rot; o.scale=(r,r,r)
    if cup:
        bpy.context.view_layer.update()
        cu=kernel((0,0,0),(0,0,0),KS,seed=seed+40,hole=((0,0.5,1),1.15),burn=False); cu.parent=o; cu.location=(0,0,-0.55); cu.rotation_euler=(math.radians(-60),0,0); cu.scale=(0.62,0.62,0.62)
    if hullbits:
        for k in range(rr.randint(4,6)):
            a=rr.uniform(0,2*math.pi); e=rr.uniform(-0.8,0.2)
            c=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*0.62
            shard(Vector(loc)+c*r*0.92,0.11*r/0.33,rr.randint(0,99),c)
    return o
def shard(loc,s,seed,nrm,vel=None):
    """curled piece of amber hull"""
    rr=random.Random(seed); bm=bmesh.new(); col=bm.loops.layers.color.new("m")
    n=6; vs=[]
    for i in range(n+1):
        row=[]
        for j in range(n+1):
            u=(i/n-0.5)*2; v=(j/n-0.5)*2
            if u*u+v*v*1.4>1.1+0.3*noise.noise(Vector((u*3,v*3,seed))): row.append(None); continue
            row.append(bm.verts.new((u,v,-0.35*(u*u+v*v)+0.08*noise.noise(Vector((u*4,v*4,seed+3))))))
        vs.append(row)
    for i in range(n):
        for j in range(n):
            q=[vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1]]
            if None in q: continue
            f=bm.faces.new(q)
            for l in f.loops: l[col]=(0,0,0.1,1)
    o=mesh_obj(bm,"shard",[HULL],sub=1); sl=o.modifiers.new("t","SOLIDIFY"); sl.thickness=0.06; o.modifiers.move(1,0)
    o.location=loc; o.rotation_euler=Vector(nrm).to_track_quat('Z','Y').to_euler(); o.scale=(s,s,s); return o
STEAM2D=[]   # (world point, world radius, alpha) painted after the render: soft vapour without slow volumes
def puff(c,r,n=7,seed=0,m=None,up=1.0,a=0.55):
    rr=random.Random(seed)
    for k in range(n*3):
        p=Vector(c)+Vector((rr.uniform(-1,1),rr.uniform(-1,1),rr.uniform(0,1.4)*up))*r*0.7
        STEAM2D.append((p,r*rr.uniform(0.35,0.75),a*rr.uniform(0.35,0.8)))
def wisp(start,d,length,r,seed=0,m=None,curl=0.3,a=0.5):
    rr=random.Random(seed); pts=[]; p=Vector(start); dv=Vector(d).normalized()
    for k in range(8):
        pts.append(p.copy()); p=p+dv*length/7+Vector((rr.uniform(-1,1),rr.uniform(-1,1),0))*curl*length/7
    P=catmull(pts,5)
    for i,q in enumerate(P):
        u=i/len(P); STEAM2D.append((q,r*(1.0+3.5*u),a*(1-u)**1.2))
def paint_steam():
    if not STEAM2D: return
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import ImageFilter
    im=np.asarray(Image.open(OUT).convert('RGB')).astype(np.float32); H,W_=im.shape[:2]
    cam_=S.camera; th=math.tan(cam_.data.angle/2); acc=np.zeros((H,W_),np.float32); rng=np.random.default_rng(3)
    for (p,r,a) in STEAM2D:
        v=world_to_camera_view(S,cam_,p)
        if v.z<=0: continue
        rp=r/(v.z*th*2)*H; cx,cy=v.x*W_,(1-v.y)*H; R_=int(rp*2.2)+2
        if rp<0.6 or cx<-R_ or cx>W_+R_ or cy<-R_ or cy>H+R_: continue
        x0,x1,y0,y1=max(0,int(cx-R_)),min(W_,int(cx+R_)),max(0,int(cy-R_)),min(H,int(cy+R_))
        if x1<=x0 or y1<=y0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; d2=((xx-cx)**2+(yy-cy)**2)/(rp*rp)
        acc[y0:y1,x0:x1]+=a*np.exp(-d2*1.6)
    # break the blobs into wispy vapour: two octaves of smooth noise (no fine grain), soft cap on opacity
    def onoise(div,blur,seed):
        g=np.random.default_rng(seed).random((max(2,H//div),max(2,W_//div))).astype(np.float32)
        return np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((W_,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(H*blur))).astype(np.float32)/255.0
    nz=0.6*onoise(40,0.012,3)+0.4*onoise(14,0.006,4); nz=np.clip((nz-0.25)*1.6,0,1)
    acc=np.asarray(Image.fromarray(np.clip(acc*80,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(H*0.004))).astype(np.float32)/80.0
    al=np.clip(acc*(0.45+0.65*nz)*float(os.environ.get('STA','0.7')),0,0.62)
    al=(1-np.exp(-al*2.2))/(1-math.exp(-2.2*0.62))*0.62; al=al[...,None]
    col=np.array([238,234,226],np.float32)
    im=im*(1-al)+col*al
    Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(OUT)

# ============================ props ============================
def burner():
    cyl((PX,PY,0.17),3.4,0.34,BLACK,bw=0.12)
    cyl((PX,PY,0.75),1.45,0.9,IRON,bw=0.06)
    cyl((PX,PY,1.25),1.15,0.12,STEEL,bw=0.03)
    for k in range(28):
        a=2*math.pi*k/28; x,y=PX+0.95*math.cos(a),PY+0.95*math.sin(a)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0,segments=32,ring_count=24); f=bpy.context.object
        for v in f.data.vertices:
            z=v.co.z; k=(1+z)**0.6 if z<0 else (1-z)**1.35; v.co.x*=k; v.co.y*=k
        for p in f.data.polygons: p.use_smooth=True
        f.scale=(0.05,0.05,0.23); f.location=(x+0.05*math.cos(a),y+0.05*math.sin(a),1.50); f.rotation_euler=(math.radians(18)*math.sin(a)*-1,math.radians(18)*math.cos(a),0); put(f,FLAME)
        cyl((x,y,1.32),0.03,0.04,BLACK,v=8)
    for k in range(3):
        a=2*math.pi*k/3+0.3; c,s_=math.cos(a),math.sin(a)
        tube([(PX+1.3*c,PY+1.3*s_,0.9),(PX+2.6*c,PY+2.6*s_,1.1),(PX+3.1*c,PY+3.1*s_,1.45),(PX+3.1*c,PY+3.1*s_,ZP+0.02)],0.09,STEEL)
    cyl((PX+1.2,PY-3.25,0.6),0.32,0.5,REDP,rot=(math.pi/2,0,0),bw=0.03); box("kn",(PX+1.2,PY-3.55,0.6),(0.12,0.12,0.42),BLACK,0.03)
    # gas canister + hose
    cyl((PX+6.6,PY+3.2,1.9),1.25,3.8,simple("can",(0.60,0.05,0.03),0.3,0.1,coat=0.8),bw=0.08); cyl((PX+6.6,PY+3.2,3.95),0.9,0.35,STEEL,bw=0.06); cyl((PX+6.6,PY+3.2,4.25),0.25,0.35,BRASS)
    tube([tuple(p) for p in catmull([(PX+6.6,PY+3.2,4.4),(PX+6.0,PY+2.0,4.5),(PX+4.6,PY+0.5,1.0),(PX+3.3,PY+0.3,0.62),(PX+1.5,PY+0.2,0.62)],6)],0.11,RUBB)
    l=light('POINT',(PX,PY,1.25),60,(0.25,0.45,1.0)); l.data.shadow_soft_size=0.3; l.visible_glossy=False
def pan():
    prof=[(0.0,0.0),(3.4,0.0),(3.75,0.08),(4.05,0.45),(4.35,0.92),(4.42,0.98),(4.30,0.98),(3.95,0.50),(3.62,0.22),(3.3,0.17),(0.0,0.17)]
    o=lathe("pan",prof,PANM,(PX,PY,ZP),seg=128)
    # oil film on the bottom, wooden handle with rivets
    h=box("hshaft",(PX-5.0,PY,ZP+0.98),(1.6,0.42,0.12),STEEL,0.04)
    tube([(PX-4.1,PY,ZP+0.94),(PX-5.0,PY,ZP+1.02),(PX-6.0,PY,ZP+1.14)],0.18,STEEL)
    tube([(PX-6.0,PY,ZP+1.14),(PX-8.6,PY,ZP+1.42)],0.34,WOODH,6)
    for x in (PX-5.4,PX-4.6): cyl((x,PY,ZP+1.05),0.08,0.06,BRASS,v=16)
    return o
def dial(loc,yaw,r,maxv,val,unit,ticks,ncol=(0.75,0.02,0.02),stem=1.2,tilt=0.0,name="d"):
    """round gauge face drawn with PIL: brass case, glass, needle; stands on a stem or a clip"""
    W_=900; im=Image.new("RGB",(W_,W_),(236,230,214)); d=ImageDraw.Draw(im); c=W_/2
    d.ellipse((10,10,W_-10,W_-10),outline=(30,24,18),width=10)
    a0,a1=math.radians(225),math.radians(-45)
    for i in range(ticks*5+1):
        v=i/(ticks*5); a=a0+(a1-a0)*v; big=i%5==0; r0=c*0.80; r1=c*(0.66 if big else 0.73)
        d.line((c+r0*math.cos(a),c-r0*math.sin(a),c+r1*math.cos(a),c-r1*math.sin(a)),fill=(20,16,12),width=9 if big else 4)
        if big:
            txt=str(int(round(maxv*v))); f=font(64); tw=d.textlength(txt,font=f); rr_=c*0.47
            d.text((c+rr_*math.cos(a)-tw/2,c-rr_*math.sin(a)-36),txt,font=f,fill=(20,16,12))
    # red zone near the value
    va=a0+(a1-a0)*(val/maxv)
    for k in range(40):
        a=va-0.12+0.24*k/40; d.line((c+c*0.82*math.cos(a),c-c*0.82*math.sin(a),c+c*0.86*math.cos(a),c-c*0.86*math.sin(a)),fill=(170,20,15),width=8)
    f=font(70); tw=d.textlength(unit,font=f); d.text((c-tw/2,c+c*0.30),unit,font=f,fill=(30,24,18))
    path=os.path.join(TMP,"%s.png"%name); im.save(path)
    m,nt,b=NM("face"+name); t=img_tex(nt,path); L(nt,t.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.5
    tc=N(nt,"ShaderNodeTexCoord"); L(nt,tc.outputs["UV"],t.inputs["Vector"])
    M=Matrix.Translation(Vector(loc))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(math.radians(90)+tilt,4,'X')
    def P(x,y,z): return M@Vector((x,y,z))
    rot=(M.to_euler())
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=0.02); fo=bpy.context.object
    # UV for the face: planar
    fo.data.uv_layers.new(); uv=fo.data.uv_layers.active.data
    for poly in fo.data.polygons:
        for li in poly.loop_indices:
            co=fo.data.vertices[fo.data.loops[li].vertex_index].co; uv[li].uv=(0.5+co.x/(2*r),0.5+co.y/(2*r))
    put(fo,m); fo.matrix_world=M
    for (rad,dep,z,mm) in ((r*1.07,r*0.22,0.0,BRASS),(r*1.02,r*0.09,0.05,BRASS)):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=dep/2,major_segments=72,minor_segments=12); tor=bpy.context.object; put(tor,mm); tor.matrix_world=M@Matrix.Translation((0,0,z))
        for p in tor.data.polygons: p.use_smooth=True
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r*1.06,depth=r*0.40); bk=bpy.context.object; put(bk,BRASS); bk.matrix_world=M@Matrix.Translation((0,0,-r*0.22)); bevel(bk,r*0.08,4)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r*1.02,segments=48,ring_count=24); gl=bpy.context.object; gl.scale=(1,1,0.16); put(gl,GLASS); gl.matrix_world=M@Matrix.Translation((0,0,0.02))@Matrix.Diagonal((1,1,0.16,1))
    for p in gl.data.polygons: p.use_smooth=True
    ang=a0+(a1-a0)*(val/maxv)-math.pi/2
    nd=simple("needle"+name,ncol,0.3,0.0,coat=0.6)
    bpy.ops.mesh.primitive_cube_add(); n_=bpy.context.object; put(n_,nd)
    n_.matrix_world=M@Matrix.Translation((0,0,0.035))@Matrix.Rotation(ang,4,'Z')@Matrix.Translation((0,r*0.32,0))@Matrix.Diagonal((r*0.035,r*0.48,0.01,1))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r*0.08,depth=0.05); cp=bpy.context.object; put(cp,BRASS); cp.matrix_world=M@Matrix.Translation((0,0,0.04))
    if stem:
        base=Vector(loc)-Vector((0,0,r*1.1))
        tube([tuple(base),(base.x,base.y,0.1)],r*0.12,BRASS); cyl((base.x,base.y,0.1),r*0.55,0.2,BRASS,bw=0.04)
def ruler(loc,yaw,length_cm=4):
    W_,H_=1600,200; im=Image.new("RGB",(W_,H_),(190,192,196)); d=ImageDraw.Draw(im)
    for mm in range(length_cm*10+1):
        x=40+mm*(W_-80)/(length_cm*10); h=(90 if mm%10==0 else (60 if mm%5==0 else 36))
        d.line((x,0,x,h),fill=(15,15,18),width=5 if mm%10==0 else 3)
        if mm%10==0: f=font(70); t=str(mm//10); d.text((x-18,h+8),t,font=f,fill=(15,15,18))
    d.text((W_-180,H_-90),"cm",font=font(60),fill=(15,15,18))
    path=os.path.join(TMP,"ruler.png"); im.save(path)
    m,nt,b=NM("ruler"); t=img_tex(nt,path); L(nt,t.outputs["Color"],b.inputs["Base Color"]); b.inputs["Metallic"].default_value=0.7; b.inputs["Roughness"].default_value=0.3
    L_=(length_cm*UNITCM)*(1600/1520); bpy.ops.mesh.primitive_plane_add(size=1); p=bpy.context.object
    p.scale=(L_,L_*0.125,1); put(p,m); p.location=loc; p.rotation_euler=(math.radians(90),math.radians(-90),yaw)
    bk=box("rb",(0,0,0),(L_*1.01,L_*0.127,0.03),STEEL,0.01); bk.parent=p; bk.location=(0,0,-0.02); bk.scale=(1/L_,1/(L_*0.125),1)
    return p
def hs_camera(loc,yaw,pitch):
    global HSM
    """tiny high-speed camera on a tripod; back screen says 2,900 fps"""
    M=Matrix.Translation(Vector(loc))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pitch,4,'X'); HSM=M
    def add(o,l):
        o.matrix_world=M@Matrix.Translation(l)@o.matrix_world
    b_=box("cbody",(0,0,0),(1.0,1.6,0.95),simple("cb",(0.018,0.018,0.02),0.38,0.04,900,coat=0.3),0.08); add(b_,(0,0,0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.34,depth=0.9,rotation=(math.pi/2,0,0)); ln=bpy.context.object; put(ln,BLACK); bevel(ln,0.03,2); add(ln,(0,1.2,0.05))
    for k in range(5):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.355,minor_radius=0.025,rotation=(math.pi/2,0,0)); rg=bpy.context.object; put(rg,RUBB); add(rg,(0,0.9+0.12*k,0.05))
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.27,depth=0.02,rotation=(math.pi/2,0,0)); gl=bpy.context.object; put(gl,simple("lensg",(0.02,0.04,0.08),0.02,0.0,coat=1.0)); add(gl,(0,1.66,0.05))
    sphere((0,0,0),0.05,simple("rec",(1,0.05,0.02),0.3,0.0,emit=(1,0.05,0.02),es=12)).matrix_world=M@Matrix.Translation((0.32,0.6,0.5))
    im=Image.new("RGB",(640,400),(8,12,18)); d=ImageDraw.Draw(im)
    d.text((22,14),"2,900 fps",font=font(50),fill=(245,245,245)); d.ellipse((574,24,606,56),fill=(230,20,10)); d.text((470,20),"REC",font=font(36),fill=(230,40,30))
    for k in range(4):     # replay strip: whole kernel, hull tears, foam bursts, flake
        x0=22+k*152; d.rounded_rectangle((x0,92,x0+140,292),12,fill=(26,30,38)); cx,cy=x0+70,215
        if k<3: d.ellipse((cx-32,cy-40,cx+32,cy+28),fill=(214,128,32)); d.polygon([(cx-24,cy+12),(cx+24,cy+12),(cx,cy+48)],fill=(214,128,32))
        if k==1: d.line((cx-10,cy-34,cx,cy-14,cx-6,cy-2),fill=(250,240,220),width=5)
        if k==2:
            for (ox,oy,rr_) in ((0,-46,30),(-24,-34,20),(24,-36,22)): d.ellipse((cx+ox-rr_,cy+oy-rr_,cx+ox+rr_,cy+oy+rr_),fill=(240,232,214))
        if k==3:
            for (ox,oy,rr_) in ((0,-10,36),(-30,4,26),(30,0,28),(-8,-40,26),(18,30,22),(-22,30,20)): d.ellipse((cx+ox-rr_,cy+oy-rr_,cx+ox+rr_,cy+oy+rr_),fill=(240,232,214))
            d.polygon([(cx-8,cy+40),(cx+16,cy+30),(cx+10,cy+56)],fill=(200,110,30))
        d.text((x0+14,300),"%d ms"%(k*5),font=font(34),fill=(190,200,210))
    d.rectangle((22,360,618,368),fill=(60,66,76)); d.rectangle((22,360,22+int(596*0.62),368),fill=(230,40,30))
    path=os.path.join(TMP,"lcd.png"); im.save(path)
    m,nt,b=NM("lcd"); t=img_tex(nt,path); em=N(nt,"ShaderNodeEmission"); L(nt,t.outputs["Color"],em.inputs["Color"]); em.inputs["Strength"].default_value=2.4
    L(nt,em.outputs[0],nt.nodes["Material Output"].inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1); sc=bpy.context.object; sc.scale=(0.8,0.5,1); put(sc,m); sc.matrix_world=M@Matrix.Translation((0,-0.81,0.05))@Matrix.Rotation(math.radians(90),4,'X')@Matrix.Rotation(math.pi,4,'Y')@Matrix.Diagonal((-0.8,0.5,1,1))
    box("sbz",(0,0,0),(0.9,0.04,0.6),BLACK,0.02).matrix_world=M@Matrix.Translation((0,-0.79,0.05))
    for k in range(3):
        a=2*math.pi*k/3+0.4; top=Vector(loc)-Vector((0,0,0.55)); ft=Vector((loc[0]+1.4*math.cos(a),loc[1]+1.4*math.sin(a),0.02))
        tube([tuple(top),tuple(ft)],0.06,BLACK); cyl(tuple(ft),0.1,0.06,RUBB,v=16)
    tube([tuple(Vector(loc)-Vector((0,0,0.5))),tuple(Vector(loc)-Vector((0,0,0.05)))],0.12,IRON)
def cob_case(c):
    x,y=c
    box("base",(x,y,0.3),(5.0,3.4,0.6),wood_mat("cbase",(0.04,0.015,0.008),(0.16,0.06,0.025),(0.28,0.12,0.05)),0.08)
    box("vel",(x,y,0.65),(4.6,3.0,0.1),VELVET,0.04)
    gm=simple("caseg",(0.96,0.98,1.0),0.01,0.0,trans=1.0,ior=1.45)
    for (cx,cy,sx,sy) in ((x,y-1.48,4.6,0.04),(x,y+1.48,4.6,0.04),(x-2.28,y,0.04,3.0),(x+2.28,y,0.04,3.0)):
        if SCN==20 and cy<y: continue
        box("gw",(cx,cy,2.2),(sx,sy,3.0),gm)
    box("gt",(x,y,3.72),(4.6,3.0,0.04),gm)
    for (cx,cy) in ((x-2.28,y-1.48),(x+2.28,y-1.48),(x-2.28,y+1.48),(x+2.28,y+1.48)): box("ed",(cx,cy,2.2),(0.07,0.07,3.06),BRASS,0.02)
    for (cx,cy,sx,sy) in ((x,y-1.48,4.6,0.07),(x,y+1.48,4.6,0.07),(x-2.28,y,0.07,3.0),(x+2.28,y,0.07,3.0)): box("et",(cx,cy,3.72),(sx,sy,0.07),BRASS,0.02)
    # small ancient cob standing on a brass pin stand (vertical fits the 9:16 frame), kernels in rows around it
    cyl((x,y,0.74),0.42,0.06,BRASS,bw=0.015); cyl((x,y,0.85),0.035,0.22,BRASS)
    L_=2.3; Z0=0.95
    lathe("cob",[(0.0,-0.02),(0.20,0.0),(0.25,0.3),(0.26,0.9),(0.23,1.5),(0.16,2.08),(0.05,2.28),(0.0,2.30)],COBM,(x,y,Z0))
    # real kernel shapes (kernel profile, crown outward), 4 mesh variants shared by linked copies; per-object material
    def akmat(i,c_):
        m,nt,b_=NM("ak%d"%i); tc=N(nt,"ShaderNodeTexCoord"); n=N(nt,"ShaderNodeTexNoise",Scale=7.0,Detail=6.0); L(nt,tc.outputs["Object"],n.inputs["Vector"])
        cr=ramp(nt,[(0.3,tuple(v*0.70 for v in c_)),(0.55,c_),(0.75,tuple(min(1,v*1.25) for v in c_))]); L(nt,n.outputs["Fac"],cr.inputs["Fac"])
        sp=N(nt,"ShaderNodeSeparateXYZ"); L(nt,tc.outputs["Object"],sp.inputs[0])
        cw=ramp(nt,[(0.0,(0.30,0.30,0.30)),(0.55,(1,1,1))]); L(nt,math_(nt,'ADD',sp.outputs["Y"],vb=0.4),cw.inputs["Fac"])      # darker deep in the row gaps
        mx=N(nt,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1.0; L(nt,cr.outputs["Color"],mx.inputs[6]); L(nt,cw.outputs["Color"],mx.inputs[7])
        L(nt,mx.outputs[2],b_.inputs["Base Color"]); b_.inputs["Roughness"].default_value=0.48; b_.inputs["Coat Weight"].default_value=0.25; b_.inputs["Coat Roughness"].default_value=0.3
        b_.inputs["Subsurface Weight"].default_value=0.15; b_.inputs["Subsurface Radius"].default_value=(0.9,0.4,0.1); b_.inputs["Subsurface Scale"].default_value=0.01
        v2=N(nt,"ShaderNodeTexVoronoi",Scale=60.0); L(nt,tc.outputs["Object"],v2.inputs["Vector"])
        bm_=N(nt,"ShaderNodeBump",Strength=0.25,Distance=0.002); L(nt,math_(nt,'ADD',n.outputs["Fac"],math_(nt,'MULTIPLY',v2.outputs["Distance"],vb=0.4)),bm_.inputs["Height"]); L(nt,bm_.outputs["Normal"],b_.inputs["Normal"]); return m
    kc=[akmat(i,c_) for i,c_ in enumerate(((0.34,0.12,0.03),(0.24,0.07,0.03),(0.42,0.22,0.06),(0.17,0.05,0.04),(0.38,0.17,0.05),(0.46,0.30,0.10)))]
    KM=[]
    for vi in range(4):
        bmk=bmesh.new(); bmesh.ops.create_uvsphere(bmk,u_segments=20,v_segments=14,radius=1.0)
        for v in bmk.verts:
            c_=v.co.copy(); c_.y=max(-1.0,min(1.0,c_.y)); p=kshape(*c_,seed=70+vi); p.y=p.y*0.75 if p.y>0 else p.y; v.co=p
        for f in bmk.faces: f.smooth=True
        me=bpy.data.meshes.new("akm%d"%vi); bmk.to_mesh(me); bmk.free(); me.materials.append(kc[0]); KM.append(me)
    rr=random.Random(9); NA=14
    for i in range(24):
        u=0.035+0.93*i/23; rad=0.25-0.16*max(0,u-0.6)/0.4
        n_=NA if u<0.85 else 10
        for k in range(n_):
            a_=2*math.pi*k/n_+rr.uniform(-0.04,0.04); nrm=Vector((math.cos(a_),math.sin(a_),0))
            if nrm.y>0.5: continue
            w=2*math.pi*rad/n_*0.5; hz=0.044*(1-0.3*max(0,u-0.75)/0.25)
            o=bpy.data.objects.new("ck",KM[rr.randrange(4)]); bpy.context.collection.objects.link(o)
            o.material_slots[0].link='OBJECT'; o.material_slots[0].material=kc[rr.randrange(len(kc))]
            tg=Vector((0,0,1)).cross(nrm)
            R=Matrix((tuple(Vector((0,0,1))),tuple(nrm),tuple(tg))).transposed().to_4x4()     # local x->cob axis, y->outward, z->tangent
            j=rr.uniform(0.85,1.05)
            S_=Matrix.Diagonal((hz*1.10/0.62*j,0.066*rr.uniform(0.9,1.08),w*1.12/0.58*rr.uniform(0.95,1.03),1))
            T_=Matrix.Translation(Vector((x,y,Z0+u*L_+rr.uniform(-0.003,0.003)))+nrm*(rad-0.006))
            o.matrix_world=T_@R@Matrix.Rotation(rr.uniform(-0.15,0.15),4,'Y')@S_
    # brass plaque
    im=Image.new("RGB",(900,260),(150,108,40)); d=ImageDraw.Draw(im); d.rectangle((10,10,890,250),outline=(70,45,15),width=8)
    for yy,txt in ((30,"פרו"),(135,"6,700 שנה")):   # Hebrew drawn right-to-left by hand (PIL has no bidi here)
        from PIL import features as _ft   # with raqm PIL lays out Hebrew right-to-left itself; without it, reverse by hand
        vis=txt if _ft.check('raqm') else " ".join(w if w[0].isdigit() else w[::-1] for w in txt.split(" ")[::-1]); f_=font(92)
        tw=d.textlength(vis,font=f_); d.text(((900-tw)/2,yy),vis,font=f_,fill=(40,24,8))
    path=os.path.join(TMP,"plaq.png"); im.save(path)
    m,nt,b=NM("plaqf"); t=img_tex(nt,path); L(nt,t.outputs["Color"],b.inputs["Base Color"]); b.inputs["Metallic"].default_value=0.9; b.inputs["Roughness"].default_value=0.3
    bpy.ops.mesh.primitive_plane_add(size=1); p=bpy.context.object; p.scale=(1.8,0.52,1); put(p,m); p.location=(x,y-1.74,0.32); p.rotation_euler=(math.radians(80),0,0)

# ============================ SCENES ============================
def common(pan_=True):
    burner(); pan()
SC=SCN; C=None
BASE={10:10,11:2,12:3,13:2,14:6,15:7,16:8,17:6,18:8,19:3,20:9,21:4}
B=BASE.get(SC,SC); PUSH=0.10; ORB=3.0
def wob(a,f=7.0): return math.sin(T*f+a)
if B==1:   # HOOK: the popcorn kernel bursts and flies, the ordinary one just darkens
    common(); u=sm(T)
    kernel((PX+0.30,PY-0.62,ZB+KS*1.4*0.5),(0,0,math.radians(35)),KS*1.4,dent=True,seed=3,burn=True)
    fl=flake((PX+0.25,PY-0.05,ZB+0.45+0.55*u),0.30+0.08*u,seed=4,rot=(0.3+0.9*T,0.5+1.4*T,0.2))
    for k,(dx,dy,dz,s_) in enumerate(((0.55,-0.25,0.15,0.05),(-0.25,0.3,0.25,0.045),(0.4,0.35,-0.2,0.04),(-0.15,-0.4,-0.05,0.05),(0.2,0.5,0.35,0.035))):
        f_=0.35+0.9*T; shard((PX+0.25+dx*f_,PY-0.05+dy*f_,ZB+0.45+0.55*u+dz*f_),s_,20+k,(dx,dy,dz+0.3))
    puff((PX+0.2,PY,ZB+0.35+0.2*u),0.12+0.16*T,8,1,a=0.5*(1-0.5*T))
    for k in range(3): kernel((PX+1.2+0.5*k,PY+0.9-0.4*k,ZB+KS*0.6),(0,0,k*1.3),KS,seed=10+k)
    C=((PX+1.05,PY-2.75,ZB+0.95+0.15*u),(PX+0.05,PY+0.0,ZB+0.40+0.24*u),48)
elif B==2: # the flake falls and lands; wide: the whole tiny stove on the giant table
    common()
    kernel((PX-0.55,PY+0.25,ZB+KS*1.15*0.5),(0,0,math.radians(30)),KS*1.15,dent=True,seed=3,burn=True)
    fall=max(0.0,1-T*1.8); bounce=0.06*abs(math.sin(min(1,max(0,T*1.8-1))*math.pi*2.5))*max(0,1-T)
    flake((PX+0.3,PY-0.1,ZB+0.30+0.7*fall*fall+bounce),0.34,seed=4,rot=(0.2+0.6*fall,0.3,1.1),hullbits=(SC!=11))
    for k in range(3): kernel((PX+1.2+0.5*k,PY+0.9-0.4*k,ZB+KS*0.6),(0,0,k*1.3),KS,seed=10+k)
    if SC==11:
        for i in range(3): wisp(Vector((PX+0.25+0.08*i,PY-0.05,ZB+0.55)),(0.15*(i-1),0.0,1.0),0.5+0.3*T,0.012,seed=40+i,curl=0.45,a=0.4)
    else: puff((PX+0.3,PY-0.1,ZB+0.55),0.3,6,2,a=0.35)
    C=((PX+5.5-2.0*T,PY-13.0+2.0*T,8.2),(PX+0.5,PY+0.3,1.6),38); PUSH=0.0
    if SC==11: C=((PX+1.1,PY-2.6,ZB+0.85),(PX+0.3,PY-0.1,ZB+0.30),55); PUSH=0.08
    if SC==13:   # under the pan: blue flames heat it
        C=((PX+2.5,PY-3.5,1.45-0.1*T),(PX,PY,1.42),38); PUSH=0.05; STEAM2D.clear()
elif B==10: # before: one popcorn kernel and one ordinary kernel side by side in the hot pan
    common()
    kernel((PX-0.22,PY+0.02,ZB+KS*1.15*0.5),(0,0,math.radians(25)),KS*1.15,dent=True,seed=3)
    kernel((PX+0.22,PY-0.02,ZB+KS*0.6+0.004*wob(0,40)),(0,0,math.radians(-15)),KS,seed=4)
    for k in range(3): kernel((PX+1.0+0.45*k,PY+0.9-0.4*k,ZB+KS*0.6),(0,0,k*1.3),KS,seed=10+k)
    C=((PX+0.55,PY-1.85,ZB+0.55),(PX,PY,ZB+0.12),52)
elif B in (3,4): # the kernel cut open: water inside the hard shell. 4 = heated: steam spins inside, gauge climbs to 10
    Q=Vector((-4.0,-2.6,0))
    k,h=specimen(Q); bpy.context.view_layer.update(); M=k.matrix_world
    rr=random.Random(4); dp_=M@Vector((0.012,0.24,0.0)); pul=1+0.12*math.sin(T*9)
    sphere(dp_,0.030*pul,simple('drop',(0.90,0.96,1.0),0.02,0.0,coat=1.0,trans=1.0,ior=1.33),(0.45,1,1),seg=64)
    for i in range(30):
        y=rr.uniform(-0.6,0.85); z=rr.uniform(-0.4,0.4); p=kshape(0.0,y,z/0.66)
        if abs(z)>abs(p.z)*0.8 or abs(y)>0.9: continue
        sphere(M@Vector((0.010,y*0.92,z)),rr.uniform(0.004,0.009),WATER,(0.5,1,1))
    if B==4:
        for i in range(6):
            a=i*1.05+T*5
            for j in range(40):
                t=j/39; STEAM2D.append((M@Vector((0.02,0.20+0.42*math.sin(a+t*6)*t,0.17*math.cos(a+t*6)*t)),0.005+0.005*t,0.08))
        dial((Q.x-0.75,Q.y+1.4,0.40),math.radians(-25),0.20,12,max(0.2,10*sm(T*1.2)),"bar",6,name="gauge")
        C=((Q.x+0.32,Q.y-1.45,0.37),(Q.x-0.10,Q.y+0.1,0.33),46)
        if SC==21: C=((Q.x-0.18,Q.y+0.25,0.48),(Q.x-0.75,Q.y+1.4,0.40),62); PUSH=0.06
    else:
        C=((Q.x+0.04,Q.y-0.95,0.30),(Q.x,Q.y,h),70)
        if SC==12: C=((Q.x+0.16,Q.y-0.42,h+0.10),(Q.x+0.05,Q.y,h+0.08),80); PUSH=0.06
        if SC==19: C=((Q.x+0.03,Q.y-0.40,dp_.z+0.01),(dp_.x,dp_.y,dp_.z),85); PUSH=0.14
elif B==5: # ordinary corn, cut: the hull leaks, steam slips out through hairline cracks
    Q=Vector((-4.0,-2.6,0))
    specimen(Q+Vector((0.5,0,0)),seed=7,s_=KS)
    k,h=specimen(Q,dent=True,seed=8,s_=KS*1.15); bpy.context.view_layer.update(); M=k.matrix_world
    crk=simple("crack",(0.05,0.02,0.005),0.8,0.0); rr=random.Random(2)
    for i in range(7):
        a=rr.uniform(-0.2,3.3); p=kshape(0.0,math.cos(a),math.sin(a),dent=True,seed=8)
        q=M@Vector((0.002,p.y*0.985,p.z*0.985)); d=(M.to_3x3()@Vector((0,p.y,p.z))).normalized()
        wisp(q+d*0.004,d+Vector((0,-0.3,1.4)),rr.uniform(0.14,0.24)+0.18*T,0.0035,seed=i,curl=0.35,a=0.6)
    C=((Q.x+0.20,Q.y-1.95,0.42),(Q.x+0.20,Q.y,h+0.0),44)
elif B==6: # 180 degrees: the hull tears and white foam bursts out, turning the kernel inside out
    common(); kp=Vector((PX+0.35,PY-0.15,ZB+KS*0.6))
    g=T if SC in (14,17) else 0.35*T
    hr=0.20+0.45*g if SC!=14 else 0.45+0.25*g
    kernel(tuple(kp),(0,0,math.radians(-20)),KS,seed=12,hole=((0.15,0.9,0.4),hr))
    if SC==14: flake(tuple(kp+Vector((0.02,0.0,0.06+0.10*g))),0.14+0.20*g,seed=6,open_=0.4+0.5*g,hullbits=False)
    elif SC==17: flake(tuple(kp+Vector((0.02,0.0,0.05))),0.06+0.08*g,seed=6,open_=0.3,hullbits=False)
    else: flake(tuple(kp+Vector((0.02,0.0,0.10))),0.16+0.06*T,seed=6,open_=0.5,hullbits=False)
    if SC!=17:
        for i in range(3): wisp(kp+Vector((0.03*(i-1),0.02,0.22)),(0.18*(i-1),0.05,1.0),0.45+0.25*T,0.012,seed=50+i,curl=0.45,a=0.42)
    for k in range(3): kernel((PX-0.6+0.5*k,PY+0.8-0.3*k,ZB+KS*0.6),(0,0,k*1.1+0.5),KS,seed=20+k)
    th=Vector((PX-0.95,PY+2.9,ZB+0.30))
    dial(tuple(th),math.radians(24),0.34,250,150+30*sm(T*1.25) if SC==6 else 180,"°C",5,stem=0,tilt=math.radians(-8),name="therm")
    tube([tuple(th+Vector((0.0,0.0,-0.44))),(th.x,th.y,ZB+0.0)],0.035,STEEL)
    C=((PX+1.35,PY-2.35,ZB+1.15),(kp.x-0.12,kp.y+0.05,kp.z+0.24),58)
    if SC==14: C=((PX+0.95,PY-1.25,ZB+0.62),(kp.x,kp.y,kp.z+0.12),70)
    if SC==17: C=((PX+0.62,PY-0.75,ZB+0.40),(kp.x+0.02,kp.y+0.08,kp.z+0.07),85); PUSH=0.05
elif B==7: # pan-level side view: the starch leg presses on the pan and kicks the kernel up; ruler shows 1 cm
    common(); lift=sm(T) if SC==7 else 0.15*T
    kp=Vector((PX+0.2,PY+0.2,ZB+0.18+0.26*lift))
    f=flake(tuple(kp),0.16,seed=8,open_=0.35,hullbits=False,leg=0.7*(1-lift),cup=False,rot=(0,math.radians(200)*lift,0))
    kernel(tuple(kp+Vector((0.0,0.0,0.06))),(math.radians(60),math.radians(25)+math.radians(200)*lift,0.3),KS*0.95,seed=13,hole=((0,-0.3,-1),0.9))
    ruler((PX+0.75,PY+0.75,ZB+0.92*0.75),math.radians(-15),3)
    for k,dx in enumerate((-1.1,-0.55,0.95,1.5)): kernel((PX+dx,PY+1.3,ZB+KS*0.6),(0,0,k*1.3),KS,seed=30+k)
    C=((PX-0.30,PY-1.75,ZB+0.22),(PX+0.2,PY+0.4,ZB+0.34),50)
    if SC==15: C=((PX-0.05,PY-0.95,ZB+0.10),(PX+0.2,PY+0.2,ZB+0.16),70); PUSH=0.06
elif B==8: # a tiny high-speed camera on the table films it: first the tear, then the steam jet = the pop
    common(); kp=Vector((PX+0.35,PY-0.15,ZB+KS*0.6))
    kernel(tuple(kp),(0,0,math.radians(-20)),KS,seed=12,hole=((0.15,0.9,0.4),0.55))
    flake(tuple(kp+Vector((0.02,0.0,0.12))),0.22,seed=6,open_=0.5,hullbits=False)
    jet=T if SC==18 else 0.5+0.5*T
    for i in range(5):
        if SC==18: wisp(kp+Vector((0.03,0.06,0.16)),(math.cos(i*1.3)*0.25,math.sin(i*1.3)*0.25,1.0),0.25+0.75*jet,0.010+0.004*i,seed=i,curl=0.35,a=0.5)
        else: wisp(kp+Vector((0,0,0.2)),(math.cos(i*1.3)*0.5,math.sin(i*1.3)*0.5,1.0),0.3+0.7*jet,0.014+0.004*i,seed=i,curl=0.55,a=0.42)
    if SC!=18: puff(tuple(kp+Vector((0,0,0.3+0.35*jet))),0.08+0.16*jet,9,4,a=0.22)
    hs_camera((PX-1.25,PY-5.6,3.35),math.radians(-16),math.radians(-15))
    C=((PX-0.6,PY-10.5,4.6),(PX-0.5,PY-2.5,2.4),40)
    if SC==16: C=(tuple(HSM@Vector((0.08,-3.2,0.20))),tuple(HSM@Vector((0.0,-0.81,0.02))),50); PUSH=0.08; STEAM2D.clear()
    if SC==18: C=((PX+1.0,PY-2.0,ZB+1.0),(PX+0.35,PY-0.15,ZB+0.55),45)
elif B==9: # new place: an ancient cob in a museum case on the same table
    common(); cob_case((-17.0,-1.0))
    C=((-17.0+0.25-0.5*T,-1.0-6.1,2.0),(-17.0,-1.0,1.45),44); PUSH=0.0
    if SC==20: C=((-17.0+0.40,-1.0-2.3,2.45),(-17.0,-1.0,2.25),58); PUSH=0.08
else:
    raise SystemExit("no scene %d"%SC)
# slow push-in + slight orbit in every shot (camera always moves)
_p=Vector(C[0]); _t=Vector(C[1]); _v=(_p-_t)*(1-PUSH*T); _v.rotate(Matrix.Rotation(math.radians(ORB*(T-0.5)),3,'Z')); C=(tuple(_t+_v),C[1],C[2])

# ---------------- stage, light, camera ----------------
_l0=set(o for o in bpy.data.objects if o.type=='LIGHT')
build_stage(W,S,mat,put,light)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o not in _l0: o.data.energy*=float(os.environ.get('STG','0.45'))
aim(light('AREA',(PX-9.0,PY-10.0,9.0),2600,(1.0,0.82,0.6),6.0),(PX,PY,ZB))           # warm key, front-left
aim(light('AREA',(PX+9.0,PY+6.0,6.0),1400,(0.55,0.75,1.0),5.0),(PX,PY,ZB))           # cool rim, back-right
if B in (3,4,5): aim(light('AREA',(-5.6,-4.4,1.4),70,(1.0,0.84,0.62),1.2),(-4.0,-2.6,0.3))
if B==9: aim(light('SPOT',(-17.0,-3.0,7.5),900,(1.0,0.85,0.6)),(-17.0,-1.0,1.9))
camera(Vector(C[0]),Vector(C[1]),lens=C[2],fstop=float(os.environ.get("FST","5.6")))
S.camera.data.clip_start=0.005
S.cycles.transparent_max_bounces=48
S.view_settings.exposure=float(os.environ.get("EXP","-0.4"))-(0.7 if B in (3,4,5) else 0.0)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o.name.startswith('pool'): o.visible_glossy=False
if os.environ.get("NORENDER"): print("BUILD OK",len(bpy.data.objects))
else:
    bpy.ops.render.render(write_still=True); paint_steam(); post()
