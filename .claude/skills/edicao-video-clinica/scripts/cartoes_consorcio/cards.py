import numpy as np,cv2,functools
from PIL import Image,ImageDraw,ImageFont
S=2;CR,BE,NV,BL,GO,GR=(246,241,231),(236,224,203),(13,30,61),(42,91,164),(199,154,60),(205,200,190)
F=functools.lru_cache(99)(lambda s,w=800:(lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype('fonts/Mont.ttf',int(s*S))))
class E:                                    # elemento: t em que entra + desenho; modo 'pop' ou 'risco' (varre da esquerda)
    def __init__(s,t,fn,modo='pop'):s.t,s.fn,s.modo=t,fn,modo
def T(x,y,t,s,c,w=800,a='mm',sp=0):
    def f(d):
        if not sp:d.text((x*S,y*S),t,c,font=F(s,w),anchor=a);return
        fo=F(s,w);L=sum(fo.getlength(q)+sp*S for q in t)-sp*S;X=x*S-(L/2 if a[0]=='m' else 0)
        for q in t:d.text((X,y*S),q,c,font=fo,anchor='l'+a[1]);X+=fo.getlength(q)+sp*S
    return f
def R(x0,y0,x1,y1,c,r=0,o=None,w=0):return lambda d:d.rounded_rectangle([v*S for v in(x0,y0,x1,y1)],r*S,fill=c,outline=o,width=int(w*S))
def P(pts,c):return lambda d:d.polygon([(x*S,y*S) for x,y in pts],fill=c)
def C(x,y,r,c,o=None,w=0):return lambda d:d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=c,outline=o,width=int(w*S))
def LN(pts,c,w):
    def f(d):
        d.line([(x*S,y*S) for x,y in pts],fill=c,width=int(w*S),joint='curve')
        for x,y in(pts[0],pts[-1]):d.ellipse([(x-w/2)*S,(y-w/2)*S,(x+w/2)*S,(y+w/2)*S],fill=c)
    return f
def G(*f):return lambda d:[q(d) for q in f]
def pill(x,y,t,bg,fg,s=24):
    w=sum(F(s).getlength(q)/S+2 for q in t)+44;return G(R(x-w/2,y-s*.86,x+w/2,y+s*.86,bg,s*.86),T(x,y,t,s,fg,sp=2))
def banco(x,y,k,c,j):
    q=lambda a,b:(x+a*k,y+b*k);f=[P([q(-60,-22),q(0,-58),q(60,-22)],c),C(*q(0,-34),7*k,j),R(*q(-56,-18),*q(56,-9),c)]
    f+=[R(*q(a-7,-4),*q(a+7,34),c) for a in(-42,-14,14,42)];return G(*f,R(*q(-58,38),*q(58,47),c),R(*q(-66,50),*q(66,60),c))
def doc(x,y,k,p,l,selo=None):
    q=lambda a,b:(x+a*k,y+b*k);f=[R(*q(-44,-56),*q(44,56),p,8*k)]+[R(*q(-30,b),*q(30 if n<3 else 6,b+6),l,3*k) for n,b in enumerate((-38,-20,-2,16))]
    if selo:f+=[C(*q(30,38),19*k,selo),LN([q(22,38),q(28,45),q(39,31)],NV,5*k)]
    return G(*f)
def check(x,y,r=17):return G(C(x,y,r,GO),LN([(x-r*.42,y),(x-r*.1,y+r*.35),(x+r*.45,y-r*.32)],NV,r*.24))
def xis(x,y,r,c,w):return G(LN([(x-r,y-r),(x+r,y+r)],c,w),LN([(x+r,y-r),(x-r,y+r)],c,w))
def seta(x0,x1,y,c):return G(R(x0,y-3,x1-14,y+3,c),P([(x1-18,y-12),(x1,y),(x1-18,y+12)],c))
def ico(x,y,t,r=19):                       # icones das metas
    g=[C(x,y,r,GO)];n=NV
    if t=='cartao':g+=[R(x-11,y-8,x+11,y+8,n,2),R(x-11,y-4,x+11,y-1,GO)]
    if t=='seguro':g+=[P([(x-9,y-9),(x,y-12),(x+9,y-9),(x+8,y+3),(x,y+12),(x-8,y+3)],n)]
    if t=='prev':g+=[C(x,y,10,None,n,3),LN([(x,y-6),(x,y),(x+5,y+2)],n,2.6)]
    if t=='emp':g+=[T(x,y,'R$',16,n)]
    if t=='cons':g+=[P([(x-12,y),(x,y-11),(x+12,y)],n),R(x-8,y-1,x+8,y+10,n),R(x-2.5,y+3,x+2.5,y+10,GO)]
    if t=='?':g+=[T(x,y,'?',24,n)]
    return G(*g)
