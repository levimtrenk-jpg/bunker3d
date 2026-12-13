# Draws small Hebrew labels on a cross-section still from the anchors fpfilm.py exports (<still>_lab.json).
# White bold Rubik with a dark outline, kept inside the frame; layer labels sit at the right margin at their layer's height.
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FHE=os.path.join(R,'popcorn','rubik-he.ttf')
def label(img_path,js_path,out_path):
    im=Image.open(img_path).convert('RGB'); W,H=im.size; d=ImageDraw.Draw(im)
    fs=int(H*0.030); f=ImageFont.truetype(FHE,fs)
    for t,x,y,al in json.load(open(js_path)):
        y=min(max(y,0.05),0.95)*H
        w=d.textlength(t,font=f,direction='rtl'); pad=W*0.03
        if x>0.80 or x<0.20:                       # anchor off to the side: put the label at that margin, at the layer's height
            cx=W-pad-w/2 if x>0.5 else pad+w/2
        else:
            cx=x*W+{"l":fs*0.6+w/2,"r":-fs*0.6-w/2,"c":0.0}[al]
            if al=="c": y+=fs*0.7
        cx=min(max(cx,pad+w/2),W-pad-w/2)
        d.text((cx,y),t,font=f,fill=(255,255,255),stroke_width=max(3,fs//9),stroke_fill=(10,10,12),anchor="mm",direction='rtl')
    im.save(out_path,quality=92)
if __name__=='__main__':
    label(sys.argv[1],sys.argv[2],sys.argv[3])
