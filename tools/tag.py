import sys, json, numpy as np, torch, librosa
from transformers import ASTFeatureExtractor, ASTForAudioClassification
torch.set_num_threads(2)
fe=ASTFeatureExtractor.from_pretrained('MIT/ast-finetuned-audioset-10-10-0.4593')
m=ASTForAudioClassification.from_pretrained('MIT/ast-finetuned-audioset-10-10-0.4593').eval()
lab=m.config.id2label
want=['Piano','Electric piano','Keyboard (musical)','Organ','Hammond organ','Synthesizer','Electric guitar','Distortion','Guitar','Choir','Orchestra','String section','Violin, fiddle','Drum kit','Brass instrument','Harpsichord','Bell','Glockenspiel','Bass guitar','Heavy metal','Rock music','Classical music']
ids=[k for k,v in lab.items() if v in want]
S=json.load(open('seg2.json'))
s=sys.argv[1]; lead=S[s]['lead']
y,sr=librosa.load(f'audio/{s}_44.wav',sr=16000,offset=lead)
win,hop=3.0,1.0
rows=[]
for st in np.arange(0,len(y)/sr-win,hop):
    seg=y[int(st*sr):int((st+win)*sr)]
    x=fe(seg,sampling_rate=16000,return_tensors='pt')
    with torch.no_grad(): p=torch.sigmoid(m(**x).logits)[0].numpy()
    rows.append({'t':round(float(st+win/2),1),**{lab[i]:round(float(p[i]),3) for i in ids}})
json.dump(rows,open(f'tags_{s}.json','w')); print(s,len(rows))
