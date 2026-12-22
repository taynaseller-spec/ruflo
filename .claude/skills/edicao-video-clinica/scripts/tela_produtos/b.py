import gzip,json,sys,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
Q=['cerave gel de limpeza','cerave locao facial hidratante','avene agua termal','hyalu b5 serum','pure vitamin c10','neutrogena hydro boost olhos','isdin fusion water 60']
def g(q):
    u='https://www.epocacosmeticos.com.br/api/catalog_system/pub/products/search?ft='+urllib.parse.quote(q)+'&_from=0&_to=14'
    try: return q,json.loads(gzip.decompress(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read()))
    except Exception as e: return q,str(e)
for q,r in ThreadPoolExecutor(4).map(g,Q):
    print('##',q, r if isinstance(r,str) else '')
    if isinstance(r,list):
        for p in r: print(' ',p['productName'],'|',p['items'][0]['images'][0]['imageUrl'].split('?')[0])
