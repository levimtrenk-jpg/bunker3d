import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib as L, street, bpy
L.reset(); L.setup(900, 24); L.S.render.resolution_y=700; L.camera(); L.hdri(street.A+'/hdri/aarfontein_dusk_1k.hdr', .75, 200); L.sun(27, 300, 15.0, (1,.77,.50)); L.box('g',(0,0,-.05),(40,40,.1),L.simple('g',(.1,.1,.1),.9)); e,o=street.car(0,0,0,(.02,.085,.24))
L.look((5.2,-4.2,1.3),(0,0,.7),35,fstop=99); L.S.camera.data.sensor_fit='HORIZONTAL'; L.S.camera.data.sensor_width=36; L.render('/tmp/car.png')
