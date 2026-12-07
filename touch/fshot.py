import sys
FPS=15; END=70.9
B=[0,3.0,6.5,11.3,17.9,24.2,28.0,33.0,36.5,41.4,48.7,56.5,64.5,END]
SC=[101,102,103,105,106,107,108,113,109,110,111,112,104]
f=int(sys.argv[1]); t=f/FPS
i=max(j for j in range(len(SC)) if t>=B[j]) if t<B[-1] else len(SC)-1
print(SC[i], round(min(1.0,(t-B[i])/(B[i+1]-B[i])),4), round(B[i+1]-B[i],3))
