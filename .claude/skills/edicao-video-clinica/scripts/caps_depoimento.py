"""Reference-style captions: 2-3 word groups revealed word by word; keyword ExtraBold orange, others Medium white;
emotional keyword echoed in gold script (Great Vibes) under the line."""
import json,re
P=json.load(open('project.json')); END=P['end']; plan=P['plan']
words=[w for w in json.load(open('words.json')) if w['s']<END]
KEY={'lindo','solução','sorrir','vergonha','socorreram','melhor','dentes','volta','maravilhosa','capacitadas','visita','gostar',
 'atendimento','recepção','preparadas','inteligência','sabedoria','capacidade','enfermidade','risco','esperança','vida','novamente',
 'ressurreição','feliz','abençoe','tudo','acolhimento','tranquilidade','recomendo','transformados','reação','definitivo','equipe','capacitado','buscando'}
SCRIPT={2.9:'Definitivo',5.5:'Lindo',11.9:'Solução',21.0:'Vergonha',32.1:'Dentes',36.3:'Maravilhosa',85.2:'Vida',87.5:'Ressurreição',
 90.2:'Feliz',104.3:'Tranquilidade',126.3:'Transformados'}
FIX={'ressucitei':'ressuscitei','carivagem':'carregada','dera':'deram','trouxer':'trouxeram','sorri':'sorria'}
KEEP={'deus':'Deus'}
def clean(t):
    t=re.sub(r"[.,!?;:]","",t).strip(); l=t.lower(); l=FIX.get(l,l); return KEEP.get(l,l)
def mode(t): return next((m for a,b,m,_,_ in plan if a<=t<b),'talk')
Y={'talk':(1250,1335),'split':(730,805),'full':(1600,1685)}
groups=[];g=[]
for k,w in enumerate(words):
    g.append(w); raw=w['w'].strip(); nx=words[k+1]['s'] if k+1<len(words) else None
    if len(g)>=3 or re.search(r"[.,!?]$",raw) or nx is None or nx-w['e']>0.3 or (len(g)==2 and len(clean(raw))>9):
        groups.append(g); g=[]
def ts(t): t=max(0,t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ev=[]
for gi,g in enumerate(groups):
    st=g[0]['s']; nxt=groups[gi+1][0]['s'] if gi+1<len(groups) else END
    en=min(nxt, g[-1]['e']+0.5, END)
    toks=[clean(w['w']) for w in g]
    keys=[t.lower() in KEY for t in toks]
    if not any(keys):  # one bold white word per line, like the reference
        b=max(range(len(toks)),key=lambda i:len(toks[i]))
    else: b=None
    md=mode(st+0.05); y,ys=Y[md]
    for k,w in enumerate(g):
        a=w['s']; z=g[k+1]['s'] if k+1<len(g) else en
        parts=[]
        for i,t in enumerate(toks):
            vis='' if i<=k else '{\\alpha&HFF&}'
            if keys[i]: parts.append(vis+'{\\fnMontserrat ExtraBold\\c&H23A6F5&}'+t+'{\\fnMontserrat Medium\\c&HFFFFFF&\\alpha&H00&}')
            elif i==b: parts.append(vis+'{\\fnMontserrat ExtraBold}'+t+'{\\fnMontserrat Medium\\alpha&H00&}')
            else: parts.append(vis+t+'{\\alpha&H00&}')
        ev.append(f"Dialogue: 1,{ts(a)},{ts(z)},Cap,,0,0,0,,{{\\pos(540,{y})}}"+' '.join(parts))
    for t0,word in SCRIPT.items():
        if st-0.05<=t0<en:
            ev.append(f"Dialogue: 2,{ts(t0)},{ts(en)},Script,,0,0,0,,{{\\pos(540,{ys})\\fad(120,100)}}{word}")
HDR="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat Medium,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,3,5,40,40,0,1
Style: Script,Great Vibes,140,&H005AC1E8,&H005AC1E8,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,3,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open('caps.ass','w').write(HDR+'\n'.join(ev)+'\n'); print(len(groups),'groups',len(ev),'events')
