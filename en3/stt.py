import glob,json,os
from faster_whisper import WhisperModel
m=WhisperModel("medium.en",compute_type="int8")
S=json.load(open("en3/swab_en.json")); L=S["lines"]+[S["follow"]]
R={}
for f in sorted(glob.glob("out/*/l*.wav"))+sorted(glob.glob("en3/kokoro/*/l*.wav")):
    i=int(os.path.basename(f)[1:3]); segs,_=m.transcribe(f,language="en",word_timestamps=True)
    txt=" ".join(s.text.strip() for s in segs); R[f]={"want":L[i],"got":txt}
    print(f,"|",txt,flush=True)
json.dump(R,open("out/stt.json","w"),indent=1)
