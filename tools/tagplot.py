import json, numpy as np, librosa
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
G={'Piano':['Piano','Electric piano','Keyboard (musical)','Harpsichord'],'Organ':['Organ','Hammond organ'],'Synth':['Synthesizer'],
   'Guitar':['Electric guitar','Distortion','Guitar'],'Choir':['Choir'],'Strings/Orch':['Orchestra','String section','Violin, fiddle'],
   'Drums':['Drum kit'],'Bells':['Bell','Glockenspiel'],'Brass':['Brass instrument']}
S=json.load(open('seg2.json'))
for s in ['nutrocker','wizards_in_winter','mad_russian']:
    R=json.load(open(f'tags_{s}.json')); t=np.array([r['t'] for r in R])
    M=np.array([[max(r[k] for k in ks) for r in R] for g,ks in G.items()])
    y,sr=librosa.load(f'audio/{s}.wav',sr=22050,offset=S[s]['lead'])
    rms=librosa.feature.rms(y=y,hop_length=2205)[0]; tr=np.arange(len(rms))*0.1
    fig,ax=plt.subplots(2,1,figsize=(28,7),sharex=True,gridspec_kw={'height_ratios':[1,2.2]})
    ax[0].plot(tr,20*np.log10(rms+1e-5),'k',lw=.8); ax[0].set_ylim(-45,-5); ax[0].grid(alpha=.3)
    ax[1].imshow(M,aspect='auto',cmap='magma',vmin=0,vmax=.6,extent=[t[0]-.5,t[-1]+.5,len(G)-.5,-.5])
    ax[1].set_yticks(range(len(G))); ax[1].set_yticklabels(list(G))
    ax[1].set_xticks(np.arange(0,t[-1],5)); ax[0].set_xticks(np.arange(0,t[-1],5))
    plt.setp(ax[1].get_xticklabels(),rotation=90,fontsize=8)
    plt.tight_layout(); plt.savefig(f'tags_{s}.png',dpi=46); plt.close()