def alvo(x,y,k,c,j):return G(C(x,y,46*k,None,c,9*k),C(x,y,25*k,None,c,8*k),C(x,y,9*k,j))
W=780;M=W/2
def risco(x0,x1,y,c=BL,w=6):return R(x0,y-w/2,x1,y+w/2,c,w/2)
wl=lambda t,s:F(s).getlength(t)/S
CARD=[]
# 1 gancho, ja pronto no quadro zero
CARD.append((0,2.6,CR,410,[E(-1,pill(M,48,'NUNCA FAÇA',BL,CR,27)),E(-1,banco(M,155,1.0,NV,GO)),E(-1,T(M,268,'CONSÓRCIO',62,NV)),E(-1,T(M,342,'EM BANCO',50,BL)),E(1.36,xis(M,155,58,GO,13))]))
a=wl('O CONSÓRCIO',44);b=wl('QUEM TE VENDE',52)
CARD.append((2.6,5.24,NV,350,[E(2.6,pill(M,52,'O PROBLEMA',GO,NV,25)),E(3.5,T(M,150,'O CONSÓRCIO',44,(190,198,212))),E(3.95,risco(M-a/2-14,M+a/2+14,152,GO,7),'risco'),E(4.24,G(T(M,252,'QUEM TE VENDE',52,CR)))]))
LI=[('cartao','CARTÃO',6.7),('seguro','SEGURO',7.6),('prev','PREVIDÊNCIA',8.2),('emp','EMPRÉSTIMO',9.0),('cons','CONSÓRCIO',10.0)]
e=[E(5.24,pill(M,46,'A META DO GERENTE',BL,CR,24)),E(5.6,alvo(620,235,1.45,NV,GO)),E(5.3,lambda d:None)]
for n,(i,t,tt) in enumerate(LI):y=112+n*62;e.append(E(tt,G(ico(76,y,i),T(114,y,t,34,NV,a='lm'))))
e+=[E(10.9,G(R(44,112+4*62-29,482,112+4*62+29,NV,29),ico(76,360,'cons'),T(114,360,'CONSÓRCIO',34,CR,a='lm'))),E(11.2,T(620,360,'SÓ MAIS UM ITEM',21,BL))]
CARD.append((5.24,12.2,CR,420,e))
CARD.append((12.2,16.0,BE,380,[E(12.2,pill(200,50,'HOJE',NV,GO,23)),E(12.5,doc(200,165,1.15,(255,255,255),GR,GO)),E(12.7,T(200,278,'TE VENDE',30,NV)),E(12.84,T(200,318,'A CARTA',30,NV)),E(13.4,seta(335,440,165,GO)),E(13.4,pill(580,50,'MÊS QUE VEM',BL,CR,23)),
 E(14.7,G(R(500,103,660,227,NV,14),T(580,166,'Nº',72,GO))),E(14.9,T(580,278,'VOCÊ É SÓ',30,NV)),E(15.24,T(580,318,'MAIS UM NÚMERO',30,BL))]))
CARD.append((16.0,18.24,NV,330,[E(16.04,T(M,76,'PENSA NO QUE VEM',30,CR,700)),E(17.4,T(M,160,'DEPOIS',84,GO)),E(17.9,T(M,254,'DE ASSINAR',50,CR))]))
Q=[('QUAL GRUPO FAZ SENTIDO?',18.24),('QUANTO DAR DE LANCE?',20.44),('QUANTO OFERTAR?',22.0),('COMO USAR O CRÉDITO?',24.3)]
e=[E(18.24,pill(M,48,'DEPOIS DE ASSINAR',NV,GO,24))]
for n,(t,tt) in enumerate(Q):y=126+n*70;e.append(E(tt,G(ico(90,y,'?',22),T(134,y,t,36,NV,a='lm'))))
CARD.append((18.24,25.3,CR,400,e))
CARD.append((25.3,26.88,NV,340,[E(25.3,banco(M,102,.95,CR,GO)),E(25.4,T(M,218,'NINGUÉM TE RESPONDE',46,GO)),E(26.1,T(M,280,'ISSO NO BANCO',36,CR))]))
CARD.append((26.88,28.92,BE,320,[E(27.0,T(214,150,'12',190,BL)),E(27.4,T(350,118,'ANOS',76,NV,a='lm')),E(27.7,T(352,186,'TRABALHANDO',38,NV,a='lm')),E(28.2,T(M,270,'COM CONSÓRCIO',34,(150,108,28)))]))
CARD.append((28.92,34.8,CR,360,[E(29.0,pill(M,48,'O QUE FAZ A DIFERENÇA',BL,CR,23)),E(30.0,doc(135,172,1.05,NV,(120,140,175),GO)),E(30.2,T(135,276,'A CARTA',27,NV)),E(30.6,T(135,310,'É SÓ O COMEÇO',21,BL)),
 E(31.9,seta(218,298,172,GO)),E(32.4,alvo(M,172,1.25,NV,GO)),E(32.6,T(M,276,'ESTRATÉGIA',27,NV)),E(33.2,seta(482,562,172,GO)),
 E(33.4,G(C(632,150,24,NV),P([(592,228),(596,202),(612,186),(652,186),(668,202),(672,228)],NV),check(672,204,19))),E(33.52,T(630,276,'ACOMPANHAMENTO',21,NV)),E(34.1,T(630,310,'ATÉ O FINAL',21,BL))]))
