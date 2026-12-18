# Builds the Monster can label (can_label.png) by unwrapping the reference photo of the real can (can_ref.png,
# Monster UK product page) onto the cylinder, then rebuilding the claw and the lettering as crisp masks.
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter
ref=np.asarray(Image.open('can_ref.png').convert('RGB')).astype(np.float32)/255.0
CX,R,Y0,HY=230.0,185.0,95.0,960.0
W=4096; H=int(W*HY/(2*np.pi*R)); print('label',W,H)
u=(np.arange(W)+0.5)/W; v=(np.arange(H)+0.5)/H
th=(u-0.5)*2*np.pi; TH,V=np.meshgrid(th,v)
ok=np.abs(TH)<1.15
xs=CX+R*np.sin(np.clip(TH,-1.45,1.45)); ys=Y0+V*HY           # image row 0 = top of the label
smp=np.stack([map_coordinates(ref[...,c],[ys,xs],order=1) for c in range(3)],-1)
r,g,b=smp[...,0],smp[...,1],smp[...,2]
rows=ys
green=((g>0.30)&(g>r*1.08)&(g>b*1.6)&ok&(rows>200)&(rows<960)).astype(np.float32)
white=((r>0.55)&(g>0.55)&(b>0.55)&(np.abs(TH)<1.45)&(((rows>740)&(rows<870))|((rows>108)&(rows<152)))).astype(np.float32)
def crisp(m,s=3.0): return np.clip((gaussian_filter(m,s)-0.5)*6+0.5,0,1)
gm=crisp(green); wm=crisp(white)
lum=gaussian_filter(np.clip(g,0,1),2.0)
lime=np.array([0.52,0.88,0.06]); deep=np.array([0.22,0.52,0.03])
k=np.clip((lum-0.35)/0.45,0,1)[...,None]; gcol=deep+(lime-deep)*k
rng=np.random.default_rng(3); grain=gaussian_filter(rng.standard_normal((H,W)),0.8)*0.006
base=np.zeros((H,W,3))+np.array([0.008,0.008,0.009])+grain[...,None]
out=base*(1-gm[...,None])+gcol*gm[...,None]
out=out*(1-wm[...,None])+np.array([0.93,0.93,0.92])*wm[...,None]
img=(np.clip(out,0,1)**(1/2.2)*255).astype(np.uint8)
Image.fromarray(img).save('can_label.png'); Image.fromarray(img).save('can_label.jpg',quality=94); print('ok')
