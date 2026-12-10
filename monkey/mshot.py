import sys
SHOTS=[(1,0.0,2.3),(12,2.3,3.4),(13,3.4,5.3),(14,5.3,7.3),(2,7.3,10.0)]
if __name__=='__main__':
    t=int(sys.argv[1])/15
    for sc,a,b in SHOTS:
        if a<=t<b: print(sc,round((t-a)/(b-a),4)); break
    else: print(SHOTS[-1][0],1.0)
