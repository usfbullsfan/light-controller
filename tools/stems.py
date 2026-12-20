import soundfile as sf, numpy as np, sys, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
songs=sys.argv[1:]
fig,axes=plt.subplots(len(songs),1,figsize=(22,5*len(songs)))
axes=np.atleast_1d(axes); A=json.load(open('analysis.json'))
out={}
for ax,s in zip(axes,songs):
    curves={}
    for st in ['piano','guitar','drums','bass','other','vocals']:
        y,sr=sf.read(f'stems/htdemucs_6s/{s}_44/{st}.wav'); y=y.mean(1) if y.ndim>1 else y
        n=len(y)//sr; r=np.sqrt((y[:n*sr].reshape(n,sr)**2).mean(1))
        curves[st]=np.convolve(r,np.ones(2)/2,'same')
    mx=max(c.max() for c in curves.values())
    for st,c in curves.items(): ax.plot(c/mx,label=st,lw=2 if st in('piano','guitar') else 1)
    key=s.replace('_44','')
    for b in A[key]['bounds']: ax.axvline(b,color='k',ls=':')
    ax.set_xticks(range(0,len(c),5)); ax.grid(alpha=.3); ax.legend(loc='upper right'); ax.set_title(key)
    # per-section dominant
    edges=[0]+A[key]['bounds']+[A[key]['dur']]
    rows=[]
    for a,b in zip(edges[:-1],edges[1:]):
        seg={st:float(c[int(a):max(int(a)+1,int(b))].mean()/mx) for st,c in curves.items()}
        rows.append((round(a,1),round(b,1),{k:round(v,2) for k,v in seg.items()}))
    out[key]=rows
    print(key)
    for r in rows: print('  %6.1f-%6.1f'%(r[0],r[1]), ' '.join(f'{k[:3]}={v:.2f}' for k,v in r[2].items()))
plt.tight_layout(); plt.savefig('stems_'+'_'.join(x[:3] for x in songs)+'.png',dpi=55)
json.dump(out,open('stems_'+'_'.join(x[:3] for x in songs)+'.json','w'))
