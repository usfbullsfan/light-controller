import json, numpy as np
S=json.load(open('seg2.json')); G=json.load(open('seg3.json'))
BAR={'nutrocker':1.30,'wizards_in_winter':4*0.395,'mad_russian':4*0.441}
out={}
for s,segs in G.items():
    d=S[s]; bt=np.array(d['beats'])-d['lead']; nov=np.array(d['nov']); bar=BAR[s]
    def nv(t): m=(bt[:len(nov)]>=t-0.7)&(bt[:len(nov)]<=t+0.7); return float(nov[m].max()) if m.any() else 0
    def snap(t): return float(bt[np.argmin(abs(bt-t))])
    cues=[]
    for g in segs:
        t0,t1=g['t0'],g['t1']; cues.append(dict(t=t0,**{k:g[k] for k in g if k not in('t0','t1')},sub=False))
        L=t1-t0
        if L>20:
            last=t0
            k=1
            picks=[]
            while t0+k*4*bar < t1-6:
                c=t0+k*4*bar
                if c-last>=8 and (nv(c)>=0.25 or (k%2==0 and c-last>=12.5)):
                    picks.append(snap(c)); last=c
                k+=1
            for p in picks: cues.append(dict(t=round(p,2),kind='PHRASE',db=g['db'],band_on=g['band_on'],drops=0,sub=True,**{x:g[x] for x in ('piano','guitar','bells','strings')}))
    out[s]=cues
    print(f'\n{s}: {len(cues)} cues')
    for c in cues: print('  {t:6.1f} {kind:6s} {db:6.1f}dB band {band_on:.2f} drops {drops} gtr {guitar:.2f} pno {piano:.2f}'.format(**c))
json.dump(out,open('seg4.json','w'))
