"""Edicao dinamica estilo "nutri" (SKILL 4g): so o apresentador + zooms, fatos em amarelo, icones, P&B, flash, cartao.
Uso: python3 -I build_dyn.py <workdir> [final | still t1,t2,...]
workdir: main.mp4, words.json (corrigido), dyn.json, ic/*.png, fonts/Montserrat-ExtraBold.ttf
final renderiza em processos paralelos (um bloco de takes por nucleo) e junta sem recodificar; audio original copiado."""
import json, subprocess, os, sys, re, hashlib
ME=os.path.abspath(__file__)
import numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(sys.argv[1]); cv2.setNumThreads(1)
FPS=30; W,H=1080,1920; WHITE=(255,255,255)
C=json.load(open('dyn.json')); YEL=tuple(C.get('hl_color',(255,230,0))); WORDS=json.load(open('words.json'))
SW,SH,N=C['src_w'],C['src_h'],C['frames']; SEG=C['segments']   # seg: f0,f1,z0,z1,ease,face[x,y],bw,rot
FONT='fonts/Montserrat-ExtraBold.ttf'; _c={}
def text(t,size,color,stroke=5):
    k=(t,size,color,stroke)
    if k not in _c:
        f=ImageFont.truetype(FONT,size); L=t.split('\n'); lh=int(size*1.08)
        w=int(max(f.getlength(x) for x in L))+60; h=lh*len(L)+60; im=Image.new('RGBA',(w,h),(0,0,0,0)); sh=im.copy()
        for i,x in enumerate(L):
            p=(w//2,30+lh*i+lh//2)
            ImageDraw.Draw(sh).text((p[0]+2,p[1]+4),x,font=f,fill=(0,0,0,170),anchor='mm',stroke_width=stroke+1,stroke_fill=(0,0,0,170))
            ImageDraw.Draw(im).text(p,x,font=f,fill=color+(255,),anchor='mm',stroke_width=stroke,stroke_fill=(0,0,0,255))
        _c[k]=np.array(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)),im))
    return _c[k]
