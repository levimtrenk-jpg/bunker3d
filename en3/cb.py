# Full English narration with Chatterbox (default voice), one file per sentence, trimmed; then word timings.
import json,os,time,numpy as np,soundfile as sf
from chatterbox.tts import ChatterboxTTS
S=json.load(open("en3/swab_en.json")); L=S["lines"]+[S["follow"]]
m=ChatterboxTTS.from_pretrained(device="cpu")
os.makedirs("out/cb_full",exist_ok=True)
for i,t in enumerate(L):
    t0=time.time(); w=m.generate(t,exaggeration=float(os.environ.get("EXA","0.5")),cfg_weight=0.5).squeeze(0).numpy()
    idx=np.where(np.abs(w)>0.01)[0]; w=w[max(0,idx[0]-240):idx[-1]+480]
    sf.write(f"out/cb_full/l{i:02d}.wav",w,m.sr); print("line",i,round(len(w)/m.sr,2),"s in",round(time.time()-t0,1),flush=True)
