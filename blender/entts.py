"""English narration via edge-tts (free). usage: entts.py SPEC.json OUTDIR
Each line is generated twice: once to measure, once at the speaking rate that fills ~96% of its slot (so there are no long gaps).
writes OUTDIR/v<id>.mp3 and OUTDIR/w<id>.json = [[word, start, end, is_key], ...] relative to the clip start."""
import asyncio, json, os, subprocess, sys
import edge_tts
spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
VOICE = os.environ.get("VOICE", "en-US-AndrewMultilingualNeural")
async def gen1(text, rate, voice):
    com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    audio = bytearray(); words = []
    async for ch in com.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary": words.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    assert audio and words, "no audio"
    return bytes(audio), words
async def gen(text, rate):
    for k in range(5):
        v = VOICE if k < 3 else "en-US-AndrewNeural"
        try: return await gen1(text, rate, v)
        except Exception as e:
            print("retry", k, v, type(e).__name__, flush=True); await asyncio.sleep(2 + 2 * k)
    raise RuntimeError("tts failed")
async def main():
    for c in spec:
        audio, words = await gen(c["text"], "+0%")
        factor = words[-1][2] / (0.96 * c["slot"])
        pct = int(max(-28, min(30, round((factor - 1) * 100))))
        audio, words = await gen(c["text"], "%+d%%" % pct)
        raw = os.path.join(out, "r%s.mp3" % c["id"]); p = os.path.join(out, "v%s.mp3" % c["id"])
        open(raw, "wb").write(audio); end = words[-1][2]
        tempo = min(1.45, max(1.0, end / c["slot"]))
        flt = ("atempo=%.3f," % tempo if tempo > 1.01 else "") + "afade=t=in:d=0.02"
        if tempo <= 1.01: tempo = 1.0
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", flt, "-ar", "44100", "-b:a", "128k", p], check=True)
        os.remove(raw)
        keys = {k.lower() for k in c["keys"]}
        ws = [[w.strip(".,?!"), round(a / tempo, 3), round(b / tempo, 3), w.strip(".,?!").lower() in keys] for w, a, b in words]
        json.dump(ws, open(os.path.join(out, "w%s.json" % c["id"]), "w"), ensure_ascii=False)
        print(c["id"], "rate %+d%%" % pct, "tempo %.2f" % tempo, "end %.2f / slot %.2f" % (end / tempo, c["slot"]), flush=True)
asyncio.run(main())
