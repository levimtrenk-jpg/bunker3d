"""English narration via edge-tts (free). usage: entts.py SPEC.json OUTDIR
writes OUTDIR/v<id>.mp3 (sped up if needed to fit its slot) and OUTDIR/w<id>.json = [[word, start, end, is_key], ...] relative to the clip start."""
import asyncio, json, os, subprocess, sys
import edge_tts
spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
VOICE = os.environ.get("VOICE", "en-US-AndrewNeural")
async def one(c):
    com = edge_tts.Communicate(c["text"], VOICE, rate="+4%", boundary="WordBoundary")
    audio = bytearray(); words = []
    async for ch in com.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary": words.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    return bytes(audio), words
async def main():
    for c in spec:
        audio, words = await one(c)
        assert audio and words, "no audio for " + c["id"]
        p = os.path.join(out, "v%s.mp3" % c["id"]); raw = p + ".raw"
        open(raw, "wb").write(audio)
        end = words[-1][2]; tempo = min(1.45, max(1.0, end / c["slot"]))
        if tempo > 1.01:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-filter:a", "atempo=%.3f" % tempo, p], check=True)
        else: os.replace(raw, p); tempo = 1.0
        if os.path.exists(raw): os.remove(raw)
        keys = {k.lower() for k in c["keys"]}
        ws = [[w.strip(".,?!"), round(a / tempo, 3), round(b / tempo, 3), w.strip(".,?!").lower() in keys] for w, a, b in words]
        json.dump(ws, open(os.path.join(out, "w%s.json" % c["id"]), "w"), ensure_ascii=False)
        print(c["id"], "tempo %.2f" % tempo, "end %.2f / slot %.2f" % (end / tempo, c["slot"]), flush=True)
asyncio.run(main())
