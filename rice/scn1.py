bathroom()
def pose1(t):
    s=sm((t-0.1)/1.3); z=0.31+0.50*s+0.010*math.sin(t*5)*sm(t-1.4)
    s2=sm(t/2.7)
    return Vector((TX+0.10*s,TY-0.02-0.10*s,z)),Euler((math.radians(-60+30*s2),math.radians(15),math.radians(20+25*s2)),'XYZ')
def srcfn(xo):
    def f(ta):
        def low(t):
            loc,rot=pose1(t); M=rot.to_matrix()
            return min([loc+M@Vector((xo,e*0.078,-0.004)) for e in (1,-1)],key=lambda q:q.z)
        p=low(ta)
        if p.z<0.385: return None
        return p,(low(ta+0.02)-p)/0.02
    return f
IMP.append((TX,TY-0.02,0.28,0.03))
for k,xo in enumerate((-0.028,-0.009,0.012,0.03)):
    for (hx,hy,th) in pour(srcfn(xo),0.0024,0.372,t_on=0.35,seed=k+1,rate=120,break_t=0.2): IMP.append((hx,hy,th,0.0035))
# splash crown at exit
rr=random.Random(5); c0=Vector((TX,TY-0.02,0.372)); t0=0.25
for i in range(18):
    ang=2*math.pi*i/18+rr.uniform(-0.1,0.1); sp=rr.uniform(0.18,0.5); vz=rr.uniform(0.9,1.7)
    v=Vector((math.cos(ang)*sp,math.sin(ang)*sp,vz)); t=T-t0
    if t<0: continue
    pos=lambda tt:c0+v*tt+G_*0.5*tt*tt
    tl=t0+vz/2
    if tl<=T:
        if T-tl<1.2: IMP.append((pos(vz/2).x,pos(vz/2).y,tl,0.004))
        continue
    pts=[pos(max(0,t-0.07*(5-k)/5)) for k in range(6)]
    tube(pts,[0.0005+0.0017*k/5 for k in range(6)]); bead(pos(t),0.0036,v+G_*t)
toilet(TX,TY)
sack(BX,BY)
loc,rot=pose1(T)
phone(loc,rot.to_quaternion().to_euler(),wet=1.0)
for i in range(30): bead(loc+Vector((rr.gauss(0,0.07),rr.gauss(0,0.05),rr.gauss(0,0.06))),rr.uniform(0.0015,0.0042))
lights_main(Vector((TX,TY,0.6)),420,loc)
sp=light('SPOT',(TX+0.3,TY-0.9,2.0),220,(0.85,0.92,1.0)); aim(sp,loc); sp.data.spot_size=math.radians(25); sp.data.spot_blend=0.8
CL=Vector((TX+0.12-0.05*u,TY-0.80,0.62+0.1*u)); tg=loc*0.6+Vector((TX,TY,0.4))*0.4
camera(CL,tg,lens=26,fstop=2.6,focus=(loc-CL).length)
