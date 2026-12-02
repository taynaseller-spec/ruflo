"""Animated half-screen scenes (1080x960) for the consórcio x financiamento video (2026-12-02).
Reuses graphics2 primitives (navy background, floating particles). Cue times = seconds from scene
start, taken from words.json. Usage: graphics3.py <outdir> <scene_name> <duration>"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from graphics2 import *          # noqa: F401,F403  (F,cl,eo,sm,pr,A,text,rr,check,cross,warn,plane,line_in,kicker,...)
import graphics2 as g2

def house(d,cx,cy,s,col,a,w=8):
    if a<=0: return
    d.line([((cx-s)*S,(cy-s*0.1)*S),(cx*S,(cy-s)*S),((cx+s)*S,(cy-s*0.1)*S)],fill=A(col,a),width=w*S,joint='curve')
    rr(d,[cx-s*0.75,cy-s*0.3,cx+s*0.75,cy+s*0.75],8,ol=col,w=w,a=a)
    rr(d,[cx-s*0.18,cy+s*0.2,cx+s*0.18,cy+s*0.75],6,fill=col,a=a)
def arrow_up(d,cx,cy,s,col,a):
    if a<=0: return
    d.polygon([(cx*S,(cy-s)*S),((cx+s*0.8)*S,cy*S),((cx+s*0.28)*S,cy*S),((cx+s*0.28)*S,(cy+s)*S),
               ((cx-s*0.28)*S,(cy+s)*S),((cx-s*0.28)*S,cy*S),((cx-s*0.8)*S,cy*S)],fill=A(col,a))
def pill(d,cx,cy,s,size,fill,txtcol,a,pad=34):
    if a<=0: return
    w=F('xb',size).getlength(s)/S+pad*2; h=size*1.6; k=0.85+0.15*eo(a)
    rr(d,[cx-w/2*k,cy-h/2*k,cx+w/2*k,cy+h/2*k],int(h/2),fill=fill,a=a); text(d,cx,cy,s,'xb',int(size*k),txtcol,a)
def bank(d,cx,cy,s,a):
    if a<=0: return
    d.polygon([((cx-s)*S,(cy-s*0.45)*S),(cx*S,(cy-s)*S),((cx+s)*S,(cy-s*0.45)*S)],fill=A(MUTED,a))
    for i in range(4):
        x=cx-s*0.72+i*s*0.48; rr(d,[x-s*0.1,cy-s*0.38,x+s*0.1,cy+s*0.55],4,fill=MUTED,a=a)
    rr(d,[cx-s,cy+s*0.6,cx+s,cy+s*0.78],4,fill=MUTED,a=a)
def coin(d,cx,cy,r,a,sym='R$'):
    if a<=0: return
    d.ellipse([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],fill=A(GOLD,a)); text(d,cx,cy,sym,'xb',int(r*0.8),BG0,a)
def money(n):
    return f'R$ {n} MIL'

# ---------------- scenes (local time t) ----------------
def s_dificil(d,t):           # 0.00-6.20  Comprar ... difícil, manter ... mais difícil ainda
    house(d,540,150,85,WHITE,pr(t,0.05))
    line_in(d,t,0.2,300,'COMPRAR FINANCIADO','xb',54)
    pill(d,540,385,'DIFÍCIL',44,GOLD,BG0,pr(t,2.05,0.3))
    line_in(d,t,2.6,490,'MANTER?','xb',62,WHITE)
    pill(d,540,580,'MAIS DIFÍCIL AINDA',44,RED,WHITE,pr(t,5.15,0.3))
def s_juros(d,t):             # 6.20-11.00  bancos subiram muito a taxa de juros
    bank(d,200,170,95,pr(t,0.15)); text(d,200,300,'BANCOS','b',34,MUTED,pr(t,0.5))
    x0,x1,y0,y1=360,960,110,330
    for i in range(4):
        y=y0+(y1-y0)*i/3; d.line([(x0*S,y*S),(x1*S,y*S)],fill=A(WHITE,0.10*pr(t,0.2)),width=S)
    pts=[(0,.15),(.15,.2),(.3,.18),(.45,.35),(.6,.42),(.75,.62),(.9,.8),(1,.95)]
    p=sm((t-0.8)/1.6); seg=[]
    for i in range(len(pts)-1):
        (ua,va),(ub,vb)=pts[i],pts[i+1]
        if p<=ua: break
        k=min(1,(p-ua)/(ub-ua)); u=ua+(ub-ua)*k; v=va+(vb-va)*k
        if not seg: seg.append((x0+(x1-x0)*ua,y1-(y1-y0)*va))
        seg.append((x0+(x1-x0)*u,y1-(y1-y0)*v))
    if len(seg)>1:
        d.line([(x*S,y*S) for x,y in seg],fill=A(RED,1),width=10*S,joint='curve')
        x,y=seg[-1]; d.ellipse([(x-14)*S,(y-14)*S,(x+14)*S,(y+14)*S],fill=A(RED,1))
    line_in(d,t,2.3,450,'TAXA DE JUROS','xb',66)
    arrow_up(d,840,450,40,RED,pr(t,2.5)*(1 if t<2.5 else 1));
    line_in(d,t,1.5,550,'SUBIU MUITO','b',46,RED)
def s_renda(d,t):             # 11.00-16.57  imóvel de 400, 500 mil, renda > 15 mil mensais
    kicker(d,t,0.05,85,'PARA FINANCIAR UM IMÓVEL DE')
    a4=pr(t,0.75)*(1-sm((t-1.45)/0.2)); a5=pr(t,1.55)
    text(d,540,180+20*(1-a4),money(400),'xb',84,WHITE,a4); text(d,540,180+20*(1-a5),money(500),'xb',84,WHITE,a5)
    line_in(d,t,2.3,300,'SUA RENDA PRECISA PASSAR DE','b',40,MUTED)
    n=int(15*sm((t-3.0)/1.2)); a=pr(t,2.9)
    text(d,540,420,f'R$ {n} MIL','xb',110,GOLD,a)
    line_in(d,t,4.85,530,'POR MÊS','xb',50,WHITE)
def s_distratos(d,t):         # 16.57-19.33  e não para por aí. Os distratos estão crescendo muito
    line_in(d,t,0.05,95,'E NÃO PARA POR AÍ...','b',40,MUTED)
    base=480
    for i,h in enumerate([70,110,160,220,290]):
        a=pr(t,1.4+i*0.18); x=250+i*120; hh=h*sm((t-1.4-i*0.18)/0.5)
        rr(d,[x-40,base-hh,x+40,base],10,fill=RED if i==4 else (120,140,170),a=a)
    arrow_up(d,880,250,55,RED,pr(t,2.0))
    line_in(d,t,1.25,560,'DISTRATOS CRESCENDO','xb',56)
def s_sinal(d,t):             # 19.33-24.40  deu um sinal, pagou durante a obra e não consegue pagar
    kicker(d,t,0.1,85,'QUEM COMPROU NA PLANTA')
    steps=[(0.95,'SINAL',GREEN,'ok'),(2.5,'OBRA',GREEN,'ok'),(4.0,'PARCELAS',RED,'x')]
    for i,(c,s,col,k) in enumerate(steps):
        x=220+320*i; a=pr(t,c)
        if i>0:
            k2=sm((t-c+0.35)/0.35); d.line([((x-320+70)*S,260*S),((x-320+70+180*k2)*S,260*S)],fill=A(MUTED,0.7*k2),width=6*S)
        d.ellipse([(x-62)*S,(260-62)*S,(x+62)*S,(260+62)*S],fill=A(col,a))
        (check if k=='ok' else cross)(d,x,260,58,WHITE,a)
        text(d,x,375,s,'xb',40,WHITE,a)
    line_in(d,t,4.05,520,'NÃO CONSEGUE PAGAR','xb',58,RED)
def s_perdeu(d,t):            # 24.40-27.13  perdeu muito dinheiro, desistiram no meio do caminho
    for i in range(7):
        c=0.15+i*0.12; k=t-c
        if k>0:
            x=200+i*115; y=120+260*(k/1.4)**1.6+40*math.sin(i)
            coin(d,x,min(y,560),42,max(0,1-k/1.6)*pr(t,c,0.2))
    line_in(d,t,0.2,250,'PERDEU MUITO','xb',72,WHITE); line_in(d,t,0.35,340,'DINHEIRO','xb',72,RED)
    line_in(d,t,1.4,470,'DESISTIU NO MEIO','b',48,MUTED); line_in(d,t,1.55,540,'DO CAMINHO','b',48,MUTED)
def s_continuar(d,t):         # 27.13-30.70  quem consegue financiar agora, vai conseguir continuar pagando?
    line_in(d,t,0.3,120,'CONSEGUIU FINANCIAR?','b',44,MUTED)
    line_in(d,t,2.2,260,'VAI CONSEGUIR','xb',66); line_in(d,t,2.35,350,'CONTINUAR PAGANDO','xb',66,GOLD)
    a=pr(t,2.9,0.3); sc=1+0.08*math.sin(max(0,t-3.2)*5)
    text(d,540,500,'?','xb',int(120*sc),RED,a)
def s_custo(d,t):             # 30.70-32.07  o custo de vida está lá em cima
    line_in(d,t,0.15,230,'CUSTO DE VIDA','xb',78)
    y=480-60*sm((t-0.8)/0.5); arrow_up(d,540,y,70,RED,pr(t,0.75))
def s_planejar(d,t):          # 32.07-36.27  planejar, estratégia, muita calma
    kicker(d,t,0.15,90,'PARA QUEM VAI COMPRAR')
    for i,(c,s) in enumerate([(1.4,'PLANEJAMENTO'),(2.55,'ESTRATÉGIA'),(3.5,'MUITA CALMA')]):
        a=pr(t,c); y=200+120*i; x=250+30*(1-a)
        d.ellipse([(x-42)*S,(y-42)*S,(x+42)*S,(y+42)*S],fill=A(GREEN,a)); check(d,x,y,44,WHITE,a)
        text(d,x+75,y,s,'xb',60,WHITE,a,anchor='lm')
def s_consorcio(d,t):         # 36.27-41.50  consórcio: sem juros, sem taxa de banco, sem aprovação
    pill(d,540,105,'CONSÓRCIO',58,GOLD,BG0,pr(t,0.3,0.35))
    for i,(c,s) in enumerate([(1.05,'SEM JUROS'),(2.65,'SEM TAXA DE BANCO'),(4.1,'SEM APROVAÇÃO DO BANCO')]):
        a=pr(t,c); y=245+115*i; x=170+30*(1-a)
        d.ellipse([(x-36)*S,(y-36)*S,(x+36)*S,(y+36)*S],fill=A(GREEN,a)); check(d,x,y,38,WHITE,a)
        text(d,x+62,y,s,'xb',52,WHITE,a,anchor='lm')
def s_carta(d,t):             # 41.50-44.90  compra quando tiver a carta na mão, sem apertar o orçamento
    line_in(d,t,0.35,90,'VOCÊ COMPRA COM A','b',40,MUTED)
    k=pr(t,1.4,0.5); cx=540; cy=250+120*(1-k); ang=0
    if k>0:
        rr(d,[cx-260,cy-120,cx+260,cy+120],28,fill=GOLD,a=k)
        text(d,cx-220,cy-70,'CARTA DE CRÉDITO','xb',38,BG0,k,anchor='lm')
        rr(d,[cx-220,cy-10,cx-130,cy+50],10,fill=(200,160,90),a=k)
        text(d,cx+220,cy+70,'CONTEMPLADO','b',30,BG0,k,anchor='rm')
        house(d,cx+190,cy+5,36,BG0,k,w=6)
    line_in(d,t,2.15,500,'SEM APERTAR','xb',58); line_in(d,t,2.3,575,'O ORÇAMENTO','xb',58,GREEN)
def s_horacerta(d,t):         # 44.90-50.07  muita gente vai se enrolar e perder dinheiro, quem se planeja chega na hora certa
    d.line([(540*S,150*S),(540*S,560*S)],fill=A(WHITE,0.18*pr(t,0.1)),width=3*S)
    a=pr(t,0.2); text(d,290,120,'MUITA GENTE','b',36,MUTED,a)
    cross(d,290,260,110,RED,pr(t,1.6,0.3))
    line_in(d,t,1.7,410,'SE ENROLA','xb',46,WHITE,x=290); line_in(d,t,2.15,480,'E PERDE','xb',46,RED,x=290)
    b=pr(t,3.2); text(d,790,120,'QUEM SE PLANEJA','b',36,GOLD,b)
    r=95; c=pr(t,3.9,0.35)
    if c>0:
        d.ellipse([(790-r)*S,(260-r)*S,(790+r)*S,(260+r)*S],outline=A(GREEN,c),width=10*S)
        ang=-math.pi/2+(t-3.9)*1.2; d.line([(790*S,260*S),((790+60*math.cos(ang))*S,(260+60*math.sin(ang))*S)],fill=A(WHITE,c),width=8*S)
        d.line([(790*S,260*S),(790*S,(260-45)*S)],fill=A(WHITE,c),width=8*S)
    line_in(d,t,4.0,410,'CHEGA NA','xb',46,WHITE,x=790); line_in(d,t,4.25,480,'HORA CERTA','xb',46,GREEN,x=790)
def s_segue(d,t):             # 50.07-54.07  compartilha ... me segue aqui
    k=sm((t-0.3)/1.1); plane(d,260+520*k,250-80*k,60,pr(t,0.3)*(1-sm((t-1.5)/0.35)))
    line_in(d,t,0.35,130,'COMPARTILHA','xb',66,GOLD)
    line_in(d,t,1.3,230,'COM QUEM ESTÁ APERTADO','b',44,WHITE); line_in(d,t,1.45,295,'COM O FINANCIAMENTO','b',44,WHITE)
    b=pr(t,3.0,0.35); on=t>=3.3; sc=1+0.06*math.sin(max(0,t-3.3)*6)*on
    rr(d,[540-170*sc,440-50*sc,540+170*sc,440+50*sc],50,fill=GOLD if on else BLUE,a=b)
    text(d,540-(18 if on else 0),440,'SEGUINDO' if on else 'SEGUIR','xb',46,BG0,b)
    if on: check(d,540+125,440,30,BG0,b)

SC={k[2:]:v for k,v in list(globals().items()) if k.startswith('s_') and callable(v) and v.__module__==__name__}
g2.SCENES.update(SC)
if __name__=='__main__': g2.render(sys.argv[2],float(sys.argv[3]),f'{sys.argv[1]}/g_{sys.argv[2]}.mp4')