def icon(name,h):
    k=('ic',name,h)
    if k not in _c:
        q=Image.open(f'ic/{name}.png').convert('RGBA'); q=q.crop(q.getbbox()); w=round(q.width*h/q.height); q=q.resize((w,h),Image.LANCZOS)
        im=Image.new('RGBA',(w+60,h+60),(0,0,0,0)); s=im.copy(); s.paste((0,0,0,120),(30,40),q.getchannel('A').point(lambda v:v*120//255)); s=s.filter(ImageFilter.GaussianBlur(10))
        im.paste(q,(30,30),q); _c[k]=np.array(Image.alpha_composite(s,im))
    return _c[k]
def card(name,role,done):
    k=('card',done)
    if k not in _c:
        w,h=880,230; im=Image.new('RGBA',(w+80,h+80),(0,0,0,0)); s=im.copy()
        ImageDraw.Draw(s).rounded_rectangle((40,50,40+w,50+h),36,fill=(0,0,0,110)); im=Image.alpha_composite(im,s.filter(ImageFilter.GaussianBlur(14)))
        d=ImageDraw.Draw(im); d.rounded_rectangle((40,40,40+w,40+h),36,fill=(255,255,255,255))
        a=Image.open('ic/avatar.png').convert('RGB').resize((170,170),Image.LANCZOS); m=Image.new('L',(680,680),0); ImageDraw.Draw(m).ellipse((0,0,679,679),fill=255)
        d.ellipse((63,63,247,247),fill=YEL+(255,)); im.paste(a,(70,70),m.resize((170,170),Image.LANCZOS))
        sz=44
        while ImageFont.truetype(FONT,sz).getlength(name)>345: sz-=1
        d.text((272,128),name,font=ImageFont.truetype(FONT,sz),fill=(20,24,32),anchor='lm'); d.text((272,184),role,font=ImageFont.truetype(FONT,26),fill=(120,126,136),anchor='lm')
        bx=(652,117,892,197); d.rounded_rectangle(bx,20,fill=(228,231,236) if done else (0,149,246))
        d.text((772,157),'Seguindo' if done else 'Seguir',font=ImageFont.truetype(FONT,34),fill=(20,24,32) if done else WHITE,anchor='mm'); _c[k]=np.array(im)
    return _c[k]
def blit(fr,sp,cx,cy,sc=1.0,al=1.0,clip=1.0):
    if al<=0 or sc<=0.02: return
    if clip<1: sp=sp.copy(); sp[:,int(sp.shape[1]*clip):,3]=0
    h,w=sp.shape[:2]; M=np.float32([[sc,0,0],[0,sc,0]]); nw,nh=int(np.ceil(w*sc))+2,int(np.ceil(h*sc))+2
    x=cx-w*sc/2; y=cy-h*sc/2; ix,iy=int(np.floor(x)),int(np.floor(y)); M[0,2]=x-ix; M[1,2]=y-iy
    p=sp.astype(np.float32); p[...,:3]*=p[...,3:]/255; p=cv2.warpAffine(p,M,(nw,nh),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
    x0,y0,x1,y1=max(ix,0),max(iy,0),min(ix+nw,W),min(iy+nh,H)
    if x1<=x0 or y1<=y0: return
    p=p[y0-iy:y1-iy,x0-ix:x1-ix]; a=p[...,3:]*al/255
    r=fr[y0:y1,x0:x1]; r[:]=np.clip(r*(1-a)+p[...,2::-1]*al,0,255).astype(np.uint8)
out3=lambda u:1-(1-min(max(u,0),1))**3
def back(u): u=min(max(u,0),1); return 1+2.4*(u-1)**3+1.4*(u-1)**2
CAPS=[]
for k,w in enumerate(WORDS):
    t=re.sub(r'[.,!?;:]','',w['w']).strip(); nx=WORDS[k+1]['s'] if k+1<len(WORDS) else w['e']+0.4
    CAPS.append((w['s'],min(nx,w['e']+0.35),t if w.get('keep') else t.lower(),bool(w.get('hl'))))
HIDE=[tuple(x) for x in C.get('hide',[])]+[(e['t0'],e['t1']) for e in C['events'] if e.get('hide_cap')]     # destaque embaixo: a legenda some enquanto ele esta na tela
def cap_y(t,bw):
    s=next((s for s in SEG if s['f0']<=t*FPS+1e-6<s['f1']),SEG[-1]); return s.get('cap_y') or (C.get('cap_y_bw',1250) if bw else C.get('cap_y',1250))
def soft(fr,cx,cy,w,h):      # blur suave atras da palavra (nao no fundo do video)
    q=C.get('cap_size',78)/78; px,py=95,62; x0,x1=max(0,cx-w//2-px),min(W,cx+w//2+px); y0,y1=cy-h//2-py,cy+h//2+py; r=fr[y0:y1,x0:x1]
    m=np.zeros(r.shape[:2],np.float32); cv2.rectangle(m,(px-int(28*q),py-int(14*q)),(m.shape[1]-px+int(28*q),m.shape[0]-py+int(14*q)),1,-1); m=cv2.GaussianBlur(m,(0,0),20)[...,None]
    b=cv2.GaussianBlur(r,(0,0),16).astype(np.float32)*.68; r[:]=(r*(1-m)+b*m).astype(np.uint8)
def overlays(fr,t,bw):
    for e in C['events']:
        a,b=e['t0'],e['t1']
        if not a<=t<b: continue
        u=t-a; o=min(1,(b-t)/0.12); x,y=e['x'],e['y']; anim=e.get('anim','pop'); sc=1; al=o; clip=1
        if e['kind']=='text':
            s=e['text']
            if 'count' in e: s=s.replace('#',str(round(e['count']*out3(u/0.6))))
            sp=text(s,e.get('size',66),YEL if e.get('hl',True) else WHITE)
        elif e['kind']=='icon': sp=icon(e['name'],e['h'])
        else: sp=card(e['name'],e['role'],t>=e['tap']); sc=1-0.05*np.exp(-((t-e['tap'])/0.06)**2)
        if anim=='pop': sc*=max(0.05,back(u/0.28))
        elif anim=='left': x-=(1-out3(u/0.3))*700; al*=min(1,u/0.15)
        elif anim=='up': y+=(1-back(u/0.4))*700
        elif anim=='type': clip=min(1,0.05+u/0.35)
        if e['kind']=='icon' and u>0.28: y+=5*np.sin((u-0.28)*3)     # leve flutuacao
        blit(fr,sp,x,y,sc,al,clip)
    for a,b,s,hl in CAPS:
        if a<=t<b and s and not any(x<=t<y or 0<=x-a<0.13 for x,y in HIDE):
            z=C.get('cap_size',78); sp=text(s,round(z*1.13) if hl else z,YEL if hl else WHITE,C.get('cap_stroke',max(3,round(z/15.6))))
            if C.get('cap_blur'): soft(fr,540,cap_y(t,bw),sp.shape[1]-60,sp.shape[0]-60)
            blit(fr,sp,540,cap_y(t,bw),(0.82+0.18*back((t-a)/0.14)) if hl else 1)
PH=945; _g=np.clip((np.arange(PH)-780)/(PH-1-780),0,1); PM=(1-_g*_g*(3-2*_g))[:,None,None].astype(np.float32); _p={}
def panel(path,j):   # painel da meia tela (1080x945, um quadro por quadro do take), leitura sequencial
    q=_p.get(path)
    if not q or q[1]>j: q=_p[path]=[cv2.VideoCapture(path),0]
    while q[1]<=j:
        ok,f=q[0].read(); assert ok,(path,j); q[1]+=1
    return f[:PH]
def frame(src,i):
    s=next(s for s in SEG if s['f0']<=i<s['f1']); n=s['f1']-s['f0']; j=i-s['f0']; t=i/FPS
    if s.get('split'):   # meia tela: apresentador desce, painel em cima com mascara suave, sem zoom e sem legenda
        d=C.get('split_shift',0); f=cv2.resize(src,(W,H),interpolation=cv2.INTER_CUBIC); f=cv2.addWeighted(f,1.35,cv2.GaussianBlur(f,(0,0),2),-0.35,0)
        fr=np.vstack([np.repeat(f[:1],d,0),f[:H-d]]) if d else f.copy()
        fr[:PH]=(panel(s['split'],j)*PM+fr[:PH]*(1-PM)).astype(np.uint8); overlays(fr,t,False); return fr
    u=j/max(1,n-1)
    u={'lin':u,'out':out3(u),'punch':out3(j/7),'push':(lambda v:v*v*(3-2*v))(min(j/18,1))}[s.get('ease','lin')]; z=s['z0']+(s['z1']-s['z0'])*u
    if s.get('ease')=='punch': z+=0.03*max(0,j-7)/n
    k=W/SW*z; ax,ay=s['face']; r=np.deg2rad(s.get('rot',0)); c,q=np.cos(r)*k,np.sin(r)*k
    M=np.float64([[c,-q,ax-c*ax*SW/W+q*ay*SW/W],[q,c,ay-q*ax*SW/W-c*ay*SW/W]])     # rosto fica no lugar
    fr=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    fr=cv2.addWeighted(fr,1.35,cv2.GaussianBlur(fr,(0,0),2),-0.35,0)
    if s.get('bw'):
        g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY).astype(np.float32); g=np.clip((g-128)*1.12+118,0,255).astype(np.uint8); fr=cv2.merge([g]*3)
    for f0 in C.get('flash',[]):
        a={-3:.25,-2:.6,-1:.9,0:.75,1:.45,2:.2}.get(i-f0,0)
        if a: fr=cv2.addWeighted(fr,1-a,np.full_like(fr,245),a,0)
    overlays(fr,t,s.get('bw')); return fr
def reader(f0,n):   # conta quadros em vez de -ss: a busca por tempo chegou 1 quadro atrasada
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i','main.mp4','-vf',f'select=gte(n\\,{f0})','-fps_mode','passthrough','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    for _ in range(n):
        b=p.stdout.read(SW*SH*3)
        if len(b)<SW*SH*3: raise RuntimeError(f'faltou quadro apos {f0}')
        yield np.frombuffer(b,np.uint8).reshape(SH,SW,3)
    p.wait()
def nome(a):
    k,f0,f1=a
    dep=[SEG[k],[e for e in C['events'] if e['t0']<f1/FPS and e['t1']>f0/FPS],[c for c in CAPS if c[0]<f1/FPS and c[1]>f0/FPS],HIDE,C.get('flash'),C.get('cap_blur'),C.get('cap_size'),C.get('hl_color'),C.get('cap_y'),C.get('cap_stroke'),C.get('split_shift'),os.path.getmtime(SEG[k]['split']) if SEG[k].get('split') else 0,open(ME).read()]
    out=f"takes/{k:02d}_{hashlib.md5(json.dumps(dep).encode()).hexdigest()[:10]}.mp4"; return out
def chunk(a):
    k,f0,f1=a; os.makedirs('takes',exist_ok=True); out=nome(a)
    if os.path.exists(out): return out      # take sem mudanca: reaproveita
    tmp=out[:-4]+'.part.mp4'
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','1','-preset','fast','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',tmp],stdin=subprocess.PIPE)
    for i,src in enumerate(reader(f0,f1-f0),f0): e.stdin.write(frame(src,i).tobytes())
    e.stdin.close(); assert e.wait()==0; os.replace(tmp,out); return out
def main():
    if sys.argv[2]=='still':
        ims=[cv2.resize(frame(next(reader(round(float(t)*FPS),1)),round(float(t)*FPS)),(360,640),interpolation=cv2.INTER_AREA) for t in sys.argv[3].split(',')]
        ims+=[ims[0]*0]*(-len(ims)%7); cv2.imwrite('still.png',np.vstack([np.hstack(ims[i:i+7]) for i in range(0,len(ims),7)]))
    else:
        jobs=sorted([(k,x['f0'],x['f1']) for k,x in enumerate(SEG)],key=lambda x:x[1]-x[2])     # um arquivo por take, os maiores primeiro
        with ProcessPoolExecutor(os.cpu_count()) as ex: outs=sorted(ex.map(chunk,jobs))
        open('list.txt','w').write(''.join(f"file '{o}'\n" for o in outs))
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-i','main.mp4','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','final.mp4'],check=True); print('OK')
if __name__=='__main__': main()
