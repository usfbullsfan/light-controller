import json, numpy as np, soundfile as sf, librosa
from shows2 import SHOWS, resolved_cues
S=json.load(open('/home/claude/seg2.json')); G=json.load(open('/home/claude/seg4.json'))
FR=0.025
out={}
for key,sh in SHOWS.items():
    s=sh['song']; lead=S[s]['lead']
    def env(st):
        z,sr=sf.read(f'/home/claude/stems/htdemucs_6s/{s}_44/{st}.wav'); z=z.mean(1); z=z[int(lead*sr):]
        hp=int(round(FR*sr)); n=len(z)//hp; z=z[:n*hp].reshape(n,hp)
        return 20*np.log10(np.sqrt((z**2).mean(1))+1e-7)
    band=np.maximum.reduce([env('drums'),env('bass'),env('guitar')]); drums=env('drums')
    y,sr=librosa.load(f'/home/claude/audio/{s}.wav',sr=22050,offset=lead)
    mix=librosa.feature.rms(y=y,frame_length=1024,hop_length=int(FR*sr))[0]; mix=20*np.log10(mix+1e-6)
    tb=np.arange(len(band))*FR
    kinds={round(c['t'],1):c['kind'] for c in G[s]}
    res=[]
    for t,code in resolved_cues(key):
        if t==0: res.append((0.0,code,'start')); continue
        kind=kinds.get(round(t,1),'PHRASE'); how=kind
        lo,hi=int((t-1.2)/FR),int((t+1.2)/FR)
        if kind=='IN':
            cand=[i for i in range(max(lo,12),min(hi,len(band))) if band[i]>-38 and band[i-12:i].mean()<-48]
            j=cand[0] if cand else lo+int(np.argmax(np.diff(band[lo:hi])))
            how='band in' if cand else 'band rise'
        elif kind in ('OUT','SOFT'):
            cand=[i for i in range(lo,min(hi,len(band)-12)) if band[i]<-48 and band[i-1]>-38]
            j=cand[0] if cand else lo+int(np.argmin(np.diff(mix[lo:hi])))
            how='band out' if cand else 'mix drop'
        elif kind=='LOUD':
            d=[mix[i:i+12].mean()-mix[i-12:i].mean() for i in range(lo,hi)]; j=lo+int(np.argmax(d)); how=f'jump {max(d):.0f}dB'
        else:  # phrase/novelty: nearest drum hit within +-0.3s
            l2,h2=int((t-0.3)/FR),int((t+0.3)/FR); dd=np.diff(drums[l2-1:h2]); j=l2+int(np.argmax(dd)); how='drum hit'
        res.append((round(j*FR,2),code,how))
    out[key]=res
    print(key); [print('  %6.2f %s %s'%r) for r in res]
json.dump(out,open('refined_cues.json','w'))
