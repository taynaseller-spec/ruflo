"""Half-screen scenes (1080x960) in the 'Ralf reference' style: navy radial background, white pill
labels, 3D blocks (gold = money, green = paid / consórcio), white 'carta de crédito' cards with stamps.
Cue times = seconds from the scene start (take them from words.json). Content stays at y<640.
Usage: graphics3.py <outdir> <scene_name> <duration>      (scenes of the 'ricos + consórcio' video)"""
import sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS=30; W,H=1080,960; S=2
FD='/usr/share/fonts/opentype/inter/'
WHITE=(250,250,248); INK=(18,20,28); GOLD=(244,196,48); GOLD_T=(255,222,110); GOLD_S=(196,150,28)
GREEN=(74,222,128); GREEN_T=(140,240,170); GREEN_S=(40,170,95); RED=(230,40,48); MUTED=(170,185,215)
_fc={}
def F(w,s):
    k=(w,s)
    if k not in _fc: _fc[k]=ImageFont.truetype(FD+{'xb':'Inter-ExtraBold.otf','b':'Inter-Bold.otf','bl':'Inter-Black.otf'}[w],int(s*S))
    return _fc[k]
def cl(x,a=0.0,b=1.0): return max(a,min(b,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def sm(x): x=cl(x); return x*x*(3-2*x)
def back(x): x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2     # overshoot pop
def pr(t,c,d=0.35): return eo((t-c)/d)
def A(c,a): return tuple(c)+(int(255*cl(a)),)
_bg=None
def bg(t):
    global _bg
    if _bg is None:
        im=Image.new('RGB',(W,H),(6,11,34)); g=Image.new('L',(W,H),0)
        ImageDraw.Draw(g).ellipse([90,-120,990,620],fill=255); g=g.filter(ImageFilter.GaussianBlur(170))
        _bg=Image.composite(Image.new('RGB',(W,H),(32,48,104)),im,g)
    return _bg.resize((W*S,H*S),Image.BILINEAR).convert('RGBA')
def text(d,x,y,s,w,size,col,a,anchor='mm'):
    if a>0: d.text((x*S,y*S),s,font=F(w,size),fill=A(col,a),anchor=anchor)
def pill(d,cx,cy,s,a,fill=WHITE,col=INK,size=34,pop=None):
    if a<=0: return
    k=back(pop) if pop is not None else 1; size=size*max(0.05,k)
    f=F('xb',size); tw=f.getlength(s)/S; h=size*1.55; w=tw+size*1.3
    d.rounded_rectangle([(cx-w/2)*S,(cy-h/2)*S,(cx+w/2)*S,(cy+h/2)*S],int(h/2*S),fill=A(fill,a))
    d.text((cx*S,cy*S),s,font=f,fill=A(col,a),anchor='mm')
def block(d,cx,base,w,h,dep,top,front,side,a):
    """3D box standing on `base` (y of front bottom edge), depth goes up-right."""
    if a<=0 or h<=1: return
    x0,x1,y0=cx-w/2,cx+w/2,base-h; dx,dy=dep*0.55,-dep*0.45
    P=lambda pts:[(x*S,y*S) for x,y in pts]
    d.polygon(P([(x1,y0),(x1+dx,y0+dy),(x1+dx,base+dy),(x1,base)]),fill=A(side,a))
    d.polygon(P([(x0,y0),(x0+dx,y0+dy),(x1+dx,y0+dy),(x1,y0)]),fill=A(top,a))
    d.rectangle([x0*S,y0*S,x1*S,base*S],fill=A(front,a))
def card(img,cx,cy,w,h,ang,title,a,stamp=None,sa=0.0,scol=GREEN_S):
    if a<=0: return
    L=Image.new('RGBA',(int(w*S)+80,int(h*S)+80),(0,0,0,0)); d=ImageDraw.Draw(L); o=40
    d.rounded_rectangle([o+8,o+14,o+w*S+8,o+h*S+14],18,fill=(0,0,0,int(70*a)))
    d.rounded_rectangle([o,o,o+w*S,o+h*S],18,fill=A(WHITE,a))
    d.text((o+w*S/2,o+h*S*(0.42 if stamp else 0.5)),title,font=F('xb',h*0.17),fill=A(INK,a),anchor='mm')
    if stamp and sa>0:
        k=1+0.6*(1-eo(sa)); f=F('xb',h*0.13*k); tw=f.getlength(stamp); sh=h*0.2*k*S
        sx,sy=o+w*S*0.68,o+h*S*0.74
        st=Image.new('RGBA',(int(tw+60),int(sh+30)),(0,0,0,0)); sd=ImageDraw.Draw(st)
        sd.rounded_rectangle([6,6,tw+50,sh+20],10,outline=A(scol,sa),width=int(5*k),fill=A((240,255,244) if scol==GREEN_S else (255,240,240),sa))
        sd.text(((tw+56)/2,(sh+26)/2),stamp,font=f,fill=A(scol,sa),anchor='mm'); st=st.rotate(9,expand=True,resample=Image.BICUBIC)
        L.alpha_composite(st,(int(sx-st.width/2),int(sy-st.height/2)))
    L=L.rotate(ang,expand=True,resample=Image.BICUBIC)
    img.alpha_composite(L,(int(cx*S-L.width/2),int(cy*S-L.height/2)))
def house(d,cx,cy,s,a,col=WHITE):
    if a<=0: return
    P=lambda pts:[((cx+x*s)*S,(cy+y*s)*S) for x,y in pts]
    d.polygon(P([(-0.62,-0.05),(0,-0.62),(0.62,-0.05)]),fill=A(col,a))
    d.rectangle([(cx-0.46*s)*S,(cy-0.08*s)*S,(cx+0.46*s)*S,(cy+0.55*s)*S],fill=A(col,a))
    d.rectangle([(cx-0.12*s)*S,(cy+0.15*s)*S,(cx+0.12*s)*S,(cy+0.55*s)*S],fill=A((32,48,104),a))
def arrow(d,x0,y0,x1,y1,k,a,col=WHITE,w=10):
    if a<=0 or k<=0: return
    xe,ye=x0+(x1-x0)*k,y0+(y1-y0)*k; d.line([x0*S,y0*S,xe*S,ye*S],fill=A(col,a),width=w*S)
    ang=math.atan2(ye-y0,xe-x0); h=w*2.6
    d.polygon([(xe*S+math.cos(ang)*h*S,ye*S+math.sin(ang)*h*S),(xe*S+math.cos(ang+2.4)*h*S,ye*S+math.sin(ang+2.4)*h*S),(xe*S+math.cos(ang-2.4)*h*S,ye*S+math.sin(ang-2.4)*h*S)],fill=A(col,a))
def lock(d,cx,cy,s,a,col=GOLD):
    if a<=0: return
    d.arc([(cx-0.32*s)*S,(cy-0.75*s)*S,(cx+0.32*s)*S,(cy-0.05*s)*S],180,360,fill=A(col,a),width=int(0.12*s*S))
    d.line([(cx-0.32*s)*S,(cy-0.4*s)*S,(cx-0.32*s)*S,(cy-0.1*s)*S],fill=A(col,a),width=int(0.12*s*S))
    d.line([(cx+0.32*s)*S,(cy-0.4*s)*S,(cx+0.32*s)*S,(cy-0.1*s)*S],fill=A(col,a),width=int(0.12*s*S))
    d.rounded_rectangle([(cx-0.5*s)*S,(cy-0.15*s)*S,(cx+0.5*s)*S,(cy+0.55*s)*S],int(0.1*s*S),fill=A(col,a))
def coins(d,cx,base,t,t0,a):
    for i in range(7):
        u=((t-t0)*0.6+i/7)%1.0
        if t<t0+i*0.12: continue
        x=cx+70*math.sin(i*2.1+u*3); y=base-u*260; r=14
        d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=A(GOLD_T,a*(1-u)),outline=A(GOLD_S,a*(1-u)),width=3*S)
def gold(d,cx,base,w,h,a,dep=70): block(d,cx,base,w,h,dep,GOLD_T,GOLD,GOLD_S,a)
def green(d,cx,base,w,h,a,dep=70): block(d,cx,base,w,h,dep,GREEN_T,GREEN,GREEN_S,a)
# ---------- scenes (cue times relative to the scene start) ----------
def s_hook(img,d,t):
    gold(d,330,380,170,190*eo(t/0.6)+20,pr(t,0))
    pill(d,345,120,'MUITO DINHEIRO',pr(t,1.4,0.2),pop=(t-1.4)/0.3)
    arrow(d,470,250,620,250,sm((t-2.2)/0.4),pr(t,2.2))
    card(img,800,250,330,190,-6+4*(1-eo((t-2.5)/0.4)),'CONSÓRCIO',pr(t,2.5,0.25))
    text(d,540,480,'QUEM TEM MUITO DINHEIRO','bl',58,WHITE,1)
    text(d,540,560,'ESTÁ ENTRANDO EM CONSÓRCIO','bl',52,GOLD,1)
def s_20mi(img,d,t):
    h=330*eo((t-0.1)/0.7)
    gold(d,420,560,230,h+10,pr(t,0.05)); coins(d,460,560-h-40,t,2.4,pr(t,2.4))
    pill(d,430,110,'R$ 20 MILHÕES',pr(t,0.8,0.2),pop=(t-0.8)/0.3,size=40)
    pill(d,800,330,'APLICADOS',pr(t,1.35,0.2),pop=(t-1.35)/0.3)
    pill(d,800,420,'VIVENDO DE RENDA',pr(t,2.0,0.2),fill=GREEN,pop=(t-2.0)/0.3)
def s_compra(img,d,t):
    house(d,300,270,190,pr(t,0.75,0.25)*1)
    pill(d,300,470,'BOM IMÓVEL',pr(t,0.8,0.2),pop=(t-0.8)/0.3)
    pill(d,300,550,'OPORTUNIDADE',pr(t,1.25,0.2),fill=GOLD,pop=(t-1.25)/0.3)
    pill(d,740,150,'COMPRA',pr(t,2.4,0.2),fill=GREEN,pop=(t-2.4)/0.3,size=40)
    gold(d,700,560,120,140*eo((t-2.9)/0.5)+5,pr(t,2.9)); gold(d,850,560,120,300*eo((t-3.5)/0.6)+5,pr(t,3.5))
    arrow(d,640,430,860,250,sm((t-3.5)/0.5),pr(t,3.5),col=GREEN)
def s_cartas(img,d,t):
    gold(d,250,560,170,250*eo((t-0.1)/0.6)+10,pr(t,0.05))
    pill(d,265,190,'JEITO DE SEMPRE',pr(t,0.9,0.2),pop=(t-0.9)/0.3,size=30)
    for i in range(3):
        c=2.25+0.18*i; k=eo((t-c)/0.4)
        card(img,740+60*(1-k)+i*28,300-i*55,330,180,-8+i*6,'CARTA DE CRÉDITO',pr(t,c,0.25))
    pill(d,760,560,'R$ 6 MILHÕES EM CONSÓRCIO',pr(t,4.2,0.2),fill=GOLD,pop=(t-4.2)/0.3,size=32)
def s_depois(img,d,t):
    card(img,280,280,330,190,-6,'CARTA DE CRÉDITO',pr(t,0,0.2))
    pill(d,280,480,'COMPRA HOJE',pr(t,0.9,0.2),pop=(t-0.9)/0.3)
    arrow(d,480,280,640,280,sm((t-1.5)/0.5),pr(t,1.5))
    house(d,820,250,190,pr(t,2.3,0.25),col=GOLD)
    pill(d,820,480,'COMPRA DEPOIS',pr(t,2.45,0.2),fill=GOLD,pop=(t-2.45)/0.3)
def s_contempla(img,d,t):
    card(img,300,290,360,210,-6,'CARTA DE CRÉDITO',pr(t,0,0.2),stamp='CONTEMPLADA',sa=cl((t-0.35)/0.25))
    arrow(d,510,290,600,290,sm((t-1.2)/0.3),pr(t,1.2))
    for i,(x,y) in enumerate([(700,200),(880,200),(790,390)]): house(d,x,y,130,pr(t,1.5+0.2*i,0.25),col=WHITE)
    pill(d,540,570,'IMÓVEIS QUE JÁ COMPRARIA',pr(t,1.9,0.2),pop=(t-1.9)/0.3,size=32)
def s_semmexer(img,d,t):
    gold(d,290,520,210,330,1); pill(d,300,110,'R$ 20 MI APLICADOS',1,size=30)
    lock(d,300,350,110,pr(t,1.85,0.25),col=INK)
    card(img,780,250,320,180,6,'CARTAS',pr(t,0.95,0.25))
    pill(d,780,420,'COMPRAM O IMÓVEL',pr(t,1.2,0.2),fill=GREEN,pop=(t-1.2)/0.3,size=30)
    pill(d,540,575,'SEM MEXER NO DINHEIRO APLICADO',pr(t,1.9,0.2),fill=RED,col=WHITE,pop=(t-1.9)/0.3,size=32)
def s_quem(img,d,t):
    text(d,540,85,'QUEM FICA MAIS RICO?','bl',60,WHITE,1)
    gold(d,280,530,170,160*eo((t-0.2)/0.6)+5,pr(t,0.15))
    pill(d,290,585,'SÓ DINHEIRO PRÓPRIO',pr(t,0.3,0.2),size=28)
    gold(d,760,530,170,160*eo((t-1.6)/0.6)+5,pr(t,1.55))
    green(d,760,370,170,150*eo((t-3.7)/0.5),pr(t,3.7))
    pill(d,770,585,'PRÓPRIO + CONSÓRCIO',pr(t,1.7,0.2),fill=GOLD,size=28)
    pill(d,790,185,'+ CONSÓRCIO',pr(t,3.9,0.2),fill=GREEN,pop=(t-3.9)/0.3,size=30)
def s_comenta(img,d,t):
    b=pr(t,0.0,0.3); d.rounded_rectangle([170*S,150*S,910*S,400*S],40*S,fill=A(WHITE,b))
    d.polygon([(280*S,398*S),(350*S,398*S),(250*S,470*S)],fill=A(WHITE,b))
    s='ESTRATÉGIA'; k=int(cl((t-0.2)/0.6)*len(s)+0.999) if t>0.2 else 0
    text(d,540,275,s[:k]+('|' if (t*2)%1<0.5 and k<len(s) else ''),'bl',84,INK,b)
    pill(d,540,95,'COMENTA AQUI EMBAIXO',pr(t,0,0.2),fill=GOLD,size=32)
    pill(d,540,540,'+ SEGUIR',pr(t,2.45,0.2),fill=GREEN,pop=(t-2.45)/0.3,size=40)
SCENES={k[2:]:v for k,v in globals().items() if k.startswith('s_')}
def frame(name,t):
    img=bg(t); d=ImageDraw.Draw(img); SCENES[name](img,d,t)
    return img.convert('RGB').resize((W,H),Image.LANCZOS)
def render(name,dur,out,off=0.0):   # off: start the scene's timeline later (scene shortened at the front)
    n=round((dur+0.7)*FPS)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(name,off+i/FPS).tobytes())
    p.stdin.close(); p.wait()
if __name__=='__main__':
    if sys.argv[2]=='preview':   # preview.jpg: last frame of every scene
        ims=[frame(k,6.0) for k in SCENES]; o=Image.new('RGB',(W*3,H*((len(ims)+2)//3)))
        for i,im in enumerate(ims): o.paste(im,((i%3)*W,(i//3)*H))
        o.resize((o.width//3,o.height//3)).save(f'{sys.argv[1]}/preview.jpg')
    else:
        off=float(sys.argv[4]) if len(sys.argv)>4 else 0.0
        render(sys.argv[2],float(sys.argv[3]),f'{sys.argv[1]}/g_{sys.argv[2]}'+(f'_{sys.argv[4]}' if off else '')+'.mp4',off)
