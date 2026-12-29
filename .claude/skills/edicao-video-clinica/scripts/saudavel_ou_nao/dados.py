N=991;FPS=30
CUT=[0,90,213,345,427,514,708,791,893,991]     # cortes da gravação
S=[(0,3.0,2.26,1),(3.0,7.1,6.62,0),(7.1,11.5,10.84,1),(11.5,14.24,13.80,0),(14.24,17.133,16.34,1),(17.133,23.6,23.22,0),(23.6,26.367,25.40,1),(26.367,29.767,29.38,0)]   # início, fim, veredito, sim?
CTA=29.767
TC=30.70      # card começa a subir antes e já está no lugar quando fala "segue" (31.08)
ROSTO=[(319,501),(337,495),(332,503),(329,501),(313,485),(337,488),(320,490),(317,482),(319,486)]
ITENS=[('bolo',.17,1),('bolao',3.22,0),('bombons',7.16,1),('barra',12.18,0),('marmita',14.30,1),('turma',18.38,0),('burger',23.76,1),('combo',26.86,0)]
L="""0.00 um;0.24 pedaço;0.58 de bolo;0.90 quando;1.04 você;1.34 visita;1.86 a sogra?;2.26 é;2.60 saudável
3.20 esse;3.34 mesmo;3.62 bolo;3.90 batendo;4.36 ponto;4.62 no seu;5.02 trabalho;5.32 de;5.56 segunda;5.88 a sexta?;6.62 aí;6.82 não é
7.14 um;7.28 bombom;7.68 de;7.94 sobremesa;8.40 depois;8.82 do almoço;9.74 estrategicamente?;10.84 é;11.06 saudável
11.62 agora;11.98 uma;12.18 barra;12.58 inteira;12.94 nessa;13.24 frequência?;13.80 aí;13.96 não é
14.30 marmita;14.76 no;14.94 trabalho;15.28 a semana;16.02 toda?;16.34 é;16.68 saudável
17.26 agora;17.54 aparecer;17.92 com essa;18.38 marmita;19.04 num;19.22 aniversário;20.02 num;20.24 casamento;20.74 e ficar;21.26 de fora;21.88 da;22.06 resenha;22.46 com a;22.68 galera?;23.22 aí;23.32 não é
23.76 delivery;24.20 no;24.48 domingo;24.84 à noite?;25.40 é;25.84 saudável
26.38 agora;26.86 toda;27.00 noite;27.34 só;27.46 porque;27.68 bateu;28.06 preguiça;28.48 de ir;28.80 pro;28.92 fogão?;29.38 aí;29.56 não é
29.82 se;29.96 identificou?;30.96 já;31.08 segue;31.20 o meu;31.42 perfil;31.70 pra mais;32.00 de;32.14 nutrição"""
W=[(float(q.split(' ',1)[0]),q.split(' ',1)[1]) for l in L.split('\n') for q in l.strip().split(';')]
