import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from make_cover import load_frame, W, H, fnt, GRID_TOP, GRID_BOT
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
YEL=(255,207,51)
def make(src,l1,l2,out,cy=960):
    im=load_frame(src,1.0)
    im=ImageEnhance.Contrast(im).enhance(1.1); im=ImageEnhance.Color(im).enhance(1.12)
    d=ImageDraw.Draw(im); s=200
    while any(d.textbbox((0,0),l,font=fnt(s))[2]>W-110 for l in (l1,l2)): s-=4
    hs=[d.textbbox((0,0),l,font=fnt(s)) for l in (l1,l2)]; gap=26
    th=sum(b[3]-b[1] for b in hs)+gap
    # הצללה רכה מאחורי הטקסט לקריאות
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle((20,cy-th/2-70,W-20,cy+th/2+70),80,fill=150)
    im.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(60)))
    d=ImageDraw.Draw(im); y=cy-th/2
    for l,b,c in zip((l1,l2),hs,((255,255,255),YEL)):
        x=(W-(b[2]-b[0]))/2-b[0]
        d.text((x,y-b[1]),l,font=fnt(s),fill=c,stroke_width=11,stroke_fill=(0,0,0)); y+=(b[3]-b[1])+gap
    assert GRID_TOP< cy-th/2 and cy+th/2 < GRID_BOT
    im.save(out,quality=92)
if __name__=='__main__': make(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],*(int(a) for a in sys.argv[5:]))

def prepend_cover(cover_jpg, vin, vout):
    """קאבר = פריים אחד בלבד בתחילת הסרטון (1/fps שנייה), thumbnailOffset 0 ב-Buffer. האודיו מוזז באותו זמן."""
    import subprocess
    p = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","csv=p=0",vin],capture_output=True,text=True).stdout.strip()
    n, dd = p.split("/"); fps = float(n)/float(dd); ms = round(1000/fps)
    fc = (f"[0:v]scale=1080:1920,setsar=1,fps={fps},format=yuv420p,trim=end_frame=1,setpts=PTS-STARTPTS[c];"
          f"[1:v]scale=1080:1920,setsar=1,format=yuv420p[v];[c][v]concat=n=2:v=1:a=0[vv];[1:a]adelay={ms}:all=1[aa]")
    subprocess.run(["ffmpeg","-v","error","-y","-loop","1","-i",cover_jpg,"-i",vin,"-filter_complex",fc,"-map","[vv]","-map","[aa]",
                    "-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-b:a","192k","-movflags","+faststart",vout],check=True)
    print("thumbnailOffset_ms 0")
# שימוש: python3 -c "import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));import make_cover_center as m;m.prepend_cover('cover.jpg','in.mp4','out.mp4')"
