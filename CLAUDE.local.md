# Local Development Configuration

## Environment Variables

```bash
CLAUDE_FLOW_CONFIG=./claude-flow.config.json
CLAUDE_FLOW_LOG_LEVEL=info
CLAUDE_FLOW_MEMORY_BACKEND=hybrid
CLAUDE_FLOW_MEMORY_PATH=./data/memory
CLAUDE_FLOW_MCP_PORT=3000
CLAUDE_FLOW_MCP_TRANSPORT=stdio
```

## Plugin Registry Maintenance (IPFS/Pinata)

Registry CID stored in: `v3/@claude-flow/cli/src/plugins/store/discovery.ts`
Gateway: `https://gateway.pinata.cloud/ipfs/{CID}`

Steps to add a plugin:
1. Fetch current registry: `curl -s "https://gateway.pinata.cloud/ipfs/$(grep LIVE_REGISTRY_CID v3/@claude-flow/cli/src/plugins/store/discovery.ts | cut -d"'" -f2)" > /tmp/registry.json`
2. Add plugin entry to `plugins` array, increment `totalPlugins`, update category counts
3. Upload: `curl -X POST "https://api.pinata.cloud/pinning/pinJSONToIPFS" -H "Authorization: Bearer $PINATA_JWT" -H "Content-Type: application/json" -d @/tmp/registry.json`
4. Update `LIVE_REGISTRY_CID` in discovery.ts and the `demoPluginRegistry` fallback

Security: NEVER hardcode API keys. Source from .env at runtime. NEVER commit .env.

## Doctor Health Checks

`npx claude-flow@v3alpha doctor` checks: Node 20+, npm 9+, git, config, daemon, memory DB, API keys, MCP servers, disk space, TypeScript.

## Hooks Quick Reference

```bash
npx claude-flow@v3alpha hooks pre-task --description "[task]"
npx claude-flow@v3alpha hooks post-task --task-id "[id]" --success true
npx claude-flow@v3alpha hooks session-start --session-id "[id]"
npx claude-flow@v3alpha hooks route --task "[task]"
npx claude-flow@v3alpha hooks worker list
```

## Intelligence System (RuVector)

4-step pipeline: RETRIEVE (HNSW) → JUDGE (verdicts) → DISTILL (LoRA) → CONSOLIDATE (EWC++)

Components: SONA (<0.05ms), MoE (8 experts), HNSW (150x-12,500x), Flash Attention (2.49x-7.47x)

## Edição de vídeo — regra para vídeos de apoio (B-roll)

- Vídeos de apoio trocam de take. Antes de usar um trecho, analisar o vídeo e localizar as trocas de take (scene change).
- Nunca usar um trecho que contenha a troca de um take para outro: o trecho escolhido tem que estar inteiro dentro de um único take.
- Se o take escolhido for mais curto do que a fala que ele cobre (não chega até o fim da palavra/frase), diminuir um pouco a velocidade do vídeo para ele durar até o final da frase, em vez de deixar entrar o take seguinte.

## Edição de vídeo — padrões fixos

- **Meia tela:** sempre com transição em blur/degradê suave entre a imagem de apoio (em cima) e a pessoa (embaixo). Nunca fazer meia tela com divisão seca, sem essa transição.
- **Legendas — usamos 2 formatos:**
  1. **Dentista (estilo "Boss"):** fonte serif Playfair Display Bold (~58 px), branca, minúscula, 2 palavras por vez, sombra suave, fade-in curto (~0,12 s). Nunca sobre a cabeça/testa; na meia tela fica perto do microfone.
  2. **Moça dos procedimentos estéticos e homem que vende consórcio:** fonte Montserrat, palavra por palavra (1 palavra por vez), com um blur/sombra preta suave atrás do texto.
  - Nunca deixar duas legendas aparecendo ao mesmo tempo.
- **Imagens de apoio:** só podem entrar ou sair quando a palavra termina. Nunca cortar no meio de uma palavra.
- **Cortes:** sempre cortes secos (sem transição animada).

## Edição de vídeo — preferências gerais (Reels)

- Responder sempre em português; mensagens de status curtas.
- Formato: Reels vertical 1080x1920, 30 fps. Arquivo final entre ~30 e 45 MB (CBR).
- Área segura: x 31–1029, y 214–1544. O botão do Instagram ocupa x ≥ 880 entre y 956–1527. Manter elementos longe das bordas laterais.
- Entrega: enviar o vídeo como arquivo (SendUserFile, status normal, display attach) e explicar em poucas linhas, em português.
- Renderizar em segundo plano; antes de renderizar, conferir uma prévia dos quadros.
- Não remover marca d'água de outros criadores.
- Evitar perguntas: tomar decisões sensatas e avisar o que foi feito (perguntar só se for realmente ambíguo).
- Imagens de IA: gerar no Canva (generate-image 9:16) e exportar em resolução cheia (create-design "Instagram Story" com a imagem full-bleed → export PNG 1080).
- Produtos reais: usar foto real (pastas de apoio ou loja online) recortada com borda limpa; não deixar a IA inventar rótulos. Para cena de IA com produtos, enviar as fotos reais como referência.
- Nunca mostrar o rosto de outro profissional em imagens de procedimento — só as mãos/procedimento.

### Pastas do Google Drive
- Vídeo cortado: 1AjGl1A88S8DOdIJjE07eqygzCVJMPeA9
- Apoio: 1TGQ1Hwn1BSLIuKoxoiQWZIHtQPf8yknK
- Apoio imagem: 1vrOpXDR_YIwi4qZFAJG5ErcM29cUek8H
- Referência Cíntia: 1t9F_GOVjrsjjUWTN2XzcgPZgIaZOnzWG
- Ralf: 1XnE-3Zivkj-ZTCp8qwVtxwcLfWLBAZd0
- Bruna: 19Jx4WaQG8NZJYPW68oDNQOp6JJ_po9BZ
- Download: `curl -sSL -o ARQ "https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t"`

### Técnicas que funcionaram
- Composição quadro a quadro: ffmpeg rawvideo → Python (numpy/cv2/PIL) → libx264 CBR (`-x264-params nal-hrd=cbr`).
- Remover fundo de pessoa: rembg `u2net_human_seg` por quadro + `cv2.ximgproc.guidedFilter` + média temporal leve.
- Recorte de produto: rembg `isnet-general-use`, binarizar, manter o maior pedaço, preencher buracos, erodir 2–3 px, borda suave 1 px.
- Transcrição: faster-whisper medium passando o áudio como array numpy.
