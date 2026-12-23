from parts import *
scan=Scan('h0')
v,q,_=scan.get(0)
v,q=quadrify(v,q)
np.savez(TMP/'kz_input.npz',v=place(v,'h')*K,q=q)
print(checkmesh(v,q))

