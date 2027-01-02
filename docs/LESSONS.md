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

## Popcorn (line A, 11.12.2026, built alone during Shabbat)
- A green render job is not proof: the first full render passed with 484 of 840 frames missing, because TMPD pointed at a folder that did not exist and every scene with a PIL texture (gauge, thermometer, ruler, screen, plaque) crashed. Now: the script creates its texture folder, the workflow fails a job when a frame file is missing, and the sample must include one shard of every scene type.
- Local NORENDER checks used an existing /tmp folder and hid the bug. Test builds with a fresh, missing TMPD.
- A shader comment written on the same line as the next statements silently deleted the links (flames rendered black). Never put a comment before more code on one line.
- Many overlapping transparent flames need cycles.transparent_max_bounces raised (48), or they turn black.
- 2D painted steam reads as dirty grey fog when it is a big puff over a dark background; thin rising wisps read as steam.
- Torn holes from noise thresholds leave pin-holes around the opening: keep only the connected region that starts at the hole centre.
- Scene sets: drop props that are not in the shot (the pan handle hung into the top of the specimen shots).
- Captions: per-shot height when the subject sits in the caption strip (popcorn S5 -> y 640).
- Loudness: a single loudnorm pass lands ~2 LU low; use two passes (measure, then linear) and a limiter at 0.80.

- Popcorn v2 (11.12.2026): "more realistic" can break the story. The macro-real pericarp (1.5% of depth, true to life) vanished on screen exactly where the narration says "hard, sealed hull". Rule: when a shot illustrates a spoken word, that part must be the most readable thing in frame, even if it is exaggerated vs reality. Check each shot against the line spoken over it.
- Re-render only what changed: popcorn-film with gl (shard list) + prev_run reused 63 of 90 shards; 27 shards took ~1 h instead of 3 h 20 m.

- MOTION LAW (Levi, 12.12.2026, after watching popcorn): too much "still picture with words". Every shot must have an object/character actually animating (not only camera drift); show the process instead of labelling it; text supports, never carries a shot; specimen-on-stand shots max ~1.5 s unless something on them changes. Self-review: 3 frames per shot (start/mid/end) side by side + count animated objects in the scene code; 0 = fail. Missed on popcorn because every check was on single still frames and "camera moves" was the only motion check, so many shots (specimens on stands, cob, drop) were mostly a still object with a camera drift. Full rule: levi-video skill section 00a.

## Fuel nozzle round 2 (12.12.2026)
- Build a known object from a reference photo first: a nozzle without its moulded hand cover, lever, guard and hose read as "a bottle on a stand".
- Lights are visible through glass/transmission even with visible_camera off: set visible_transmission=False too, or clear tubes turn white.
- A soft light placed at the lens makes black plastic read grey (it mirrors straight back). Keep fills off-axis; black albedo ~0.007.
- Chrome mirrors the wooden table and looks like wood: add emissive reflector cards seen only in glossy rays.
- Levi 12.12: fix and improve stills on your own before showing them, without asking. Liquid must never pour into thin air: show where it really goes (here: nozzle in a real car that turns x-ray, petrol down the pipe into the tank). Camera need not show the whole table; go close and cinematic.
- X-ray look that works: mix(original, mix(Transparent, Emission tint) by LayerWeight.Facing^5) by XR; keep rim strength ~0.3 or big flat panels at grazing angles turn milky. A big volume of petrol turns red: thin the absorption by position (z) inside the tank.
- A horizontal object in a 9:16 frame: tilt the camera (dutch roll ~30 deg) instead of rotating the object out of its real pose.
- Levi 12.12 (standing rule): while one video renders, start preparing the next one in parallel (script with "what moves in each shot", facts checked against 2+ sources, narration, stills prep), so its render can start the moment the machines are free after his approval.
- Channel name is always spelled "מחוץ לקופסה" (with ה, never קופסא): titles, tag, follow card, captions, descriptions, pinned comments, file names. Grep for קופסא before every delivery.
- Levi 12.12 (standing rule): never promise "in the next video" or name an upcoming topic unless that video is already finished and set as the very next upload. End on a loop back to the hook or a question instead. (The sewing-machine video promised the elevator video; it came ~30 videos later and viewers asked for it.)

