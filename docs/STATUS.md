**Channel name: the.dan.studio** (since 12.12.2026; was "מחוץ לקופסה"). Narration: EILAI - FRIENDLY, model eleven_v4, always.
> העלאות: לקרוא קודם docs/UPLOADS.md (גובר על כל מה שכתוב כאן).

# STATUS — videos in this repo (bunker3d)

Updated: 2026-12-11 (chat "monkey"). Each chat updates only its own section and never deletes another chat's lines.

## Sewing machine — FINISHED
- Delivered `sewing_machine_final_v3.mp4` with the long follow card (version 3 "marker"). Stays as it is.

## Five monkeys and the ladder ("המרה") — DELIVERED, waiting for Levi's verdict
- Full film `monkeys_full.mp4`, 58.0 s, 1080x1920, 30 fps, -17.2 LUFS. Code: `monkey/mfilm.py`, `monkey/mshot.py`, workflow `monkey-full`, result branch `monkey-full`.
- Levi has not yet judged: fur stability in motion, narration and SFX by ear.
- Known flaws, not fixed: bananas look like balloons; messy top-down shot at 50-54 s; rendered at 60 % and upscaled.
- Not yet given to him for this film: platform descriptions + pinned comment (give them when he approves).

## Scientist doll (channel human character) — IN PROGRESS, look not approved
- Last version: v17 (commit "doll v17"). Stills on branches `doll17-still-30/34/35`; last walk clip is v14 on branch `doll-walk10`.
- Levi's last instruction: stills only (no video), keep improving in a loop.
- Next steps, in order:
  1. Thin horizontal line at the knee and under the crotch (border between leg parts). Proposed: one continuous leg from hip to ankle; risk: cloth may slide a little on the leg while walking. Not approved yet.
  2. Yoke stitch on one side runs under the belt.
  3. Hand is hidden behind the clipboard (one grip attempt failed and was reverted).
  4. Scene 32 (valve): doll small in frame, hair renders brown under the lamp.
  5. Bananas in the room (shared with the monkey film).
- After approval: write the final doll recipe into the skill (section 11R holds the rounds so far) and use the doll as the channel scientist.

## Other videos (from other chats — status not known in this chat)
- Popcorn ("why only popcorn pops"): script chosen 11.12.2026. Bread mould, maglev: see their own chats.

## Popcorn ("why only popcorn pops") — LINE A (this account only), stills round 1 sent 11.12.2026
- Code popcorn/pfilm.py (scenes 1-9), workflow popcorn-still (inputs scenes/res/smp) -> branch popcorn-stills; partial results via collect-stills (pattern pst-*) -> popcorn-stills-a.
- Narration: 2 takes popcorn/voice1.mp3, voice2.mp3 (84.3 s / 86.0 s, 9.8 s of pauses). Too long for the <=60 s rule -> asked Levi: shorten text (proposed ~110 words) or keep.
- Waiting on Levi: stills verdict + narration length decision.

## Line timing log (minutes) — fill per video
| Video | Script | Stills build | Stills render | Narration | Sample | Full render | Approval wait |
|---|---|---|---|---|---|---|---|
| Popcorn (A) | done earlier | ~55 + ~90 (21 animated shots, 3 self-review rounds) | r1 5-20, r2/r3 ~4 each (21 in parallel) | 1 (short take, 334 credits) | 25 render + 1 compose | 44 + 66 re-render (484 frames lost, see LESSONS) + 1 compose | none (self-approved, Shabbat trial) |

## Process rules (Levi, 11.12.2026, both lines)
- Two lines: A renders only on levimtrenk-jpg/bunker3d, B only on jss123www-sys/film2. Each line always has one video in the ladder; while a full render runs, start the next idea/script.
- Scripts in batches: line A takes ideas 1,3,5,7.. of the ranked list, line B 2,4,6..; a batch doc of full scripts goes to Levi for approval at once.
- Narration right after a script is approved, in parallel with stills. ONE take only from the final text (~800-1,000 credits per video max); fix a word by spelling for the voice (like "תאקבו"), regenerate only the broken sentence; reuse the standard follow line audio (common/follow_line.mp3).
- Script length: EILAI reads ~2.0 words/s (popcorn: ~170 words -> 84 s). For <=60 s write <=110 words.
- Object library in lib/README.md: reuse and always upgrade.
- After each stage: review and fix myself, then send to Levi; he approves or gives fixes.
- Accounts: bunker3d is PUBLIC -> free unlimited Actions minutes, 20 jobs at once. ElevenLabs creator plan 121,424 credits/month (~118k left on 11.12).

