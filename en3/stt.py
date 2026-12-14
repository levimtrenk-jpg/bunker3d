import glob,json,os,re
from faster_whisper import WhisperModel
m=WhisperModel("medium.en",compute_type="int8")
S=json.load(open("en3/swab_en.json")); L=S["lines"]+[S["follow"]]
def norm(s): return re.sub(r"[^a-z' ]","",s.lower().replace("-"," ")).split()
for d in ("out/cb_full","en3/kokoro/am_puck"):
    out=[]; bad=[]
    for i in range(len(L)):
        segs,_=m.transcribe(f"{d}/l{i:02d}.wav",language="en",word_timestamps=True,initial_prompt="earwax, eardrum, cotton swab")
        ws=[[round(w.start,3),round(w.end,3),w.word.strip()] for s in segs for w in s.words]
        got=" ".join(w[2] for w in ws); ok=norm(got)==norm(L[i]); print(d,i,"OK" if ok else "DIFF","|",got,flush=True)
        if not ok: bad.append([i,L[i],got])
        out.append(ws)
    json.dump({"lines":out[:11],"follow":out[11],"mismatch":bad},open(f"out/words_{os.path.basename(d)}.json","w"),indent=0)