## Narration voice check (12.12.2026, Levi: fuel narration sounded "weird")
- Channel voice is ALWAYS ElevenLabs "EILAI - FRIENDLY" (voice_id 5ZuCTWWvxNUUVgzchR0n) with model **eleven_v4**.
- Fuel v1 was generated with eleven_v3 (copied from my own earlier run, never checked against a written rule) and sounded off. Re-voiced with v4.
- Before EVERY narration call: confirm voice name + model_id = eleven_v4 in the call, and write both into the video's notes. Never copy settings from a previous run without checking this line.

## Channel name (12.12.2026, Levi)
- The channel is now **the.dan.studio** (exactly, lowercase with dots) on YouTube and Instagram; TikTok still shows the old name until Levi changes it.
- Channel tag / follow card / end card show "the.dan.studio" (Latin font rubik-la.ttf; rubik-he.ttf has no Latin glyphs). Hashtag #thedanstudio replaces #מחוץ_לקופסה in every text set.

## PRE-DELIVERY CHECKLIST (Levi 12.12.2026: "check and anticipate, as few correction rounds as possible")
Run at EVERY stage (script, stills, 10 s sample, full video). Report the result in one line with each delivery.
1. Facts: verified in 2+ sources, and scoped right (e.g. fingerprint BUTTON, not under-screen optical).
2. No "next video" promise or named upcoming topic; end on a loop line or a question.
3. Channel name the.dan.studio; spelling (קופסה with ה) and grammar in captions, titles, descriptions, pinned comment.
4. Voice = ElevenLabs "EILAI - FRIENDLY" (5ZuCTWWvxNUUVgzchR0n) + model eleven_v4, one take.
5. Pronunciation: niqqud on every homograph BEFORE generating (תֶּפֶס not tafas, מְכַסֶּה not mikhse, הַמְּכָל, קְרוּם, טָבַע not teva...). Then speech-to-text (eleven_scribe_v1 on an uploaded copy of the mp3, NOT on the generation node: that returns the input text) and compare word by word. STT cannot hear vowel/stress errors, so the niqqud pass is the real guard. Never change the approved words; only niqqud/phonetic spelling in the TTS input; a word that can't be fixed that way goes to Levi with a suggested replacement.
6. Rude-sounding words: read the script aloud in your head for words that could be heard as rude or as a sigh/curse (the "מזיזים" -> "אוי" comment). Replace only with Levi's OK.
7. Follow card = v4 (common/follow_card.py v4): button pops in, light sweep, press -> "עוקבים" with a tick. NO arrow, no scribbled ring.
8. Visual rules: realism, warm colours, correct proportions, nothing floating, camera moves in every shot, scene change every 5-10 s, no blown highlights.
9. SFX always under the narration.
10. Last step: ask "what will Levi say is wrong?" and fix that first.

## Topic order (Levi 13.12.2026)
- Topics can be anything (elevator, camera, everyday questions), not only devices.
- Never two videos in a row on the same theme (two phone topics, two cooling/fridge topics, two food topics).
- Alternate build videos ("build it, it fails, add a part, it becomes a device") with how-it-works videos.
- Planned upload order (both lines): escalator (B) -> speaker build (A) -> 5-second rule (B) -> fridge build (A) -> overnight 100% charging (B) -> AC build (A) -> Israeli tap water (B) -> microwave cold middle (A).
- Fingerprint sensor video cancelled by Levi (12.12).

## Pace (Levi 13.12.2026)
- One video at a time: start the next video's script only when the current video's FINAL render is running. Not several videos in parallel while the first is still at its start, unless Levi says so.

## Rendering and pacing per account (Levi 13.12.2026, firm)
- Per line/account only ONE full video renders at a time, and only after everything is approved.
- While it renders: prepare only the NEXT video's script, stills and 10-second sample. Its full render starts when the line is free.
- Never several videos in progress at once in one line.