## Popcorn — DELIVERED 11.12.2026 (self-approved trial during Shabbat, nothing uploaded)
- Final: /mnt/project-files/popcorn/popcorn_final.mp4 — 59.7 s, 1080x1920, 30 fps, -16.3 LUFS, peak -1.9 dBTP. Rendered at 60 % (648x1152) and upscaled.
- Code: popcorn/pfilm.py (21 shot ids), ptime.py -> edit.json, pshot.py, pcompose.py (captions per-shot height), workflow popcorn-film (gl + prev_run for re-renders). Frames: runs 48814526598 + 48823279733, branch popcorn-full2.
- Texts for platforms + pinned comment: /mnt/project-files/popcorn/publish_texts.md
- Waiting on Levi: verdict on the video; whether lines may self-approve from now on.

## Popcorn v2 — DELIVERED 11.12.2026 23:00 UTC (coordinator asked for v2 during Shabbat; v1 kept untouched)
- File: /mnt/project-files/popcorn/פופקורן v2.mp4 — 59.7 s, 1080x1920, 30 fps, rendered at FULL resolution (res 100, 32 samples), -16.3 LUFS, -1.9 dBTP. Same voice/captions/edit as v1.
- Changes vs v1: full-res render; macro-real cut face (thick visible hull with tangential fibres, aleurone line, glassy endosperm with radial cells, chalky core, germ with embryo axis, clear water bead); real kernel shapes and 6 colours packed in rows on the 6,700-year cob; bigger ordinary kernel in the hook kept in frame; see-through blue flames; wispier steam.
- Frames: run 48844199842 (f1457ad, branch popcorn-v2) + re-render of 27 cut-face shards run 48881128478 (a25098e, branch popcorn-v2b). Full render ~3 h 20 m on 20 runners + 1 h re-render.
- Comparison image: /mnt/project-files/popcorn/פופקורן - השוואה v1 מול v2.jpg
- Recommendation in report: v2. Remaining weak points: water bead reads less blue than v1, cob kernels still slightly bead-like at the closest shot.

## Fuel nozzle (line A) — 12.12.2026
- Final: 44.4 s, 1080x1920 30 fps, -16.5 LUFS, peak -1.9 dB. fuel-film run 49025572500 (67 shards, res 60 smp 32, ~70 min) -> branch fuel-full -> fcompose.py. Not uploaded.
- Look: real OPW-style nozzle with black hand insulator, nozzle in a real car (blue rear quarter) that turns x-ray in the hook; petrol runs down the filler pipe into the tank and climbs back; cut-away nozzle shots stay in the car with a dutch tilt.
- Next: fingerprint sensor script (in /mnt/project-files/fingerprint), waiting for Levi's OK before narration.

## 13.12.2026 fingerprint (line A)
- Full video done (fp-film run 49054114613, res 60 smp 32, 1h26m): /mnt/project-files/fingerprint/טביעת אצבע - סרטון סופי.mp4, 61.98 s, -16.2 LUFS. Texts + pinned comment in טביעת אצבע - טקסטים לפרסום.md. Not uploaded.
- Pipeline: fingerprint/fptime.py (edit plan), fpshot.py, fpcompose.py (CAPYS env for caption height per shot), .github/workflows/fp-film.yml, fp-still.yml.
- Next for line A per the topic order: speaker build (parked v3 script), only after Levi says go.

## 14-15.12.2026 hummus + fold (line A) — PAUSED 15.12 16:35 Israel (Levi needs this server free for an ad)
- Hummus DONE: /mnt/project-files/hummus/בונים חומוס מאפס - סרטון מלא.mp4 (58.5 s, -16.3 LUFS, -1.9 dBTP), שער.jpg, texts "חומוס - טקסטים לפרסום.md". Frames: hummus-film run 49413028595 + 49409766678 -> branch hummus-final; compose hummus/hcompose.py. Not uploaded by this line.
- Lighting rule + gate: hummus/hfilm.py studio_rig() + lightcheck() (LCHK=strict to make fatal). Lessons in docs/LESSONS.md.
- Fold (paper folded 42 times reaches the Moon) NOT STARTED in the cloud: fold/ffilm.py has a first local build of 10 scenes (desk fold, notebook, mug, mannequin, city, desert tower, space station + astronaut, Moon, Sun, galaxies). Known fixes: S1 fold geometry, S5 window shader check, S8 Moon column, S10 galaxies, space-scene lighting fails lightcheck (S9 backlit, S10 front). Waiting for the final Hebrew script from research (/mnt/project-files/research, paper-fold final file; draft in ויראלי-להעתקה-15.12.md).
- To resume: read this block + .task-notes working-notes; no workflow runs are in progress; do nothing on line A until Levi says the server is free.