CARD.append((34.8,37.5,NV,320,[E(34.84,T(M,92,'SORTEIO É SOBERANO',44,CR)),E(35.95,T(M,154,'MAS',30,(170,182,204),700)),E(36.14,G(R(M-300,186,M+300,276,GO,45),T(M,231,'ESTRATÉGIA É FUNDAMENTAL',33,NV)))]))
ez=lambda t:1-(1-min(1,max(0,t)))**3
@functools.lru_cache(400)
def layer(ci,ei):
    h=CARD[ci][3];im=Image.new('RGBA',(W*S,h*S),(0,0,0,0));CARD[ci][4][ei].fn(ImageDraw.Draw(im));a=np.asarray(im).astype(np.float32);al=a[...,3:]/255;a[...,:3]*=al
    r=cv2.resize(np.dstack([a[...,2],a[...,1],a[...,0],al[...,0]*255]),(W,h),interpolation=cv2.INTER_AREA);return r/255
@functools.lru_cache(40)
def base(ci):
    _,_,c,h,_=CARD[ci];im=Image.new('L',((W+160)*S,(h+160)*S));ImageDraw.Draw(im).rounded_rectangle([80*S,80*S,(80+W)*S,(80+h)*S],22*S,fill=255);a=cv2.resize(np.asarray(im),(W+160,h+160),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return a,cv2.GaussianBlur(a,(0,0),20)*.42
def desenha(im,t,CY=450):
    for ci,(t0,t1,c,h,es) in enumerate(CARD):
        sai=t1<37.4 and t1<=t<t1+.17          # o anterior se dissolve por baixo do novo
        if not(t0<=t<t1 or sai):continue
        k=1 if t0==0 else ez((t-t0+.07)/.24);out=(1-(t-t1)/.17 if sai else 1) if t1<37.4 else 1-ez((t-t1+.2)/.2)
        a,sh=base(ci);fg=np.zeros(a.shape+(3,),np.float32)+np.float32(c[::-1])
        for ei,e in enumerate(es):
            q=ez((t-e.t)/(.30 if e.modo=='risco' else .24))
            if t<e.t or q<=0:continue
            L=layer(ci,ei)
            if e.modo=='risco':L=L.copy();xs=np.nonzero(L[...,3].max(0)>.1)[0];L[:,int(xs[0]+(xs[-1]-xs[0]+2)*q):]=0;q2=1;dy=0
            else:q2=q;dy=int(round(12*(1-q)))
            R_=fg[80+dy:80+h,80:80+W];l=L[:h-dy]*q2;R_[:]=R_*(1-l[...,3:])+l[...,:3]*255
        s=.94+.06*k;al=k*out;H_,W_=a.shape
        if s<.999:
            Mx=np.float32([[s,0,W_/2*(1-s)],[0,s,H_/2*(1-s)]]);fg=cv2.warpAffine(fg,Mx,(W_,H_),borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(a,Mx,(W_,H_));sh=cv2.warpAffine(sh,Mx,(W_,H_))
        x,y=540-W_//2,CY-H_//2;Z=im[y:y+H_,x:x+W_];Z[:]=Z*(1-(sh*al)[...,None])+np.float32([14,10,8])*(sh*al)[...,None];Z[:]=Z*(1-(a*al)[...,None])+fg*(a*al)[...,None]
