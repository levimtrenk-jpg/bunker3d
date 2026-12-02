from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
FD='/tmp/fnt/package/files/'
im=Image.open('frames/f0510.png').convert('RGB').resize((W,H),Image.LANCZOS).convert('RGBA')
g=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
for y in range(0,900):
    d.line((0,y,W,y),fill=(5,8,16,int(190*(1-y/900)**1.6)))
im.alpha_composite(g)
def txt(t,y,sz,fill,stroke=14):
    f=ImageFont.truetype(FD+'heebo-hebrew-900-normal.woff',sz); lay=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(lay)
    dd.text((W//2,y+14),t,font=f,fill=(0,0,0,170),anchor='mm',direction='rtl',stroke_width=stroke,stroke_fill=(0,0,0,170))
    lay=lay.filter(ImageFilter.GaussianBlur(10)); dd=ImageDraw.Draw(lay)
    dd.text((W//2,y),t,font=f,fill=fill,anchor='mm',direction='rtl',stroke_width=stroke,stroke_fill=(10,12,22,255))
    im.alpha_composite(lay)
txt("100 ליטר",330,250,(255,217,61,255),16)
txt("או 13?",560,230,(255,255,255,255),16)
im.convert('RGB').save('cover.png')
