---
name: edicao-video-clinica
description: "Padrão de edição de Reels/TikTok verticais (clínica de estética e outros clientes, ex.: consórcio/imóveis) (meia tela com máscara suave, B-roll, legenda palavra a palavra, transições e efeitos sonoros sofisticados). Use SEMPRE que a usuária pedir para editar, cortar, legendar, enquadrar ou finalizar um vídeo, analisar vídeos de referência, ou mexer em B-roll/meia tela/transições/efeitos sonoros. Contém as preferências aprovadas, o registro de erros corrigidos e o pipeline (scripts) que gerou a versão aprovada."
---

# Padrão de edição — Reels da clínica de estética

Este arquivo é a **memória permanente** do padrão de edição da usuária. Ele vale para todo projeto
de vídeo, não só para o primeiro. Leia inteiro antes de editar.

## 0. Regras de trabalho (como colaborar)

1. **Toda correção da usuária vira regra aqui.** Ao receber uma correção que expresse preferência
   (não um ajuste pontual daquele vídeo), registre-a na seção 5 ("Registro de aprendizados") e,
   se mudar o padrão, atualize também a seção 2 ou 3. Faça commit no mesmo turno.
2. **Na dúvida sobre o padrão, pergunte antes de executar.** Exemplos de dúvida legítima: um tipo de
   vídeo novo (ex.: depoimento de paciente, antes/depois), material que não cabe nas regras
   (B-roll horizontal, foto estática), pedido que contradiz uma regra registrada. Não pergunte o que
   já está decidido aqui.
3. Nunca entregue sem a **verificação visual** da seção 4.
4. Responda em português, de forma direta.

## 1. Material de entrada (Google Drive)

- Pastas usadas: `Vídeo cortado` (vídeo bruto já com cortes secos), `Imagens` (B-roll), `Referência`.
- O conector do Drive **não baixa** arquivos grandes (estoura). Baixe por
  `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`.
- Se vier HTML de login, a pasta está privada: peça à usuária para mover o arquivo para uma pasta
  pública **ou** compartilhar como "Qualquer pessoa com o link". Explique em passos curtos.

## 2. Padrão visual aprovado

**Estilo geral:** clean, elegante, adequado a clínica. Nada de glitch, flash, shake, zoom agressivo
ou excesso de transições. Inspiração = referências da pasta `Referência`, mas mais sóbrio.

**Formato:** 1080x1920, 30 fps, H.264 CRF 18, AAC 192k, `+faststart`.

**Três modos de quadro** (alternam ao longo do vídeo, corte a cada ~2–5 s):
- `talk` — apresentadora em tela cheia (enquadramento original).
- `split` — **meia tela**: B-roll em cima (1080x960), borda inferior **com máscara em degradê
  suave** (smoothstep de 300 px; nunca linha reta). A apresentadora **desce** (`presenter_shift`,
  470 px no vídeo aprovado) para que a cabeça comece onde o degradê termina — o rosto dela nunca
  fica coberto. Calcule o shift pela posição do rosto dela (faces.py no vídeo principal).
- `full` — B-roll em tela cheia, 1,5–2,6 s.

**Gancho:** título em caixa alta, 3 linhas, Inter ExtraBold 62, branco com sombra, nos primeiros
~6 s, sobre a meia tela (na faixa do degradê). Primeiro corte por volta de 3 s, título sai ~6 s.

**Legenda:** uma palavra por vez, minúscula (exceto nomes próprios via `keep_case`),
**Montserrat ExtraBold 78** (pedido de 2026-11-11; antes era Inter ExtraBold 76). A fonte não vem
instalada: baixe de `https://cdn.jsdelivr.net/gh/JulietaUla/Montserrat@master/fonts/ttf/Montserrat-ExtraBold.ttf`
(licença OFL) e passe a pasta em `ass=...:fontsdir=`. A palavra-chave do CTA (ex.: INVESTIR) vai
em caixa alta e dourada, branca, contorno preto 4 + sombra, sem pontuação. Posição **nunca sobre rostos**:
`talk` y=1250 (peito), `split` y=1580 (peito da apresentadora deslocada), `full` y=1640 (abaixo do
queixo do B-roll). Transcrição: faster-whisper `medium`, pt, word timestamps.

**Cartão de nome** no CTA: "Dra. Nome" (ExtraBold 74) + "ESPECIALIDADE" (SemiBold 42,
espaçado), centralizado y≈1640/1724, fade 0,3 s, ~5 s.

**Zoom:** só nos B-rolls `full`, push-in lento de **3%**, ancorado no rosto. Nenhum zoom no resto.

## 3. Enquadramento de B-roll (regra mais importante — ver aprendizado #1)

Cada B-roll é analisado e enquadrado **individualmente**. Nunca aplicar a mesma posição de corte em
todos.

1. Rode `faces.py` em todos os clipes (3 amostras/s) → posição e tamanho do rosto ao longo do clipe.
2. Escolha trechos que sejam **um único plano** (sem troca de cena dentro do trecho).
3. **Decida o modo pelo tamanho do rosto:**
   - Close / rosto grande (altura do rosto > ~230 px numa fonte 576 px de largura) → **`full`**,
     no enquadramento original. Close em meia tela sempre corta testa ou queixo.
   - Plano médio (tapete vermelho, corpo inteiro, meio corpo) → **`split`**.
4. No `split`, o corte vertical é calculado por clipe (`split_crop` em build.py):
   olhos no terço superior da área limpa (0–660 px), **≥40 px de respiro acima do cabelo
   (prioridade máxima)**, queixo no máximo 60 px dentro do degradê. Escala = mínima para cobrir
   (sem zoom extra, sem esticar, sem bordas).
5. Se a cabeça já encosta no topo no **próprio clipe original**, ele **não serve para meia tela**:
   use em `full` ou descarte. Nunca cortar cabeça/testa/queixo.
6. Evite trechos com texto queimado, setas, adesivos/emojis ou marca d'água do clipe de origem.
7. B-roll vertical estreito (9:16) não permite ajuste horizontal em meia tela sem zoom — ajuste só
   no eixo vertical e diga isso à usuária se for relevante.
8. Combine o B-roll com a fala (ex.: "por trás" → bastidores de maquiagem; "identidade" → cenas de
   épocas diferentes; "continuar parecendo você" → close sorrindo).

## 4. Transições e som (aprovados)

