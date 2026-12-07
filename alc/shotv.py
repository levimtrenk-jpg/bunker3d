import sys
FPS=15; B=[0,3.4,6.0,9.0,12.5,21.2,24.0,34.5,42.0,45.0,48.6,53.1]; SC=[51,52,53,54,24,25,26,27,28,29,30]
f=int(sys.argv[1]); t=f/FPS
i=max(j for j in range(len(SC)) if t>=B[j]) if t<B[-1] else len(SC)-1
print(SC[i], min(1.0,(t-B[i])/(B[i+1]-B[i])), B[i+1]-B[i])