## 15.12 16:50 Israel: fold paused again (line A must stay free for Levi's ad)
- Levi briefly resumed (16:39), then paused again (16:46): channel videos run only on line B now. Start nothing on line A until he/coordinator says.
- Done locally (no renders dispatched): narration fold/voice_v1.mp3 (26.3 s, EILAI eleven_v4, one take, fetched by fetch-voice), fold/words.json (alignment timings), sil.json, ftime.py (29.9 s, 448 frames, follow card after "בעולם." raw 10.36), fshot.py, costs.json, labels.json (14/23/42/103 counters + 384,000 ק"מ).
- fold/ffilm.py scenes rewritten to the final script (research/קיפול-דף-סופי.md): 1/3/4 sheet folds over blue blueprint grid, 2 mannequin + 1.64 m column, 6 Y-tower 828 m + 839 m column + clouds, 7 up the strip above Earth + ISS, 8 strip touches Moon from below + floating astronaut + dust, 9 Jupiter + Saturn fly-by, 10 nebula + galaxies. All build OK; lightcheck OK except nebula spheres flagged "no shadow" (volume, harmless: rename to galaxyneb objects).
- Workflows ready: fold-still.yml, fold-film.yml. Still to write: fold/fcompose.py (copy hcompose: hook "דף נייר אחד / עד הירח?", KEY words, SFX).
- Resume: dispatch fold-still (scenes 1,2,3,4,6:0.3,6:0.9,7,8,9:0.25,9:0.75,10; res60 smp20) + fold-film g0 0 g1 14 branch fold-sample, self-check, send script+stills+sample together.

## 17.12 05:45 Israel: fold + sea + cancer ready for Levi's approval (line A resumed at 05:00)
- Fold: stills /mnt/project-files/fold/סטילס (11 + sheet), sample "קיפול דף - דוגמה 10 שניות.mp4" (fold-sample run 49964358533 + fold-sample2 run 49965985638 for shards 11-14). Real man from humans lib in S2 (workflows fetch branch humans-lib). Full video 29.9 s = 448 frames, shards 0..44. Full render on approval: fold-film g0 0 g1 44 res60 smp20 branch fold-final (can reuse nothing: sample S6/S7/S8/S10 changed after shards). Then fcompose full + cover + texts.
- Sea: sea/sfilm.py diorama world (terrain+river+lake+palms+jungle) + close sets; voice sea/voice_v1.mp3 (67 s raw, TEMPO 1.15 -> 62.2 s, 933 frames); stills /mnt/project-files/sea/סטילס; sample "למה הים מלוח - דוגמה 10 שניות.mp4" (sea-film run 49967911539). Known weak: toy-like palms, steam reads as streaks, river quads visible.
- Cancer: script v3 for approval at /mnt/project-files/cancer/סרטן - תסריט לאישור.md (no line work yet).
- STT checked for both voices (scribe text matches script).

## Eraser short (chat handover 29.12, main Claude chat)
- Stills fixed (s1b surface following, page under tear, liquid ink); latest branches eraser-stills-c (all) and -f (s1b,s5), -e (s6). Waiting for Levi approval before the 10 s sample. No full render without it.

## Uploads 29.12 (main Claude chat, 05:06)
Buffer, Israel time: handshakes IG Trial 10:00 + TikTok 10:00, IG reel 11:30. Flamingo IG Trial + TikTok 17:00, IG reel 18:30.
Fixed: regular reel had been scheduled before the Trial on both. No YouTube post for either yet.
Levi: quality low, motion not smooth (frames rendered at 15fps and blended to 30) - discuss after 13:00, before new renders.
YouTube (Buffer, max 1/day): handshakes 30.12 10:00, flamingo 31.12 10:00. vidIQ is connected only to the English channel.

## 29.12 14:05 - main chat took over all video work (Levi approved)
- New rule: every video goes to YouTube at the same time as Instagram + TikTok. Buffer YT limit 1/day -> asked Levi to connect the Hebrew channel to vidIQ.
- Eraser: sound clip fix in eraser/sound.py; 10 s sample (15 fps blended) sent to Levi, waiting.
- Pizza: scenes render true 30 fps (no STEP in pizza.yml). Full render waits for Levi's yes. 30.12 IG/TikTok queue still empty.

## 29.12 14:40 - upload rule (Levi)
- Exactly 3 regular uploads every day, never fewer. Each video goes to all networks at the same time. Trial Reels are optional, do not count, do not list them to him.
- Hebrew YouTube (UCZr9EVfzP99GC_5c8pw_9bg) uploads through Metricool brand 8772227 (no new connection needed). IG/TikTok through Buffer. Buffer YouTube posts for letters/flamingo moved to drafts (avoid duplicates).
- 29.12: letters (YT 14:50), flamingo 17:00, fridge40 20:00.
- 30.12 needs 3 approved videos (pizza, eraser, desal candidates).

## 29.12 15:00 - fridge40 pulled, keep improving it (Levi)
- Fridge NOT uploaded today: Buffer 6b33a937fca14a42e2eae867 / 6b33a93808b98c8bb3fdef0b and Metricool uuid 3782328472112480384 are drafts. 20:00 slot = pizza (Levi chose), needs his OK on the finished video.
- Fix list: f12 "pump doesn't stop" shows a socket-like object, not the pump; f14/f15 schnitzel through the face, hand not holding; black squares on cabinet (0:25); floating object left edge (0:09); pump floating + black hole (0:18); schnitzels look like sponge, flat green smell lines; fridge-shaped cabinet at 0:04 spoils the reveal (ask before changing); ice and foam look flat.
- Stills to Levi before any render.

## 29.12 - Levi's fridge v3 brief
- Foam: a real person comes with a foam spray can and sprays into the wall; foam must look like real expanding foam.
- Many different shots and scenes, strong opening, smooth constant motion, angles, lots of detail, real shadows/realism (level of the pen video).
- X-ray / opened-from-behind view: whole pipe system through the fridge, gas moving, clear and tangible.
- The "gas goes in" moment was a corner of the cabinet with a strange object entering: unreadable. Every step must be obvious (whole context first, then close-up).

## 29.12 16:30 fridge v3
- fridge40/shots3.py: v03 hammer, v04 ice, v05b pipe bending, v05 see-through loop, v07 compressor, v08 frost spray, v09 warm air, v10 foam can, v11 frost pile, v12 thermostat, v13 door reveal. Local stills: `FAST=1 python3 film.py OUT 270 8 0/1 "v03@.45" still` (one scene per run; heap f01 runs out of memory locally).
- Stills sheet sent to Levi (13 scenes), awaiting his notes. Scenes 1-2 still old (f01/f02); f02 green marks need replacing.
- Pizza composed (36s), awaiting Levi's OK for 20:00.

## 29.12 17:10 Hebrew YouTube route broken
- Letters YouTube 14:50 (Metricool 491996141) FAILED: "Metricool account limit". Buffer automatic YouTube publish refused (Free plan). vidIQ: only English YouTube connected; sent Levi a fresh connect link for the Hebrew channel.
- Flamingo YouTube (Metricool 491995974) PUBLISHING at 17:07 - verify. Pizza YouTube route depends on the above.

## 29.12 17:35
- Eraser full composed (eraser_he.mp4, 32.8s), sent to Levi for approval (follow pop moved below captions).
- Flamingo 17:00: IG HE+EN + TikTok sent; Hebrew YouTube FAILED (Metricool limit), same as letters. Both wait for Hebrew YT in vidIQ.

## 29.12 18:00
- Eraser approved by Levi for 29.12 20:00: Buffer IG 6b33d76f131484acae096514, TikTok 6b33d7718c7ad6599fd1f297. Pizza moved to 30.12.
- Jar (clay pot, 54s) composed from jar-frames-full-* + p16 (compose.py), jar_he.mp4 sent for approval. Same theme as fridge40 (ends on a fridge) - not both on the same day.
- Ascent end clips (4 files, from Duet folder, not visible here): Levi mentioned adding; needs the files + trigger word.

## 29.12 18:01 - jar CANCELLED for good (Levi)
- "The jar (כד במדבר): cancel completely, never make/upload it. It was meant to be the fridge video and we upgraded it (fridge40)." Do not propose it again, HE or EN (jar/, jar-frames-* stay only as history).
- 30.12: pizza + fridge v3 (when ready) + one more (proposed: desal).

## 29.12 18:57 — desal 10s sample sent, waiting approval
- Output desal_sample_he.mp4 (12.2s, d01-d03 with fixed water drops). Open: drops read as sweat, but extra water really leaves via urine; fix before full render.
- Full render needs d04-d10 retimed to word times.
- Buffer refuses new automatic YouTube posts on Free plan (checked 29.12).

## 29.12 19:55 — Ascent end clips rules (Levi) + line B
- TikTok: only the two "מחכה לכם קישור בפרופיל" clips. Hebrew Instagram only: the two "תגיבו אסנט" clips. When appending, remind Levi to verify it was done right.
- Voice source: ElevenLabs flow "ascent-cta" (waWvWZe74NJI0iFYAQ9t). Recorded comment clips say "תגיבו רוצה ... אשלח לכם את האפליקציה" (NOT אסנט) — asked him to approve re-record; video files not here (asked him to attach).
- Line B (film2) was idle, not broken. Now renders line A shots too: film2 workflow remote-desal.yml.

## 29.12 20:28 — Ascent end cards rebuilt
- ascent/endcard.py BG_VIDEO smart|scroll comment|link OUT [APPEND]. Levi keeps the word "רוצה" (not sure yet about the name Ascent).
- TikTok: link cards only. Hebrew Instagram: comment cards only. Remind Levi to verify. Needs a working link before upload.
- 29.12 20:36 Levi chose only the "smart" pair: ascent smart comment -> Hebrew Instagram, smart link -> TikTok. The "scroll" pair is not used.
- 29.12 21:00 desal full video composed (54.1s, -14 LUFS), sent to Levi. Waiting for upload approval. Frames: fa/fb + fc (d05 re-render, wheel fix) + d01/d03 from sample.

## 29.12 ~21:40 — island video (replaces rejected desal)
Script approved (12 lines, stranded on an island; sand filter fails, then boil). Code island/scene.py (shots a-d), workflow island.yml (inputs tag; branches island-TAG-a..d). Friend character "pal" added to humans-lib.
Sent 4 key stills, waiting for Levi. Still open: other 8 shots, wet clothes, footprints, motion, sharper faces, wave edge, voice.

## 29.12 ~23:50 - two lines running again (Levi)
- Desalination/island: bottom of the list. docs/scripts/poop_he.md = approved script, waits in the queue.
- Line A: fridge v4 = fridge40/film4.py + times4.py + shots4.py (look pass over shots3), workflow fridge4.yml, branches fr4-frames-TAG-N. 18 stills sent, waiting for OK -> 10 s sample. Known: hand behind the foam can (14), pump gas turquoise (9), compose.py still needs the times4 cut list.
- Line B: Levi picked the reel DhRj4aaMAbQ (history of saying hello to computers). Script in docs/scripts/hello_he.md, waiting for OK. Own visuals, no Mac/iPhone look, no copied characters.
- Ideas list lives in the control-board artifact DB (collection ideas).

## 30.12 ~01:15
- Fridge v4: 10 s sample sent (fridge_sample.mp4; compose4.py/sound4.py/times4.py). Waiting for OK -> full: fridge4.yml res 1080 smp 16, split lines A+B.
- Achoo (line B): script approved docs/scripts/achoo_he.md; achoo/scene.py = close-up (blast|pre), stills via film2 workflow remote-still.yml -> branches still-TAG-VARIANT. Blast at 1080/64 is slow (>15 min a frame): must be made much cheaper before animating. tousle() = new real hair, reuse for every kid.
- Dan clip: skateboard + spraying the channel name; model not started, reference dan/ref_profile.jpg.
- Pizza: finished, sent, waiting for his OK to upload 30.12.

## 30.12 02:05: two full films rendering at the same time
- Fridge: line A, fridge4.yml tag full1 (started 01:18), 1207 frames -> `fridge40/compose4.py`.
- Sneeze ("achoo"): line B, film2 remote-film.yml tag full1 (started 02:01, res 900, smp 14), 1237 frames on branches rf-full1-0..19 -> `python3 achoo/compose.py FRAMES OUT.mp4`. Code: achoo/{base,anatomy,film,shots_a,b,c,sound,compose,times}.py. 15 shots, 41.2 s. A 360 px motion check of the whole film ran first (13 min).
- Reusable: achoo/anatomy.py = glass head, brain, nerves, throat, lungs (XHead, b08, b09); shots_b.py = Spray (sneeze drops), sundisc, skin_cu; shots_c.py = car drive with real motion blur.
- Neither film goes up without Levi's yes. Next: Dan 3D model + skateboard clip.

## 30.12 03:55 — end cards rule (Levi)
- From now: "comment רוצה" card ONLY on Hebrew Instagram, "link in profile" card ONLY on TikTok. Never on YouTube, English YouTube or English Instagram.
- Append: python3 ascent/endcard.py VIDEO smart comment|link OUT append
- Pizza 30.12 10:00 posts updated with the two versions (IG asset 6b34638be91b07b2f62e61df, TikTok 6b3463e8e91b07b2f62e627a).
- Open: Levi must have a working link in TikTok profile and reply to "רוצה" comments with a link.
- Levi wakes ~13:00; fridge + achoo wait for his approval.

## 30.12 04:05 — ONE call to action per video (Levi)
- Hebrew Instagram: "comment רוצה" card. TikTok: "link in profile" card. Both WITHOUT the "תעקבו" follow segment.
- YouTube and English versions: "תעקבו"/follow only, no comment/link card. Never both.
- achoo: follow card is mid-video (CIN 22.02) — IG/TikTok versions need it removed (cut video+voice) before appending the card; keep it for YouTube.
- Pizza 10:00 posts updated without follow: IG 6b3466662a84d7a2711e16d1, TikTok 6b34667018d990040cb312f9.
- Fridge: Levi reviews it tomorrow.

## 30.12 04:12 — achoo scheduled (Levi approved 04:06)
- 18:00 today: IG Hebrew (post 6b34689457756705bf8c914a, comment card) + TikTok (6b34689557756705bf8c93f4, link card), no follow segment.
- Hebrew YouTube NOT connected (vidIQ list shows only the English channel @thedanstudio.animation) -> achoo_full.mp4 (with follow card) must go to Hebrew YouTube manually/after connecting. Do not post to the English channel.
- Rule: 3 uploads/day: pizza 10:00 + achoo 18:00 + one more TBD (fridge is for tomorrow).

## 30.12 04:20 — fridge scheduled today 17:00 (Levi: "המקרר להיום")
- IG Hebrew 6b346a47f825697b228c34aa (comment card), TikTok 6b346a48ee76f8b08e41f942 (link card). Today: pizza 10:00, fridge 17:00, achoo 18:00 = 3 uploads. Hebrew YouTube still not connected.

## 30.12 04:30 — Hebrew YouTube = manual by Levi
- Hebrew YouTube is connected to Buffer but Buffer Free refuses auto-publish. Levi uploads by himself. At ~14:00 he will write; then send him the files for Hebrew YouTube WITH follow card: pizza_he.mp4, achoo_full.mp4, fridge_full.mp4 (fridge has no follow card), plus a title + description for each, in one message.

## 30.12 04:36 — TikTok: NO link-in-profile card until Levi says otherwise
- All 3 TikTok posts today (pizza 10:00, fridge 17:00, achoo 18:00) replaced with plain versions: no link card, no follow segment (pizza_tiktok_plain, fridge_tiktok_plain, achoo_tiktok_plain in outputs). Instagram Hebrew keeps the comment card. When Levi says, restore link cards (ascent/endcard.py ... smart link).

## 30.12 13:25 publishing state (READ BEFORE ANY UPLOAD)
- Metricool: "account limit" again (pizza IG 13:17 failed). NEVER use Metricool as fallback; fridge 493904702 and achoo 493904793 there will fail too.
- Hebrew Instagram in Buffer is DISCONNECTED (since before 10:00). English Instagram (the.dan.studio_) in vidIQ is disconnected too. Both need Levi to reconnect.
- Buffer IG posts for fridge+achoo were deleted; recreate after reconnect with assets 6b346a38e91b07b2f62e6c04 (17:00), 6b346756e91b07b2f62e67c4 (18:00), pizza 6b3466662a84d7a2711e16d1 (now), and remove the Metricool copies.
- Every upload also needs an English version (rule). Missed for 30.12. pizza EN: EN=1 pizza/compose.py works.

## 30.12 13:35 (replaces 13:25)
- Buffer IG reconnected. Pizza IG is UP: instagram.com/reel/DhkjVIogLgK/. Buffer IG scheduled: fridge 6b34eb68897ea29066758a9a 17:00, achoo 6b34eb6b0ddb17bb3ed189f2 18:00. TikTok unchanged. Metricool copies of both are drafts (will not post).
- Levi: NO manual uploads at all, everything automatic. Hebrew YouTube -> connect to vidIQ (link sent); English IG -> reconnect in vidIQ (link sent).
- Pizza EN: vidIQ draft a68302ef-b729-463a-b0c3-14e697dca02f rev fc724fe0, English YouTube, waits for his yes. Fridge/achoo EN not built yet.

- English Instagram the.dan.studio_ (30303217755929716) reconnected in vidIQ 13:37. Pizza EN IG draft 6a01ff3f-3c79-4e5a-90ee-9aa2d9279030 rev cfda85c3, waits for yes. Hebrew YouTube still not in vidIQ.
- fridge/achoo EN: need an English take of the CURRENT narration (fridge40/en is the old 30 s script), then compose with EN=1.

## 30.12 14:05 (newest, overrides above)
- vidIQ Free: 3 YouTube uploads/day for Hebrew+English TOGETHER, reset 10:00 Israel. Only ONE YouTube channel connected at a time (now Hebrew UCZr9EVfzP99GC_5c8pw_9bg; English replaced). Used up today: pizza EN, fridge HE, achoo HE.
- Fridge + achoo on Hebrew YouTube are handled by Duet today. Do NOT upload them.
- YouTube files = follow-card version, never the Instagram file with the comment card.
- Hebrew IG + TikTok stay in Buffer. English IG in vidIQ: fridge 17:00 (post 00767146), achoo 18:00 (post 02426f1b) scheduled. Pizza EN live: youtube vfRIf2SdUPI, instagram DhkkQL6OMnD.
- NOT on YouTube yet: pizza HE (pizza_he.mp4), fridge EN (fridge_en.mp4), achoo EN (achoo_en.mp4). Earliest 31.12 10:00.

## 30.12 15:00 videos for 31.12
- Proposed: stapler + toothpaste stripes (docs/scripts/stapler_he.md, toothpaste_he.md). Waiting for approval, then stills. Next two candidates: pyramids (list; 31.3M short), red milk cow (71.3M reel).
- Desalination: not making it for now (Levi 30.12). vidIQ paid credits are used up; uploads still free.

- 30.12 14:55 Levi approved both scripts (stapler, toothpaste). YouTube HE 31.12: stapler, toothpaste, pizza; backlog later.

- 30.12 Levi: red-milk cow NOT now (same idea as the flamingo), maybe in a week. Next pair: pyramids + another idea.

## 30.12 15:35 stapler + toothpaste stills sent to Levi
- Code stapler/film.py, tpaste/film.py (shared base pizza/). One workflow for every film: film.yml (dir, still, only, tag; branches DIR-TAG). Voices recorded, words.json ready. Stills branches: stapler-stills-a/b, tpaste-stills-a/b. NEXT after his OK: compose + sound + 10 s sample, then full.

## 30.12 16:30 stapler: stills OK by Levi, 10 s sample sent (branch stapler-sample, frames 0-306 smp 20; compose.py + sound.py work). a01 page now slides from .45 s, a11 wider: re-render in the full film.
- toothpaste: rebuilt after references (US2789731 text: grooves 11 lead to holes 12 near the opening, cup 14; galaxus.ch diagram + cut tube photo): screw thread, foil liner, knurled crimp, wet paste, filling nozzle, patent sheet with fig 1+2. Stills branch tpaste-stills-c.
- Levi 16:17: does not want browser permission prompts. References only through WebSearch / Firecrawl, never the cloud browser for pictures.

## 30.12 17:32 both 10 s samples sent to Levi (stapler, toothpaste). Waiting for ONE OK for both full films. Frames: branches stapler-sample (a01 changed since), tpaste-sample (0-71) + tpaste-sample2 (72-306, 864 px). Speed on runners: about 50 s a frame at 864 px / 16 smp, so a full film (1350 frames, 20 machines) is about 60 min; render stapler first.

## 30.12 18:05 Levi OK (17:46) for both FULL films
- stapler: frames = stapler-sample (0-306) + stapler-full-a (a01, new) + stapler-full-b (307+). toothpaste: tpaste-sample (0-71) + tpaste-full-b (72+), queued after it.
- English: common/voice_en.py DIR, retime.py, EN=1 compose.py; all ready for both.
- Fridge 17:00 is up: IG HE, TikTok, IG EN. Next: assemble, press, send; then ONE upload approval per film for 31.12.

## 30.12 19:10 Instagram images (new kind of deliverable)
- carousel/: film.py (studio paper, pizza set p0-p6, s2), space.py (space set c0-c6, h1 history), page.py (Hebrew text over the pictures by Chrome). 7 slides 1080x1350 + stories 1080x1920. Sent to Levi. Pizza set is a spare (pizza video went up 30.12). About 5 min an image at 1080 / 40 samples on the sandbox.
- Topic rule: never a topic we already made a video about (he said so about pizza). Last slide: roza + the app.

## 30.12 19:57 stapler HE full sent to Levi (27 MB). Scene a11 (frames 931-1081) re-rendering: branch stapler-full-c; then rebuild HE + EN. Toothpaste: tpaste-full-b running (18 machines), expected ~21:00. All stapler frames in /tmp/stf.

## 30.12 21:53 stapler FINAL in 4 versions in /mnt/user-data/outputs (he, en, instagram with roza, tiktok_plain); HE + EN sent. Waiting for his upload OK (31.12 17:00). Toothpaste: last machine still rendering, then /tmp/tpgo.sh.

## 30.12 22:30 stapler scheduled 31.12 17:00 (Buffer IG+TikTok, vidIQ EN IG). Hebrew YouTube: draft 2bb881c8, publish after 10:00 when the vidIQ quota resets (scheduled reminder 10:06). Toothpaste HE+EN final done, waiting for upload OK.

## 30.12 22:45 Levi: BOTH lines must always have a video rendering. If the channel has none, one line goes to a client video (details not received yet). Plane script proposed (docs/scripts/plane_he.md). Stapler 17:00 + toothpaste 18:00 scheduled for 31.12; Hebrew YouTube for both published after 10:00 by reminders.
- 31.12 00:20: קטע הג'ירפה נשלח (giraffe-talk1), תמונות המטוס נשלחו (plane-st1) ומחכות לאישור. אחרי אישור: דגימה של 10 שניות עם קול.

## 31.12 11:55 מטוס גרסה 2 (לוי אישר 11:36)
- פריסה: plane/slices.py, 30 פרוסות; הקצב איטי ב-12% (K ב-voice.py) + שקט של 1.3 ש אחרי "הזנב"; מעברים כמעט בלי סאונד (compose.py). 1379 פריימים, 46 ש.
- רינדור מלא 11:50: פס א פריימים 0-659 (ענף plane-v2full), פס ב 660-1378 (film2, ענפים rf-plv2-0..19). כשנגמר: bash plane/finish_v2.sh, לבדוק ולשלוח ללוי. לא להעלות בלי אישורו.
- 31.12 12:12 לוי: מאשר להעלות את המטוס כשהוא מוכן, בלי תמונות ודוגמיות נוספות ובלי לשאול שוב. לתזמן ל-1.1 10:00 בכל הרשתות (לבדוק שהשעה שמורה). רינדור מלא: עד שעה וחצי. לא להשתמש בכלים שמקפיצים לו בקשות אישור שוב ושוב (הדפדפן).

## 31.12 13:30 סילבסטר (לוי אישר 12:41/12:45, סרטון מלא בלי לחכות לאישור נוסף; לוח: היום 20:00 כל הרשתות)
- sylv/film.py (17 שוטים, 46.7 ש), sylv/compose.py, sylv/finish.sh. פריימים: פס א film-people.yml תגית full (0-699), פס ב remote-film תגית syl (700-1400), אנגלית תגית en (שוטים עם כיתוב).
- אנגלית למטוס ולסילבסטר: voice_en.mp3, retime.py, EN=1 compose.py ... yt.
- לא היום: "מי חוגג ראשון" (docs/scripts/newyear_he.md) נשמר לעתיד.
- 13:31: פס א = סילבסטר כולו (film-people: full 0-699, full2 700-, en). פס ב = מטוס, ואחריו האצבעות (עוד אין קוד סצנות, תסריט ב-docs/scripts/fingers_he.md). חלק המטוס שכבר רץ בפס א (11 מכונות) מסיים ולא נעצר.
- 13:32 (לוי): סילבסטר בקדימות על כל מה שעוד לא התחיל, ועולה ב-17:00 (או 16:00 אם מוכן). משחת שיניים עברה ל-20:00. החצי השני של סילבסטר (700-1400) בתור גם בפס א (full2) וגם בפס ב (syl): מי שמסיים ראשון; אז לבטל את השני.
- 13:52: פס ב: המטוס בוטל (רונדר 3 פעמים), סילבסטר 700- עלה מיד. אחריו בתור בפס ב: מטוס 660-1378 (תגית plv2).

## 31.12 18:10
סילבסטר עלה ב-17:00. משחת שיניים גרסה 2 (tpaste/film2.py, finish_v2.sh) מתוזמנת ל-20:00. מטוס סופי מתוזמן ל-1.1 10:00. שני הפסים פנויים. הבא: האצבעות המקומטות (docs/scripts/fingers_he.md), אין עוד קוד סצנות. לבנות מיד בסגנון האקשן: שוט חדש כל 1 עד 1.5 שניות.