**Transições** (todas com tempo fixo, sem alterar a sincronia com o áudio):
- Entrada `talk→split`: apresentadora desliza para baixo (easeOutCubic 0,38 s) enquanto o B-roll
  entra com **focus pull** (desfocado → nítido) + fade de alfa. Saída `split→talk`: o inverso
  (smoothstep **0,18 s** — ver aprendizado #7), emendando perfeitamente no quadro seguinte.
  **A meia tela sai quando a voz termina a frase**: o fim do trecho `split` fica no início do
  silêncio real (silencedetect -33 dB, d=0,12) + 0,06 s, nunca no início da frase seguinte.
  Não use o fim de palavra do whisper (ele estica até a próxima palavra) e não confunda pausa no
  meio da frase com fim de frase.
- `split→split`: crossfade só do painel de cima, com foco; apresentadora parada.
- `full`: dissolve com desfoque (0,30 s entrada, 0,28 s saída) sobre o vídeo da apresentadora.

**Efeitos sonoros** — sintetizados em `sfx.py` (originais, sem direitos autorais):
- Abertura: impacto grave suave (-13) + brilho/cristal (-16) com o título.
- Entradas de `full`/`split`: whoosh de ar L→R (-13/-14), pico no corte; seeds diferentes por
  evento para não repetir. `split→split`: whoosh suave (-17). Saída de `split`: whoosh curto (-22).
- Cartão de nome: brilho/cristal (-17).
- Mix: voz com `loudnorm I=-14 TP=-2`; efeitos ~16 dB abaixo da voz (média do whoosh ≈ -34 dB vs
  voz ≈ -17 dB); limiter 0,92; fade-out 0,4 s no fim. **Sem trilha** (não foi pedida).

**Verificação obrigatória antes de entregar:**
- Folha de quadros (início/meio/fim) de **cada** B-roll: nenhuma cabeça cortada, nada importante
  fora do quadro, sem bordas pretas.
- Tiras quadro a quadro de cada tipo de transição.
- Legendas não cobrem rostos; nome próprio com acento correto.
- `ebur128` ≈ -14 LUFS; `volumedetect` dos efeitos vs voz.
- Envie o vídeo com `SendUserFile` + a imagem de verificação. Avise que o arquivo é grande demais
  para subir pelo conector do Drive.

## 4b. Corte de vídeo bruto + luz + velocidade (pedido de 2026-11-10)

Quando a usuária pedir "corta o bruto, melhora a luz e acelera": entregar **só isso** (sem
legenda, B-roll, título ou efeitos, a menos que peça).
- **Cortes:** transcreva (whisper) + `silencedetect n=-38dB d=0.25`. Remova silêncios, mantendo
  0,08 s antes e 0,14 s depois da fala; **junte trechos separados por pausas < 0,35 s** (evita
  micro-pulos na imagem); descarte respirações/ruídos soltos.
- **Repetições:** quando uma fala é gravada várias vezes, fique com a **última tomada completa**.
- **Ordem:** se um item foi gravado fora de lugar (ex.: depois do CTA), mova-o para o lugar
  lógico (antes da conclusão) e **avise** a usuária na entrega.
- Sem punch-in/zoom nos cortes (regra de zoom da seção 2); pequeno fade de áudio de 12–15 ms em
  cada corte para não estalar.
- **Luz:** compare 3 correções lado a lado no rosto e meça `signalstats YAVG` do rosto. Aprovada
  em gravação contra janela clara: `hqdn3d=1.5:1.5:3:3,curves=master='0/0.01 0.15/0.23 0.4/0.55
  0.7/0.81 1/0.96',colorbalance=rm=0.03:bm=-0.03:rh=-0.01:bh=0.01,eq=saturation=1.08:contrast=1.02`
  (rosto 79→104, fundo sem estourar). Não clarear a ponto de lavar o fundo.
- **Velocidade:** `setpts=PTS/1.2` + `atempo=1.2` (voz sem efeito de esquilo).
- **Áudio:** loudnorm + ajuste de ganho e limiter até medir ≈ -14 LUFS (o loudnorm de uma
  passada ficou em -16).
- **Verificação:** transcreva o resultado para confirmar que nenhuma palavra foi cortada no início
  ou no fim de um trecho ("Compartilha" virou "Partilha" com o corte 0,15 s tarde → abrir o corte
  no fim do silêncio anterior). Envie também a imagem antes/depois.

## 4c. Vídeos de outros clientes / sem B-roll fornecido (2026-11-11)

O padrão vale para **qualquer cliente**, não só a clínica (ex.: consultor de consórcio/imóveis).
- **Nunca reaproveite B-roll de outro projeto.** Os clipes que estão na pasta `Imagens` podem ser
  de um vídeo anterior. Se o tema não bate, não use e não pergunte se pode usar.
- **Sem B-roll do tema → busque você mesmo**, antes de perguntar. Neste ambiente só o
  **Wikimedia Commons** é acessível (vídeos do Pexels também, ver 4k; Pixabay, Mixkit e Coverr não servem).
  Os vídeos de lá raramente servem; use **fotos**, de preferência as que vieram do Unsplash ou do
  Pexels (busque "<tema> Unsplash"). Use `scripts/commons.py` para buscar e `scripts/dl.py` para
  baixar (com retry para erro 429). Thumbs só em larguras padrão (**960/1280/1920**; 2560 falha), e
  o host é upload.wikimedia.org (thumb.wikimedia.org é bloqueado). Prefira CC0/domínio público.
  Se usar CC BY ou BY-SA, passe os créditos à usuária para colocar na legenda do post.
- Monte uma folha de candidatas, escolha **por fala do roteiro** e prefira material do Brasil
  quando houver (ex.: placa "ALUGA-SE").
- **Foto em meia tela** (`scripts/build_photo.py`): escala mínima para cobrir, ponto focal
  (`fx,fy`) no meio da área limpa, deriva lenta de 3% ancorada no foco (para não ficar parada),
  `zoom` extra por foto só quando melhora a composição (ex.: céu demais acima da placa).
  As regras de respiro e de rosto da seção 3 também valem para fotos.
- **"Meia tela somente"** = só os modos `split` + `talk`: sem B-roll em tela cheia. Se ela pedir
  "sem legenda e sem título", tire também o brilho de abertura e o cartão de nome; mantenha as
  transições, os whooshes e o impacto suave.
- **Gráficos animados originais** (`scripts/graphics.py`): quando faltar imagem boa do tema, use
  painéis 1080x960 em azul-marinho com dourado, branco e vermelho/verde, fonte Inter, conteúdo
  só na área limpa (y<640) e elementos que entram **sincronizados com a palavra** (pegue o tempo
  em `words.json`). Modelos prontos: gráfico de juros subindo, renda × parcela estourando o limite,
  lista de motivos, barras de procura/oferta/aluguel, cards financiamento × consórcio (com
  "JUROS" riscado e "SEM JUROS"), balão de comentário com a palavra do CTA. Desenhe novos no
  mesmo estilo. No `plan`, o painel entra como `gfx/g_<nome>.mp4`. Gere uma prévia estática
  antes de renderizar.
- O Wikimedia também pode bloquear os **arquivos de vídeo** (429 "Too many requests" em
  upload.wikimedia.org): em 2026-11-11 foram 30 tentativas, uma por minuto, por 30 min, e nenhuma
  passou. Não insista além disso. Peça à usuária que coloque os vídeos na pasta **"Vídeos de apoio"**
  (pode ser pelo celular, no Pexels ou Mixkit) e dê a lista de termos de busca por fala do roteiro.
  Ela prefere **vídeos** a fotos ("não quero imagem de fotos, quero vídeos").
- **Vídeos do Pexels funcionam por `videos.pexels.com`: ver Seção 4k.**
- Mixkit até libera o host, mas devolve 429 (anti-robô). **Não tente contornar.** Pexels e
  Pixabay ficam bloqueados. Se a usuária puder, peça que ela baixe vídeos no Pexels ou Mixkit e
  salve na pasta Imagens; se não puder, use gráficos + as melhores fotos.
- **"Totalmente meia tela"** = o vídeo inteiro em `split`, do primeiro ao último quadro
  (`start_split` / `end_split` no project.json). Só trocam os painéis de cima, com crossfade e
  foco. Quando não houver vídeos reais, use as cenas animadas de `scripts/graphics2.py`
  (fundo azul com bolhas subindo, sempre em movimento; copo de leite com nível animado, caixa,
  lupa, selos, listas sincronizadas com a fala), uma cena a cada 2–7 s, sincronizada com a
  transcrição. Exemplo: `project.leite.example.json` (vídeo do Nutri Alexandre, 17 cenas).
- Confira o volume final: a voz + `volume` pode passar de -14 LUFS (chegou a -12,7). Ajuste o
  ganho do mix e meça com `ebur128`.
- Ritmo: não deixe o apresentador mais de ~10 s seguidos na meia tela. Frases de impacto
  ("isso é uma grande oportunidade", "o juro não entra no consórcio") ficam com o rosto em tela
  cheia.
- `presenter_shift` é calculado para cada apresentador: topo da cabeça ≈ 840 px na meia tela
  (foi 470 para a Dra. Cíntia e 230 para o consultor).

## 4d. Pedido com zoom in/out, pop, ding, click (2026-11-12)

Quando o pedido listar explicitamente zoom in/out e efeitos estilo CapCut (whoosh, pop, click, ding,
swipe), o build.py aceita, por segmento `talk`, um 6.º campo no `plan`: `"in"` (aproximação lenta
até `zoom_max`, padrão 1,10), `"out"` (afastamento) ou `"punch"` (aproximação rápida em ~0,23 s,
para frases de impacto), ancorado em `presenter_face` [x,y]. Cada `in`/`punch` leva um whoosh
suave. Use `sfx_extra` para `ding` (informação importante), `click` (enumeração "primeiro",
"segundo") e `pop`. `sfx_gain` ajusta os ganhos. `cta_words` deixa a palavra do CTA em caixa
alta e dourada. `title_lines` e `name_card` são opcionais (sem nome informado → sem cartão).
- O título precisa sair **antes** da saída da meia tela (`title_end` ≤ fim do split − 0,3 s), senão
  cobre o rosto do apresentador durante a transição.
- B-roll sem pessoas (tour de apartamento): zere as detecções de `faces.json` desse clipe
  (falsos positivos deslocam o corte).
- Pessoa de cabeça baixa (ex.: assinando contrato) não é detectada e o corte central encosta a
  cabeça no topo: use em `full`.

## 4e. Alinhar ao take + transições e sons v2 (2026-11-12)

- **Todo limite de segmento do `plan` fica exatamente num corte de take do vídeo principal**
  (ou dentro de um take, nunca 1–5 quadros antes/depois de um corte). Detecte os cortes antes de
  montar o plano: `signalstats` YDIF no main (corte = YDIF > ~4× a mediana) ou
  `select='gt(scene,0.06)'`. Entrada de `full`/`split` começa no corte; a saída termina no corte
  ou no meio do mesmo take. Verifique no final: YDIF do `final.mp4` sem "lascas" (dois cortes
  separados por < 5 quadros que não sejam movimento de transição).
- `zoom_through` (ex.: 0.06) no project.json: na tela cheia o apresentador avança sob o dissolve
  e o B-roll pousa de 1,08 → 1,0; na saída, o inverso. Na meia tela o painel pousa com zoom suave
  e sai com um leve avanço.
- `sfx_style: "v2"` troca os sons por: `air` (whoosh de ar com doppler e reverb, mais macio),
  `air_soft`, `air_down`, `chime` (sino FM de duas notas, para palavras-chave), `boom` (impacto
  grave na abertura), `pluck` (nota de marimba quando o painel aparece). Ganhos aprovados para
  teste: air -12, air_soft -16 (só em zoom `punch`), air_down -18 (saída de split e de full), boom
  -12, pluck -21, chime -20. Todo som sintetizado precisa de fade no fim (`_tail`): sem isso o
  sino e o impacto estalam (dá para ver no `showspectrumpic` como uma linha vertical).
- `captions: false` remove a legenda; sem `title_lines`, sem título.

## 4f. Abertura direta + sons "comuns" (2026-11-12)

- `cold_open: true` → o vídeo **já abre em meia tela** no primeiro quadro: sem deslize, sem
  focus pull e sem fade de entrada no primeiro segmento. A saída continua normal. A usuária
  pediu assim ("não precisa dessa transição, já comece com a meia tela").
- `sfx_style: "common"` → sons no estilo dos clássicos do CapCut, curtos e secos, quase sem
  reverb: `whoosh_c` (entrada de B-roll e abertura), `swipe_c` (saídas e zoom punch), `pop_c`,
  `ding_c` (sino de notificação nas palavras-chave), `click`. Ganhos usados: whoosh -9, swipe
  -14/-15, abertura -11, pop -13, ding -15 (o v2 ficou "bonito" mas pouco familiar; para esta
  usuária, **prefira o estilo common**).
- `crop_y: {"<clip>@<início>": y}` força o corte vertical (px já escalados) na meia tela quando
  a detecção falha (pessoa de costas). Confira sempre a folha de quadros: o detector errou num
  B-roll com a moça de costas para a câmera e cortou a cabeça.

## 4g. Edição dinâmica "estilo nutri" (2026-12-22)

Quando ela mandar uma referência de nutricionista à mesa mostrando alimentos ("deixa dinâmico igual"):
sem meia tela nem B-roll. Script: `scripts/build_dyn.py <wd> final` (`still t1,t2` = prévia rápida).
- **Zoom por take**, sempre dentro dos cortes: gancho 1→1,16 lento; `punch` em ~7 quadros nas frases
  de impacto; aproximações leves de 3–10% no resto, ancoradas no rosto.
- **Legenda padrão** (Montserrat ExtraBold 78, uma palavra, minúscula, y=1250), com as
  **palavras-chave em amarelo** (#FFE600, 88, com pop).
- **Dados** em amarelo **no lugar da legenda** (y=1250; 2ª linha 1345) com `"hide_cap": true`: a legenda some
  enquanto o dado está na tela. Nunca os dois juntos. O dado entra já na 1ª palavra dele. E comparações com ícones no topo livre
  (427mg × 240mg), entrando na palavra exata e saindo no corte do take. Não repita a mesma
  palavra em amarelo na legenda e na linha de dado.
- "Ah nutri..." (fala do paciente) = **preto e branco**, mais perto (1,38) e levemente inclinado.
- **Um** flash branco suave na troca de assunto (exceção à seção 2, só quando a referência tem).
- Ingredientes surgem na mesa (y≈1650) conforme são falados.
- **Sem cartão de "Seguir"** no final (ela pediu para tirar).
- Ícones: `icons/` (lata, requeijão, orégano, originais) + Fluent Emoji 3D da Microsoft (MIT) via
  `cdn.jsdelivr.net/gh/microsoft/fluentui-emoji@main/assets/<Nome>/3D/<nome>_3d.png`.
- Nutricionista do vídeo da sardinha: **Oswaldo Carius** (com W; ele se apresenta como "nutri Oswaldo Carius").
- Nome falado que não dá para confirmar: mostre só o que estiver legível (jaleco) e pergunte.
- Modelo do plano: `project.dyn.example.json` (vira `dyn.json` no workdir).

## 4h. Sincronia da legenda (obrigatório em todo vídeo com legenda)

Os tempos do whisper chegam **atrasados** (até 0,3 s, sobretudo em palavra depois de pausa). Antes de
renderizar, realinhe com `scripts/align.py` (modelos ONNX do Hugging Face:
`onnx-community/mms-300m-1130-forced-aligner-ONNX` → `onnx/model_quantized.onnx` e
`onnx-community/wav2vec2-large-xlsr-53-portuguese-ONNX` → `onnx/model_q4.onnx`, mais o `vocab.json`)
e aplique com `scripts/retime.py`: a palavra entra **0,06 s antes** do som, sem atravessar corte de
take; dados e ícones andam junto. Só entregue com mediana legenda−fala entre −0,08 e 0.

## 4i. Vídeo que já vem com meia tela pronta (2026-12-22)

Ex.: podcast em cima, apresentador embaixo, depois ele sozinho. **Mexa só na parte em que ele está
sozinho** (depois da meia tela): zoom in e zoom out alternados por take (1,08↔1,32, `punch` nas frases
de impacto) e legenda palavra por palavra. Na meia tela, sem legenda e sem zoom.
- "Blur no fundo" = desfoque suave **atrás da palavra da legenda** (`"cap_blur": true` no dyn.json),
  **nunca** desfocar o cenário do vídeo.
- `build_dyn.py` aceita `cap_y` por segmento e `hide: [[t0,t1]]` (trechos sem legenda).
- Divida trechos longos sem zoom em vários segmentos (cada um vira um processo; renderiza mais rápido).

## 4j. Vídeo de ranking (1 a 10 / 1 a 5) (2026-12-22)

`scripts/build_rank.py` (config `rank` no dyn.json). Padrão pedido por ela, a partir de duas referências:
- **Início:** título e números surgem juntos e "pulam" (escala 0,88 → 1,37 → 1,11 → 0,88 → 0,95 → 1, um quadro cada).
- **Título** em até 3 linhas, maiúsculo, branco com uma linha laranja, brilho preto desfocado atrás. Ela manda o texto: usar exatamente o dela.
  A legenda segue a **fala**, mesmo que o título use outra palavra (ex.: fala "pança", título "bucho").
- **Números** em coluna à esquerda, mas **longe da margem** (centro em x=160, nada antes de x≈110) para não cortar ao postar. Título abaixo de y≈240.
- **Imagem** recortada entra pela direita quando o alimento é citado, fica embaixo da legenda e voa para o número quando ele diz o lugar. Fica lá até o fim.
  Se ele não disser o lugar, deduzir pelo que sobra e avisar. Número deixado "para os comentários" fica com `?`.
- Vídeo sem zoom (os números são fixos), legenda 56 no peito.
- **Imagens:** achar a página no Pexels pela busca e baixar por `images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg?w=1880`; recortar com
  ISNet (`isnet-general-use.onnx`, do rembg). O gerador do Canva pode recusar depois da 1ª imagem.
- **Imagem bonita é obrigatória:** nada de recorte de carne crua solta e apagada. Escolher foto clara e saturada, com
  folhinha/limão, em prato, tábua ou tigela; se não houver, montar (carne + elipse de tábua/prato + folha recortada).
  IDs Pexels aprovados na montagem: salmão 5014596, frango 6107728, patinho 6896518, porco 7333264, atum 19572488,
  tilápia 14062110, tábua 30910208, prato 2611817, limão 38221002, folha de manjericão 6107728. Subir saturação/brilho ~10%.
  O Canva por aqui só devolve miniatura de 200 px e tem cota de IA: não contar com ele.

### 4k. Vídeos do Pexels e meia tela igual à que já existe

- **Achar:** WebSearch com `allowed_domains: pexels.com` (`pexels.com/video <tema>`); o id é o número no fim do link. `scripts/pexels_sheet.py` mostra as capas, inclusive dos ids vizinhos (mesma gravação). `scripts/pexels_video.py` acha o arquivo HD.
- **Chupeta em vídeo quase não existe no Pexels:** usar fotos com zoom lento e avisar.
- **Pesquisa citada na fala:** bandeira do país, depois a página real da notícia com marca-texto. Nunca inventar manchete.
- **Encaixe:** medir a primeira meia tela do vídeo (máscara e altura da cabeça) e repetir. No vídeo da chupeta: pessoa 70 px mais baixa (em 1280), máscara de 520 a 630. Entrar e sair em corte de tomada; `scripts/build_overlay.py`.
- **Áudio:** medir sempre; esse veio a -32 LUFS e foi para -14.

### 4l. Vídeo de passo a passo com apoio em meia tela
- Uma meia tela por passo, com a cena entrando na palavra que nomeia o passo; ela fica sozinha quando mostra o objeto na mão, na abertura e na chamada final. Cerca de 1/3 do vídeo em meia tela, sem emendar tudo.
- `build_panels.py` (lista `P`) gera `panel/<f0>.mp4` já com a passagem de 8 quadros; no `dyn.json` o take leva `"split": "panel/<f0>.mp4"`, `split_shift` desce a pessoa (topo da cabeça abaixo de y=865) e `"cap_y": 815` põe a legenda na divisão (ver #27). Palavra que atravessa a troca de tela: começa ou termina no corte, para não pular de lugar.
- Banco grátis não tem raspador de língua, fio dental nem irrigador em uso (Pexels). Usar o 3D próprio: `dental3d.html` + `dental3d_render.js` (cenas `lingua`, `fio`, `jato`; precisa de `npm i three@0.170` na pasta; ~0,6 s por quadro; `node dental3d_render.js jato 1.5 q 0 149 1.1 0.2` = cena, nitidez, pasta, quadro inicial, final, velocidade, início). Dizer que é animação.

### 4m. Vídeo comparativo "ruins x bons" (animação, sem fala)

Recriado do zero a partir da referência (nunca recortar o vídeo de outra pessoa). Arquivos em `scripts/comparativo/`:
`cena.html` (dentes e bonequinhos em three.js; `?c=mal|bem`), `r.js` (renderiza quadros PNG: `node r.js bem 1.5 q 0 300`), `recorte.py` (fotos do Pexels recortadas com ISNet), `lay.py` + `bg.html` + `shot.js` (títulos e nomes), `comp.py` (fundo, alimentos, brilho; `s 20` = quadro de teste, `0 75` = trecho), `som.py` (efeitos próprios).
Precisa de `three@0.170` em `node_modules` e das fontes Cormorant Garamond e Montserrat (`@fontsource`). As pastas dos quadros são `q` (ruim) e `q2` (bom).

- 10 s, 30 fps, todos os ciclos dividem 10 s para o vídeo emendar em loop.
- Fundo para perfil sofisticado: nude rosé à esquerda, marfim à direita, nicho em arco com fio dourado, títulos em vinho e sálvia. Nada de mármore líquido, roxo ou cor forte.
- **Alimentos:** composição farta, como em foto de propaganda (ovos inteiros + cortado, abóbora + fatia, cumbuca + amêndoas soltas), nunca um item solitário recortado de foto comum. Os 17 prontos estão em `scripts/comparativo/alimentos/` (copiar para `ic2/`).
- **Gerar novos:** Canva `generate-image` com uma grade 3x3 em fundo branco, uma geração por vez (a segunda simultânea dá erro de `jobId`). A prévia vem com 200 px; para ter 2048 px, colocar a imagem numa página auxiliar (`import-design-from-url` + `edit-design-v2`) e usar `export-design`. Depois `folha.py` recorta tudo.
- Conferir quadros espalhados pelo vídeo todo: a escova sumia no vão das raízes e só apareceu na folha de contato.

### 4n. Trocar legenda já gravada no vídeo (e o card do final)
- `scripts/troca_legenda/limpa.py ini fim` apaga a legenda antiga (branca com contorno preto) usando o fundo dos quadros vizinhos; ajustar a faixa `Y0,Y1`; rodar em 4 blocos paralelos. `sobra.py` procura letras que restaram.
- `fin.py` põe a legenda padrão (48, branca, sem contorno, blur suave) e o card novo. O card novo segue o movimento do antigo e fica um pouco maior, para cobri-lo inteiro. Enquanto ele sobe, a legenda vai logo abaixo, nunca branca em cima do card branco.
- Usar a legenda antiga para corrigir a transcrição ("pra", "deem"). Trecho sem fala fica sem legenda.

### 4o. Tela fixa com lista de produtos (ex.: "ordem certa do skincare")
- Tudo em **Montserrat**: título em cima (500 e 700), etapas à esquerda (600, tamanho 42), produtos deitados à direita, inteiros e com margem. Texto branco com o blurzinho suave atrás. Tudo aparece desde o primeiro quadro, como na referência.
- `scripts/tela_produtos/`: `b.py` busca fotos dos produtos na loja Época Cosméticos (escolher rótulo em português e a versão exata do roteiro), `rec.py` recorta, `tela.py` + `t.js` montam a tela, `m.py` faz a máscara do blur, `go.sh` guarda o filtro do ffmpeg.
- Produto não encosta na boca nem no rosto; "(Manhã)" não fica em cima de objeto do fundo: reenquadrar com zoom leve.

### 4p. Traduzir letreiro de um vídeo pronto (ex.: animação de Natal)
- `scripts/traduz_letreiro/`: `mascara.py` acha as letras fixas, `preenche.py ini fim passo threads` refaz o fundo com o LaMa (baixar `lama_fp32.onnx` de Carve/LaMa-ONNX; ~3,5 s por quadro com 4 threads, rodar em 2 blocos), `letreiro.py` põe o texto em português no mesmo estilo (dourado com glitter, fonte Amarante), entrando no mesmo tempo do original.
- Aqui o letreiro faz parte da animação: manter o visual do original, não trocar por Montserrat branca.
- Manter a assinatura de quem criou o vídeo; nunca trocar pelo nome da cliente.

### 4q. Pessoa recortada + anatomia + produtos (referência "face dump")

Modelo em `scripts/recorte_produtos/` (`matte.py` recorta a pessoa com RVM, `recorta_embalagem.py` recorta os frascos, `fin.py` monta; `fin.py t saida.jpg 150 640` gera prévia de quadros, `fin.py r parte ini fim` renderiza em partes).

- "Como na referência, mas não igual": manter a ideia (anatomia, top 3, produtos), trocar o visual. Sem figurinha de STOP, sem tela colorida, sem legenda colorida.
- **Correção (#39): anatomia vai em meia tela normal**, com corte seco na entrada e na saída; `fin.py` já está assim. A pessoa recortada na frente só se for pedida.
- (versão 1, recusada) Anatomia atrás: pessoa recortada desce ~470 px; vídeo de apoio enviado pela usuária em fundo creme, retimado para a mudança cair na fala certa. Na volta, a pessoa sobe junto com o fundo real (nunca fusão de duas posições: dá imagem dupla).
- Produtos acima da cabeça: descer o quadro esticando só o teto (`warp`), escurecer de leve o topo, frasco à esquerda + nº, nome e uso em Montserrat branca. Rotina completa: itens entram um a um na palavra.
- Marcas do roteiro: usar a foto oficial da embalagem (site da marca ou farmácia), só o frasco, conferindo nome e versão. Sem marca informada, perguntar ou usar frasco neutro.
- Legenda some enquanto o título ou o nome do produto repete a mesma palavra. Quadros pretos no fim do vídeo de apoio: conferir antes. Não usar `-shortest` (corta os quadros finais).

## 5. Registro de aprendizados (erros e correções da usuária)

| # | Data | Erro | Correção / regra permanente |
|---|------|------|-----------------------------|
| 1 | 2026-11-10 | V1 cortou todos os B-rolls de meia tela com o mesmo deslocamento vertical fixo (30%). Closes de rosto ficaram com testa/queixo cortados e assunto mal posicionado. A usuária pediu "refinamento profissional dos cortes e enquadramentos". | Enquadramento individual guiado por detecção de rosto; closes vão para tela cheia; respiro acima da cabeça é prioridade; clipe com cabeça encostada no topo não entra em meia tela; um plano por trecho; conferir início/meio/fim de cada corte. (Seção 3) |
| 2 | 2026-11-10 | Na V1, a legenda saiu no centro da tela (sobre cabelo/testa) e o B-roll de meia tela cobria o rosto da apresentadora até ela ser deslocada. | Legenda sempre no peito/abaixo do queixo, por modo; apresentadora desce na meia tela. (Seção 2) |
| 3 | 2026-11-10 | Primeira mixagem dos efeitos ficou ~23 dB abaixo da voz (inaudível no celular). | Efeitos ~16 dB abaixo da voz; medir antes de entregar. (Seção 4) |
| 4 | 2026-11-10 | Pedido inicial: "não exagera nas transições nem nos zooms, vídeo bem clean". Depois: "transições e efeitos sonoros bem sofisticados". | Sofisticado = suave e discreto (focus pull, deslize, dissolve com desfoque, whoosh de ar), nunca chamativo. Zoom máximo 3% só em `full`. |
| 5 | 2026-11-11 | Num vídeo novo (consórcio/imóveis), perguntei se ela ia mandar B-roll ou se eu usava os da pasta, citando os clipes da Millie Bobby Brown do projeto anterior. Ela respondeu irritada: "não tem nada a ver com Millie Bobby Brown" e mandou o roteiro. | B-roll precisa casar com o roteiro do vídeo atual. Material de projeto anterior nunca é opção. Sem B-roll do tema, eu mesmo busco imagens adequadas (seção 4c) e entrego, sem fazer perguntas desnecessárias. |
| 6 | 2026-11-11 | No vídeo de consórcio ela não gostou das fotos do Commons (muitas fracas: fachada gasta, sala escura, calculadora pequena) e pediu "efeitos sonoros e transições", que já existiam mas estavam discretos demais para ela perceber. | Prefira gráficos animados sincronizados com a fala às fotos fracas; use só fotos fortes (arquitetura moderna, chaves, sala clara). Efeitos mais presentes para esse estilo: whoosh -10, suave -13, saída -18, impacto -11, mais um **pop** (-19) a cada elemento gráfico que aparece. Medido: whoosh ~13 dB abaixo da voz. |
| 7 | 2026-11-11 | "Arruma os atrasos na hora que a meia tela sai": o B-roll ficava na tela até o começo da frase seguinte e saía em 0,32 s, o que dava sensação de atraso (não havia quadro congelado; conferi com YDIF). | Saída em 0,18 s, terminando no fim real da voz (detectado na forma de onda). Vale para `build.py` e `build_photo.py`. |
| 8 | 2026-11-12 | V1 do vídeo do consórcio (consultor de imóveis): limites dos segmentos 2–3 quadros fora dos cortes do vídeo cortado; as transições começavam num take e terminavam em outro ("ultrapassando outro take"). Ela também achou que havia meia tela e B-roll demais, pediu efeitos "mais bonitos" e transições mais sofisticadas, e pediu sem legenda e sem título. | Alinhar todo limite aos cortes de take (seção 4e). Em vídeo de ~40 s: ~2 meias telas + ~2 B-rolls em tela cheia, o resto com o apresentador e zooms. Sons v2 + `zoom_through`. |
| 9 | 2026-11-12 | V2 do consórcio: ela trocou o B-roll de abertura (vídeo novo na pasta), pediu para começar já em meia tela, sem transição de entrada, e pediu "efeitos sonoros mais comuns" no lugar dos sons v2 (sintéticos/etéreos). | `cold_open` + `sfx_style: common` (seção 4f). Sons familiares (whoosh, swipe, pop, ding) em vez de designs elaborados. |
| 10 | 2026-11-12 | Na V3 do consórcio, depois de testar sons v2 e common, ela pediu para tirar todos os efeitos sonoros. | `"sfx": false` no project.json = só a voz. Para esta usuária, nos próximos vídeos, pergunte se ela quer efeitos sonoros antes de colocá-los (ou entregue sem e ofereça). |
| 11 | 2026-12-22 | No vídeo da sardinha, incluí no final um cartão de perfil com botão "Seguir", copiado da referência; ela pediu para tirar. | Não usar cartão/botão de seguir, mesmo que a referência tenha. (Seção 4g) |
| 12 | 2026-12-22 | Legenda do vídeo da sardinha aparecia um pouco atrasada: usei os tempos do whisper direto (62 de 147 palavras com mais de 0,1 s a corrigir). | Sempre realinhar a legenda antes de renderizar. (Seção 4h) |
| 13 | 2026-12-22 | Linha de dado em amarelo logo abaixo da legenda ficou "embolada". | Quando o destaque aparece, a legenda some e ele ocupa o lugar dela (`hide_cap`). (Seção 4g) |
| 14 | 2026-12-22 | No vídeo do consórcio com podcast, entendi "um blur no fundo" como desfocar a sala e pus legenda também na meia tela. Ela corrigiu as duas coisas. | Blur é atrás da legenda; legenda e zoom só quando o apresentador está sozinho. (Seção 4i) |
| 15 | 2026-12-22 | Achou a legenda (78) muito grande no vídeo do consórcio. | Reduzida para 56 com `"cap_size": 56` no dyn.json. Começar por 56 nos próximos vídeos dinâmicos. |
| 16 | 2026-12-22 | Ranking: pediu números sem encostar na margem e mandou o título exato em 3 linhas. | Margem mínima de ~110 px na lateral; título com o texto dela. (Seção 4j) |
| 17 | 2026-12-22 | Achou as imagens do ranking feias: "pega as imagens igual a referência mais bonitinhas". | Refeitas com comida viva e apresentada (alecrim, limão, manjericão, tábua, prato, tigela). (Seção 4j) |
| 18 | 2026-12-22 | Mandou ela mesma 8 imagens para o ranking (carnes em tábua redonda, peças inteiras, tilápia no prato, atum na alface). | Usar as imagens dela, na ordem enviada; é esse o estilo que ela quer. Item sem imagem nova mantém a anterior. Prato branco em fundo branco: o recorte perde o prato, refazer com elipse. |
| 19 | 2026-12-22 | Ranking: imagens emboladas umas nas outras; pediu para afastar os números. | Ranking de 10: `y0 465, dy 116, slot 180x100, title_y 312`. A altura do slot tem de ser menor que `dy` (folga de ~15 px). |

## 6. Pipeline (scripts em `scripts/`)

Dependências: `ffmpeg` (libass), `pip install faster-whisper scipy "opencv-python-headless<4.11"`.
Para baixar o modelo whisper neste ambiente: `export HF_HUB_DISABLE_XET=1`.
Trabalhe no scratchpad, nunca na raiz do repositório.

```bash
WD=<scratchpad>/edit; mkdir -p $WD/br     # main.mov + br/b1.mp4 ...
ffmpeg -i $WD/main.mov -ac 1 -ar 16000 $WD/audio.wav
HF_HUB_DISABLE_XET=1 python3 -I scripts/transcribe.py $WD/audio.wav medium $WD/words.json
python3 -I scripts/faces.py $WD/faces.json $WD/br/*.mp4      # rode de dentro de $WD (caminhos br/...)
# rosto da apresentadora (para presenter_shift): reduza o main.mov e rode faces.py nele
# escreva $WD/project.json (modelo: project.example.json = vídeo aprovado da Dra. Cíntia)
python3 -I scripts/build.py $WD            # all | none (só re-mixa/legenda) | 3,5 (re-renderiza segmentos)
```

`project.json`: `end`, `presenter_shift`, `title_lines`, `title_end`, `name_card{name,role,start,end}`,
`keep_case`, `plan` = lista `[início, fim, modo, clipe, início_no_clipe]` cobrindo o vídeo inteiro
sem buracos. Monte o `plan` a partir da transcrição (frases) + `faces.json` (seção 3).
| 20 | 2026-12-22 | Vídeo da chupeta: pediu bebês com chupeta, dormindo, dia a dia, e um trecho da pesquisa dos EUA, tudo "de meia tela igual tá a primeira imagem". | Quando o vídeo já traz uma meia tela pronta, medir a máscara e a posição da pessoa nela e repetir igual. Método na Seção 4k. |
| 21 | 2026-12-22 | Mandou 5 vídeos de bebê com chupeta e animação dos dentes: "substitui algumas imagens por esses vídeos". | Vídeo dela tem prioridade sobre banco de imagens. Casar cada um com a fala (animação do céu da boca em "o céu da boca fica estreito"; chupeta na mão em "comece a tirar"). Texto queimado sai no recorte do painel. |
| 22 | 2026-12-22 | Trocou a última foto (bebê deitado) por trecho ainda não usado dos vídeos dela. | Confirma: foto parada incomoda. Antes de deixar foto, procurar trecho não usado nos vídeos que ela mandou. |
| 23 | 2026-12-22 | Vídeo da chupeta: "onde não tem meia tela coloca um zoom in e zoom out". | Zoom lento 1,00↔1,16 ancorado no rosto, alternando in/out em cortes de tomada, nunca na meia tela (lista `Z` do `build_overlay.py`). |
| 24 | 2026-12-22 | Vídeo da rotina bucal: "um pouco mais dinâmico mas sofisticado, sem letra colorida, com a legenda que a gente sempre faz". | Legenda 56 toda branca (`"hl_color": [255,255,255]`); destaque só no tamanho e num pop leve. Zoom por take com `ease: "push"` (aproximação macia em 0,6 s, dentro de takes longos). Se ela segura objetos, legenda no peito logo abaixo do queixo (y=1020), nunca sobre o objeto. Sem efeitos sonoros. |
| 25 | 2026-12-22 | Rotina bucal v2: "coloca vídeos de apoio mostrando os passos que ela está falando" (e trocou a gravação). | Seção 4l. Fonte nova: comparar com a antiga, manter a edição do que não mudou e só refazer o trecho trocado. |
| 26 | 2026-12-22 | Rotina bucal: "apagar as imagens do óleo de coco, do coco, da prótese sendo feita". | Apoio só quando mostra o passo sendo feito no paciente (raspar, passar fio, irrigar, escovar). Ingrediente solto ou bastidor de laboratório não entra: sem cena do passo, deixar ela sozinha com zoom e legenda. |
| 27 | 2026-12-22 | Rotina bucal: "não entendi por que na meia tela não aparece a legenda; pode colocar na divisão da meia tela, certinha". | **Padrão novo: legenda também na meia tela**, na divisão (y=815, sobre o degradê, acima do cabelo). O "legenda só quando estou sozinho" (consórcio) valia só para aquele vídeo. |
| 28 | 2026-12-22 | Rotina bucal: "diminui um pouco a legenda, tira esse traço preto, coloca o blurzinho que a gente sempre usa". Aprovou o resto. | **Legenda padrão:** branca, tamanho 48, sem contorno (`"cap_stroke": 0`) e com blur suave atrás (`"cap_blur": true`), em todos os vídeos. |
| 29 | 2026-12-22 | Alimentos x dentes: "faça bem parecido, mas não gostei desse fundo, tá bem grotesco, o perfil dela é bem sofisticado". | Copiar a ideia e a estrutura da referência, mas trocar o fundo por paleta neutra e elegante (ver 4m). O acabamento tem que combinar com o perfil da profissional. |
| 30 | 2026-12-22 | Alimentos x dentes: "coloca umas imagens dos alimentos mais bonitas, igual da referência". | Alimento em vídeo comparativo = composição farta, colorida e com acabamento de propaganda, no mesmo estilo da referência (ver 4m). |
| 31 | 2026-12-22 | Amálgama: "trocar essa legenda, colocar ela menor e do jeito que a gente usa com o blurzinho atrás e colocar esse card no final". | Vídeo pronto com legenda gravada: apagar a antiga e aplicar a padrão; card de perfil = o print enviado, com cantos arredondados (ver 4n). |
| 32 | 2026-12-22 | Skincare da manhã: referência + roteiro com título, etapas e produtos. | Roteiro com "(texto na tela)" e produtos = tela fixa no layout da referência, com os produtos exatos do roteiro (ver 4o). |
| 33 | 2026-12-22 | Skincare: "coloca em Montserrat". | Texto na tela é sempre Montserrat, mesmo quando a referência usa outra fonte. |
| 34 | 2026-12-22 | Skincare: "afasta um pouco as palavras da margem". | Palavras laterais a pelo menos ~120 px da borda (em 1080), sem cobrir o rosto. |
| 35 | 2026-12-22 | Skincare: "o título você pode mudar um pouco para não ficar tão igual a referência". | Referência serve para o formato; o título deve ter texto e desenho próprios (ex.: pergunta em negrito + linha menor embaixo). |
| 36 | 2026-12-22 | Skincare: "abaixa um pouco o título". | Título não fica colado no topo: começar a ~165 px da borda de cima (em 1080x1920). |
| 37 | 2026-12-22 | Animação de Natal de outra profissional: "coloca em português e troca o nome". Fiz uma animação própria do zero e a usuária preferiu o vídeo original: "pode pegar esse vídeo, é só colocar em português". | Traduzir só o letreiro, igual ao original em estilo e tempo, mantendo a assinatura de quem criou (ver 4p). Não passar muito tempo numa versão própria sem mostrar uma prévia antes. |
| 38 | 2026-12-23 | Vídeo da queda do rosto: "como na referência, mas não igual, coloca zoom in e zoom out e a legenda que sempre usamos". Durante a edição enviou o vídeo da anatomia envelhecendo e o roteiro com os produtos reais. | Mesma ideia com visual próprio (ver 4q). Zoom alternado em cada tomada, legenda padrão, embalagens reais do roteiro no lugar de frascos genéricos. |
| 39 | 2026-12-23 | "Coloca a imagem derretendo o rosto de meia tela normal, quero corte seco e mude as imagens de procedimentos, não mostre outro profissional". Depois enviou dois clipes de aplicação. | Vídeo de apoio em meia tela normal, entrada, saída e troca de imagem em corte seco (sem fusão nem deslize). Procedimento só com o rosto da paciente, luva e seringa: nunca rosto, cabelo ou corpo de outro profissional; recortar o quadro se aparecer no canto. Clipes enviados pela usuária têm prioridade sobre os de banco. |
| 40 | 2026-12-23 | "Mas são só 5 produtos, aí tem 6". O roteiro listava dois produtos no item do retinol e coloquei os dois frascos. | O número de frascos na tela tem que ser igual ao número que a pessoa fala: um frasco por item. Se o roteiro trouxer dois no mesmo item, usar o principal e avisar qual ficou de fora. |
| 41 | 2026-12-23 | "Intercala mais uma imagem de procedimentos estéticos, ficou muito repetitivo". Eu tinha alternado só dois clipes (A, B, A, B). | Não repetir clipe na mesma meia tela: uma cena diferente por trecho da fala (~1 a 1,7 s cada). Se a usuária mandar poucos clipes, completar com closes de banco (Mixkit/Pexels: só paciente, luva e seringa) e avisar. Conferir o tom de pele dos clipes amarelados. |
| 42 | 2026-12-23 | "Bem vinda não tem hífen". A legenda saiu "bem-vinda". | Na legenda, escrever "bem vinda" sem hífen (preferência da usuária; a norma usa hífen, avisar uma vez e seguir o pedido). |
| 43 | 2026-12-23 | Rotina bucal, retorno da cliente: "dá a entender que a melhor escovação é a de manhã, e a melhor é a da noite; enxugaria, ficou muito longo". | Vídeo educativo: conferir se a fala não passa a informação errada e mirar em ~50 s (um exemplo por passo; cortar exceções e assuntos paralelos). Para enxugar vídeo já editado usar `scripts/enxugar_video.py` (corta fonte, palavras, takes e áudio pelos mesmos quadros). Emenda no meio da frase: achar o ponto no espectrograma (o tempo do whisper chegou 0,25 s adiantado), trocar o zoom no corte e conferir transcrevendo a emenda. Só emendar fala para dizer o que a própria pessoa pediu, e avisar na entrega. |
| 44 | 2026-12-23 | Rotina bucal: "eu melhorei o corte que fala antes de dormir, agora só faz os restantes". Trocou minha emenda ("horário é / antes") por "o melhor horário / principalmente antes de dormir". | Emendar nas pausas e com palavras inteiras (a palavra de ligação que ela já fala), nunca colar no meio de fala corrida. Quando a usuária devolver o vídeo com corte próprio: achar o quadro exato comparando com a versão anterior, manter o corte dela e renderizar do projeto original (sem recomprimir o arquivo enviado). |
| 45 | 2026-12-23 | Vídeo da chupeta, retorno da Dra. Bruna: "os quadros ficaram grandes, eu gosto um pouco mais próximo". | **Enquadramento dessa cliente: mais fechado.** Sozinha: zoom 1,32 a 1,46 com o rosto perto de y=830 (pouco teto em cima, mãos ainda visíveis); meia tela: pessoa 1,14 maior; com card em cima: 1,23 a 1,33 e rosto em y=960. Se o vídeo enviado já tem legenda/título/card gravados, não dar zoom por cima: refazer da gravação limpa seguindo o mapa de quadros da versão enviada, com o áudio dela (`scripts/enquadrar_perto.py`). |
| 46 | 2026-12-23 | Avaliação de marcas (skincare coreano): "legendas mais organizadas, na referência achei tudo muito embolado; imagem dos produtos um pouco menor; organizado e sofisticado, padrão da clínica" | Uma zona para cada coisa: na parede vazia acima da cabeça, bloco fixo com produtos recortados pequenos (110 a 226 px de altura) à esquerda e, à direita, nome da marca + 5 estrelas brancas + nota. As estrelas ficam apagadas até ela dizer "nota" e então preenchem. Legenda palavra a palavra só no peito (y 1330), e some quando o nome ou a nota estão sendo ditos. Nada em cima do rosto nem das mãos. Marca troca junto com o corte da tomada; no fim, resumo com as 5 notas. Fotos de produto em fundo branco: lojas vtex (Época, Pague Menos), conferindo o rótulo. Cortar a tela preta com logo do CapCut no final. Scripts: `scripts/avaliacao_marcas/` |
| 47 | 2026-12-23 | Skincare coreano v1 (bloco em cima da cabeça): "Faz igual a referência". | **Quando houver referência, manter a estrutura dela** (posição do cartão, etiqueta, nota, enquadramento) e só limpar o que ela achou embolado; não inventar outro layout. Formato: pessoa mais perto (zoom 1,26 a 1,36, cabelo em y≈104), título fixo pequeno (y 1040), legenda (y 1112), cartão branco arredondado 912x452 em y 1212 com 4 a 6 produtos da marca em fila, etiqueta com o nome na borda de cima, entra pela esquerda e sai pela direita. Na nota: estrela amarela + número branco com contorno, e os produtos clareiam para o número ficar limpo. Aqui o amarelo e o contorno são permitidos porque são da referência. Script: `scripts/avaliacao_marcas/fin_cartao.py` |
| 48 | 2026-12-23 | Skincare coreano: "Tira o zoom e coloca o card em cima; Nota pro skincare coreano". Pus os produtos em cima (v3) e a correção foi: "Não, o card sozinho em cima e as imagens aparecem em baixo". | "Card" era o **título**, sozinho em cima. Produtos ficam **embaixo**, no cartão da referência (88%, y 1262), legenda logo acima (y 1176), quadro parado sem zoom. |
| 49 | 2026-12-23 | Print do perfil dracintiacolombino: "O card assim". | **Card de título da Dra. Cintia (padrão do perfil dela):** uma tarja por linha, amarelo-claro #FAF5AE, cantos retos, texto preto com serifa estreita (Source Serif 4 semibold, largura 81%, corpo 92, tarja de 104 px, 13 px entre as linhas), centralizado, sem sombra forte. Usar nos próximos vídeos dela. Função `titulo()` em `scripts/avaliacao_marcas/fin_titulo_em_cima.py` (fonte: pacote npm `@fontsource/source-serif-4`). |
| 50 | 2026-12-23 | Skincare coreano v4: "No já me segue pode apagar tudo da tela". | Na chamada final ("e já me segue…") **a tela fica limpa**: sai título, cartão e legenda, no corte seco. Não inventar resumo ou card nessa parte. |
| 51 | 2026-12-23 | Skincare coreano v5: "Sobe um pouco a legenda na altura do microfone, que o microfone dela aparece na altura do colar". | Com cartão embaixo, a legenda fica na **altura do colar/microfone** (y 1090), com respiro até o cartão, e não colada nele. Se a palavra encosta no microfone branco, reforçar o blur escuro atrás (dk 0,82). |
| 52 | 2026-12-24 | Consórcio (vídeo já com meia tela) + referência com cartões animados: "Edita nesse estilo para mim mas coloca os card desde o começo". | **Estilo de cartões do consórcio:** na metade de cima, cartão arredondado 780 px de largura (centro y 450), alternando creme #F6F1E7, bege #ECE0CB e azul-marinho #0D1E3D, com azul #2A5BA4 e dourado #C79A3C; etiqueta no topo, Montserrat ExtraBold maiúscula, ícones simples, itens entrando um a um quando ele fala, risco no que é negado. **Primeiro cartão já pronto no quadro zero.** Um cartão por ideia, só com o que ele diz (não inventar dado). Legenda palavra a palavra no peito (y 1400), some quando o cartão traz a frase inteira. Final ("compartilhe/me segue") sem cartão. Troca em corte seco (ver #53). Conferir os últimos quadros do arquivo dela (veio 1 quadro preto). Scripts: `scripts/cartoes_consorcio/` |
| 53 | 2026-12-24 | Cartões do consórcio v1: "Consórcio no banco? Esse é o título e confere porque tem uns quadros que estão sobrepondo em cima dos outros". | **Troca de cartão sempre em corte seco**: o novo entra inteiro, com a etiqueta já visível, no quadro em que o anterior sai. Nunca dissolver um cartão sobre o outro nem deixar cartão transparente. Conferir os quadros antes e depois de cada troca. Primeiro cartão = título que ela passar. |
| 54 | 2026-12-24 | Consórcio v2 + print do perfil: "Coloque esse card descendo, deslizando para baixo, não muito grande, em cima, na hora que ele fala me segue". | Card do perfil (print dela, sem a barra de voltar e os três pontos, cantos arredondados, 740 px de largura) **desliza de cima para baixo** em 0,36 s e para na metade de cima (centro y 450), entrando um pouquinho antes do "e me segue" para dar tempo de ler. Função `perfil()` em `scripts/cartoes_consorcio/fin.py` (o print não vai para o repositório). |
| 55 | 2026-12-24 | Ranking dos wheys (nutri Oswaldo) + referência da bicicleta: "igual esse que a gente fez das proteínas, mas a referência é esse da mulher... Cuidado com as margens". No meio, mandou as embalagens de Growth, Soldiers, WPink e Super Whey. | Mesma base do ranking das proteínas (4j), com o da referência: **embalagem grande embaixo da legenda enquanto fala do produto, depois gira 90 graus e voa deitada para o número**. O número da vez fica laranja e dá um pulinho quando ele diz o lugar. Nada fora de x 110 a 970 nem abaixo de y 1600; título já no quadro zero. Embalagem que ela mandar tem prioridade sobre a achada. Fotos oficiais: API VTEX das farmácias (Pague Menos, Drogaria SP, Pacheco, Indiana), site da marca, Zoom. Recorte ISNet: preencher furos por dentro (letra branca em pacote preto some). Sem card do perfil no final (ver #58). Conferir se sobrou frase repetida na gravação. Scripts: `scripts/ranking_produtos/`. |
| 56 | 2026-12-24 | Ranking dos wheys v1: "Afasta um pouco os números, pode dar uma afastadinha e aumentar a imagem dos produtos". | Ranking de 10 com produto: `Y0 262, DY 143`, número 66, produto grande com 490 de altura (centro 700, 1368). Para caber, a coluna começa ao lado do título e o título vai para a direita (centro x 700), como na referência. Usar já na primeira versão. |
| 57 | 2026-12-24 | "Quero todos do mesmo tamanho e deixa o efeito no início maior está muito curtinho". | Na lista, **todas as embalagens com o mesmo comprimento (206) e altura entre 116 e 128** (ajuste leve de proporção entre pote e pacote). Entrada: ver #59. |
| 58 | 2026-12-24 | "Tira o card do final" (ranking dos wheys). | **Card de perfil no final só quando ela pedir**, mesmo que a referência ou um vídeo anterior tenha. `CARD=0` em `scripts/ranking_produtos/fin.py`. |
| 59 | 2026-12-24 | Ranking dos wheys v2: "A imagem dos produtos tem que aparecer na hora exata que ele fala e o início eu quero igual o da proteína que te falei". | **Produto já parado no lugar no instante em que ele começa a dizer o nome**: a entrada começa 0,2 s antes da voz e termina junto com ela (não começar a deslizar só na palavra). **Início do ranking igual ao das proteínas:** título e todos os números pulam **juntos** (0 → 0,88 → 1,3 → 1,11 → 0,88 → 0,95 → 1), 2,2 quadros por passo (~0,45 s). Nunca números um a um. |
| 60 | 2026-12-24 | "Oswaldo Carius tem que ser maiúsculo". | Legenda em minúsculas, **menos nome de pessoa: inicial maiúscula** (Oswaldo, Carius). Aplicar sempre, sem ela pedir (lista `NOME` em `fin.py`). |
| 61 | 2026-12-24 | (Consórcio "demora demais") "Na parte que estou sozinho coloca zoom in, zoom out estratégico e dinâmico e coloca legenda". | Só mexer no trecho sozinho; meia tela dela fica intacta. Zoom **1,03 a 1,52**, rosto como âncora, trocando em todo corte e nas frases longas: aproxima devagar no raciocínio, **gesto rápido (~0,36 s) na palavra-chave** ("plano?", "poder de compra", "me segue"), e afasta no contraste ("o lá não tá mais lá"). Legenda 50 no peito, y 1270. Script: `scripts/zoom_sozinho/`. |
| 62 | 2026-12-24 | "O lar não está lá e pode deixar a transição de flash que coloquei". | **Transição que já vem no vídeo dela é escolha dela: não tirar** (flash branco incluído); se parecer defeito, só avisar. Legenda: "quando você chega lá, o **lar** não tá mais lá" (lá/lar soam iguais: conferir pelo assunto). |
| 63 | 2026-12-24 | "Vídeo de IA de Natal do Papai Noel, bem realista, para clínica de estética; use sua criatividade" e "pode fazer esse" (H3 Max). | **Vídeo de IA:** Canva `create-video`, guia `generic`, motor **h3max** (15 s, 768p, 9:16; Seedance exige o aviso do limite de IA e resposta). 4 cenas com início e fim visíveis, personagem gerado como `presenter`, fala curta em PT nos últimos segundos. Sai com ~-21 LUFS e 768x1344 a 24 fps: baixar, ampliar para 1080x1920 e subir para -14 LUFS. Nome/logo da clínica entra na edição, nunca pelo gerador. |
| 64 | 2026-12-24 | "O nome dela é Bruna Dorileo, coloca de marca d'água" (Papai Noel). | **Marca d'água:** só o nome, Montserrat 600 tamanho 46, letras espaçadas, branco a ~70% com sombra suave, centralizado no alto (y ~188), fixo o vídeo todo e sem cobrir rosto. |
| 65 | 2026-12-24 | "Coloca algo referente a dentista, sorrindo com os dentes bonitos"; "coloca o doutora, mas bem clarinho, marca d'água mesmo". | Dra. Bruna Dorileo é **dentista**: sorriso em destaque. Marca d'água "Dra. Bruna Dorileo" **bem clarinha** (~42%, sombra 22%), no alto. |
| 66 | 2026-12-24 | Natal com a família da cliente: família inventada de costas "ficou muito diferente"; porta-retrato colado sobre fundo desfocado "ficou horrível, tem que estar na cena". | **Não recriar rosto de pessoa real com IA.** Usar a foto verdadeira num **porta-retrato dentro da cena**: gerar a moldura com cartão verde liso, seguir a moldura quadro a quadro e encaixar a foto com perspectiva, luz, foco e sombra (`scripts/foto_na_moldura/`). Nunca moldura colada por cima. "Feliz Natal" em letra cursiva, uma palavra por vez junto com a fala. |
| 67 | 2026-12-24 | "Coloca o Feliz Natal em amarelo, aparecendo com um efeitinho de glitter, de brilhos". | Texto de Natal em **amarelo-dourado com textura de glitter**, escrevendo-se da esquerda para a direita junto com a fala, soltando brilhos e estrelinhas que somem; depois só algumas cintilam (`txt` em `scripts/foto_na_moldura/fin.py`). Só em data festiva; a legenda normal continua branca. |
| 68 | 2026-12-24 | "Marca d'água bem apagadinha, Feliz Natal em dourado brilhante, não precisa aquele blur preto muito forte atrás". | **Sem mancha escura atrás do texto dourado**: só contorno marrom fino (1,6 px) e sombra justa (`scripts/foto_na_moldura/feliz_natal_dourado.py`). Marca d'água ainda mais apagada (~32%). Se a fala fica no fim, alongar o sorriso final para o texto ficar ~1,5 s inteiro na tela. |
| 69 | 2026-12-24 | Referência do Papai Noel guardando implante no presente: "um desse estilo, roupa vermelha, em vez de implante lentes de resina" + marca d'água. | Refazer **original no mesmo estilo** (oficina à noite, presente entregue para a câmera), nunca reaproveitar o vídeo de outro perfil. **Lentes de resina = seis lâminas finas em formato de dente da frente**, em curva de sorriso sobre veludo vermelho, com um close; nada de parafuso, raiz ou molar. Marca d'água clara e "Feliz Natal" dourado na fala. |
| 70 | 2026-12-24 | "Papai Noel dando um recado para duas crianças, falar coisinhas de criança para ficarem animadas". | Recado pessoal: Papai Noel na casa dele, chama pelo nome no começo e no fim, rena comendo cenourinha, trenó, biscoitinho, tchau. Até ~37 palavras em 15 s. **Sem marca d'água de clínica**; "Feliz Natal" + nomes em dourado, cada palavra na hora da fala, nomes em linha menor para caber na margem. Não mostrar as crianças nem gravar os nomes delas aqui. |
| 71 | 2026-12-24 | Lentes de resina: "ficou ótimo, só tira ele falando Feliz Natal, deixa só escrito". | Ao tirar a fala, tirar também a **boca mexendo**: segurar o sorriso de antes da fala (só depois que o movimento parou, senão freia de repente) com aproximação bem leve, e continuar a música com um trecho dela mesma, sem buraco. |
| 72 | 2026-12-24 | "A música dá uma parada, deixa contínua; no final dá um clique, tira também". | **Não emendar trecho da música nela mesma.** Para cobrir alguns segundos: usar a música inteira de antes da fala e esticar de leve (`rubberband` ~0,85), com saída suave. Olhar o espectrograma antes de entregar: risco vertical = clique (batidinhas de objeto do vídeo de IA) e deve ser limpo. |
| 73 | 2026-12-24 | "Deixa o barulho das lentes entrando na caixa como estava". | Ao limpar cliques, tirar **só o que a pessoa apontou** (o do final). Barulho que combina com a ação na tela (lente encostando na caixa) fica, no tempo e volume originais. |
| 74 | 2026-12-24 | Referência da corrente de presentes (mãos passando presente): "faz um assim, no final uma mulher abrindo, com lentes de porcelana; Feliz Natal não brilhante, mais moderno, que ela quer". | Dra. Bruna prefere **moderno**: "Feliz Natal" em **Outfit 300 fina, cor lisa** (vinho em fundo claro, branco em fundo escuro), letras surgindo uma a uma; **sem glitter, sem cursiva**. Corrente: a manga de quem recebe é a de quem entrega na cena seguinte, só adultos, cortes secos. Porcelana = lâminas mais brancas e translúcidas. Marca d'água escura e leve quando o fundo é creme. Não usar a música famosa da referência: trilha original. |
| 75 | 2026-12-24 | "Mais dinâmico, mais rápido igual a referência; ficou esquisito o final das lentes; tira a mulher do final". | Corrente de presentes: 6 entregas de 1 a 1,25 s, **câmera correndo junto com o presente o plano inteiro**, cortes na batida. **Sem rosto de mulher**: só mãos abrindo a caixa. Final: **nada de fileira de dentes** no cetim nem lente vista de lado; uma lâmina só, fina, **de frente para a câmera**, fundo escuro desfocado e "Feliz Natal" branco. Em vídeo de IA, contar as mãos em cada plano (apareceram três ao abrir a caixa) e reenquadrar ou cortar. |
| 76 | 2026-12-24 | Papai Noel das lentes: "tira o Feliz Natal do final; escreve igual esse último vídeo que fizemos". | O "Feliz Natal" **moderno** (Outfit 300, 150 px, branco liso, letras surgindo uma a uma) vira o **padrão dos vídeos de Natal da Dra. Bruna**; não voltar ao dourado cursivo com brilho sem ela pedir. |
| 77 | 2026-12-24 | Vídeo de IA em inglês: "coloca ele falando em português e o final em português também". | Dublar em cima do **mesmo vídeo**: voz "Papai Noel" brasileira da ElevenLabs, uma frase por vez no tempo da boca, calando só a voz original e **mantendo os outros sons**. Final: apagar o texto em inglês e escrever "Feliz Natal" moderno (vinho em fundo claro). Se o texto antigo cruza com a pessoa sumindo, refazer a dissolução com quadros de antes do texto, sem apagar por máscara em cima dela. |
| 78 | 2026-12-24 | Sobre a dublagem do Papai Noel em inglês: "não ficou bom, não tem como você fazer um para mim em português". | **Corrige o #77:** voz nova por cima de boca em inglês é rejeitada. Para vídeo de IA em outra língua, **gerar um novo já falado em português** (mesma ideia e enquadramento, boca batendo com a fala) e só acrescentar o texto final. |
| 79 | 2026-12-24 | "Deixa mais parecido com a referência, está muito lento, e deixa o Papai Noel mais bonito igual à referência". | Quando a referência é um personagem de IA, **enviar os quadros dela como imagem de referência** ao gerador (Canva `reference_images`), não só descrever. Ritmo: ~10 s, frases curtas sem pausa, primeira fala no segundo 0, cortar as poses paradas, texto final logo após o efeito e música até o último segundo. |
| 80 | 2026-12-24 | "Coloca o feliz natal igual a referência e a batida na tela com o dedo". | **O texto final segue a referência quando houver uma** (aqui: cursiva dourada em 2 linhas, Meow Script engrossada, ouro chapado, escrita por uma estrelinha com pó dourado); a letra moderna do #76 fica para quando não há referência. Copiar também os **gestos** dela: dedo de luva vindo na lente, 2 batidas a ~0,33 s, som de vidro e leve tremor da tela no quadro exato do toque. |
| 81 | 2026-12-24 | "Ficou dando uma travadinha" (emendas dentro da mesma tomada). | **Nunca emendar com mistura de quadros parados** (congela 3 quadros e pula). Dentro de uma tomada: tempo contínuo; para encurtar, acelerar só as poses paradas com rampa suave (interpolar a 96 fps); alinhar o rosto quando o gerador muda o enquadramento e soltar o zoom aos poucos. Antes de entregar, **medir o movimento quadro a quadro** (fluxo óptico): valor quase zero seguido de pico = travadinha. |
| 82 | 2026-12-28 | Compra ou Lixo (protetores), frascos genéricos feitos por IA: "Não", "Pode parar", "Tem que ser produtos que existe". | **Produto na tela tem que existir de verdade**, mesmo quando o roteiro diz "imagem genérica, sem marca": não gerar frasco por IA. Quando o produto vai ser criticado ("lixo"), quem escolhe a marca é a cliente ou a profissional: pedir os nomes ou mostrar opções para aprovar antes de montar. |
| 83 | 2026-12-28 | Compra ou Lixo: "pode ser de marcas inferiores", "Garnier não", "não gostei dessa cor laranja" (título). | No "lixo", produtos reais de linha barata, **sem Garnier**; listar as marcas na entrega para a profissional aprovar. **Título da Dra. Cintia no amarelo-claro #FAF5AE com letra preta** (#49), mesmo que o roteiro peça laranja. Formato: produto entra à direita na pergunta e voa para o card na resposta; conferir para que lado ela aponta (se for o contrário dos cards, espelhar o vídeo); subir a voz de quem pergunta; tela limpa e legenda no "já me segue". Scripts: `scripts/compra_ou_lixo/`. |
| 84 | 2026-12-28 | Compra ou Lixo: "card compra e lixo em cima, título no meio, as imagens aparecem no meio e vão para o lugar". | Layout do formato: **cards Compra/Lixo no topo** com os produtos em fileiras logo abaixo (acima da cabeça), **título no peito** (y 1070/1172), produto grande no centro (540,1432) na pergunta e, na resposta, sobe pela lateral até o card, sem passar no rosto. |
| 85 | 2026-12-28 | "Melhora o corte do Ollie" (recorte automático comeu o ombro do frasco branco). | **Ampliar o recorte de cada produto sobre fundo escuro antes de renderizar**, principalmente embalagem branca em fundo branco; se a borda falhar, recortar por contorno (`ol.py`) e conferir se a própria foto da loja não vem cortada. Conferir também manchas de cor nos quadros-chave do original (`cor.py`). |
| 86 | 2026-12-28 | "Diminui o card no meio" (Compra ou Lixo). | Título no peito em **escala 0,7** (~530 px de largura, y 1121/1192): discreto, sem cobrir o corpo dela. |
| 87 | 2026-12-28 | Nutri Oswaldo + referência de perguntas rápidas com plaquinhas; ele gravou sem as plaquinhas. | **Formato "sim ou não":** título fixo em 2 linhas no topo (Montserrat branca, sombra suave, emojis ✅ ❌), plaquinha verde sobe pela esquerda no "sim" e vermelha pela direita no "não", desce no fim da resposta; corte mais perto na resposta; legenda palavra a palavra em pergunta e resposta; tela limpa no "me segue". Legenda da resposta não pode sobrar depois do corte. **Comparar pergunta x resposta com o roteiro**: se a gravação não bater, entregar completo e sem o bloco, e avisar. Scripts: `scripts/sim_ou_nao/`. |
| 88 | 2026-12-28 | "A penúltima plaquinha sobe atrasada". | Marcar o **início exato do "sim/não" pelo espectrograma** (o tempo da transcrição atrasa até 0,2 s) e começar a subida 0,12 s antes, para a plaquinha já estar no alto na palavra. Se a pessoa responde só com gesto, subir no gesto. |
| 89 | 2026-12-29 | Print do perfil do Oswaldo: "coloca esse card subindo no final na hora que ele aponta para baixo". | Card do perfil (sem a barra de voltar e os três pontos, 800 px, cantos arredondados) **sobe de baixo no primeiro gesto de apontar**, para em y 1425, embaixo da mão e da legenda, e fica até o fim. Função `perfil()` em `scripts/sim_ou_nao/fin.py` (o print não vai para o repositório). |
| 90 | 2026-12-29 | "Pq você está mandando 2 vídeos" / mandou a gravação corrigida. | **Entregar um vídeo só.** Se a gravação tiver erro de conteúdo, escolher a versão mais segura e avisar em uma frase, sem mandar duas. Vídeo trocado: comparar com o anterior quadro a quadro e refazer só o trecho que mudou. |
| 91 | 2026-12-29 | Dois vídeos prontos do Ralph + print atualizado: "troca o card desses dois vídeos", "só troca se o vídeo tiver card". | **Vídeo sem card fica como está; não acrescentar.** Para trocar: medir a base do card antigo quadro a quadro, pôr o novo por cima seguindo a mesma descida, uns 5 px maior de cada lado, e olhar todos os quadros da entrada (é onde sobra o antigo). Áudio copiado sem mexer. `scripts/trocar_card/t.py`. |
| 92 | 2026-12-29 | Dra. Cintia "Madame x Econômica" + referência "Rica x Esperta": "parecido com a referência, mas não igual, com o mesmo sentido". | Categoria em cima na tarja amarela da Cintia, dois cards fixos (vinho e verde fechados, não vermelho e verde vivos), produto de cada uma entra na fala e fica até a categoria mudar; todos da mesma altura. **Gravação que chega com legenda automática errada: apagar e pôr a padrão** (`masc.py` acha as letras, `lam.py` refaz o fundo em quadros-chave, `prop.py` leva para os outros; ~5 min para 25 s). Sem preço se o roteiro não pede. Card do perfil só com dado real do print. `scripts/madame_economica/`. |
| 93 | 2026-12-29 | "Coloca os preços e coloca o título menor e assim" (print de post da Cintia). | **Título da Cintia = Playfair Display SemiBold reta, preta, em tarja amarela #F5EDA3 de cantos retos, sem inclinar; letra ~66** (substitui a itálica inclinada das #92 e anteriores). Comparação de produtos leva preço: etiqueta branca embaixo de cada um, entrando logo depois do produto. Preço real, todos da mesma loja, no tamanho da embalagem mostrada, com a data anotada (`pc.py` consulta as farmácias); avisar que preço muda. |
| 94 | 2026-12-29 | "O último produto da econômica aparece antes dela falar." | Produto entra **no nome dele** (marca ou produto), nunca no "a econômica/a madame" que vem antes, e nunca adiantado para esconder defeito da imagem: consertar o defeito. Conferir a entrada de cada item contra o tempo da palavra antes de entregar. |
| 95 | 2026-12-29 | "Deixa todos os takes do mesmo tamanho, a cabeça dela na mesma altura; tem parte mais pra baixo e parte mais pra cima." | Gravação em vários takes: **igualar tamanho e posição da cabeça em todos** antes de montar. `ro.py` mede testa, boca e centro do rosto por take; o zoom sai da medida e um acompanhamento bem lento mantém a cabeça no lugar até o corte. Com cards fixos na tela, sem zoom alternado entre takes. |
| 96 | 2026-12-29 | Dra. Cintia "Especialista ranqueia (marcas de skincare)": card amarelo fixo o vídeo todo, cinco marcas com a linha de produtos, "igual um que já fizemos". | Junta dois formatos aprovados: cartão branco da marca embaixo (skincare coreano) + coluna de 1 a 5 (wheys). Cartão entra no nome da marca, encolhe e voa para o número quando ela diz o lugar, sem passar no rosto. Coluna do lado em que a parede fica livre **em todos os takes**. Número da vez em amarelo-claro. Rosto igualado entre takes (#95). Produto branco em cartão branco: usar a foto cortada rente (`rec2.py`), não o recorte. `scripts/ranking_marcas/`. |
| 97 | 2026-12-29 | Ranking de marcas v1: "Coloca mais produtos de cada, dá um zoom e coloca mais para a esquerda". | Linha de marca = **6 a 8 produtos por cartão**, mesmo que o roteiro cite 3. Com coluna de um lado, a pessoa fica **mais perto e deslocada para o outro lado** (rosto ~380 px, centro x 422), e a coluna ganha a sobra (cartões de 284 px). Take em que ela anda: acompanhar o rosto com suavização forte (`tr.py`). Conferir selo ou texto extra na foto da loja. |
| 98 | 2026-12-29 | Ranking de marcas v2: "a imagem do produto no meio pode abaixar um pouco, está muito perto dos números". | Cartão da marca com respiro de pelo menos ~75 px entre a etiqueta do nome e o último cartão da coluna (etiqueta em y≈1172, cartão até y≈1622). |
| 99 | 2026-12-29 | Ranking de marcas v3: "diminui um pouco o card dos produtos". | Cartão da marca com ~765 px de largura (escala .85, `K` no `fin.py`), sem ocupar a largura toda; mantém o respiro da #98. |
| 100 | 2026-12-29 | Ranking de marcas v4: "me chegar um pouco mais para a esquerda e afastar um pouquinho as imagens da margem". | Pessoa com o rosto em x≈376 (zoom sobe para ~406 px de rosto, senão falta imagem na direita); coluna de cartões termina em x≈917, ou seja, **~160 px da margem direita**, não 110. |
| 101 | 2026-12-29 | Cintia "qual ativo para cada problema" (perguntas e respostas, referência com produtos no topo). | 4 produtos fixos no topo; foto do problema em cartão embaixo com tarja amarela Playfair, sem cobrir a caneca com o nome dela; o produto certo fica **verde com brilho e cresce na palavra da resposta**. Legenda só nas respostas e na chamada final (a pergunta já está na tarja). Na chamada final some tudo e ela fica mais perto. Fotos de pele: páginas de saúde/beleza (`wb.py`); Canva pode estar sem créditos de IA. Avisar sobre direitos de uso das fotos. Scripts em `scripts/ativos_pele/`. |
| 102 | 2026-12-29 | Ativos de pele v1: "aumenta as imagens do meio". | Foto do problema com **640x370** (não 500x300), tarja por dentro da borda de baixo para não descer demais; continua sem cobrir o nome na caneca. |
| 103 | 2026-12-29 | Ativos de pele v2: "coloca escrita em amarelo em cima da imagem e coloca deslizando". | Tarja amarela na **borda de cima** da foto; o cartão entra **deslizando de baixo para cima** (~0,45 s, passa um pouco e assenta), sem fade. |
| 104 | 2026-12-29 | Nutri "SAUDÁVEL ou NÃO É?": "coloca as imagens parecidas com da referência", "coloca pessoas na festa igual na referência", card subindo no "segue" | Headline = duas placas (verde/vermelha), a certa cresce e brilha no veredito; itens em colunas esquerda/direita entrando na palavra exata; tela limpa no CTA e card do perfil sobe no "segue". Cada imagem deve mostrar o MESMO assunto da referência (festa = turma de pessoas animadas, não bolo com balões). NÃO usar por padrão a correção de cor a cada 120 quadros (criava manchas nas mãos). Scripts em `scripts/saudavel_ou_nao/`. |
| 105 | 2026-12-29 | "Tira esse ou"; "você colocou do lado contrário, pode tirar os efeitos e usar só zoom out" (Saudável ou não) | Antes de montar colunas/placas, olhar para que LADO a pessoa aponta em cada resposta e pôr a placa e as imagens daquele lado (não copiar o lado da referência). Sem "ou" entre as placas. Sem brilho, crescimento, deslize, mola nem sons de efeito: câmera e imagens só em zoom out suave. |
| 106 | 2026-12-29 | "Aumenta um pouco as imagens" (Saudável ou não) | Imagens das colunas com ~250–270 px de largura (eram ~215–236), linhas a cada 218 px; para caber sem cobrir o rosto nem encostar na margem, abrir um pouco o enquadramento da pessoa (escala 1.70 → 1.60). |
| 107 | 2026-12-29 | "O card sobe atrasado" (card do perfil no "segue") | O card do perfil tem que estar NO LUGAR quando a pessoa fala "segue", não começar a subir nessa hora: iniciar a subida ~0,35–0,4 s antes da palavra (no "já me segue", sobe junto com o "já"). |
| 108 | 2026-12-29 | "Um lado fica fixo, o outro que aparece, igual a referência" (Saudável ou não) | Lado É SAUDÁVEL com TODAS as imagens fixas desde o primeiro quadro; só as do NÃO É SAUDÁVEL aparecem, cada uma na palavra. Placas com o texto da referência. Antes de montar, conferir na referência o que já está na tela no quadro 0 e o que entra depois. |
| 109 | 2026-12-29 | "Ah, não, pode colocar do jeito que tava, aparecendo toda vez que ele aponta" (desfaz a 108) | Preferência final: as imagens dos DOIS lados aparecem uma a uma. Se a pessoa aponta o dedo ao citar o item, a imagem entra junto com o dedo; se não aponta, entra na palavra. Placas É SAUDÁVEL / NÃO É SAUDÁVEL mantidas. |
| 110 | 2026-12-30 | "Tira o card do final" (Madame x Econômica) | Sem cards de perfil nem aviãozinho no CTA; ficam só as placas e a legenda. Tirar junto os sons que acompanhavam o card. |
| 111 | 2026-12-30 | Nutri "CAFÉ DA MANHÃ / PRA CRESCER MÚSCULO" (título troca a cada refeição, fotos na lateral) | Título em 2 linhas brancas com blur (refeição maior), troca no corte; fotos na coluna do lado para onde ele aponta, entrando de cima para baixo no ritmo da mão, só com zoom out e sem sons; final limpo com legenda. Fotos: folhas 4x2 de IA no Canva, UMA geração por vez (com outra em andamento, o Canva recusa); pratos redondos recortados por círculo (`prato.py`). Scripts em `scripts/refeicoes_musculo/`. |
| 112 | 2026-12-30 | "Troca esse macarrão com almôndegas, fica parecendo uma lasanha" | A comida tem que ser reconhecida de relance no tamanho pequeno: macarrão com os fios aparentes no prato, sem queijo gratinado por cima nem travessa. Conferir cada foto já no tamanho do vídeo. |
| 113 | 2026-12-30 | "Pode deixar os produtos fixos na tela, aí ele só passa a mão" | Quando a pessoa passa a mão pela lista: todas as fotos já entram no corte e ficam paradas (sem animação), e o braço passa ATRÁS delas (corrigido no #114). |
| 114 | 2026-12-30 | "O braço dele tem que passar atrás, não na frente dos alimentos" | Fotos SEMPRE por cima da pessoa: o braço e a mão passam por trás delas. Não recortar a pessoa para a mão ficar na frente sem ela pedir. |
| 115 | 2026-12-30 | "Sobe a legenda e coloca esse card subindo no final" (refeições do nutri) | Legenda na altura do peito (centro y≈1170), não perto do chão; com fotos na lateral, deslocar para x≈590 para não encostar nelas. Card do perfil sobe por baixo da legenda e já está parado quando ele fala "seguir" (começa ~0,45 s antes); print recortado sem a barra de cima e com respiro embaixo. |
| 116 | 2026-12-30 | "Pode colocar perto do microfone" (legenda) | Substitui a altura do #115: quando a pessoa segura o microfone, a legenda fica na ALTURA DO MICROFONE, ao lado dele (aqui centro x≈562, y≈935), sem cobrir o microfone, o rosto nem as fotos. Já é o segundo pedido igual: usar como padrão. |
| 117 | 2026-12-30 | "Pode colocar mais para a direita" (legenda perto do microfone) | Ajusta o #116: a legenda fica centralizada NA PESSOA (não ao lado, no fundo), na linha logo abaixo da espuma do microfone (aqui x≈735, y≈1015), com a espuma à mostra. |
| 118 | 2026-12-30 | Cintia "SKINCARE: QUANDO COMEÇAR" (AOS 20, 30, 40; perguntas e respostas, referência com colunas no topo) | Título amarelo-claro Playfair + três etiquetas brancas no topo; foto quadrada no peito na pergunta e, na palavra da resposta, voa pela lateral (sem passar no rosto nem na legenda) para a coluna da idade, que acende em amarelo; 3 por coluna (2 em cima, 1 embaixo). Zoom ancorado no topo para sobrar parede acima da cabeça; rosto igualado. Tela limpa no "já me segue". Produtos reais com rótulo brasileiro (`pg.py`), fotos de procedimento por IA no Canva sem mostrar outro profissional. Scripts em `scripts/skincare_por_idade/`. |
| 119 | 2026-12-30 | "No E já me segue, no E tem que sair as imagens, tá saindo atrasada" | A tela limpa começa **no corte do take do "e já me segue"**, antes do "E", nunca no "já". Conferir quadro a quadro: nenhum quadro do take novo pode ter card, foto ou legenda da frase anterior. Medir o começo real da fala pelo volume, porque a transcrição pode errar ~0,2 s. |
| 120 | 2026-12-30 | "Hidratante mais encorpado tem que ser para o rosto, não pode ser para o corpo" | Em vídeo de skincare, todo hidratante mostrado precisa ter **"facial" no rótulo**; pote grande (453 g) é corporal, mesmo que o roteiro cite "Cetaphil Creme Hidratante". Usado: Cetaphil Optimal Hydration Creme Hidratante Facial 48 g. Se o produto do roteiro for corporal, avisar antes. Ao trocar uma imagem, refazer **todas** as partes em que ela aparece, até o último quadro. |
| 121 | 2026-12-30 | Dra. Bruna (diastema): "Troca o card" + print novo do perfil | Mesma regra do 91. Card antigo que entra transparente: o detector de branco não pega os primeiros quadros; medir a base pela queda de brilho entre linhas e cobrir desde o primeiro quadro. Print sem a barra de voltar e os três pontos, com margem branca. Conferir se o arquivo recebido não veio cortado no fim (`partial file` no ffprobe) e avisar. `scripts/trocar_card/t2.py`. |
| 122 | 2026-12-30 | Infográfico "O QUE A SUA LÍNGUA ESTÁ TENTANDO TE DIZER" (9 sinais, sem fala): layout do 2º exemplo, imagens realistas como as do vídeo da língua da criança, clipe da consulta enviado junto | Clipe em câmera lenta como fundo (sem desfoque) e cartões lilás por cima, título já no quadro zero, um item a cada ~0,95 s e tudo parado até ~20 s. Fotos de boca de ADULTO por IA, realistas: rachadura não pode parecer veia e ponta vermelha não pode parecer ferida. Textos exatamente como no roteiro. Trilha própria leve (o áudio do clipe vem mudo). Scripts em `scripts/infografico_lingua/`. |
| 123 | 2026-12-30 | Infográfico da língua: "deixa a parte de cima e a de baixo com o mesmo espaço", "coloca as imagens fixas, não precisa ir colocando um de cada" | Infográfico sem fala: bloco inteiro centralizado na vertical, com a **mesma sobra em cima e embaixo** (aqui 260 px), e **tudo fixo desde o quadro zero**, sem entrada item por item nem som de entrada. Só o clipe do fundo se mexe. |
| 124 | 2026-12-30 | Infográfico da língua: "troca o vídeo de fundo", "deixa em 10 segundos" | Infográfico fixo = **10 s**, não 20. Clipe curto vira câmera lenta por fluxo óptico até completar o tempo (`scripts/infografico_lingua/lento.py`, ~12 s em 4 núcleos; bem mais rápido que `minterpolate`), sem repetir. |
| 125 | 2026-12-30 | "6 jantas" (nutri Oswaldo) + referência dos 5 alimentos: "igual essa referência, com efeito sonoro, com efeito nos números, e o restante de acordo com o que fala" | Título em 2 linhas (branco + laranja) e números 1 a 5 fixos desde o quadro zero. O número falado **estoura grande em laranja, voa para o lugar dele e chega com anel de brilho**; o prato sobe na palavra e voa girando para o número. A 6ª, que ele deixa de mistério, só entra na fala, com cloche e "?". Legenda some enquanto o número grande está na tela e não pode voltar depois. Som em cada movimento (`sfx.py`). Prato branco some no ISNet: usar elipse (`prato.py`). Scripts em `scripts/contagem_jantas/`. |
| 126 | 2026-12-30 | Refeições pra crescer músculo: "acrescenta banana na ceia" | Ceia = pasta de amendoim + banana, 2 fotos do mesmo tamanho uma embaixo da outra, fixas desde o corte. Pedido pontual: refazer só as partes afetadas e copiar o áudio da versão anterior; conferir por PSNR que só aquele trecho mudou. |
| 127 | 2026-12-31 | Ralph: print novo (10 mil) + 4 vídeos, "troca o card dos vídeos que precisar" | Olhar cada vídeo e só mexer nos que têm card com número antigo (aqui, os 4). Card novo no mesmo lugar, tamanho e movimento do antigo, uns 5 px maior de cada lado para cobrir. Card que entra transparente: usar o fundo limpo do quadro anterior e refazer a transparência. Quando ela manda vários vídeos, devolver todos. `scripts/trocar_card/t3.py`. |
| 128 | 2026-12-31 | Retrospectiva "Obrigada, 2026" (referência + fotos e vídeos em várias levas, sem texto) | Cortes secos na batida (meia batida a 120 BPM por foto, uma batida por vídeo), flash preto de 3 quadros de vez em quando, zoom leve alternado; título serifado e subtítulo fixos em y≈1330, fora dos rostos; grupos e sorrisos de perto inteiros sobre preto; usar TODO o material e juntar as levas novas antes de entregar; fechar com a cena que mostra a marca; trilha própria, não a da referência. Fotos de família não vão para o repositório. Scripts em `scripts/retrospectiva/` |
| 129 | 2026-12-31 | "Está muito rápido" + referência "2025 Recap" ("Faz tipo assim") | Retrospectiva: cena de no mínimo meio segundo (1 batida a 120 BPM), nunca 0,25 s no corpo do vídeo; abertura de 2 s em preto e branco rápida, tela preta com o título serifado em fade ("Retrospectiva / 2026"), depois colorido em tela cheia SEM texto e sem tarja preta; fotos largas ou de grupo entram em dupla dividindo a tela, com 1 s; última cena de 2 s com a marca. Scripts `fin2.py` e `au2.py` |
| 130 | 2026-12-31 | "Se tiver repetida não coloca duas vezes não" | Cada foto ou vídeo aparece UMA vez só no vídeo inteiro: a abertura em preto e branco usa imagens exclusivas (4, com meio segundo cada), que não voltam coloridas; comparar toda leva nova com as anteriores e descartar as repetidas. Substitui a abertura rápida da linha 129 |
| 131 | 2026-12-31 | "Coloca os efeitos sonoros e a música igual no vídeo, pega os melhores takes" | Medir na referência os quadros de corte e o áudio e usar os MESMOS tempos (abertura P&B de 3 quadros por imagem, título no silêncio, 1 corte por batida a 140 BPM a partir do quadro 114, ~19,7 s); só os melhores takes no corpo, as sobras viram a abertura, sem repetir; som: cliques de câmera e fita na abertura, violão próprio no mesmo andamento (não copiar a gravação da referência), clique e whoosh leves. Scripts `fin3.py` e `au3.py` |
| 132 | 2026-12-31 | "As fotos divididas têm que ficar do mesmo tamanho" / "Mesmo que apareceram na abertura têm que aparecer depois também" / "Fotos que dá para colocar inteira não deixa divididas" | Tela dividida sempre em partes iguais; TODA foto/clipe enviado aparece uma vez na parte colorida (a abertura P&B rápida é extra, não conta como repetição nem como "já apareceu"); foto vertical vai em tela cheia, só divide horizontal ou grupo em que alguém seria cortado, com 2 a 3 batidas para dar tempo de ver; conferir se cada foto nova já existe antes de incluir. Áudio: lowpass 15 kHz + AAC 320k evita pico depois da codificação. Scripts `fin5.py` e `au5.py` |
| 133 | 2026-12-31 | "Não pega essa parte que ela está se ajustando na cadeira, pega uma parte melhor" | Em clipe curto, escolher o trecho em que a pessoa está firme fazendo a ação (digitando, atendendo), nunca se ajeitando, sentando ou mexendo na roupa; medir o movimento do corpo ao longo do clipe inteiro e olhar os quadros antes de escolher |
| 134 | 2026-12-31 | "Pega a parte que a câmera se movimenta" / "Não, câmera lenta só no take do dente" | Em clipe com movimento de câmera (ex.: do sorriso até o modelo), mostrar o movimento INTEIRO, com 2 a 6 batidas; câmera lenta (80%) só no take que ela pedir, os outros em velocidade normal; conferir quadro a quadro que não há quadro repetido nas emendas |
| 135 | 2026-12-31 | Referência "Thanks, 2026" reenviada: "Faz igual esse" | Copiar a grade da referência quadro a quadro (7,1 s, 22 cenas, 7 piscadas pretas de 3 quadros), texto pequeno FIXO no centro (serifado 68 + sem serifa 42, y≈948/1016) por cima de tudo, tela cheia sem tarja nem divisão, só os melhores takes com prioridade para vídeos da clínica e pacientes; a retrospectiva completa continua em arquivo separado. Scripts `thx.py` e `aut.py` |
| 136 | 2026-12-31 | "Está muito rápido e está faltando foto" / "Pode ser maior" | "Igual a referência" vale para o ESTILO (texto fixo, piscadas pretas), nunca para a velocidade nem para cortar material: usar SEMPRE todas as fotos e vídeos enviados e 0,8 s por cena (grupos 1,6 s), mesmo que o vídeo passe de 50 s. Não entregar versão curta com seleção sem ela pedir. Scripts `thx2.py` e `aut2.py` |
| 137 | 2026-12-31 | "Pode ser na velocidade do vídeo de referência. As escritas também têm que ser igual, no meio. E só acrescenta mais fotos." | Substitui o ritmo da linha 136 nesse estilo "Thanks, 2026": repetir a grade de cortes da referência (4 a 23 quadros por cena, piscadas de 3) até caber TODAS as imagens (64 em 19 s); grupos nas vagas longas, rostos simples nas curtas; texto medido e comparado lado a lado com a referência (serifado 68, espaçamento -4,5, y 947; sem serifa 41, y 1016), segunda linha mais larga que a primeira. Scripts `thx3.py` e `aut3.py` |
| 138 | 2026-12-31 | "Coloca essa foto por último, mas não apaga aquela última, só acrescenta" | Acrescentar foto = somar no lugar pedido sem tirar nem encurtar nenhuma cena; a última imagem fica 1 s na tela com o texto e a música termina junto |
| 139 | 2026-12-31 | "Sincroniza com essa música" (gravação de tela) / "Deixa no máximo 30 segundos" | Usar o áudio que ela mandou, só o trecho com vocal, sem a parte da troca de faixa; medir as batidas REAIS (`batida1.py` + `batida2.py`; banda ao vivo varia o andamento, não usar BPM fixo); 1 imagem por batida, dente 3, grupo triplo/estojo/última 2; piscada preta nos 3 quadros ANTES da batida para a imagem entrar em cima dela; sem cliques por cima da música; conferir desvio 0 com `ck5.py`. Teto de 30 s com todas as fotos |
