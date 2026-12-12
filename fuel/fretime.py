# retime the rendered clean video from the old edit (edit.json) to the new one (edit_v4.json), shot by shot
import json,subprocess,sys
D='/home/user/bunker3d/fuel'
O=json.load(open(f'{D}/edit.json')); N=json.load(open(f'{D}/edit_v4.json'))
SRC,OUT=sys.argv[1],sys.argv[2]
assert len(O['shots'])==len(N['shots'])
fc=''; labs=''
for k,(o,n) in enumerate(zip(O['shots'],N['shots'])):
    assert o[1]==n[1]
    od=o[4]-o[0]; nd=n[4]-n[0]; r=nd/od
    f=f'[0:v]trim={o[0]:.4f}:{o[4]:.4f},setpts=(PTS-STARTPTS)*{r:.5f}'
    if r>1.06: f+=',minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'
    f+=f',fps=30,trim=0:{nd:.4f},setpts=PTS-STARTPTS[v{k}];'
    fc+=f; labs+=f'[v{k}]'
    print(k,n[1],'%.3f'%r)
fc+=f'{labs}concat=n={len(O["shots"])}:v=1:a=0[v]'
subprocess.check_call(['ffmpeg','-y','-v','error','-i',SRC,'-filter_complex',fc,'-map','[v]','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p',OUT])
