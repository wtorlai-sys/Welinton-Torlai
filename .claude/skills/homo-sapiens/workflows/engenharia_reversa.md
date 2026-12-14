# Workflow — Engenharia reversa de novas referências

Use quando o usuário mandar vídeos/perfis novos. Resultado: arquivos `research/analise_<nome>.md` no mesmo formato dos existentes e, se surgirem padrões novos, atualização de `comparacao_dos_videos.md` e `dna_criativo.md`.

## 1. Coleta
1. **Vídeos enviados = fonte primária.** Copie para uma pasta de trabalho (scratchpad), nunca para o repositório.
2. **Perfil:** tente abrir a página. Se o TikTok/agregadores estiverem bloqueados na rede (aconteceu na investigação original), use busca web por `site:tiktok.com/@<perfil>` e registre só o que os snippets mostram, com a ressalva. Se o usuário puder, peça para liberar `www.tiktok.com` no ambiente ou mandar prints da aba de vídeos ordenada por popularidade.
3. **Data pelo ID do TikTok:** `python3 -c "import datetime;print(datetime.datetime.utcfromtimestamp(<ID> >> 32))"`.
4. Nunca invente views, retenção ou seguidores. Marque cada dado como *verificado*, *snippet* ou *estimativa*.

## 2. Medições automáticas
Rode `tools/analisar_video.sh <video.mp4> <pasta_saida>` (desta skill). Ele gera:
- `info.txt` — duração, resolução, fps, loudness integrado
- `cortes.txt` — tempos de corte (scene ≥ 0,12)
- `contato.jpg` — folha de contato 1 quadro/s (8×8)
- `gancho.jpg` — 12 quadros dos 3 primeiros segundos
- `transcricao.json/.txt` — fala com tempo por palavra (faster-whisper, se instalado)

Depois rode `python3 tools/metricas.py <pasta_saida>` para: palavras, ppm, nº de planos, plano médio/máximo, % de cortes no início de frase.

## 3. Análise humana (abra as imagens!)
Para cada vídeo, preencha as seções de `research/analise_video_01.md`: ficha técnica · transcrição com tempo · gancho (7 perguntas + classificação) · roteiro desmontado em tabela com função de cada parte · visual (estilo, geometria, proporções, materiais, paleta, luz, sombra, cenário, câmera, animação, simulação, transições, como o abstrato vira visual) · edição · retenção (momentos de risco × solução) · elementos reutilizáveis.

## 4. Comparação
Atualize a matriz de presença (padrão em 3 / em 2 / exclusivo). Só promova algo a "padrão" se aparecer em todas as referências analisadas. Separe sempre hipótese de evidência.

## 5. Atualização do DNA
Mudanças no DNA exigem: evidência em ≥ 2 referências **e** compatibilidade com a identidade v2 (macro clínico + diferenciais do guia §0). Registre a mudança com data no fim de `dna_criativo.md`.
