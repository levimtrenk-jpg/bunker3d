import sys
# global timeline (seconds), tied to the narration word timings: (scene, start, end, T0, T1)
SHOTS=[(1,0.0,4.6,0.0,1.0),(3,4.6,12.4,0.0,1.0),(4,12.4,18.8,0.0,1.0),(6,18.8,22.0,0.0,0.55),(5,22.0,30.4,0.0,1.0),(1,30.4,34.0,0.45,1.0),(6,34.0,38.0,0.55,1.0)]
FPS=15
if __name__=="__main__":
    t=int(sys.argv[1])/FPS
    for sc,a,b,t0,t1 in SHOTS:
        if a<=t<b: print(sc,round(t0+(t1-t0)*(t-a)/(b-a),4)); break
    else: print(SHOTS[-1][0],1.0)
