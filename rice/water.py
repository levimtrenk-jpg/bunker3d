# water / sack / heap helpers, exec'd into scenes.py globals
from mathutils import Euler
G_=Vector((0,0,-4.0))
DUR={1:2.7,2:1.8,3:2.34,4:4.32,5:6.08,6:5.2,7:2.68,8:3.0,9:3.84,10:4.14}
T=CT*DUR.get(SCN,3.0)
IMP=[]
tealM=mat("teal",(0.08,0.62,0.48),0.32,emit=(0.05,0.55,0.4),es=0.7,noise=0.6,nscale=300)
stainM=mat("stain",(0.04,0.3,0.24),0.55,emit=(0.04,0.4,0.3),es=0.5)
def _soft(m):
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]; out=nt.nodes["Material Output"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); gr=nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type='SPHERICAL'
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=5.0; nz.inputs["Detail"].default_value=8
    mx=nt.nodes.new("ShaderNodeMath"); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=0.8; 
    nt.links.new(tc.outputs["Object"],gr.inputs["Vector"]); nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    ad=nt.nodes.new("ShaderNodeMath"); ad.operation='ADD'
    sb=nt.nodes.new("ShaderNodeMath"); sb.operation='SUBTRACT'; sb.inputs[1].default_value=0.5
    nt.links.new(nz.outputs["Fac"],sb.inputs[0]); mu=nt.nodes.new("ShaderNodeMath"); mu.operation='MULTIPLY'; mu.inputs[1].default_value=0.9
    nt.links.new(sb.outputs[0],mu.inputs[0]); nt.links.new(gr.outputs["Fac"],ad.inputs[0]); nt.links.new(mu.outputs[0],ad.inputs[1])
    cr=nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value=0.0; cr.inputs["From Max"].default_value=0.45
    nt.links.new(ad.outputs[0],cr.inputs["Value"])
    tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mix=nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(cr.outputs["Result"],mix.inputs["Fac"]); nt.links.new(tr.outputs[0],mix.inputs[1]); nt.links.new(b.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],out.inputs["Surface"])
_soft(stainM)
kraft=mat("kraft",(0.42,0.27,0.12),0.9,noise=0.5,nscale=160)
band=mat("band",(0.42,0.05,0.04),0.7,noise=0.3,nscale=200)
bowlW=mat('bowlw',(0.62,0.82,0.95),0.04,trans=0.55,ior=1.33)
DRT=DR.copy(); DRT.data=DR.data.copy(); DRT.data.materials.clear(); DRT.data.materials.append(tealM); S.collection.objects.link(DRT); DRT.hide_render=True
DRS=DR.copy(); DRS.data=DR.data.copy(); DRS.data.materials.clear(); DRS.data.materials.append(stainM); S.collection.objects.link(DRS); DRS.hide_render=True
def inst(src,p,sc,rot=(0,0,0)):
    o=src.copy(); S.collection.objects.link(o); o.hide_render=False; o.location=p; o.scale=sc; o.rotation_euler=rot; return o
def tube(pts,radii,mat_=None,seg=8):
    if len(pts)<2: return None
    me=bpy.data.meshes.new("tube"); bm_=bmesh.new(); n=len(pts); rings=[]
    for i,p in enumerate(pts):
        p=Vector(p); t=(Vector(pts[min(i+1,n-1)])-Vector(pts[max(i-1,0)]))
        if t.length<1e-9: t=Vector((0,0,-1))
        t.normalize(); a=Vector((0,0,1)) if abs(t.z)<0.9 else Vector((1,0,0))
        u_=t.cross(a).normalized(); v_=t.cross(u_).normalized(); r=max(radii[i],1e-5)
        rings.append([bm_.verts.new(p+(u_*math.cos(2*math.pi*k/seg)+v_*math.sin(2*math.pi*k/seg))*r) for k in range(seg)])
    for i in range(n-1):
        for k in range(seg): bm_.faces.new((rings[i][k],rings[i][(k+1)%seg],rings[i+1][(k+1)%seg],rings[i+1][k]))
    bm_.faces.new(rings[0][::-1]); bm_.faces.new(rings[-1])
    bm_.to_mesh(me); o=bpy.data.objects.new("tube",me); S.collection.objects.link(o)
    for p_ in me.polygons: p_.use_smooth=True
    return put(o,mat_ or water)
