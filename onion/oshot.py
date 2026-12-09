import sys
# global timeline (seconds), tied to the narration word timings
SHOTS=[(1,0.0,4.6),(3,4.6,12.4),(4,12.4,18.8),(6,18.8,22.0),(5,22.0,30.4),(1,30.4,34.0),(6,34.0,37.9)]
FPS=15
t=int(sys.argv[1])/FPS
for sc,a,b in SHOTS:
    if a<=t<b: print(sc,round((t-a)/(b-a),4)); break
else: print(SHOTS[-1][0],1.0)
