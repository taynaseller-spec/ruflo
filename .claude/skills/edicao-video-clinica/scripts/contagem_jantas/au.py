import json,re
s=open('fin.py').read();ns={};exec(s[s.index('B=[('):s.index('YL=')],ns);E=[];add=lambda k,t,g,sd=0:E.append(dict(kind=k,t=round(t,3),gain=g,seed=sd))
for j in range(5):add('click',.18+.11*j-.03,-24,j)
for n,p,a,b,v in ns['B']:
    a-=.05;b-=.06;tl=a+.54
    add('pop_c',a,-15,n);add('swipe_c',a+.30,-23,n);add('ding_c',tl,-23,n);add('whoosh_c',b-.06,-21,n);add('whoosh_c',v-.04,-20,n+9);add('pop_c',v+.36,-17,n)
add('whoosh_c',66.5,-20,40);add('ding_c',66.86,-23)
json.dump(E,open('ev.json','w'))
