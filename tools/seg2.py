import librosa, numpy as np, soundfile as sf, json, scipy.signal as sg
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
LEAD={'wizards_in_winter':3.185,'nutrocker':10.112,'mad_russian':2.296}
STEMS=['piano','guitar','drums','bass','other','vocals']
out={}
for s in LEAD:
    y,sr=librosa.load(f'audio/{s}.wav',sr=22050)
    oenv=librosa.onset.onset_strength(y=y,sr=sr)
    tempo,beats=librosa.beat.beat_track(onset_envelope=oenv,sr=sr,tightness=200)
    bt=librosa.frames_to_time(beats,sr=sr)
    bt=bt[bt>LEAD[s]]
    # stem per-beat log energy
    E=[]
    for st in STEMS:
        z,zsr=sf.read(f'stems/htdemucs_6s/{s}_44/{st}.wav'); z=z.mean(1) if z.ndim>1 else z
        e=[np.sqrt((z[int(a*zsr):int(b*zsr)]**2).mean()+1e-9) for a,b in zip(bt[:-1],bt[1:])]
        E.append(np.log10(np.array(e)+1e-4))
    E=np.array(E)  # stems x beats
    # chroma per beat (harmony changes)
    ch=librosa.feature.chroma_cqt(y=y,sr=sr)
    bf=librosa.time_to_frames(bt,sr=sr)
    C=librosa.util.sync(ch,bf,aggregate=np.median)[:,1:E.shape[1]+1]
    F=np.vstack([ (E-E.mean(1,keepdims=True))/ (E.std(1,keepdims=True)+1e-6)*1.5, (C-C.mean(1,keepdims=True))/(C.std(1,keepdims=True)+1e-6)*0.6])
    n=F.shape[1]
    def nov(L):
        S=np.corrcoef(F.T); S=np.nan_to_num(S)
        g=np.outer(sg.windows.gaussian(2*L,L/2),sg.windows.gaussian(2*L,L/2))
        k=g*np.block([[np.ones((L,L)),-np.ones((L,L))],[-np.ones((L,L)),np.ones((L,L))]])
        P=np.pad(S,L,mode='edge'); v=np.array([np.sum(P[i:i+2*L,i:i+2*L]*k) for i in range(n)])
        v=np.maximum(v,0); return v/v.max()
    v=0.5*nov(8)+0.5*nov(16)
    # downbeat phase: drums low energy pattern by beat mod 4 -> choose phase where section-change novelty + drum accents peak
    d=E[STEMS.index('drums')]
    ph=max(range(4),key=lambda p: v[p::4].sum()+0.3*d[p::4].mean())
    pk,_=sg.find_peaks(v,height=0.15,distance=12)
    # snap to bar starts (phase ph)
    snapped=sorted(set(int(round((p-ph)/4)*4+ph) for p in pk))
    cand=[(round(float(bt[i]),2), round(float(bt[i]-LEAD[s]),2), round(float(v[min(i,n-1)]),2)) for i in snapped if 0<=i<len(bt)]
    out[s]=dict(tempo=float(np.atleast_1d(tempo)[0]),lead=LEAD[s],phase=ph,beats=[round(float(x),3) for x in bt],cand=cand,
                E=E.round(3).tolist(),nov=v.round(3).tolist())
    print(s,'tempo',round(out[s]['tempo'],1),'beats',len(bt),'phase',ph)
    for c in cand: print('   file %6.2f  music %6.2f  nov %.2f'%c)
    # plot
    fig,ax=plt.subplots(2,1,figsize=(26,9),sharex=True)
    for i,st in enumerate(STEMS): ax[0].plot(bt[:-1],E[i],label=st,lw=2 if st in('piano','guitar','drums') else 1)
    ax[0].legend(loc='upper right'); ax[1].plot(bt[:n],v,'k')
    for c in cand:
        for a in ax: a.axvline(c[0],color='r',ls='--',alpha=.7)
    for a in ax: a.set_xticks(np.arange(0,bt[-1],5)); a.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(f'seg_{s}.png',dpi=50); plt.close()
json.dump(out,open('seg2.json','w'))
