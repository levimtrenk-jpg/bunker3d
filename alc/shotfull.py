import sys
FPS=8
B=[0,3.2,6.2,9.2,15.9,21.9,27.0,32.1,39.4,44.0,51.6,55.4]
SC=[1,13,3,12,4,6,2,7,8,9,10]
f=int(sys.argv[1]); t=f/FPS
i=max(j for j in range(len(SC)) if t>=B[j]) if t<B[-1] else len(SC)-1
print(SC[i], min(1.0,(t-B[i])/(B[i+1]-B[i])))
