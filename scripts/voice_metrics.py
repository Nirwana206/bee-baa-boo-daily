import sys, numpy as np, soundfile as sf
def hnr(y, sr):
    n=int(0.04*sr); hop=n//2; vals=[]
    for i in range(0,len(y)-n,hop):
        x=y[i:i+n]*np.hanning(n)
        if np.sqrt((x**2).mean())<0.02: continue
        ac=np.correlate(x,x,'full')[n-1:]; ac/=ac[0]+1e-12
        lo,hi=int(sr/600),int(sr/150)
        r=ac[lo:hi].max()
        if r>0.3: vals.append(10*np.log10(r/(1-r+1e-6)))
    return np.median(vals), np.percentile(vals,10), len(vals)
for p in sys.argv[1:]:
    y,sr=sf.read(p)
    if y.ndim>1: y=y.mean(1)
    y=y/np.abs(y).max()
    d=np.abs(np.diff(y))
    m,p10,nv=hnr(y,sr)
    print(f"{p}: HNR median {m:.1f} dB, p10 {p10:.1f}; jumps>0.3: {(d>0.3).sum()}")
