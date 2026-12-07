import sys
FPS=15; B=[0,3.4,6.0,8.0,10.5]; SC=[51,52,53,54]
f=int(sys.argv[1]); t=f/FPS
i=max(j for j in range(4) if t>=B[j]) if t<B[-1] else 3
print(SC[i], min(1.0,(t-B[i])/(B[i+1]-B[i])), B[i+1]-B[i])
