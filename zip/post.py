import numpy as np
from PIL import Image, ImageFilter
def old(im,seed=1):
    """Flashback film: brown/sepia toning, lifted blacks (everything visible), vertical scratches, flicker, dust, mild vignette."""
    rng=np.random.default_rng(seed)
    a=np.asarray(im.convert("L")).astype(float)/255
    a=np.clip(a*1.12,0,1)**0.86; a=np.clip((a-0.5)*1.15+0.5,0,1)                                 # lift shadows so detail shows
    bl=np.asarray(Image.fromarray((a*255).astype("uint8")).filter(ImageFilter.GaussianBlur(8))).astype(float)/255
    a=np.clip(a+0.12*np.clip(bl-0.6,0,1),0,1)
    h,w=a.shape
    a=np.clip(a+rng.normal(0,0.022,a.shape),0,1)                # fine grain
    a*=0.95+0.05*np.sin(seed*2.1)                               # flicker
    lo=np.array([0.16,0.10,0.06]); hi=np.array([1.0,0.90,0.72]) # brown shadows -> cream highlights
    t=lo+(hi-lo)*a[...,None]
    yy,xx=np.mgrid[0:h,0:w]; v=1-0.28*(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2); t*=np.clip(v,0.4,1)[...,None]
    for k in range(5):                                          # vertical scratches
        x=int(rng.integers(0,w)); L=int(rng.integers(h//3,h)); y0=int(rng.integers(0,h-L)); 
        t[y0:y0+L,x:x+1,:]=np.clip(t[y0:y0+L,x:x+1,:]*0.55+(0.35 if k%2 else -0.0),0,1)
    for k in range(10):                                         # dust
        x,y=int(rng.integers(2,w-2)),int(rng.integers(2,h-2)); r=int(rng.integers(1,3)); t[y-r:y+r+1,x-r:x+r+1,:]=lo*1.1
    bar=int(h*0.03); t[:bar,:,:]*=0.35; t[-bar:,:,:]*=0.35       # slight gate shadow top/bottom
    return Image.fromarray((np.clip(t,0,1)*255).astype("uint8"))
