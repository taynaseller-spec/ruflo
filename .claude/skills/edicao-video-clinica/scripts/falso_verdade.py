# overlay FALSO/VERDADE: gera frames RGBA em stdout
import sys,json
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
D=sys.argv[1]; cfg=json.load(open(D+'/fv.json'))
W,H,FPS=1080,1920,30; N=int(cfg['end']*FPS)
F=cfg['font']; FG=(22,22,24)
def ease_o(x): x=min(max(x,0),1); return 1-(1-x)**3
def ease_io(x): x=min(max(x,0),1); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def shadowed(img,r,pad=24,alpha=80,blur=12,dy=8):
    w,h=img.size; out=Image.new('RGBA',(w+2*pad,h+2*pad),(0,0,0,0))
    sh=Image.new('RGBA',out.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+dy,pad+w,pad+h+dy),r,fill=(0,0,0,alpha))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); out.alpha_composite(img,(pad,pad)); return out
def sticker(path,S):
    im=Image.open(path).convert('RGBA'); im.thumbnail((S,S),Image.LANCZOS)
    pad=40; out=Image.new('RGBA',(S+2*pad,S+2*pad),(0,0,0,0)); x=pad+(S-im.width)//2; y=pad+(S-im.height)//2
    sh=Image.new('RGBA',out.size,(0,0,0,0)); a=Image.new('L',out.size,0); a.paste(im.getchannel('A').point(lambda v:int(v*0.35)),(x,y+10))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(14))); out.alpha_composite(sh); out.alpha_composite(im,(x,y)); return out
def tile(path,S,crop=None,focus=(.5,.5),border=10,r=30):
    ph=Image.open(path).convert('RGB')
    if crop: ph=ph.crop(tuple(crop))
    ph=ImageOps.fit(ph,(S-2*border,S-2*border),Image.LANCZOS,centering=tuple(focus)).convert('RGBA')
    m=Image.new('L',ph.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,ph.width-1,ph.height-1),max(r-border,6),fill=255); ph.putalpha(m)
    t=Image.new('RGBA',(S,S),(0,0,0,0)); ImageDraw.Draw(t).rounded_rectangle((0,0,S-1,S-1),r,fill=(255,255,255,255)); t.alpha_composite(ph,(border,border)); return t
