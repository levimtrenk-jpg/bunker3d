import sys,numpy as np
from PIL import Image, ImageFilter
def bw(im,seed=1):
    a=np.asarray(im.convert("L")).astype(float)/255
    bl=np.asarray(Image.fromarray((a*255).astype("uint8")).filter(ImageFilter.GaussianBlur(10))).astype(float)/255
    a=np.clip(a+0.18*np.clip(bl-0.55,0,1),0,1)          # halation
    a=np.clip((a-0.5)*1.12+0.5,0,1); a=a**0.95            # gentle contrast
    rng=np.random.default_rng(seed); g=rng.normal(0,0.028,a.shape); a=np.clip(a+g*(0.6+0.8*(1-a)),0,1)
    h,w=a.shape; yy,xx=np.mgrid[0:h,0:w]; v=1-0.32*(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2); a=a*np.clip(v,0,1)
    for _ in range(3):                                    # dust specks
        x,y=rng.integers(0,w),rng.integers(0,h); a[max(0,y-1):y+2,max(0,x-1):x+2]=0.85
    return Image.fromarray((a*255).astype("uint8")).convert("RGB")
