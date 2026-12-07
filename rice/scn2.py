bathroom(); toilet(TX,TY)
SH=0.5; base=SH-0.075
pxy=Vector((BX+0.01,BY-0.005)); yaw=math.radians(35)
z0=SH+0.55; timp=math.sqrt(2*(z0-(base+0.012))/4.0)
if T<timp: pz=z0-2*T*T; sink=0.0
else:
    sink=0.034*(1-math.exp(-(T-timp)*4.5)); pz=base+0.012-sink
fall=1-sm(T/timp)
sack(BX,BY,base=base,pxy=pxy,yaw=yaw,timp=timp)
phone(Vector((pxy.x,pxy.y,pz)),(math.radians(8+55*fall),math.radians(6),yaw+0.5*fall),wet=1.0)
rr=random.Random(41)
if T>timp:
    ti=T-timp
    for i in range(380):
        ang=rr.uniform(0,6.283); sp_=rr.uniform(0.06,0.5); vz=rr.uniform(0.2,1.5)
        if rr.random()<0.4: vz*=0.4
        p=Vector((pxy.x+math.cos(ang)*0.04+math.cos(ang)*sp_*ti,pxy.y+math.sin(ang)*0.03+math.sin(ang)*sp_*ti,base+0.01+vz*ti-2*ti*ti))
        if p.z<base+0.004: p.z=base+0.004
        if abs(p.x-BX)>0.165 or abs(p.y-BY)>0.095: continue
        grain(p)
    for i in range(24):
        ang=rr.uniform(0,6.283); sp_=rr.uniform(0.05,0.3); vz=rr.uniform(0.4,1.3)
        v=Vector((math.cos(ang)*sp_,math.sin(ang)*sp_,vz-4*ti)); p=Vector((pxy.x,pxy.y,base+0.012))+Vector((math.cos(ang)*sp_*ti,math.sin(ang)*sp_*ti,vz*ti-2*ti*ti))
        if p.z>base+0.012: bead(p,rr.uniform(0.0015,0.004),v)
lights_main(Vector((BX,BY,0.45)),380)
l3=light('AREA',(BX,BY-0.25,SH+0.7),150,(1,0.95,0.9),0.9); aim(l3,Vector((BX,BY,SH)))
ss=sm(CT)
CL=Vector((BX-0.10,BY-0.8,SH+0.55)).lerp(Vector((BX-0.07,BY-0.22,SH+0.14)),ss); tg=Vector((BX,BY,SH-0.02)).lerp(Vector((BX,BY,SH-0.05)),ss)
camera(CL,tg,lens=28,fstop=2.8,focus=(tg-CL).length)
