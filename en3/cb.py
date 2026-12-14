# Chatterbox test: same lines as Kokoro, three voice settings. Then whisper check of every wav.
import json,os,sys,time,torch,glob,numpy as np,soundfile as sf
from chatterbox.tts import ChatterboxTTS
S=json.load(open("en3/swab_en.json")); L=S["lines"][:4]
m=ChatterboxTTS.from_pretrained(device="cpu")
# voice prompts made from the Kokoro lines (Apache 2.0), so the clone source is licensed
for v in ("am_michael","am_puck"):
    sf.write(f"/tmp/ref_{v}.wav",np.concatenate([sf.read(f)[0] for f in sorted(glob.glob(f"en3/kokoro/{v}/l0[0-3].wav"))]),24000)
for tag,ref,ex in (("cb_default",None,0.5),("cb_michael",f"/tmp/ref_am_michael.wav",0.5),("cb_puck",f"/tmp/ref_am_puck.wav",0.6)):
    os.makedirs(f"out/{tag}",exist_ok=True)
    for i,t in enumerate(L):
        t0=time.time(); w=m.generate(t,audio_prompt_path=ref,exaggeration=ex,cfg_weight=0.5)
        sf.write(f"out/{tag}/l{i:02d}.wav",w.squeeze(0).numpy(),m.sr); print(tag,i,round(w.shape[-1]/m.sr,2),"s audio in",round(time.time()-t0,1),"s",flush=True)
