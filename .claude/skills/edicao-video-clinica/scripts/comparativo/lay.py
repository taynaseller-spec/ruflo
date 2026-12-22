import json
B=[('gelo','Gelo',1),('alcool','Álcool',1),('pirulito','Pirulito',1),('balas','Balas de goma',1),('refri','Refrigerante',1),('cookie','Biscoito',1),('chocolate','Chocolate',1),('cupcake','Doces',1)]
A=[('ovo','Ovo',1),('queijo','Queijo',1),('peixe','Peixe',1),('abobora','Abóbora',1),('amendoas','Amêndoas',1),('pera','Pera',1),('batata','Batata-doce',1),('brocolis','Brócolis',1),('agua','Água',1)]
IT=[]
for i,(k,n,z) in enumerate(B): IT.append((k,n,[158,392][i%2],864+i//2*222,170*z,42))
for i,(k,n,z) in enumerate(A): IT.append((k,n,[688,922][i%2] if i<8 else 805,860+i//2*178,134*z,38))
json.dump(IT,open('it.json','w'))
