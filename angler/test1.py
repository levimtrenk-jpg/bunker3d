import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look, rig, bpy
S = look.reset(); look.materials(); look.sea(); look.settings(int(sys.argv[2]), int(sys.argv[2]) * 16 // 9, int(sys.argv[3]))
which = sys.argv[1]
def lights():
    look.area((2.6, -3.6, 3.4), (0, 0, 0), 1.6, 420, (1.0, .80, .60)); look.area((-3.0, 2.6, 3.0), (0, 0, .1), 1.8, 520, (.45, .78, 1.0)); look.area((-2.2, -3.2, -2.4), (0, 0, -.4), 2.6, 60, (.30, .62, .85)); look.area((2.4, 2.8, -1.6), (0, 0, -.5), 1.4, 170, (.40, .75, 1.0))
if which in 'abcd':
    f = rig.Female(h=float(os.environ.get('H', .014))); f.pose(.6); lights()
    cam = dict(a=((3.7, -6.2, -1.5), (.10, 0, .02), 48), b=((.5, -3.6, -1.35), (-.10, -.55, -1.0), 80), c=((4.4, -3.4, .4), (.7, 0, .3), 75), d=((0, -7, .1), (0, 0, 0), 60))[which]
    look.camera(cam[0], cam[1], cam[2], fstop=8); look.snow(cam[0], cam[1])
else:
    m = rig.FreeMale(); m.pose(.3, gaze=(10, 0)); look.area((1.0, -1.6, 1.4), (0, 0, 0), .5, 26, (1.0, .80, .62)); look.area((-1.0, 1.0, 1.0), (0, 0, 0), .6, 40, (.45, .78, 1.0)); look.area((-.8, -1.2, -1.0), (0, 0, 0), 1, 5, (.3, .62, .85))
    look.camera((.9, -2.9, .15), (-.05, 0, 0), 62, fstop=8); look.snow((.5, -2.6, .15), (0, 0, 0))
t = time.time(); look.render(f'/tmp/t_{which}.png'); print('render', time.time() - t)
