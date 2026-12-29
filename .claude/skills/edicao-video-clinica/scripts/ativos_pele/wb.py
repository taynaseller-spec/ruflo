import subprocess,re,html,cv2,numpy as np,json,hashlib,concurrent.futures as c
from urllib.parse import urljoin
P={'bol':"""https://www.tuasaude.com/queratose-pilar/
https://www.cnnbrasil.com.br/saude/o-que-e-queratose-pilar-conheca-causas-e-tratamento/
https://brasil.perfil.com/saude/conheca-a-queratose-pilar-o-segredo-para-suavizar-as-bolinhas-asperas-na-pele.phtml
https://womanandhome.com/beauty/how-to-banish-chicken-skin-for-good-335286
https://www.theinkeylist.com/blogs/news/keratosis-pilaris-treatment-guide
https://www.healthline.com/health/keratosis-pilaris-treatment/
https://www.frankbody.com/ca/?p=4058""",'pel':"""https://www.tuasaude.com/pelo-encravado/
https://www.tuasaude.com/news/2026/12/21/bolinhas-vermelhas-coceira-depois-depilacao-encravado-foliculite/
https://catracalivre.com.br/saude-bem-estar/pelo-encravado-apareceu-depois-da-depilacao-a-primeira-solucao-nao-e-agulha-nem-pinca/
https://catracalivre.com.br/estilo/como-acabar-pelos-encravados-truques-evita-los/
https://www.drogasil.com.br/blog/beleza/corpo/pelo-encravado
https://www.correiobraziliense.com.br/cbradar/a-solucao-mais-eficaz-para-quem-sofre-com-pelos-encravados/
https://home.ulike.com/blogs/blog/ingrown-hair-pictures
https://www.em.com.br/emfoco/?p=128526""",'pe':"""https://www.tuasaude.com/news/2026/10/24/como-tratar-o-calcanhar-rachado/
https://www.tuasaude.com/news/2026/11/15/como-usar-o-creme-com-ureia-no-calcanhar-rachado-concentracao-forma-e-o-que-a-ciencia-diz/
https://www.tuasaude.com/news/2026/11/22/calcanhar-rachado-quando-usar-creme-nao-e-suficiente/
https://www.folhavitoria.com.br/saude/pes-rachados-especialistas-dao-dicas-para-resolver-a-situacao/
https://catracalivre.com.br/noticias/adeus-calcanhares-rachados-um-creme-alemao-com-ureia-ajuda-a-combater-o-ressecamento-e-recuperar-a-suavidade-com-o-uso-diario/
https://www.correiobraziliense.com.br/cbradar/calcanhar-rachado-verao-amolecer-pele-antes-lixar-passar/""",'esp':"""https://araujo.com.br/blog/manchas-de-acne/
https://www.belezanaweb.com.br/loucas-por-beleza/como-tratar-manchas-e-cicatrizes-de-acne/
https://elle.com.br/beleza/tirar-manchas-de-espinhas
https://diariodonordeste.verdesmares.com.br/opiniao/colunistas/livia-carvalho/como-clarear-manchas-de-acne-veja-tratamentos-e-formas-de-prevencao-1.3363058
https://www.folhavitoria.com.br/beleza/melhor-acido-para-clarear-manchas-de-espinha-veja-quais-funcionam-e-como-usar-com-seguranca/
https://www.correiobraziliense.com.br/cbradar/como-clarear-manchas-de-acne-no-rosto-de-forma-segura-usando-este-ativo-famoso/""",'cra':"""https://www.tuasaude.com/cravos-e-espinhas/
https://www.tuasaude.com/news/2026/01/21/esses-cuidados-ajudam-a-diminuir-os-cravos-no-nariz-aos-poucos-e-sem-agredir-a-pele/
https://www.drogasil.com.br/blog/beleza/skincare/cravos
https://www.drogaraia.com.br/blog/beleza/skincare/cravos-entenda-as-causas-e-aprenda-a-combater-de-maneira-eficaz
https://www.gazetasp.com.br/estilo-de-vida/5-metodos-caseiros-para-tirar-cravos-do-nariz-em-5-minutos/
https://www.belezanaweb.com.br/loucas-por-beleza/como-eliminar-cravos-da-pele/
https://catracalivre.com.br/noticias/como-fazer-uma-limpeza-profunda-nos-poros-do-nariz-em-casa-sem-espremer-nem-machucar-a-pele/""",'ver':"""https://www.tuasaude.com/tratamento-para-rosacea/
https://araujo.com.br/blog/rosacea/
https://www.tuasaude.com/news/2026/06/29/principais-causas-e-tratamentos-da-rosacea/
https://www.tuasaude.com/news/?p=69749"""}
def get(u,o='-'):return subprocess.run(['curl','-sL','--compressed','-m','12','--max-filesize','9000000','-A','Mozilla/5.0','-o',o,u],capture_output=True).stdout
J=[(k,u) for k in P for u in P[k].split('\n')]
def pg(a):
    h=get(a[1]).decode('utf8','ignore');L=re.findall(r'<meta[^>]+og:image"[^>]+content="([^"]+)',h)+re.findall(r'<meta[^>]+content="([^"]+)"[^>]+og:image"',h)
    b=re.search(r'<article.*?</article>|<main.*?</main>',h,re.S);b=b[0] if b else h
    L+=re.findall(r'<img[^>]+?(?:data-src|src)="([^"]+)"',b)[:14];o=[]
    for x in L:
        x=urljoin(a[1],html.unescape(x))
        if x.startswith('http') and not re.search(r'\.svg|logo|avatar|icon|author|gravatar',x) and x not in o:o.append(x)
    return [(a[0],x,a[1]) for x in o[:9]]
with c.ThreadPoolExecutor(12) as e:R=[y for o in e.map(pg,J) for y in o]
with c.ThreadPoolExecutor(12) as e:list(e.map(lambda i:get(R[i][1],f'wb/{i}'),range(len(R))))
json.dump(R,open('wb.json','w'));o=[];s=set()
for i,(k,u,_) in enumerate(R):
    try:b=open(f'wb/{i}','rb').read()
    except OSError:continue
    h=hashlib.md5(b).hexdigest();m=cv2.imread(f'wb/{i}')
    if h in s or m is None or min(m.shape[:2])<200:continue
    s.add(h);t=np.zeros((200,240,3),np.uint8);q=min(240/m.shape[1],180/m.shape[0]);z=m.shape;m=cv2.resize(m,None,fx=q,fy=q);t[20:20+m.shape[0],:m.shape[1]]=m[:180,:240];cv2.putText(t,f'{k} {i} {z[1]}x{z[0]}',(2,14),0,.45,(0,255,255),1);o.append(t)
print(len(R),len(o))
while len(o)%11:o.append(np.zeros((200,240,3),np.uint8))
cv2.imwrite('wb.jpg',np.vstack([np.hstack(o[k:k+11]) for k in range(0,len(o),11)]))
