# Build the clean video for a new narration take: every shot of the old render is retimed to the new shot length,
# and shots listed in NEWSHOTS come from freshly rendered 15 fps frames (dir FR, files fNNNN.jpg on the NEW timeline).
# usage: FE_OLD=edit.json FE_NEW=edit_v5.json NEWSHOTS=1,10 FR=/tmp/fr python3 fretime.py old_clean.mp4 out.mp4
import json,subprocess,sys,os
D=os.path.dirname(os.path.abspath(__file__))
O=json.load(open(f"{D}/{os.environ.get('FE_OLD','edit.json')}")); N=json.load(open(f"{D}/{os.environ.get('FE_NEW','edit_v4.json')}"))
NEW={int(x) for x in os.environ.get('NEWSHOTS','').split(',') if x}; FR=os.environ.get('FR',''); NC=os.environ.get('NEWCLEAN','')  # NEWCLEAN: the workflow's clean.mp4 on the NEW timeline
SRC,OUT=sys.argv[1],sys.argv[2]
assert len(O['shots'])==len(N['shots'])
inp=['-i',SRC]; fc=''; labs=''; MI='minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'
for k,(o,n) in enumerate(zip(O['shots'],N['shots'])):
    assert o[1]==n[1]
    nd=n[4]-n[0]
    if n[1] in NEW and NC:
        inp+=['-i',NC]; j=len(inp)//2-1
        fc+=f'[{j}:v]trim={n[0]:.4f}:{n[4]:.4f},setpts=PTS-STARTPTS,fps=30,trim=0:{nd:.4f},setpts=PTS-STARTPTS[v{k}];'; print(k,n[1],'new clip')
    elif n[1] in NEW:
        a=int(n[0]*15+0.5); b=int(n[4]*15+0.5)
        lst=f'/tmp/fretime_{k}.txt'
        with open(lst,'w') as f:
            for i in range(a,b+1):
                p=f'{FR}/f{i:04d}.jpg'
                if os.path.exists(p): f.write(f"file '{p}'\nduration {1/15:.6f}\n")
        inp+=['-f','concat','-safe','0','-i',lst]; j=len(inp)//2-1
        fc+=f'[{j}:v]fps=15,setpts=N/15/TB,{MI},trim=0:{nd:.4f},setpts=PTS-STARTPTS[v{k}];'
        print(k,n[1],'new frames',a,b)
    else:
        od=o[4]-o[0]; r=nd/od
        f=f'[0:v]trim={o[0]:.4f}:{o[4]:.4f},setpts=(PTS-STARTPTS)*{r:.5f}'
        if r>1.06: f+=','+MI
        fc+=f+f',fps=30,trim=0:{nd:.4f},setpts=PTS-STARTPTS[v{k}];'; print(k,n[1],'%.3f'%r)
    labs+=f'[v{k}]'
fc+=f'{labs}concat=n={len(O["shots"])}:v=1:a=0,tpad=stop_mode=clone:stop_duration=1[v]'
subprocess.check_call(['ffmpeg','-y','-v','error']+inp+['-filter_complex',fc,'-map','[v]','-t',f"{N['end']:.3f}",'-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p',OUT])
