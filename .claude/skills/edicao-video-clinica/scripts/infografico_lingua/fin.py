# infografico das 9 linguas por cima do clipe da consulta. fin.py t quadros.. | r parte ini fim
import cv2,numpy as np,subprocess,sys,functools,json,math
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);N=624;LI=(243,238,252);RX=(91,44,145);PT=(20,18,28);K=3
IT=[('Rachaduras na língua','Geralmente é uma variação normal. Pede higiene caprichada nas fendas.'),
('Língua vermelha e lisa','Pode indicar falta de vitamina B12, folato ou ferro.'),
('Saburra no fundo da língua','Acúmulo de bactérias, boca seca ou pouca higiene da língua.'),
('Saburra amarelada','Higiene, cigarro, café ou boca seca.'),
('Marcas dos dentes nas laterais','A língua pressionando os dentes. Pode ter relação com a mordida, o apertamento dos dentes ou o sono.'),
('Ponta vermelha','Irritação por comida quente, ácida ou apimentada.'),
('Língua geográfica','Inflamação benigna, de causa desconhecida.'),
('Saburra preta','Acúmulo de bactérias e fungos, cigarro, antibióticos ou pouca higiene.'),
('Saburra no centro','Pouca higiene da língua ou boca seca.')]
X0,X1,GX,GY=72,1008,14,12;CW=(X1-X0-GX)//2;FW=158;Y0=476;AL=[196,196,196,196,232]
T0=lambda k:-9                                  # tudo fixo desde o quadro 0
def F(s,w):f=ImageFont.truetype('Mont.ttf',s*K);f.set_variation_by_axes([w]);return f
def linhas(t,f,w):
    o=['']
    for p in t.split():
        q=(o[-1]+' '+p).strip()
        if f.getlength(q)>w*K:o.append(p)
        else:o[-1]=q
    return o
def icone(k,s):
    S=s*4;im=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse([0,0,S-1,S-1],fill=RX);W='white';u=S/40;w=round(2.4*u)
    L=lambda *p:d.line([(x*u,y*u) for x,y in p],fill=W,width=w,joint='curve')
    if k==0:L((20,8),(18,15),(22,21),(19,32));L((18,15),(11,12));L((22,21),(29,17));L((21,25),(28,30));L((20,24),(12,28))
    elif k==1:
        c=Image.new('RGBA',(S,S),(0,0,0,0));e=ImageDraw.Draw(c);e.rounded_rectangle([14*u,8*u,26*u,32*u],6*u,outline=W,width=w);e.rectangle([15*u,20*u,25*u,20*u+w],fill=W);e.rounded_rectangle([14*u,20*u,26*u,32*u],6*u,fill=W);im.alpha_composite(c.rotate(-40,3))
    elif k==2 or k==7:
        R=(6.2 if k==2 else 7.2);d.ellipse([(20-R)*u,(20-R)*u,(20+R)*u,(20+R)*u],outline=W,width=w) if k==2 else d.ellipse([(20-R)*u,(20-R)*u,(20+R)*u,(20+R)*u],fill=W)
        for a in range(0,360,45):c,z=math.cos(math.radians(a)),math.sin(math.radians(a));L((20+R*c,20+R*z),(20+(R+4.5)*c,20+(R+4.5)*z));d.ellipse([(20+(R+4.5)*c-1.5)*u,(20+(R+4.5)*z-1.5)*u,(20+(R+4.5)*c+1.5)*u,(20+(R+4.5)*z+1.5)*u],fill=W)
    elif k==3:
        d.rounded_rectangle([10*u,17*u,25*u,30*u],4*u,fill=W);d.arc([21*u,18.5*u,31*u,27*u],-100,100,fill=W,width=w)
        for x in(14,20):L((x,14),(x+1.5,11.5),(x-.5,9.5),(x+1,7))
    elif k==4:
        p=[(11,13),(13,9.5),(17,9.5),(20,11),(23,9.5),(27,9.5),(29,13),(28.5,18),(26.5,23),(25.5,30),(23.5,31),(22,25),(20,22.5),(18,25),(16.5,31),(14.5,30),(13.5,23),(11.5,18)];d.polygon([(x*u,y*u) for x,y in p],fill=W);d.line([(x*u,y*u) for x,y in p+p[:2]],fill=W,width=w,joint='curve')
    elif k==5:d.polygon([(x*u,y*u) for x,y in[(21,7),(25,14),(29,20),(28.5,26),(25,31),(20,32.5),(15,31),(11.5,26),(12,20),(15,16),(17,19),(19,13)]],fill=W);d.polygon([(x*u,y*u) for x,y in[(20.5,20),(24,26),(22,30),(18.5,30),(16.5,27)]],fill=RX)
    elif k==6:d.polygon([(x*u,y*u) for x,y in[(12,19),(28,19),(20,33)]],fill=W);d.ellipse([11*u,7*u,29*u,25*u],fill=W);d.ellipse([16.3*u,12.3*u,23.7*u,19.7*u],fill=RX)
    elif k==8:d.polygon([(x*u,y*u) for x,y in[(20,7),(26.8,18),(13.2,18)]],fill=W);d.ellipse([12*u,15*u,28*u,31.5*u],fill=W)
    elif k==9:
        t=np.linspace(0,2*np.pi,90);d.polygon([((20+.72*16*np.sin(a)**3)*u,(19.5-.72*(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a)))*u) for a in t],fill=W);d.line([(x*u,y*u) for x,y in[(9,20),(16,20),(18,15),(21.5,25),(23.5,20),(31,20)]],fill=RX,width=w)
    return im
