# (início da pergunta, resposta, fim, sim?)
C=[(0, 2.86, 4.833, 1), (4.833, 6.13, 8.067, 1), (8.067, 9.39, 11.4, 0), (11.4, 12.65, 14.75, 0), (14.75, 16.72, 21.3, 1), (21.3, 22.83, 25.833, 0), (25.833, 27.42, 29.667, 1), (29.667, 31.38, 32.467, 1), (32.467, 34.66, 39.6, 0), (39.6, 41.52, 43.9, 1), (43.9, 44.73, 46.867, 0), (46.867, 48.25, 51.833, 1), (51.833, 53.8, 59.467, 0), (59.467, 61.34, 62.8, 0), (62.8, 64.45, 68.333, 1), (68.333, 70.58, 73.467, 1), (73.467, 75.42, 77.067, 0)]
CTA=77.067;N=2442
L="""0.06 pra;.48 secar;1.10 tem que;1.48 gastar;1.82 mais;2.02 do que;2.32 come?
2.90 sim;3.84 sem;4.02 isso;4.38 não;4.62 sai
4.96 anotar;5.30 caloria;5.68 ajuda?;6.17 sim;6.80 mas dá;7.08 pra;7.20 viver;7.46 sem;7.68 também
8.34 cardio é;8.78 obrigatório?;9.43 não;9.85 ajuda;10.46 mas não;10.92 é regra
11.58 carboidrato;12.10 engorda?;12.69 não;13.30 o que;13.76 engorda;14.22 é o;14.44 exagero
15.03 pode;15.21 mandar;15.47 um;15.63 arrozinho;16.05 de;16.21 noite?;16.76 sim;17.33 desde que;17.95 seja em;18.37 pouca;18.63 quantidade;19.45 entre;19.69 duas a;20.21 três;20.41 horas;20.65 antes de;21.02 dormir
21.36 jantar;21.70 depois;21.90 das;22.14 oito;22.40 engorda?;22.87 não;23.40 desde que;23.96 esteja no;24.48 contexto;24.96 da sua;25.42 dieta
25.98 caprichar;26.40 na;26.58 proteína;26.98 ajuda?;27.46 sim;28.18 sem;28.44 precisar;28.86 ficar;29.06 neurótico
29.67 dá pra;30.05 secar;30.45 e;30.55 ganhar;30.79 músculo;31.10 junto?;31.42 sim;31.88 com;32.03 certeza
32.61 pular o;32.93 café da;33.27 manhã;33.51 faz;33.69 secar;34.05 mais;34.27 rápido?;34.70 não;35.09 pelo;35.27 contrário;35.81 você;35.93 vai;36.07 chegar;36.23 na;36.45 refeição;37.01 seguinte;37.49 com;37.89 muita;38.21 fome;38.47 e vai;38.75 acabar;38.95 exagerando
39.65 comida;40.00 saudável;40.50 pode;40.80 engordar?;41.56 sim;42.22 ainda;42.46 mais;42.74 as;43.20 gordurosas
44.05 fruta;44.30 engorda?;44.77 não;45.15 gente;45.56 deixa a;46.06 fruta;46.24 em paz
46.90 Coca;47.16 Zero;47.48 ajuda;47.86 a;48.02 secar?;48.29 sim;49.01 quebra;49.33 um;49.57 galhão;50.11 e;50.27 alivia;50.57 a;50.65 vontade;51.07 de comer;51.47 doce
51.85 dá pra;52.17 queimar;52.47 gordura;52.95 só da;53.33 barriga?;53.84 não;54.69 o corpo;54.95 não;55.27 deixa;55.57 você;55.93 escolher;56.43 onde;56.71 você;56.97 vai;57.11 perder;57.33 gordura;57.95 perde;58.11 gordura;58.47 do;58.71 corpo;59.09 todo
59.59 suar;59.93 muito;60.25 queima;60.61 mais;60.77 gordura?;61.38 não;62.00 suor;62.29 é;62.47 água
62.98 dormir;63.30 mal;63.48 atrapalha?;64.49 sim;65.10 o nível;65.50 de;65.64 ansiedade;66.30 fica;66.54 absurdo;67.28 e a;67.64 fome;67.84 aperta
68.36 uma;68.52 refeição;69.02 fora;69.32 do;69.54 plano;69.74 estraga;70.25 a;70.37 semana?;70.95 pode;71.33 zerar;71.75 o que;71.93 você;72.19 fez;72.45 nos;72.61 dias;72.86 anteriores
73.60 exercício;74.17 é o;74.33 que;74.47 mais;74.76 pesa;75.00 pra;75.15 secar?;75.46 não;76.00 a;76.19 comida;76.45 pesa;76.82 mais
77.14 e onde;77.37 aprendo;77.73 mais;77.97 dicas;78.27 como;78.53 essa?;78.70 pra mais;78.97 dicas;79.24 como;79.45 essa;79.63 é só;79.81 seguir;80.07 o nutri;80.32 Oswaldo;80.68 Carius"""
W=[(float(q.split(' ',1)[0]),q.split(' ',1)[1]) for l in L.split('\n') for q in l.strip().split(';')]
