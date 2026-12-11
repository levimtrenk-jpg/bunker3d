# LESSONS — video pipeline (bunker3d)

Append-only log. The full rules live in the `levi-video` skill; this file records what each chat learned, with the date. Never delete lines; add below.

## 2026-12-10/11 — monkey film + doll character (chat "monkey")

### Script and facts
- Do not reveal the ending in the hook: three scripts were rejected for that. For a "המרה", start like the source and improve the wording.
- Check whether a "famous experiment" really happened before writing (five monkeys and the ladder: it did not happen as told).
- Never change a word of the narration without asking (the added "אז" in the follow line).
- Captions: no niqqud. Whole film under 60 s (shorten pauses > 0.35 s to 0.25 s, then atempo up to ~1.13, remap word times).

### Follow moment
- ~3.5 s, line "כל יום מסבירים פה משהו חדש. תעקבו." Voice text spells "תאקבו" (alef, no niqqud) and ends with a period. Flat design, small rounded check. Assets in `common/follow_card.py`, `common/follow_line.mp3`.

### Rendering
- No volumes (light shaft, mist): one still took > 30 min and blocked the run. Fake the shaft with an emissive cone.
- Fur flicker: rigid parts + seeded hair curves (`fur_part`), static camera per shot, 2-D push in compose, `atadenoise` before upscaling.
- Walking characters: true 30 fps, no 15 fps + blend.
- apt/ffmpeg installs fail sometimes (exit 100): keep the retry loop in every workflow.
- A new workflow file needs ~20 s after the push before it can be dispatched.
- Artifacts cannot be downloaded from the chat sandbox: workflows push results to a branch.
- Local bpy: thumbnails only, at most 4-6 in parallel (more gets OOM-killed).
- Fused (remesh + smooth) parts make a still round slower: ~35 min instead of ~25.

### Doll (human character) — Levi's corrections
- Shirt tucked into trousers with a belt (a coat skirt looked like underwear).
- No blush. Head smaller (about 4.3 heads tall).
- No visible balls anywhere: shoulders, hips, seat, cheeks, chin. Volume comes from the profile of the shape itself, joints are fused and smoothed.
- Shoulder cap must stay under the neck-to-shoulder line; sleeve widens into the shoulder and tapers to the wrist.
- Mouth, brows, stitches, pockets: always computed on the real surface, never floating.
- Jeans: twill wrapped around the limb axis, orange stitching, pockets, rivets, yoke, seat seam, hems.
- Knee tone band = bent knee from wrong IK length + different roll per part + large object-space noise. Check front and back stills.
- While polishing a look: stills only, no video, keep iterating and send every round with an honest flaw list.

### Process
- After a patch script, confirm it finished (one failed assert = nothing written).
- Do not say a cause is found before a still proves it.
- Estimates were missed several times (stills 40 min vs 15, sample 45 vs 20): give the measured numbers, and report the delay as soon as it is clear.
- A message that arrives during a render may refer to the previous version.