def rr(w,h,r):a=Image.new('L',(w*K,h*K));ImageDraw.Draw(a).rounded_rectangle([0,0,w*K-1,h*K-1],r*K,fill=255);return a
def fim(im,w,h,r,op=1.):                      # -> cartao premultiplicado BGR com sombra
    a=np.float32(rr(w,h,r).resize((w,h),1))/255*op;m=np.float32(im.resize((w,h),1))[...,2::-1]*a[...,None];Q=30;m=cv2.copyMakeBorder(np.dstack([m,a*255]),Q,Q,Q,Q,0);b=m[...,3]/255;s=np.roll(cv2.GaussianBlur(b,(0,0),9),5,0)*.3;m[...,3]=(b+s*(1-b))*255;return m
def card(k,w,h):
    im=Image.new('RGB',(w*K,h*K),LI);d=ImageDraw.Draw(im);p=Image.open(f'ic/{k}.png').convert('RGB');p=p.crop((6,6,p.width-6,p.height-6));s=max(FW*K/p.width,h*K/p.height);p=p.resize((round(p.width*s),round(p.height*s)),1);x=(p.width-FW*K)//2;y=(p.height-h*K)//2;im.paste(p.crop((x,y,x+FW*K,y+h*K)),(0,0))
    x=FW+13;tw=w-x-10;fn,fd=F(22,800),F(20,600);nl=linhas(IT[k][0],fn,tw-46);dl=linhas(IT[k][1],fd,tw);hn=max(40,len(nl)*25);H=hn+8+len(dl)*24.5;y=(h-H)/2
    if y<6:print('APERTADO',k,H,h)
    ic=icone(k,40*K//4*1).resize((38*K,38*K),1) if 0 else icone(k,160).resize((38*K,38*K),1);im.paste(ic,(round(x*K),round((y+(hn-38)/2)*K)),ic)
    for i,l in enumerate(nl):d.text(((x+46)*K,(y+(hn-len(nl)*25)/2+i*25+12.5)*K),l,PT,font=fn,anchor='lm')
    for i,l in enumerate(dl):d.text((x*K,(y+hn+8+i*24.5+12)*K),l,(52,46,64),font=fd,anchor='lm')
    return fim(im,w,h,22)
def titulo():
    w,h=X1-X0,202;im=Image.new('RGB',(w*K,h*K),LI);d=ImageDraw.Draw(im)
    for t,y,s,c in(('O QUE A SUA LÍNGUA',44,54,PT),('ESTÁ TENTANDO',102,60,RX),('TE DIZER',160,54,PT)):d.text((w*K/2,y*K),t,c,font=F(s,900),anchor='mm')
    for s in(-1,1):
        for a in(-28,0,28):x=w/2+s*(300+0*a);c,z=math.cos(math.radians(a)),math.sin(math.radians(a));d.line([((x+s*8*c)*K,(102+26*z)*K),((x+s*38*c)*K,(102+(26+22)*z)*K)],fill=RX,width=4*K)
    return fim(im,w,h,26)
def rodape():
    w,h=X1-X0,108;im=Image.new('RGB',(w*K,h*K),(255,255,255));d=ImageDraw.Draw(im);ic=icone(9,280).resize((70*K,70*K),1);im.paste(ic,(24*K,19*K),ic)
    d.text((116*K,36*K),'A língua sozinha não fecha diagnóstico.',PT,font=F(29,800),anchor='lm');d.text((116*K,74*K),'Mudança que não passa merece uma avaliação.',RX,font=F(28,800),anchor='lm');return fim(im,w,h,24)
@functools.lru_cache(None)
def pecas():
    P=[(titulo(),(X0+X1)/2,260+101,-9)];y=Y0;ys=[]
    for h in AL:ys.append(y);y+=h+GY
    for k in range(9):
        c,l=(0,k) if k<5 else (1,k-5);P.append((card(k,CW,AL[l]),X0+c*(CW+GX)+CW/2,ys[l]+AL[l]/2,T0(k)))
    P.append((rodape(),(X0+X1)/2,y+54,T0(9)));return P
def quadro(i,q):
    t=i/30;im=np.vstack([q[129:0:-1],q[:1791]]).astype(np.float32)
    for m,x,y,t0 in pecas():
        u=(t-t0)/.3
        if u<0:continue
        u=min(u,1);e=1-(1-u)**3;s=.9+.1*e;h,w=m.shape[:2];x0,y0=int(x-w/2),int(y-h/2)
        if u<1:m=cv2.warpAffine(m,np.float32([[s,0,w*(1-s)/2],[0,s,h*(1-s)/2+(1-e)*18]]),(w,h))*e
        D=im[y0:y0+h,x0:x0+w];D[:]=D*(1-m[...,3:]/255)+m[...,:3]
    return im.clip(0,255).astype(np.uint8)
def run(a,b,snk):
    p=subprocess.Popen(f"ffmpeg -v error -threads 1 -ss {max(0,a/30-.001):.4f} -i bg.mp4 -frames:v {b-a} -vf scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -",shell=True,stdout=-1)
    for i in range(a,b):
        d=p.stdout.read(1080*1920*3)
        if len(d)==1080*1920*3:q=np.frombuffer(d,np.uint8).reshape(1920,1080,3)
        snk(quadro(i,q))
if sys.argv[1]=='t':
    o=[];z=float(sys.argv[2])
    for i in map(int,sys.argv[3:]):run(i,i+1,lambda m:o.append(cv2.resize(m,None,fx=z,fy=z,interpolation=3)))
    cv2.imwrite('t.png',np.hstack(o))
else:
    c,a,b=map(int,sys.argv[2:5]);e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 17 -threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 p{c}.mp4",shell=True,stdin=-1)
    run(a,b,lambda m:e.stdin.write(m.tobytes()));e.stdin.close();e.wait()
