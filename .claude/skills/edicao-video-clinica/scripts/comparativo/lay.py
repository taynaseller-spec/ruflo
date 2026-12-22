import json
B=[('gelo','Gelo',1.0),('vinho','Álcool',1.12),('pirulito','Pirulito',1.12),('balas','Balas de goma',1),('refri','Refrigerante',1.05),('cookie','Biscoito',1),('chocolate','Chocolate',1),('cupcake2','Doces',1.05)]
A=[('ovo','Ovo',1),('queijo','Queijo',1.05),('peixe','Peixe',1.1),('abobora','Abóbora',1.02),('amendoas','Amêndoas',1),('pera','Pera',1),('batata','Batata-doce',1),('brocolis','Brócolis',1),('agua','Água',1.02)]
IT=[]
for i,(k,n,z) in enumerate(B): IT.append((k,n,[158,392][i%2],872+i//2*222,150*z,42))
for i,(k,n,z) in enumerate(A): IT.append((k,n,[688,922][i%2] if i<8 else 805,866+i//2*178,118*z,38))
json.dump(IT,open('it.json','w'))
