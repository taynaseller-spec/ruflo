"""'Card' layout (2026-12-02): presenter always full screen; graphics/photos appear in a small
rounded card floating in front of the presenter, below the face. Uses the same project.json/plan
as build.py: every 'split' segment becomes a card (its panel clip, cropped to the content zone).
Usage: python3 -I build_card.py <workdir>
project.json extras: card {w, cy, crop_h, radius}, end_fade, sfx (ignored: voice only)."""
import json, os, sys, subprocess, numpy as np, cv2
W=sys.argv[1]; os.chdir(W); P=json.load(open('project.json')); FPS=30
fr=lambda t: round(t*FPS); E=fr(P['end'])/FPS; N=fr(P['end'])
C=dict(w=640, cy=1330, crop_h=700, radius=30); C.update(P.get('card',{}))
CW=C['w']; CH=round(CW*C['crop_h']/1080); TI=0.32; TO=0.22; XF=0.22
plan=[x for x in P['plan']]
def rd(path,ss,n,w,h,vf):
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.3f}','-i',path,'-frames:v',str(n),'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(p,np.uint8); k=len(a)//(w*h*3); a=a[:k*w*h*3].reshape(k,h,w,3)
    if k<n: a=np.concatenate([a,np.repeat(a[-1:],n-k,0)])
    return a
# card content per split segment (pre-cropped, at card size)
cards={}
for i,(s0,e0,m,clip,*_) in enumerate(plan):
    if m!='split': continue
    n=fr(e0)-fr(s0)+fr(XF)+2
    cards[i]=rd(clip,0,n,CW,CH,f"fps=30,crop=1080:{C['crop_h']}:0:0,scale={CW}:{CH}:flags=lanczos")
seg_of=[None]*N
for i,(s0,e0,*_) in enumerate(plan):
    for f in range(fr(s0),min(fr(e0),N)): seg_of[f]=i
# rounded mask + soft shadow (at card size, padded)
PAD=60
mask=np.zeros((CH,CW),np.float32); cv2.rectangle(mask,(C['radius'],0),(CW-C['radius'],CH),1,-1); cv2.rectangle(mask,(0,C['radius']),(CW,CH-C['radius']),1,-1)
for x,y in [(C['radius'],C['radius']),(CW-C['radius']-1,C['radius']),(C['radius'],CH-C['radius']-1),(CW-C['radius']-1,CH-C['radius']-1)]: cv2.circle(mask,(x,y),C['radius'],1,-1,cv2.LINE_AA)
mask=cv2.GaussianBlur(mask,(3,3),0)
border=np.clip(mask-cv2.erode(mask,np.ones((7,7),np.uint8)),0,1)   # thin white rim
shadow=np.zeros((CH+2*PAD,CW+2*PAD),np.float32); shadow[PAD+14:PAD+14+CH,PAD:PAD+CW]=mask; shadow=cv2.GaussianBlur(shadow,(0,0),22)*0.55
MZ=P.get('main_zoom')   # {z, y0, cx}: static zoom on the presenter (less headroom), crop then scale back
ENH=P.get('enhance')   # quality pass (SKILL #18): light denoise before the zoom, sharpen + clarity after
MVF=('hqdn3d=1.2:1.2:2:2,' if ENH else '')+'scale=1080:1920,fps=30'+(f",crop={round(1080/MZ['z'])//2*2}:{round(1920/MZ['z'])//2*2}:{round(MZ.get('cx',540)-540/MZ['z'])}:{MZ['y0']},scale=1080:1920:flags=lanczos" if MZ else '')+(",unsharp=5:5:0.9:5:5:0,cas=0.4,eq=contrast=1.04:saturation=1.08,curves=master='0/0 0.25/0.23 0.75/0.78 1/1'" if ENH else '')
main=subprocess.Popen(['ffmpeg','-v','error','-i','main.mov','-frames:v',str(N),'-vf',MVF,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-',
    '-c:v','libx264','-preset','slow','-crf',str(P.get('crf',18)),'-tune','film','-pix_fmt','yuv420p','video_only.mp4'],stdin=subprocess.PIPE)
eo=lambda x: 1-(1-min(max(x,0),1))**3
sm=lambda x: (lambda u: u*u*(3-2*u))(min(max(x,0),1))
for f in range(N):
    fb=np.frombuffer(main.stdout.read(1080*1920*3),np.uint8).reshape(1920,1080,3).astype(np.float32)
    i=seg_of[f]; t=f/FPS
    if i is not None and plan[i][2]=='split':
        s0,e0=plan[i][0],plan[i][1]; lf=f-fr(s0); lt=lf/FPS; D=(fr(e0)-fr(s0))/FPS
        prev=plan[i-1] if i>0 else None; nxt=plan[i+1] if i+1<len(plan) else None
        ein=not(prev and prev[2]=='split'); eout=not(nxt and nxt[2]=='split') and fr(e0)<N
        img=cards[i][lf].astype(np.float32)
        if not ein and lt<XF:   # crossfade from the previous card's content
            pl=fr(prev[1])-fr(prev[0]); pimg=cards[i-1][min(pl+lf,len(cards[i-1])-1)].astype(np.float32); k=sm(lt/XF); img=pimg*(1-k)+img*k
        a=1.0; sc=1.0; dy=0.0
        if ein: k=eo(lt/TI); a*=min(1,lt/(TI*0.7)); sc*=0.86+0.14*k; dy+=40*(1-k)
        if eout: k=sm((D-lt)/TO); a*=k; sc*=0.92+0.08*k; dy+=25*(1-k)
        if a>0.003:
            cw,ch=max(2,round(CW*sc)),max(2,round(CH*sc))
            im=cv2.resize(img,(cw,ch),interpolation=cv2.INTER_AREA); mk=cv2.resize(mask,(cw,ch))[...,None]*a; bd=cv2.resize(border,(cw,ch))[...,None]*a*0.85
            sh=cv2.resize(shadow,(round((CW+2*PAD)*sc),round((CH+2*PAD)*sc)))[...,None]*a
            cx,cy=540,C['cy']+dy
            x0,y0=round(cx-cw/2),round(cy-ch/2); sx,sy=round(cx-sh.shape[1]/2),round(cy-sh.shape[0]/2)
            reg=fb[sy:sy+sh.shape[0],sx:sx+sh.shape[1]]; reg*=(1-sh[:reg.shape[0],:reg.shape[1]])
            reg=fb[y0:y0+ch,x0:x0+cw]; reg[:]=reg*(1-mk)+im*mk; reg[:]=reg*(1-bd)+255*bd
    enc.stdin.write(np.clip(fb,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); main.wait()
EF=P.get('end_fade',0.4)
subprocess.run(['ffmpeg','-v','error','-y','-i','video_only.mp4','-i','main.mov','-filter_complex',
 f"[1:a]atrim=0:{E},asetpts=PTS-STARTPTS,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,aformat=channel_layouts=stereo,alimiter=limit=0.92:level=false,afade=t=out:st={E-EF}:d={EF}[a]",
 '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest','final.mp4'],check=True)
print('OK')
