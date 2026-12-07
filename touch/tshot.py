import sys
FPS=15; B=[0,3.2,7.2,9.4,10.9]; SC=[101,102,103,104]
f=int(sys.argv[1]); t=f/FPS
i=max(j for j in range(len(SC)) if t>=B[j]) if t<B[-1] else len(SC)-1
print(SC[i], round(min(1.0,(t-B[i])/(B[i+1]-B[i])),4), B[i+1]-B[i])