## Build-video scripts (Levi 13.12.2026: speaker v1 rejected)
- Never name the end product at the start ("let's build a speaker" kills the hook and the curiosity).
- Structure like the bunker film: a relatable problem -> "you start with what you have" -> it is not enough BECAUSE x -> so you add y -> new problem -> ... -> reveal at the end ("congrats, you have a ___").
- Every step needs a reason. Offer 2-3 script options for him to choose from.
- (13.12, speaker v3) Explain every concept the viewer needs (vibration -> sound) before using it; show each problem as a picture (satellite zoom-out, string falling), not just words; more build steps, ~60-70 s, and end on a real device (Bell's first telephones).

## Render settings and test formats (Levi, 13.12.2026, from the research doc)
- Stills and 10-second samples render at 16 samples (not 32) from now on. The final full video stays at 32 until he says otherwise.
- A 25%-resolution full motion check only where it saves time overall (complex videos with many moving scenes). Never a mandatory extra step.
- Try on some videos, not all, and tell him which ones used it: (a) opening with a common misconception; (b) highlighting on screen exactly what the narrator names.
- fp-still bug (13.12): with JPG=1 the scene script deletes the png, so the workflow must upload out/* (not *.png), or the sheet job finds 0 files.

## Realism, not illustration (Levi, 13.12.2026, fingerprint stills round 1)
- He rejected stills that "look painted/animated, not real 3D like the other videos", worst on a layered tissue cross-section built from flat painted bands.
- Fix that worked: cut tissue = wet coat + SSS + relief (bump from the marbling/lobules), real 3D fat lobules and vessels sitting in the face, oblique camera so the block shows depth; no dark backing card; dim reflector cards near glossy wet surfaces (they wash colours pink).
- Holograms/maps: unlit cells transparent (light, not printed tiles), a real coloured light from the map onto the scene, bloom in post; no flat glass plates or dark tiles behind them.
- Before showing any still, ask: would this frame sit next to the fuel-pump video without looking like a different, cartoon style?

## Standing rules from Levi's escalator feedback (13.12.2026, apply to every video from now on)
- No channel-name tag at the start of the video (compose scripts: off by default, TAGON=1 only if he asks).
- Whatever the narrator names is on screen at that moment, clearly: close, from a good angle, obvious what we are looking at.
- Keep the subject in the centre of the frame (Zack D. Films style) so the viewer makes zero effort to find or understand it.
- Camera motion must be much better: read the camera-motion research line B adds to the levi-video skill before the next stills.
- Hooks: strong, curiosity-driven, correct everyday Hebrew (e.g. "מתקפלות", not "נקפלות"); never a flat or clumsy line.
- Before delivery, watch the whole video for mistakes of this kind, not only the technical checks.

## More standing rules (Levi, 13.12.2026 afternoon)
- Check every narration line for Hebrew language errors before voicing: gender and number agreement, verb forms, word choice, one consistent person (אתה or אתם) through the whole script.
- Hook: a strong curiosity question or an action moment (e.g. "אי פעם תהיתם איך...?"), never a clumsy statement. Bring 3 hook options with a pick before voicing.
- Ending: the last line answers or calls back to the hook and gives the viewer a payoff ("I understood something and got something"). Nothing unrelated tacked on.
- The mechanism must be visible, not only narrated: show the motion that matters (e.g. fuel rising fast and covering the hole, with a sound; the valve snapping shut on the click), close and centred.
- Lighting shows every detail: no blown-out bright areas, no dark hidden parts. Camera moves smoothly, and things around the subject move too. It must always be obvious what each part does at that moment.
## PRE-DELIVERY CHECKLIST additions
11. Hebrew language check of every line (agreement, verbs, word choice, person).
12. Hook strength + ending calls back to the hook with a payoff.
13. Every narrated object is on screen, close, centred, well lit, and its action is visible.
14. No channel tag at the start.

## 13.12 Levi: cinematography and editing, not just camera moves
- Shots drifted slowly left, then right, then in/out. Rule now: one purposeful move per shot (push-in = look here, pull-out = context/result, follow = moving thing, orbit = hidden side, static when the object's motion tells it), ease in/out + 6-10 frame hold; cut to a new angle/scale (≥30-45° or one size step) on the key word or on action; establishing → medium → close → result; same screen direction; subject at the same screen spot across cuts.
- Every video now gets a shot list with a reason per shot BEFORE stills. Full rules + sources: /mnt/project-files/research/צילום ועריכה בסרטוני הסבר - כללים.md
- Do not re-ask him something he already decided (fingerprint script was approved; I asked again and he was annoyed).

- 13.12 (Levi, fuel hook): when the narrator names a place ("the tank"), open on an establishing WIDE shot that shows it whole (full tank + the pipe rising from it), then glide in after the action. Never start inside a detail the viewer cannot place.

- 13.12 (Levi): ONE final file for all platforms (TikTok, Instagram, YouTube). The follow card has no arrow precisely so no per-platform versions are needed. Never deliver separate TikTok/Instagram cuts.

- 14.12 (skill 8b): pinned comment = extra sourced fact + easy guess question (2-3 options), no engagement asks anywhere, YouTube audience "not made for kids". Template: /mnt/project-files/research/תבנית-תגובה-נעוצה-ותיאורים.md, checklist items 21-25.

- 14.12 (Levi, solar heater and others): NO shot where the picture stays static while the narrator talks and the camera only drifts slowly one way, maybe zooms, then cuts. He calls it unprofessional, odd and boring. Every shot needs real motion of the SUBJECT (parts working, things flowing, something changing) plus a purposeful camera move or a cut to a new angle every ~1.5-3 s. If nothing in the scene moves, the shot is not allowed.

## Data review 14.12 (Metricool, 42 IG reels + 31 TikToks) - full doc: /mnt/project-files/research/ניתוח נתונים 14.12 - מה לתקן.md
- 5 videos = 62% of IG views; all were about the VIEWER (danger to you, your body, your home, shared memory) or a from-scratch build. Pure "how device X works" videos all stalled at 1.3-3.9K.
- Hooks that won: second-person situation ("the elevator falls. what do you do?"), not "how does X work?".
- Avg watch time fell from 22 s to 16 s in the newest videos (fuel 12.5 s of 35). Builds hold best (31-33 s).
- Sends per reach (the key IG signal for non-followers) near 0 on device explainers; highest on mold (1.14%) and eye rubbing.
- Comments ~0.02%. Caption asks got 0. Comments came only from a real choice inside the video.
- IG audience: 83% men, mostly 25-44; under 18 about 2%. Keep simple language, aim topics at adult men.
- Each new video went up twice on IG: splits likes/sends. One copy per network unless it is a deliberate test.

- 14.12 skill update saved by Levi: research/skill-fixes-14.12.md (2 s scrub gate, camera-only moment max 1.5 s, cuts on motion; how-it-works 35-45 s, builds up to 60; audience adult men; one copy per network; post 10:00 or 17:00-18:00; no engagement asks in IG/YouTube captions).

- 14.12 round B saved by Levi: research/skill-fixes-14.12-b.md (12-year-old thinking level for everyone; a new motion starts every 2-4 s; per-metric script gate: skip, completion, comments, sends, saves, reposts, follows; every script passes it before Levi sees it).

## 14.12 swab video: how to build organic anatomy that reads (took 6 still rounds; start here next time)
- Heightfield + Gaussian ridges = "clay/sausage" ear. Symmetric bumps on a flat plate never read as cartilage.
- What worked (ear2 in swab/sfilm.py): plate (heightfield with only the bowls: concha, cymba, fossa, canal) + real tubes for the rim (helix, starting as the crus inside the bowl) and the Y fold (antihelix + crura), spheres for tragus/antitragus/lobe, each sunk partly into the plate; join, VOXEL remesh 0.028, SMOOTH 0.8 x22, subsurf 1. Solidify the plate BACKWARD (offset -1) or it buries the tubes.
- Skin realism: Geometry > Pointiness and Ambient Occlusion multiplied into base colour (creases dark-red, rims light), pores at noise scale ~55-70 in cm units (900 is invisible), SSS 0.6 scale 0.35, a few vellus hairs and dark tragus hairs, a dark plug inside the canal opening (no orange see-through).
- Swab direction: insert almost perpendicular to the head into the canal opening behind the tragus; a shallow angle passes through the pinna.
- Cut-away: add the outer-ear funnel + plate at the opening (revolved, cut, cartilage cap) so no backdrop shows at the block edge.
- Jaw in a section: a side-view mandible OUTLINE (condyle in a socket, neck, notch, coronoid) filled with a point-in-polygon grid + a thin flesh outline; a tube with a round end reads as a bottle/finger.
- Hands: bare metaball arms/elbows read as fingers or worse. Show fingers only with nails and creases, and only where they hold something (fingertips over the towel edge).
- Water: clear stretched drops (transmission, no emission) plus beads on the skin and a bright area light for highlights; emissive streaks look drawn.
- Ready-made models: the sandbox and the runner route to download them were blocked; ask Levi before trying again.

## No glossy CG look (Levi 14.12, dig video)
- Cause: flat single-colour materials, roughness 0.25-0.4 + coat, bump in absolute units (invisible on big objects), no real relief.
- Fix: run finish() before every render (dig/dfilm.py): roughness floor 0.62 (metal 0.38), no coat, specular 0.28, roughness variation + grime + micro bump in Generated coords (scales with object size). roughen() = SUBSURF simple + DISPLACE clouds on cut faces and rock walls. Gloss only for water, glass, sparks, glowing lines.
- Globe: densify + jitter coastlines, height relief, colour by height/latitude, matte ocean, soft cloud deck.

## Cover image for every finished video (14.12)
- `python3 common/cover.py frame.png out.jpg "line1|line2" keyword [center_y]`: strongest clean frame (from clean.mp4, no captions), 3-5 hook words, white with dark outline, key word yellow, inside the safe zone (y 384-1440), no channel name, JPG under 1 MB.
- The Hebrew font has no ? ! digits or gershayim: those runs are drawn in the Latin font (same in labels: dig/dcompose.py runs_img).

## Faster line (Levi approved 14.12)
- Render: 20 samples, max 4 bounces, adaptive threshold 0.03 (dfilm defaults; measured 40% faster on the heaviest shot, no visible difference). Shards ordered heaviest first (costs.json per video), pip cache keeps the Blender download between jobs.
- Script, stills and 10 s sample go to Levi together in one message; the sample renders right after the script, parallel to the stills, and is thrown away if the stills change.
- Every still is self-checked against real reference photos and fixed before he sees it.
- A fix re-renders only the changed shots (gl list + prev_run).
- While a video renders, write the next videos' scripts ahead.
- Parts library: lib3d/INDEX.md (score 1-10 + what's missing). Below 7 is improved before use; each use saves an improved version back; every Friday before Shabbat improve the 3 weakest of the most used.

## Objects that ignore the light (Levi 14.12, hummus soaking bowl)
- Symptom: the chickpeas in the bowl looked evenly, fully lit with no dark side and no shadow, while the bowl looked lit, so the frame read as fake.
- Root cause: the kitchen key light stood on the camera's side (front light) and every light was a large soft panel. With light from the lens direction nothing shows a lit side, a dark side or a contact shadow. Subsurface was NOT the cause (tested on/off, same look).
- Fix (hummus/hfilm.py studio_rig): lights are placed relative to the camera at render time. Key 60-100 deg off the camera axis, raised ~45 deg, small (0.55) so shadows have edges; fill on the other side at about 1/7 of the key; warm rim from behind; night light from the window side, never from the camera.
- Gate (lightcheck, runs before every render, LCHK=strict makes it fatal): fails if the strongest light is under 40 deg or over 150 deg from the camera axis, if a used material glows without being a flame/sky/sun, if a used material is near-white (>0.92), or if a mesh doesn't cast shadows (glass/water/sky excepted).
- Also: light pale food (cooked chickpeas) needs a mid albedo (~0.55-0.8), not 0.9+, or AgX turns it into flat white.

## Delivery times in Israel time (14.12, said 00:50 when it was already 00:50)
- Before giving an ETA: run `TZ=Asia/Jerusalem date +%H:%M` and add the measured shard time x waves. Runner times are UTC; Israel is UTC+2. Never convert in your head.

## Humans (Dec 15-16 2026, humans/README.md)
- MPFB rest pose is not the CMU BVH T-pose: retarget in world space with the rig posed by MPFB's t-pose.json, swing-align limbs only (spine/clavicles keep their own rest, or shoulders hunch and legs cross).
- Use the game_engine rig (fingers, better weights), not cmu_mb (no fingers, rigid flat hands).
- The pelvis has a parent (Root): key its location too, or the body never travels. CMU frame 0 is a T-pose: start clips at source frame >= 10.
- Lower the clavicles (~15 deg) INSIDE the retarget loop (applied to the clavicle world matrix) so the arms keep the mocap direction; rotating them afterwards swings the whole arm inward.
- Shoulder bulge: shrinkwrap on tops tears sleeves; dropping the clavicles is what fixed "head pops out".
- Hair: card meshes look like a plastic cap. Short hair = scalp tint + 150-250k short strands; long hair = clumped strands along the card UV flow over a darkened card. Keep the scalp tint well inside the hairline or the forehead gets dirty blotches.
- Face shots: aim the camera from the eye meshes, not the head bone axis.

## RULE (Levi 23.12 17:07, every video from now on)
- Search references for EVERYTHING in every shot, as many as possible (photos, models, libraries, tutorials). Build as exact as possible at the highest level of realism and texture. Make a reference sheet per shot before building.

- 29.12: two chats edited the same videos at once. Before touching a video, check git log and gh run list for another active session. Objects on a deformed page must be placed from the page surface (raycast), not from the formula.

## 29.12 fridge40 (Levi)
- Mechanism videos: never a tight corner close-up without context. Show the whole machine (see-through / from behind), then push in on the part; the flow must be visibly continuous.
- Actions need an actor: a person with a tool (spray can) doing it, not material appearing by itself.
- Watch the finished video second by second before calling it ready.
- 29.12 uploads: a PENDING scheduled post is not an upload. Check the status right after publish time; Metricool free tier has a monthly post limit.

## 29.12 21:04 — desal full video rejected by Levi
Big problems, not small bugs: too little motion, camera moves, shots, realism and detail; structure is weak. Wanted: put the viewer inside a story (you and a friend stranded on an island, salty sea, sand bucket seen in cutaway), lots of action. Lesson: a static subject with a slow push-in is not motion; approve a story + shot list with a real action per shot before any render.

## 29.12 - proposed a video that already existed ("hello to computers" = shalom/)
Cause: picked from the ideas list without checking what was made. Fix: before ANY topic or script, read docs/DONE-VIDEOS.md; add every finished video there the same day.
- 30.12: run a 360 px / 8 sample motion check of the WHOLE film (10-13 min on 20 machines) before the full render: it showed an actor leaving the frame, empty first seconds inside the nose, a title that was too wide and a crash on one frame (time -0.001 -> complex number; the runner now clamps t to 0).
- 30.12: the fetch-voice workflow waits in line while 20 render jobs run on the same account: fetch audio on the other account.
- 30.12: drops without refraction (clear middle, bright rim) and mist on cards render 10x faster than glass drops, and look the same in motion.

- 30.12: never stack two calls to action. Before appending an end card, remove the follow segment from that version.

- 30.12: check isDisconnected on every channel (Buffer list_channels, vidIQ account list) the evening before and before each upload; read STATUS for known limits before picking a fallback; English version is part of every video, not an extra.

- 30.12: before building an English version, look in the video folder for an existing take (fridge40/en was ready since 29.12). English cut from Hebrew frames takes minutes: one take, start each line on its Hebrew picture (achoo/en.py).
- 30.12: vidIQ Free has 3 YouTube uploads a day over all channels; plan the slots in the morning.

- 30.12: a python -c "..." block inside a workflow must use single quotes; test the collect step. Cut-open models: never two faces on the same plane (move the front part 0.02-0.05 forward). Pillow with Hebrew: draw characters in visual order and look at the text before sending.

- props.sst(x, a, b): a and b are the two END POINTS, not start + duration (sm is start + duration).

- 30.12: two film runs back to back: the second one takes all 20 machines and the first one's collect job waits an hour. film.yml now uses max-parallel 18, so collect always has a machine.

- 30.12: max-parallel 18 with 20 jobs = the last 2 jobs only start after the first wave, doubling the time. Matrix must be 18 jobs (0-17) and /18.

- 30.12: opening title was cut at the sides in English. Always look at frame 0.7 s in BOTH languages; max title width 900 px.
- vidIQ: scheduling a YouTube video also needs a free slot on the day you press publish. After the 3 are used, publish the draft after 10:00 next day.
- מרנדרים ב-GitHub: אין ffmpeg בשרתים. קוד הרינדור קורא רק wav. ירוק בעבודה לא מוכיח שנוצרו פריימים (|| true מסתיר שגיאות).
- 31.12 (לוי): רינדור מלא של סרטון עד שעה, לכל היותר שעה וחצי. שער לפני רינדור: למדוד את הפריים הכבד על מכונה; 15 תמונות לשנייה, 40 שניות = 600 פריימים / 20 מכונות = 30 למכונה, לכן פריים עד 2 דקות. אם לא, להוריד רזולוציה/דגימות/לפשט לפני ההרצה. תמיד סרטון אחד מרנדר בכל פס.

## Plane sample (31.12)
- 15→30 fps by averaging neighbour frames ghosts every moving edge: hold frames instead, or render 30.
- 31.12: לוי רוצה לראות כל פרוסה מתקלפת (כמו במקור), לא 4 חלקים מפוצלים; ומעברים בלי סאונד בכל שוט. בפריסה: אנשים וחפצים קטנים נשארים שלמים, ופני חתך של גופים סגורים נסגרים.
- 31.12 13:30 (לוי): שני פסים = שני סרטונים שונים. כל פס (20 מכונות) מרנדר סרטון אחד שלם. לא לפצל סרטון אחד בין שני הפסים.
- 31.12 13:52: remote-film.yml מריץ את הסרטון 3 פעמים (ניסיונות חוזרים). כל film.py חייב לדלג על פריימים שכבר קיימים, אחרת פס ב עובד פי 3. במטוס זה עלה שעתיים. אם מכונה לא מסיימת אחרי 1.5x מהזמן של פס א: לבדוק מיד.

- 31.12 (לוי): משחת השיניים הייתה איטית. כל שנייה משהו חדש קורה (נופל, נלחץ, ניתז, מסתובב), המצלמה זזה תמיד, שוט חדש כל 2 עד 4 שניות (tpaste/film2.py: take, bounce, wob, pump, Drops, לשימוש חוזר).
- 31.12 (לוי): רינדור מלא עד שעה. 864 רוחב, 14 דגימות, שני הפסים. כשמבקשים תיקון מרנדרים מיד, לא מחכים לאישור.

- 31.12 (לוי), סאונד: צליל רק כשרואים על המסך משהו שעושה אותו, בדיוק באותו פריים. שום צליל 'סתם'. כשמחליפים אנימציה כותבים את הפסקול מחדש, לא מלבישים על הישן. משתמשים בספרייה של הקלטות אמיתיות (sfxlib/cc0, ומחפשים עוד עם workflow sfx-find, רק CC0), לא ב-ElevenLabs. דוגמה: tpaste/sound.py (clip, bed, flow, hit). לצייר גרף של האפקטים מול השוטים ולבדוק שאין צליל בלי אירוע.

## חוק קצב וסאונד (לוי 31.12 18:37, גובר על כל כלל קצב קודם)
- שוט חדש כל 2 עד 4 שניות (לוי 18:38). מקום חדש בערך כל 5 עד 10 שניות. בכל שנייה מתחילה פעולה. מצלמה אף פעם לא נחה.
- צליל לכל דבר שקורה על המסך (מחוג זז, מים נשפכים), בדיוק באותו פריים. אין צליל בלי אירוע.
- מקור: sfxlib, workflow sfx-find (CC0) או סינתזה בקוד. לא ElevenLabs לאפקטים.
- דוגמה מלאה: tpaste/film2.py + tpaste/sound.py.

- 31.12 20:39 (לוי, נאמר כמה פעמים): **כל פס מרנדר סרטון אחר, תמיד שני סרטונים שונים במקביל.** לא לשים סרטון אחד על שני הפסים (טעיתי עם הגולות), אלא אם לוי ביקש. רינדור של סרטון שלם: עד שעה, לכל היותר שעה וחצי. יותר מזה = משהו לא נכון: למדוד פריים כבד על מכונה לפני, ולהקטין. סצנות תאורה פנימית (תנור) היו האיטיות: 70 דקות.
- 31.12: אף פעם לא להריץ הרכבת סרטון בפקודה עם מגבלת זמן: שלוש הרכבות במקביל נקטעו באמצע ויצאו קבצים קטועים (43 מתוך 55 שניות). להריץ ברקע, אחת אחרי השנייה, ולבדוק אורך עם ffprobe לפני שליחה.
- 31.12: אחרי איסוף פריימים לסרוק קפיצות בין פריימים סמוכים (446-457 בגולות יצאו בלי קירות).

- 31.12 21:45: אצבעות וגלידה חרגו מהשעה (כ-1:35). 864 רוחב, 14 דגימות = 185 שניות לפריים במחשב שלי (2 ליבות) בסצנות מים, זכוכית ועור; הבנייה עצמה רק 2-6 שניות. בסרטון של 42-45 שניות (1,300 פריימים) על 18-20 מכונות זה יותר משעה. לפני שליחה: למדוד פריים כבד ב-864 אצלי, לחלק ב-2.3, להכפיל במספר הפריימים למכונה. אם יוצא מעל 50 דקות: smp 8 (עם ניקוי הרעש).

- 31.12: לפני רינדור מלא לבדוק 3 נקודות בזמן בכל שוט שיש בו חפץ שנכנס לפריים (הפטיש ב-z4 היה מחוץ לתמונה, החוקר הסתכל לצד הלא נכון). dafm: הראש בתנוחת הבסיס מסובב, להוסיף neck_01 +18 ו-head +22.

- **31.12 (לילה):** הזרימה `film.yml` (פס א) לא הורידה את ספריית האנשים `dandruff-people`, ולכן סצנות עם אנשים נפלו בשקט (0 פריימים, ובכל זאת "הצלחה"). תוקן. כלל: 5 דקות אחרי כל שליחה לבדוק ביומן של חלק אחד שמתרנדרים פריימים, ולא להסתמך על הסימון הירוק.
- **31.12:** 14 דגימות על סצנות עור, מים וזכוכית לקחו יותר משעתיים. ברירת המחדל מעכשיו: 9 דגימות, thr .06.

- **1.1:** בתוך הפה: אור רך ליד המצלמה, לא באמצע הפה (הלשון עוברת דרכו והאור קופץ). הגלידה בצבע בהיר, אחרת נראית כמו בשר.
- **1.1:** קצה הקיר הירוק נראה למעלה כשהמצלמה רחוקה: לבדוק את 15% העליונים של כל סצנה בסט השולחן לפני רינדור.
- **1.1:** יד או שמיכה שעוברת דרך המצלמה = פריימים שחורים. בכל סצנה לבדוק גם את הפריים הראשון, ובסוף לסרוק פריימים כהים.

- **1.1 (לוי):** כשמשהו קורה בתוך הגוף (שריר נתפס), להראות את כל האיבר מהצד, תנועה אחת גדולה ופתאומית על המילה, שינוי צבע לאדום, ותוצאה שרואים בחוץ (כף הרגל נמשכת). לא תקריב של גוש שמתנפח.
- **1.1:** לפני שנותנים לו שעה, לבדוק מה השעה עכשיו.

- **1.1 (לוי):** לא לרנדר ולא לתזמן סרטון שבראש התסריט שלו כתוב "ממתין לאישור". קודם לשלוח לו את התסריט בצ'אט, לקבל אישור על התסריט הזה בשמו, ולעדכן את הכותרת. אישור כללי לא מספיק.

- **תהליך קבוע (לוי 1.1):** תסריט בצ'אט, אישור בשם, סרטון, שליחה בצ'אט, אישור, ורק אז העלאה. כשמבקש "את הכול", לשלוח את כל הקבצים ואת כל התסריטים, כל סרטון בכרטיס נפרד.
- 2.1.2027 (כיפת ברזל): סרטון שלם מתסריט לדוגמית מלאה ב-35 דקות: מנוע סצנות קטן וחדש, בדיקת תמונות מוקטנות לכל הסצנות בבת אחת, רינדור 432 בשני הקווים (חצי לכל קו), עריכה מקומית. מילות הקריינות עם הזמנים מגיעות כבר מתשובת ההקלטה, לא צריך תמלול נפרד.
- בזמן מלחמה: בלי צליל אזעקה, בלי מיקומים ונפגעים, ולא לשלוח אנשים החוצה.
