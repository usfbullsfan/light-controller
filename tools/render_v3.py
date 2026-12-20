import sys, subprocess, json, math
from PIL import Image, ImageDraw, ImageFont
from shows2 import *
key=sys.argv[1]; sh=SHOWS[key]; beat=BEAT[key]; sh['scenes']=ALL
cues=resolved_cues(key)
S=json.load(open('/home/claude/seg2.json')); lead=S[sh['song']]['lead']
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'/mnt/user-data/uploads/{sh["song"]}.aifc']))-lead
FPS=20; LS=20; Wd,Hd=W*LS+40, H*LS+150
font=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
F1,F2,F3=font(30),font(22),font(18)
cache={}
def led(code,i):
    k=(code,i)
    if k not in cache: cache[k]=led_img(sh['scenes'][code][1][i],LS)
    return cache[k]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{Wd}x{Hd}','-r',str(FPS),'-i','-',
   '-ss',str(lead),'-i',f'/mnt/user-data/uploads/{sh["song"]}.aifc','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p',
   '-c:a','aac','-b:a','160k','-shortest',f'out5/{key}_preview.mp4'],stdin=subprocess.PIPE)
starts=[c[0] for c in cues]
nf=int(dur*FPS)
for fi in range(nf):
    t=fi/FPS
    ci=max(i for i,s in enumerate(starts) if s<=t)
    code=cues[ci][1]; name,frs,bpf=sh['scenes'][code]
    fl=beat*bpf; idx=int((t-starts[ci])/fl)%len(frs)
    im=Image.new('RGB',(Wd,Hd),(12,26,20))
    nxt=cues[ci+1] if ci+1<len(cues) else None
    left=(nxt[0]-t) if nxt else None
    warn=left is not None and left<=1.0
    d=ImageDraw.Draw(im)
    if warn: d.rectangle([0,0,Wd,H*LS+40],fill=(255,178,26))
    im.paste(led(code,idx),(20,20))
    y0=H*LS+34
    d.text((20,y0),f'{code}  {name}',font=F1,fill=(255,255,255))
    m,s=divmod(t,60); d.text((Wd-120,y0+4),f'{int(m)}:{s:04.1f}',font=F2,fill=(170,185,175))
    if nxt:
        nn=sh['scenes'][nxt[1]][0]
        d.text((20,y0+44),f'Next: {nxt[1]}  {nn}',font=F2,fill=(255,178,26) if warn else (200,210,200))
        d.text((Wd-120,y0+44),f'in {left:4.1f}s',font=F2,fill=(255,178,26) if warn else (200,210,200))
        span=nxt[0]-starts[ci]; w=int((Wd-40)*(1-left/span))
        d.rectangle([20,y0+82,Wd-20,y0+92],fill=(40,60,50)); d.rectangle([20,y0+82,20+w,y0+92],fill=(229,38,47))
    else:
        d.text((20,y0+44),'Last scene - ride it out',font=F2,fill=(200,210,200))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print(key,'done',nf,'frames')
