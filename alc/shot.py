import sys
B=[0,26,62,80,101,132]; f=int(sys.argv[1])
i=max(j for j in range(5) if f>=B[j])
print(i, (f-B[i])/max(1,B[i+1]-B[i]-1))
