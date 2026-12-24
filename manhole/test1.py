import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time, lib as L, cast, street, math
t=time.time(); L.reset(); L.setup(int(os.environ.get('W',540)), int(os.environ.get('SMP',24))); L.camera(); L.hdri(street.A+'/hdri/aarfontein_dusk_1k.hdr', .55, 200); L.sun(27, float(os.environ.get('AZ',150)), 15.0, (1,.77,.50)); L.S.view_settings.exposure=float(os.environ.get('EX',.0))
street.ground(); street.shaft(); cast.frame(); o=cast.lid(); street.litter(); 
if os.environ.get('BLK'): street.block()
print('build', time.time()-t); v=sys.argv[1]
if v=='top': L.look((.35,-1.15,1.05),(0,0,0),40,fstop=8)
if v=='low': L.look((-.55,-.95,.22),(0.02,0,.0),40,(0,-.1,0),2.8)
if v=='open': o.location=(.55,.35,.02+.045); L.look((.1,-1.2,1.15),(.05,.03,0),38,fstop=8)
if v=='wide': o.location=(-.3,-.33,.325); o.rotation_euler=(math.pi/2,.4,0); L.look((-.1,-2.5,.55),(0,0,.36),30,(-.3,-.33,.3),4)
t=time.time(); L.render(f'/tmp/t_{v}.png'); print('render', time.time()-t)
