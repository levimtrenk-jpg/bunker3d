import sys
SHOTS=[(1,0.0,6.0,0.0,1.0),(2,6.0,10.0,0.0,1.0)]
t=int(sys.argv[1])/15
for sc,a,b,t0,t1 in SHOTS:
    if a<=t<b: print(sc,round(t0+(t1-t0)*(t-a)/(b-a),4)); break
else: print(SHOTS[-1][0],1.0)
