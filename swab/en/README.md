English version of the cotton-swab video (pilot, 14.12.2026). No 3D re-render: same clean render (branch swab-final, clean.mp4).
- Script: swab_en.json (11 lines, one per Hebrew sentence, + follow line).
- Voice: Chatterbox default voice (MIT), made on Actions by branch en-voice (workflow en-voice.yml runs tts_chatterbox.py + stt_words.py on push); wavs in voice/, word timings in words.json (STT matched every line).
- Compose: python3 en_scompose.py clean.mp4 ../edit.json voice words.json out.mp4  (REPO=path of this repo). Retimes the picture sentence by sentence to the English narration, English captions/labels/hook/follow card.
