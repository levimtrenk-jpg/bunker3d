# python3 dandruff/dbuild.py NAME OUTDIR : builds a dandruff character with humans/hbuild.py; hair_mode "none" leaves the scalp bare (hair is grown in dandruff/groom.py)
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(here, "..", "humans"); sys.path[:0] = [H, here]
import chars; from dchars import D
chars.C.update(D)
src = open(os.path.join(H, "hbuild.py")).read().replace('if s.get("hair_mode") == "short":', 'if s.get("hair_mode") == "none": pass\nelif s.get("hair_mode") == "short":').replace("os.path.dirname(os.path.abspath(__file__))", repr(H))
exec(compile(src, os.path.join(H, "hbuild.py"), "exec"))