def bead(p,r,vel=None,flat=1.0):
    o=DR.copy(); S.collection.objects.link(o); o.hide_render=False; o.location=p
    if vel is not None and vel.length>0.02:
        st=1+min(2.4,vel.length*0.55); o.scale=(r/math.sqrt(st),r/math.sqrt(st),r*st)
        o.rotation_euler=Vector((0,0,1)).rotation_difference(vel.normalized()).to_euler()
    else: o.scale=(r,r,r*flat)
    return o
def pour(srcfn,r0,surf_z,t_on=0.0,rate=48,life=1.0,break_t=0.09,seed=0,puddle=False):
    rr=random.Random(seed*131+7); imps=[]
    def path(ta,a):
        r_=srcfn(ta)
        if r_ is None: return None
        p,v=r_; v0=v*0.3+Vector((0,0,-0.15)); return p+v0*a+G_*0.5*a*a, v0+G_*a, p, v0
    pts=[];rad=[];n=9
    for k in range(n):
        a=break_t*k/(n-1)
        if T-a<t_on: continue
        q=path(T-a,a)
        if q is None: continue
        pts.append(q[0]); rad.append(r0*(1.15-0.55*k/(n-1))*(1+0.15*math.sin(k*2.1)))
    if len(pts)>=2: tube(pts[::-1] if False else pts,rad)
    tot=int((T-t_on-break_t)*rate)+1
    for j in range(max(0,tot)):
        ta=T-break_t-j/rate
        if ta<t_on: break
        q=path(ta,T-ta)
        if q is None: continue
        pos,vel,z0p,v0=q; a=T-ta
        if pos.z<=surf_z:
            d=z0p.z-surf_z; vz=v0.z
            ah=(vz+math.sqrt(max(vz*vz+8*max(d,0),0)))/4
            hp=z0p+v0*ah+G_*0.5*ah*ah
            imps.append((hp.x,hp.y,ta+ah))
            if puddle:
                age=T-(ta+ah); rad_=r0*(1.2+2.6*(1-math.exp(-age*5)))
                bead(Vector((hp.x,hp.y,surf_z+0.001)),rad_,None,0.12)
            continue
        if (T-ta)>life: continue
        bead(pos,r0*rr.uniform(0.85,1.3),vel)
    return imps
def water_surface(TX,TY,z,R,ey,imps,T_):
    nr=34; na=96; bm_=bmesh.new(); cen=bm_.verts.new((0,0,0)); rings=[]
    def hgt(x,y):
        h=0
        for (cx,cy,t0,A) in imps:
            dt=T_-t0
            if dt<0: continue
            d=math.hypot(TX+x-cx,TY+y-cy); front=0.30*dt
            h+=A*math.exp(-dt*1.8)*math.sin((d-front)*70)*math.exp(-((d-front)/0.07)**2)/(1+d*6)
        return h+0.0015*math.sin(x*60+T_*3)*math.cos(y*50)
    cen.co.z=hgt(0,0)
    for i in range(1,nr+1):
        r=R*i/nr; ring=[]
        for a in range(na):
            ang=2*math.pi*a/na; x=r*math.cos(ang); y=r*math.sin(ang)*ey
            ring.append(bm_.verts.new((x,y,hgt(x,y))))
        rings.append(ring)
    for a in range(na): bm_.faces.new((cen,rings[0][(a+1)%na],rings[0][a]))
    for i in range(nr-1):
        for a in range(na): bm_.faces.new((rings[i][a],rings[i][(a+1)%na],rings[i+1][(a+1)%na],rings[i+1][a]))
    me=bpy.data.meshes.new("wsurf"); bm_.to_mesh(me); o=bpy.data.objects.new("wsurf",me); S.collection.objects.link(o); o.location=(TX,TY,z)
    for p_ in me.polygons: p_.use_smooth=True
    return put(o,bowlW)
