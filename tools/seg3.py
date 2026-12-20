import json, numpy as np, librosa
S=json.load(open('seg2.json'))
G={'piano':['Piano','Electric piano','Keyboard (musical)'],'guitar':['Electric guitar','Distortion','Guitar'],'bells':['Bell','Glockenspiel'],'strings':['Orchestra','String section','Violin, fiddle']}
res={}
for s in ['nutrocker','wizards_in_winter','mad_russian']:
    d=S[s]; lead=d['lead']; bt=np.array(d['beats'])-lead; E=np.array(d['E']); nov=np.array(d['nov'])
    y,sr=librosa.load(f'audio/{s}.wav',sr=22050,offset=lead); dur=len(y)/sr
    rms=librosa.feature.rms(y=y,hop_length=2205)[0]; L=20*np.log10(rms+1e-5); tl=np.arange(len(L))*0.1
    R=json.load(open(f'tags_{s}.json')); tt=np.array([r['t'] for r in R])
    tag={g:np.array([max(r[k] for k in ks) for r in R]) for g,ks in G.items()}
    band=E[[1,2,3]].max(0)
    ev=[]
    # a) re-entries after a dropout, and long dropouts
    i=1
    while i<len(band):
        if band[i]<-2.6:
            j=i
            while j<len(band) and band[j]<-2.0: j+=1
            if j<len(band):
                ev.append((bt[j],'IN',3))
                if bt[j]-bt[i]>=2.5: ev.append((bt[i],'OUT',2))
            i=j+1
        else: i+=1
    # b) loudness steps
    for k,b in enumerate(bt):
        a=L[(tl>=b-4)&(tl<b)]; c=L[(tl>=b)&(tl<b+4)]
        if len(a)>10 and len(c)>10 and abs(np.median(c)-np.median(a))>=6: ev.append((b,'LOUD' if np.median(c)>np.median(a) else 'SOFT',2))
    # c) strong novelty
    for k in range(1,len(nov)-1):
        if nov[k]>=0.45 and nov[k]>=nov[k-1] and nov[k]>=nov[k+1]: ev.append((bt[k],'NOV',1))
    ev.sort()
    # merge clusters within 3s, keep highest priority (earliest among equals)
    merged=[]
    for e in ev:
        if merged and e[0]-merged[-1][0]<3.0:
            if e[2]>merged[-1][2]: merged[-1]=e
        else: merged.append(e)
    merged=[(0.0,'START',9)]+[m for m in merged if m[0]>2.0]
    segs=[]
    for k,(t0,kind,_) in enumerate(merged):
        t1=merged[k+1][0] if k+1<len(merged) else dur
        m=(tl>=t0)&(tl<t1); mt=(tt>=t0)&(tt<t1)
        mb=(bt[:-1]>=t0)&(bt[:-1]<t1)
        segs.append(dict(t0=round(float(t0),2),t1=round(float(t1),2),kind=kind,db=round(float(np.median(L[m])),1),
            band_on=round(float((band[mb]>-2.0).mean()) if mb.any() else 0,2),
            drops=int(((band[mb][1:]<-2.6)&(band[mb][:-1]>=-2.0)).sum()) if mb.sum()>1 else 0,
            **{g:round(float(v[mt].mean()) if mt.any() else 0,2) for g,v in tag.items()}))
    res[s]=segs
    print(f'\n{s}  ({len(segs)} segments)')
    for g in segs: print('  {t0:6.1f}-{t1:6.1f} {kind:5s} {db:6.1f}dB band {band_on:.2f} drops {drops} | pno {piano:.2f} gtr {guitar:.2f} bell {bells:.2f} str {strings:.2f}'.format(**g))
json.dump(res,open('seg3.json','w'))
