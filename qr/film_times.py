# where the frames of the other opening start (same sum as in film.py, without loading Blender)
import sound, json, math
_w = [x[2].strip('.,?!') for x in sound.W_]; END = sound.T(sound.W_[_w.index('תקלפו')][1]) + .55; TR0 = math.ceil(END) + 1
