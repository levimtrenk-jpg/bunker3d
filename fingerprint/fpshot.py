# prints "scene T" for a video frame (15 fps), or "none" for frames under the follow card
import sys; from fptime import frame, NFR
f=int(sys.argv[1])
if f>=NFR: print("end"); sys.exit()
s,t=frame(f); print("none" if s is None else "%d %.4f"%(s,t))