def heapmesh(BX,BY,hw,hd,base,pxy,yaw,timp,pc=0.05,pl=0.095):
    bm_=bmesh.new(); bmesh.ops.create_grid(bm_,x_segments=56,y_segments=36,size=1.0)
    for v in bm_.verts:
        x=v.co.x*hw; y=v.co.y*hd; z=base+0.01*math.sin(x*21)*math.cos(y*17)
        if pxy is not None and T>=timp:
            dx=BX+x-pxy.x; dy=BY+y-pxy.y; c=math.cos(-yaw); s_=math.sin(-yaw)
            lx=dx*c-dy*s_; ly=dx*s_+dy*c; d=math.hypot(lx/pc,ly/pl); ti=T-timp
            dep=0.034*(1-math.exp(-ti*4.5))
            z+=0.016*math.exp(-((d-2.2)/0.6)**2)*(1-math.exp(-ti*6))-(dep+0.012)*math.exp(-(d/1.7)**2)
        v.co=(x,y,z)
    me=bpy.data.meshes.new("heap"); bm_.to_mesh(me); o=bpy.data.objects.new("ricefill",me); S.collection.objects.link(o); o.location=(BX,BY,0)
    put(o,riceM); rice_cover(o,7500); return o
def sack(BX,BY,SW=0.36,SD=0.22,SH=0.5,base=None,pxy=None,yaw=0.0,timp=999.0,loose=True):
    bm_=bmesh.new(); bmesh.ops.create_cube(bm_,size=1.0)
    for v in bm_.verts: v.co.x*=SW; v.co.y*=SD; v.co.z=(v.co.z+0.5)*SH
    bmesh.ops.delete(bm_,geom=[f for f in bm_.faces if f.normal.z>0.5],context='FACES')
    bmesh.ops.subdivide_edges(bm_,edges=list(bm_.edges),cuts=9,use_grid_fill=True)
    for v in bm_.verts:
        zz=v.co.z/SH; k=1+0.26*math.sin(math.pi*min(1,zz*1.05)); pin=1-0.14*sm((zz-0.78)/0.22)
        v.co.x*=k*pin; v.co.y*=(1+0.5*(k-1))*pin
        if zz>0.97: v.co.z+=0.02*math.sin(v.co.x*38)+0.012*math.cos(v.co.y*50)
    me=bpy.data.meshes.new("sack"); bm_.to_mesh(me); o=bpy.data.objects.new("sack",me); S.collection.objects.link(o); o.location=(BX,BY,0)
    put(o,kraft)
    sd=o.modifiers.new("sol","SOLIDIFY"); sd.thickness=0.006; sd.offset=-1
    ns=bpy.data.textures.new("crumple2","STUCCI"); ns.noise_scale=0.09
    dd=o.modifiers.new("d","DISPLACE"); dd.texture=ns; dd.strength=0.022
    sb=o.modifiers.new("s","SUBSURF"); sb.levels=1; sb.render_levels=1
    for p_ in me.polygons: p_.use_smooth=True
    box("band",(BX,BY-SD/2*1.13-0.006,SH*0.5),(SW*0.86,0.004,0.13),band,bw=0.002)
    box("band2",(BX,BY-SD/2*1.13-0.0075,SH*0.5),(SW*0.7,0.002,0.02),mat("whiteb",(0.9,0.88,0.8),0.8),bw=0.001)
    for sx in (-1,1):
        box("fold",(BX+sx*(SW/2-0.004),BY,SH-0.004),(0.012,SD,0.02),kraft,bw=0.004,rot=(0,sx*0.35,0))
    base=base if base is not None else SH-0.075
    hw=SW/2-0.012; hd=SD/2-0.012
    heapmesh(BX,BY,hw,hd,base,pxy,yaw,timp)
    if loose:
        rr=random.Random(9)
        for i in range(260):
            a=rr.uniform(0,6.28); r=0.2+0.45*rr.random()**2
            grain((BX+r*math.cos(a)*1.3,BY-0.12-abs(r*math.sin(a))*0.8,0.006),(math.pi/2,0,rr.random()*6.28))
    return base
