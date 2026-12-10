import sys
SHOTS=[(1, 0.0, 7.08), (2, 7.08, 14.22), (3, 14.22, 23.51), (4, 23.51, 28.95), (1, 28.95, 32.27), (5, 32.27, 43.0), (6, 43.0, 46.89), (7, 46.89, 50.47), (8, 50.47, 59.36)]
DUR=59.36
if __name__=='__main__':
    t=int(sys.argv[1])/15
    for i,(sc,a,b) in enumerate(SHOTS):
        if a<=t<b:
            T=(t-a)/(b-a)
            if i==4: T=0.2+0.6*T
            print(sc,round(T,4)); break
    else: print(SHOTS[-1][0],1.0)
