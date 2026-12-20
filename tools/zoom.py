import json, numpy as np, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S=json.load(open('seg2.json')); STEMS=['piano','guitar','drums','bass','other','vocals']
COL={'piano':'tab:blue','guitar':'tab:orange','drums':'tab:green','bass':'tab:red','other':'tab:purple','vocals':'tab:brown'}
s=sys.argv[1]; d=S[s]; bt=np.array(d['beats']); E=np.array(d['E']); ph=d['phase']
lead=d['lead']; T=bt[-1]; span=62
panels=int(np.ceil((T-lead)/span))
fig,axes=plt.subplots(panels,1,figsize=(24,4.2*panels))
for k,ax in enumerate(np.atleast_1d(axes)):
    a=lead+k*span; b=a+span
    m=(bt[:-1]>=a-1)&(bt[:-1]<=b+1)
    for i,st in enumerate(STEMS): ax.plot(bt[:-1][m]-lead,E[i][m],color=COL[st],lw=2.2 if st in('piano','guitar','drums') else 1.2,label=st)
    for j in range(ph,len(bt),4):
        if a-1<=bt[j]<=b+1:
            ax.axvline(bt[j]-lead,color='k',alpha=.35 if ((j-ph)//4)%4 else .8,lw=.8)
            if ((j-ph)//4)%2==0: ax.text(bt[j]-lead,-0.95,f'{bt[j]-lead:.1f}',fontsize=8,rotation=90,va='top')
    ax.set_xlim(a-lead,b-lead); ax.set_ylim(-4,-0.7)
    if k==0: ax.legend(loc='lower right',ncol=6)
plt.tight_layout(); plt.savefig(f'zoom_{s}.png',dpi=48)
