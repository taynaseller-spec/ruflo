import sys,json
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
D=sys.argv[1]; F=D+'/fonts/Montserrat-ExtraBold.ttf'
W,H=1080,1920; BG=(255,255,255,245); FG=(20,20,22)
COLS={'L':(110,525),'R':(555,970)}
def shadow(img,box,r):
    sh=Image.new('RGBA',img.size,(0,0,0,0)); b=(box[0],box[1]+6,box[2],box[3]+6)
    ImageDraw.Draw(sh).rounded_rectangle(b,r,fill=(0,0,0,70)); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
def card(img,box,lines,emoji,fs=50):
    shadow(img,box,22)
    d=ImageDraw.Draw(img); f=ImageFont.truetype(F,fs)
    x0,y0,x1,y1=box; d.rounded_rectangle(box,22,fill=BG)
    lh=fs*1.18; ty=y0+(y1-y0-lh*len(lines))/2
    em=Image.open(emoji).convert('RGBA').resize((int(fs*0.95),)*2,Image.LANCZOS)
    for i,l in enumerate(lines):
        tw=d.textlength(l,font=f); extra=(em.width+12) if i==len(lines)-1 else 0
        tx=(x0+x1-tw-extra)/2; y=ty+i*lh
        d.text((tx,y),l,font=f,fill=FG)
        if extra: img.alpha_composite(em,(int(tx+tw+12),int(y+fs*0.22)))
hd=Image.new('RGBA',(W,H),(0,0,0,0))
card(hd,(555,130,970,330),['AJUDA O','COLÁGENO'],D+'/em/check.png')
card(hd,(110,130,525,330),['NEM FAZ','CÓCEGAS'],D+'/em/x.png')
hd.save(D+'/ov/header.png')
items=json.load(open(D+'/items.json'))
for k,it in enumerate(items):
    img=Image.new('RGBA',(W,H),(0,0,0,0)); x0,x1=COLS[it['side']]; cx=(x0+x1)//2
    S=290; ph=Image.open(D+'/'+it['img']).convert('RGB')
    if 'crop' in it: ph=ph.crop(tuple(it['crop']))
    fx,fy=it.get('focus',(0.5,0.5)); ph=ImageOps.fit(ph,(S,S),Image.LANCZOS,centering=(fx,fy)).convert('RGBA')
    m=Image.new('L',(S,S),0); ImageDraw.Draw(m).rounded_rectangle((0,0,S-1,S-1),20,fill=255); ph.putalpha(m)
    py=355; img.alpha_composite(ph,(cx-S//2,py))
    d=ImageDraw.Draw(img); f=ImageFont.truetype(F,38); lines=it['label'].split('|')
    lw=max(d.textlength(l,font=f) for l in lines); lh=46; bw=lw+40; bh=lh*len(lines)+22
    by=py+S-30; shadow(img,(cx-bw/2,by,cx+bw/2,by+bh),16); d=ImageDraw.Draw(img); d.rounded_rectangle((cx-bw/2,by,cx+bw/2,by+bh),16,fill=BG)
    for i,l in enumerate(lines): d.text((cx-d.textlength(l,font=f)/2,by+9+i*lh),l,font=f,fill=FG)
    img.save(D+f'/ov/i{k}.png')
print('ok')
