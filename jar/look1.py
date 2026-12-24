import sys; from desert import *; import time
w, smp, what = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; t0 = time.time(); begin(w, smp, .06, -.35, HOT)
if what == 'jar':
    desert(avoid=[(0, 0, .5)]); claymat(); watermat(); woodmats(); [None for _ in stand()]; j = Jar(); j.o.location = (0, 0, .43); s = Sweat(j, loc=(0, 0, .43)); s.frame(2.0); cam((.55, -1.15, 1.02), (0, 0, .62), 40, (0, -.2, .7), 8); area((-1.2, -1.4, 1.3), (0, 0, .7), .8, 10, (1.0, .72, .5))
if what == 'macro':
    desert(small=False, rings=((7, .06), (40, .30), (240, 1.5), (1200, 8), (6500, 50))); claymat(); watermat(); j = Jar(); j.o.location = (0, 0, .43); s = Sweat(j, loc=(0, 0, .43)); s.frame(2.0); cam((.10, -.42, .78), (.02, -.22, .74), 60, (.02, -.232, .74), 11); area((-.5, -.7, 1.1), (0, -.2, .74), .2, 1.2, (1.0, .78, .55))
if what == 'eggs':
    desert(); woodmats(); c = crate(); E_ = [Egg(i, bend=.01 + .02 * (i % 3), nt=90, nz=110) for i in range(6)]
    for i, e in enumerate(E_): e.set([0, .0, .5, 1, .8, 0][i]); e.put((-.15 + .062 * i, -.03 if i % 2 else .03, .055), rot(80 if i % 2 else -80, 8 * i, 10 * i - 20))
    cam((.30, -.75, .62), (0, 0, .08), 50, (0, 0, .1), 8); area((-.8, -.8, .9), (0, 0, .1), .5, 5, (1.0, .72, .5))
print('built', time.time() - t0); t0 = time.time(); render(f'/tmp/{what}.png'); print('rendered', time.time() - t0)
