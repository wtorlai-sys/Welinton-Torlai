# Padrões de análise

## Níveis de evidência (obrigatório marcar)
| Tag | Significa | Exemplo |
|---|---|---|
| `[OBS]` | Visto num frame, ouvido ou lido na transcrição | "Aos 5,33 s aparece ícone ⏪ e glitch VHS" |
| `[MED]` | Medido por ferramenta (com o número) | "1º corte em 3,07 s; 177 ppm; trilha 16 dB abaixo da voz" |
| `[INF]` | Dedução razoável a partir de OBS/MED | "O ⏪ indica que o plano inicial é o resultado final" |
| `[HIP]` | Hipótese psicológica ou sobre desempenho — **não comprovada** | "Mostrar o fim primeiro cria lacuna de curiosidade" |

Nunca apresentar `[HIP]` como fato. Métricas de desempenho (views etc.) só com fonte citada.

## Análise visual — o mínimo
1. Rodar `tools/analyze_video.py` (mede **todos** os frames: diferença, histograma, fluxo óptico, luma).
2. Ler `timeline_draft.md` e **todas** as contact sheets (amostra adaptativa: ~6 frames/s em movimento rápido, 1/s no resto,
   + início/meio/fim de cada plano).
3. Para cada evento rápido/ambíguo (whip, flash, pop-in, texto que aparece) extrair frames individuais:
   `ffmpeg -ss T -i V.mp4 -frames:v 12 -vf "select=1" out_%02d.png` ou `-vf fps=30` num intervalo curto, e olhar.
4. Confirmar visualmente o rótulo de câmera do script (é estimativa: zoom digital, câmera 3D e movimento de personagem se confundem).
5. Ler textos na tela olhando os frames (o script não faz OCR). A legenda na tela corrige erros do Whisper.

Declarar no relatório: nº de frames medidos, nº de frames inspecionados, trechos vistos frame a frame.

## Eventos de edição (vocabulário)
`corte_seco` · `flash_branco` (transição por clarão) · `dip_preto` (mergulho no preto **ou** cena noturna — confirmar) ·
`whip_ou_move_rapido` (chicote/swipe com motion blur **ou** reposicionamento rápido de câmera contínua — confirmar) ·
`transicao_gradual` (dissolve/fade **ou** movimento lento contínuo — confirmar) · pop-in de objeto/rótulo · rebobinar (⏪).

## Áudio — o mínimo
- Velocidade: ppm total e de articulação; primeira palavra; pausas ≥350 ms (pausas estratégicas).
- Trilha: nível nas brechas da fala vs voz (`voice_to_bed_db`). >-45 dB nas brechas = há trilha/ambiente por baixo.
- SFX: impactos fora da fala (candidatos) cruzados com eventos visuais (whoosh em transição, pop em rótulo).
- O script não separa música de SFX nem avalia entonação: descreva entonação só se tiver ouvido/inferido com cuidado, marcado `[INF]`.

## Rubrica de avaliação de ideias (1–5, sem prever views)
| Critério | 1 | 5 |
|---|---|---|
| Curiosidade | fato conhecido | "não fazia ideia" para leigo |
| Força do gancho | precisa de contexto | 1 frase + 1 imagem resolvem em 2 s |
| Retenção | 1 revelação | 3+ revelações escalonadas com virada |
| Compartilhamento | nicho | "manda pra alguém que…" / gera debate |
| Clareza | exige termos técnicos | entende sem som, só com imagem+legenda |
| Potencial visual 3D | conceito abstrato | transformação física visível (construir, crescer, cortar, montar) |
| Narrativa | lista de fatos | problema → solução → virada |
| Diferenciação | já publicado | tema ou ângulo inédito no perfil |
Total /40. Mostrar a nota de cada critério com 1 frase de justificativa. Empates: priorizar potencial visual e diferenciação.

## Qualidade de um relatório
Tem tabela cronológica completa (Tempo · Imagem/cena · Narração · Edição · Função narrativa) cobrindo o vídeo inteiro,
todas as seções do `templates/video-analysis-template.md`, tags de evidência e seção "reutilizável" concreta.
