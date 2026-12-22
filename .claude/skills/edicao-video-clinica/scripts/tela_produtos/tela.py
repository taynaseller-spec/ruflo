import cv2,json
R=1034; K=1.08; y=478; gap=24
L=[('gel',385),('avene',385),('hyalu',345),('c10',345),('olhos',345),('locao',375),('isdin',285)]
T={'gel':'Limpeza','avene':'Tônico','hyalu':'Séruns','olhos':'Área dos olhos','locao':'Hidratante','isdin':'Protetor solar'}
h='';c={}
for k,l in L:
    im=cv2.imread(f'ic/{k}.png',-1); r=cv2.rotate(im,cv2.ROTATE_90_COUNTERCLOCKWISE); cv2.imwrite(f'ic/r_{k}.png',r); w=round(l*K); t=round(w*r.shape[0]/r.shape[1]); h+=f'<img src="ic/r_{k}.png" style="left:{R-w}px;top:{y}px;width:{w}px">'; c[k]=(y,y+t); y+=t+gap
c['hyalu']=(c['hyalu'][0],c['c10'][1]); print('fim',y-gap)
for k,t in T.items(): h+=f'<div class=l style="top:{sum(c[k])/2}px">{t}</div>'
open('tela.html','w').write('''<meta charset=utf8><style>@font-face{font-family:J;src:url(fonts/Jost.ttf);font-weight:100 900}@font-face{font-family:C;src:url(fonts/Crimson.ttf)}
body{margin:0;width:1080px;height:1920px;background:transparent;position:relative;overflow:hidden}img{position:absolute;filter:drop-shadow(0 8px 12px rgba(40,25,20,.32))}
.l,.t{position:absolute;color:#fff;white-space:nowrap;text-shadow:0 1px 3px rgba(45,30,24,.55),0 0 16px rgba(45,30,24,.5)}
.l{font:58px C;left:225px;transform:translate(-50%,-54%)}.t{left:540px;transform:translateX(-50%);font-family:J}</style>
<div class=t style="top:122px;font-size:58px;font-weight:300">Ordem certa do</div><div class=t style="top:184px;font-size:80px;font-weight:300">seu skincare <span style="font:66px 'Noto Color Emoji';text-shadow:none;vertical-align:4px">☀️</span></div><div class=t style="top:290px;font:62px C">(Manhã)</div>'''+h)
