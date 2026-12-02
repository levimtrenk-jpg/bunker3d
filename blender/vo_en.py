"""English narration clips for the camera film (edge-tts); same slots as vo.py."""
import json, os
from vo import load, span, clip_path, SR  # same loaders
_s = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "en_spec_film.json")))
VO = [(int(c["id"]), c["start"], c["text"], c["keys"][0]) for c in _s]
