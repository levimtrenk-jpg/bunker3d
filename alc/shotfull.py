import sys
FPS=8
B=[0,3.2,6.4,9.0,17.2,23.9,29.0,34.5,41.9,45.0,53.4,57.1]
SC=[1,13,3,12,4,6,2,7,8,9,10]
f=int(sys.argv[1]); t=f/FPS
i=max(j for j in range(len(SC)) if t>=B[j]) if t<B[-1] else len(SC)-1
print(SC[i], min(1.0,(t-B[i])/(B[i+1]-B[i])))