def pill(text,fs,emoji=None,padx=34,pady=18):
    f=ImageFont.truetype(F,fs); d=ImageDraw.Draw(Image.new('RGBA',(1,1)))
    tw=d.textlength(text,font=f); ew=int(fs*0.9)+12 if emoji else 0
    w=int(tw+ew+2*padx); h=int(fs*1.25+2*pady)
    im=Image.new('RGBA',(w,h),(0,0,0,0)); dd=ImageDraw.Draw(im); dd.rounded_rectangle((0,0,w-1,h-1),h//2,fill=(255,255,255,250))
    dd.text((padx,pady+fs*0.08),text,font=f,fill=FG)
    if emoji:
        e=Image.open(emoji).convert('RGBA').resize((int(fs*0.9),)*2,Image.LANCZOS); im.alpha_composite(e,(int(padx+tw+12),int((h-e.height)/2)))
    return shadowed(im,h//2,alpha=60)
def paste_c(base,im,cx,cy,scale=1.0,alpha=1.0):
    if scale!=1.0: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
    if alpha<1.0:
        a=im.getchannel('A').point(lambda v:int(v*alpha)); im=im.copy(); im.putalpha(a)
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
hdr={s:pill(cfg['headers'][s]['text'],cfg['hdr_fs'],D+'/'+cfg['headers'][s]['emoji']) for s in 'FV'}
HX={'F':cfg['col_x'][0],'V':cfg['col_x'][1]}; HY=cfg['hdr_y']
BIG=cfg['big']; TH=cfg['thumb']; BC=cfg['big_center']
items=[]; cnt={'F':0,'V':0}
for it in cfg['items']:
    big=sticker(D+'/'+it['sticker'],it.get('size',BIG)) if it.get('sticker') else shadowed(tile(D+'/'+it['img'],BIG,it.get('crop'),it.get('focus',(.5,.5))),30,pad=40,alpha=90,blur=18,dy=12)
    lab=pill(it['label'],cfg['lab_fs']) if it.get('label') else None
    k=cnt[it['side']]; cnt[it['side']]+=1
    slot=(HX[it['side']], cfg['slot_y0']+k*(TH+cfg['slot_gap'])+TH/2)
    items.append(dict(it,bigim=big,lab=lab,slot=slot,c=it.get('pos',BC),fs=TH/it.get('size',BIG)))
extras=[dict(e,bigim=sticker(D+'/'+e['sticker'],e.get('size',BIG)) if e.get('sticker') else shadowed(tile(D+'/'+e['img'],BIG,e.get('crop'),e.get('focus',(.5,.5))),30,pad=40,alpha=90,blur=18,dy=12),lab=pill(e['label'],cfg['lab_fs']) if e.get('label') else None,c=e.get('pos',BC)) for e in cfg.get('extras',[])]
OUT=cfg['clear_at']; MV=0.7; IN=0.35
cache=None; ckey=None
for n in range(N):
    t=n/FPS; ga=1.0-ease_o((t-OUT)/0.3) if t>=OUT else 1.0
    key=[round(ga,3)]; active=[]
    for it in items:
        s,m=it['show'],it['move']
        if t<s: continue
        if t<m: key.append((it['label'],round(min((t-s)/IN,1),3),0)); 
        else: key.append((it['label'],1,round(min((t-m)/MV,1),3)))
    for e in extras:
        if e['show']<=t<e['hide']: key.append((e.get('label') or e['sticker'],round(min((t-e['show'])/0.25,1,(e['hide']-t)/0.25),3)))
    pulse={}
    for it in items:
        dt=t-(it['move']+MV)
        if 0<=dt<0.35: pulse[it['side']]=dt
    key.append(tuple(sorted((k,round(v,2)) for k,v in pulse.items())))
    key=tuple(key)
    if key!=ckey:
        fr=Image.new('RGBA',(W,H),(0,0,0,0))
        if ga>0:
            for s in 'FV':
                sc=1.0
                if s in pulse: import math; sc=1+0.05*math.sin(math.pi*pulse[s]/0.35)
                paste_c(fr,hdr[s],HX[s],HY,sc,ga)
            for it in items:
                s,m=it['show'],it['move']
                if t<s: continue
                bsc=BIG/ (BIG+80)  # not used
                if t<m:
                    p=ease_o((t-s)/IN); sc=0.9+0.1*p
                    paste_c(fr,it['bigim'],it['c'][0],it['c'][1],sc,p*ga)
                    if it['lab']: paste_c(fr,it['lab'],it['c'][0],it['c'][1]+BIG/2+cfg['lab_gap'],sc,p*ga)
                else:
                    p=min(max((t-m)/MV,0),1); fs=it['fs']; C=it['c']
                    ps=ease_o(min(p*1.4,1)); px=ease_o(min(p*1.25,1)); py=ease_io(max(0,(p-0.25)/0.75))
                    sc=1+(fs-1)*ps
                    cx=C[0]+(it['slot'][0]-C[0])*px; cy=C[1]+(it['slot'][1]-C[1])*py
                    paste_c(fr,it['bigim'],cx,cy,sc,ga)
                    la=max(0,1-p/0.35)
                    if la>0 and it['lab']: paste_c(fr,it['lab'],C[0],C[1]+BIG/2+cfg['lab_gap'],1.0,la*ga)
            for e in extras:
                if e['show']<=t<e['hide']:
                    a=min((t-e['show'])/0.25,1,(e['hide']-t)/0.25); p=ease_o(a); sc=0.9+0.1*p
                    paste_c(fr,e['bigim'],e['c'][0],e['c'][1],sc,p*ga)
                    if e['lab']: paste_c(fr,e['lab'],e['c'][0],e['c'][1]+BIG/2+cfg['lab_gap'],sc,p*ga)
        cache=fr.tobytes(); ckey=key
    sys.stdout.buffer.write(cache)
