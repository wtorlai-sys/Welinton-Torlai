# Workflow — Produção de vídeo (ponta a ponta)

```
1 Pauta → 2 Ideias → 3 Verificação → 4 Roteiro → 5 Narração → 6 Storyboard
→ 7 Fichas/assets → 8 Prompts/animação → 9 Edição+som → 10 QC → 11 Publicação
```

## 1–3. Pauta, ideias e verificação
`workflows/pesquisa_de_assuntos.md` → `templates/gerador_de_ideias.md` → `workflows/verificacao_cientifica.md`. **Pare e mostre as ideias ao usuário** antes de roteirizar, a não ser que ele já tenha escolhido.

## 4. Roteiro
`templates/roteiro.md`. Ler em voz alta (ou contar palavras) e ajustar a 160–200 palavras.

## 5. Narração (ElevenLabs)
- Gerar com a voz fixa da operação. Exportar WAV/MP3 + timestamps por palavra.
- Se o serviço não devolver alinhamento, transcrever o áudio com `tools/analisar_video.sh` (faster-whisper) para obter os tempos.
- Duração real manda: recalcular os tempos do storyboard com os timestamps reais.

## 6. Storyboard
`templates/storyboard.md`. Entregar tabela-resumo + cenas detalhadas.

## 7. Fichas e assets
`visual/fichas_personagens.md` + `visual/guia_consistencia_visual.md`. Criar/atualizar ficha do episódio. Gerar a **folha de referência do paciente** (a parte do corpo em 3 ângulos, com o objeto-chave na escala da ficha) e usá-la em todas as cenas; no caminho 3D, modelar/reusar a parte do corpo e o kit de instrumentos antes de animar.

## 8. Prompts e animação
`templates/prompts_animacao.md`. Produzir na ordem: cena 1 (thumbnail/gancho) → cenas de clímax → resto. Revisar cada cena contra a ficha.
**No repositório Remotion atual:** ele é do formato "E se…?" (personagem 2D, `STYLE_GUIDE.md`). Para codar episódios Homo Sapiens aqui, combinar antes com o usuário (pasta própria e guia próprio); reaproveitar utilitários de câmera, luz, legendas e determinismo (`src/components/CameraRig.tsx`, `Lighting.tsx`, `Captions.tsx`, `src/style/random.ts`), sem `Math.random()`/`Date.now()`.

## 9. Edição e som
- Montagem na ordem do storyboard; corte seco; mergulho ≤ 2×.
- Legenda palavra a palavra (guia §9).
- **SFX** (sincronizar com ação, no quadro): whoosh curto no mergulho; "tic" metálico quando ferramenta toca; "plop"/gota em fluidos; zumbido baixo para insetos; "pop" leve em revelação de número; impacto grave curto em microclímax. Máx. 1 SFX a cada ~2 s; nunca sobre palavra-chave.
- **Trilha:** instrumental leve e contínua (pulso suave, sem vocal), −18 a −22 dB abaixo da voz, com ducking. Sem silêncio total.
- Mix final −14 LUFS, true peak ≤ −1 dBTP. No repo existe `scripts/mixar.sh` (ducking + loudness) que pode ser reaproveitado.

## 10. QC
`templates/checklist_qualidade.md` em quadros de cada cena (no mínimo 1 por cena + quadro 1 + último quadro). Corrigir todo ✘.

## 11. Publicação
`workflows/adaptacao_facebook.md`: texto do post, capa, variante de teste, registro.
