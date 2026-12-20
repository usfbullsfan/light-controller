import os, zipfile, shutil
from shows2 import *
from lib import sheet as mk, to_img, check
OUT='out5'; shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT+'/gifs')
def delays(beat,bpf,n):
    tot=round(beat*bpf*n*100); b=[tot//n]*n
    for i in range(tot-sum(b)): b[i]+=1
    return [x*10 for x in b]
def fname(code,name): return code+'_'+''.join(ch if ch.isalnum() else '_' for ch in name).strip('_')+'.gif'
# shared X scenes timed to the average of the two Christmas songs' beats
for code,(name,frs,bpf) in ALL.items():
    check(frs,code); ims=[to_img(f) for f in frs]
    beat=BEAT['nutrocker'] if code.startswith('N') else (0.395+0.441)/2
    ims[0].save(f'{OUT}/gifs/{fname(code,name)}',save_all=True,append_images=ims[1:],duration=delays(beat,bpf,len(ims)),loop=0,disposal=1)
for nm,codes in (('nutrocker_scenes',[c for c in ALL if c.startswith('N') or c in scenes_for('nutrocker')]),('christmas_scenes_for_santa_and_christmas_eve',[c for c in ALL if c.startswith('X')])):
    z=zipfile.ZipFile(f'{OUT}/{nm}.zip','w')
    for c in sorted(set(codes)): z.write(f'{OUT}/gifs/{fname(c,ALL[c][0])}',fname(c,ALL[c][0]))
    z.close()
mk([(c,(ALL[c][1],100)) for c in ALL if c.startswith('X')],f'{OUT}/X_sheet.png')
for k in SHOWS: print(k,len(resolved_cues(k)),'cues', sorted(scenes_for(k)))
