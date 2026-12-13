# Realistic fingerprint ridge pattern: oriented Gabor growth from noise on a loop/whorl/arch orientation field,
# then minutiae (ridge endings and splits) found on the thinned ridges. Pure numpy (no scipy), deterministic.
import numpy as np
def _orient(kind,U,V):
    Z=U+1j*V
    if kind=="loop":
        zc=0.05+0.28j; zd=0.62-0.52j
        th=0.5*(np.angle(Z-zd)-np.angle(Z-zc))+0.5*np.angle(zc-zd)*0+0.0
    elif kind=="loopL":
        zc=-0.05+0.28j; zd=-0.62-0.52j
        th=0.5*(np.angle(Z-zd)-np.angle(Z-zc))
    elif kind=="whorl":
        c=0.0+0.15j; d1=-0.62-0.50j; d2=0.66-0.46j
        th=np.angle(Z-c)-0.5*(np.angle(Z-d1)+np.angle(Z-d2))
    else:  # arch
        a=0.55*np.exp(-(V+0.1)**2/0.9); th=np.arctan(-2*a*U*np.exp(-U**2/0.35)/0.35)
    return th
def _thin(img):
    """Zhang-Suen thinning, vectorised"""
    I=img.astype(np.uint8).copy()
    def nb(I):
        P=np.pad(I,1)
        p2=P[:-2,1:-1];p3=P[:-2,2:];p4=P[1:-1,2:];p5=P[2:,2:];p6=P[2:,1:-1];p7=P[2:,:-2];p8=P[1:-1,:-2];p9=P[:-2,:-2]
        return [p2,p3,p4,p5,p6,p7,p8,p9]
    ch=True; it=0
    while ch and it<60:
        ch=False; it+=1
        for step in (0,1):
            p=nb(I); B=sum(p)
            seq=p+[p[0]]; A=sum(((seq[k]==0)&(seq[k+1]==1)).astype(np.uint8) for k in range(8))
            p2,p3,p4,p5,p6,p7,p8,p9=p
            if step==0: c1=p2*p4*p6; c2=p4*p6*p8
            else: c1=p2*p4*p8; c2=p2*p6*p8
            m=(I==1)&(B>=2)&(B<=6)&(A==1)&(c1==0)&(c2==0)
            if m.any(): I[m]=0; ch=True
    return I
def gen(kind="loop",seed=21,nu=512,period=22.0,iters=28,nbins=16):
    rng=np.random.default_rng(seed)
    nv=int(nu*1.25)
    u=np.linspace(-1,1,nu); v=np.linspace(-1.25,1.25,nv); U,Vv=np.meshgrid(u,v)
    th=_orient(kind,U,Vv)
    # small natural waviness of the field
    th=th+0.10*np.sin(3.1*U+1.3*Vv+seed)*np.cos(2.3*Vv-0.7*U)
    phi=np.mod(th+np.pi/2,np.pi)                       # ridge-normal direction
    f=1.0/period; sg=0.42*period; R=int(2.6*sg)
    ky,kx=np.mgrid[-R:R+1,-R:R+1]
    Kf=[]
    for b in range(nbins):
        a=np.pi*b/nbins
        k=np.exp(-(kx**2+ky**2)/(2*sg*sg))*np.cos(2*np.pi*f*(kx*np.cos(a)+ky*np.sin(a)))
        k-=k.mean(); pad=np.zeros((nv,nu)); pad[:2*R+1,:2*R+1]=k; pad=np.roll(pad,(-R,-R),(0,1))
        Kf.append(np.fft.rfft2(pad))
    bf=phi/np.pi*nbins; b0=np.floor(bf).astype(int)%nbins; b1=(b0+1)%nbins; w1=bf-np.floor(bf); w0=1-w1
    x=rng.standard_normal((nv,nu))
    for i in range(iters):
        X=np.fft.rfft2(x); y=np.zeros_like(x)
        for b in range(nbins):
            sel0=(b0==b); sel1=(b1==b)
            if not (sel0.any() or sel1.any()): continue
            r=np.fft.irfft2(X*Kf[b],s=x.shape)
            y+=np.where(sel0,w0,0)*r+np.where(sel1,w1,0)*r
        y/= (np.abs(y).max()+1e-9)
        x=np.tanh(4.0*y)
    ridge=0.5+0.5*x                                    # 1 = ridge crest
    e=np.sqrt((U/0.95)**2+(Vv/1.2)**2)
    mask=np.clip((1-e)/0.06,0,1)
    # minutiae on the thinned ridges
    sk=_thin((ridge>0.5)&(e<0.97))
    P=np.pad(sk,1); ring=[P[:-2,1:-1],P[:-2,2:],P[1:-1,2:],P[2:,2:],P[2:,1:-1],P[2:,:-2],P[1:-1,:-2],P[:-2,:-2]]
    cn=sum(np.abs(ring[k].astype(int)-ring[(k+1)%8].astype(int)) for k in range(8))//2
    ends=np.argwhere((sk==1)&(cn==1)&(e<0.78)); spl=np.argwhere((sk==1)&(cn==3)&(e<0.78))
    cand=[(int(a),int(b),-1) for a,b in ends]+[(int(a),int(b),1) for a,b in spl]
    # drop clusters (two minutiae closer than ~1.2 ridge periods are noise / spur artefacts)
    keep=[]
    for i,(yy,xx,s) in enumerate(cand):
        near=[1 for (y2,x2,s2) in cand if (y2,x2)!=(yy,xx) and (y2-yy)**2+(x2-xx)**2<(1.3*period)**2]
        if not near: keep.append((yy,xx,s))
    minu=[(u[xx],v[yy],s) for (yy,xx,s) in keep]
    return dict(u=u,v=v,ridge=ridge,mask=mask,minu=minu,sk=sk)
