---
name: viral-intelligence-engine
description: Laboratório de inteligência viral. Faz engenharia reversa de vídeos de referência (frame a frame, roteiro, áudio, retenção), mantém uma base de conhecimento persistente, consulta o perfil de referência do Facebook ("Explicando 3D") e gera ideias, roteiros e storyboards originais em 3D low-poly. Usar quando o usuário disser ANALISAR VÍDEOS, NOVAS IDEIAS, DESENVOLVER IDEIA, ANALISAR CONCORRÊNCIA ou ATUALIZAR BASE, enviar vídeos para análise, ou pedir ideias, pautas, ganchos, roteiro ou storyboard baseados nas referências.
---

# Viral Intelligence Engine

Sistema contínuo: **estudar referências → aprender padrões → descobrir oportunidades → produzir conteúdo original.**
Tudo que é aprendido fica gravado em `database/` (versionado no git). Nada é inventado.

Raiz da skill: `.claude/skills/viral-intelligence-engine/` (todos os caminhos abaixo são relativos a ela).

## Comandos

| O usuário diz | Faça | Workflow |
|---|---|---|
| **ANALISAR VÍDEOS** (ou envia vídeos) | Engenharia reversa completa de cada vídeo + relatório individual + atualizar padrões | `workflows/video-analysis.md` → `workflows/reverse-engineering.md` |
| **NOVAS IDEIAS** | Consultar o perfil, atualizar inventário, cruzar com a base, gerar e ranquear ideias | `workflows/idea-discovery.md` |
| **DESENVOLVER IDEIA** | Transformar a ideia escolhida em projeto completo (roteiro, narração, storyboard, SFX, legendas) | `workflows/script-production.md` |
| **ANALISAR CONCORRÊNCIA** | Padrões editoriais, temas recorrentes, lacunas e diferenciação | `workflows/competitor-analysis.md` |
| **ATUALIZAR BASE** | Registrar vídeos, análises, ideias e conteúdos produzidos | `workflows/update-base.md` |

Leia o workflow correspondente **antes** de executar. Leia também `config/analysis-standards.md` (regras de evidência) e,
para qualquer coisa que envolva o perfil, `config/reference-sources.md`.

## Regras invioláveis
1. **Nunca afirmar que consultou o Facebook sem ter conseguido.** Tente a escada de acesso de
   `config/reference-sources.md`; registre o resultado (data, método, sucesso/falha) no log de acesso desse arquivo e diga
   ao usuário, em uma linha clara, o que foi e o que não foi verificado.
2. **Nada de números inventados**: visualizações, curtidas, datas e "probabilidade de viralizar" só com fonte. Sem fonte → "não disponível".
3. **Separar sempre** `[OBS]` observado/medido · `[INF]` inferência · `[HIP]` hipótese psicológica/de desempenho.
   Dados observados e hipóteses ficam em seções diferentes da base.
4. **Amostragem ≠ todos os frames.** O script mede métricas em 100% dos frames, mas as imagens inspecionadas são uma amostra
   adaptativa. Diga qual foi a densidade; quando um trecho for rápido/ambíguo, extraia e olhe frames individuais.
5. **Originalidade**: reproduzir a *arquitetura de retenção*, nunca roteiro, personagens, cenas, marca ou identidade das referências.
   Troca de título não é ideia nova. Antes de propor um tema, rode `tools/kb.py check`.
6. **Atualizar a base ao fim de cada comando** (análise, ideias sugeridas, ideia desenvolvida) e fazer commit.

## Ferramentas
```bash
pip install -r tools/requirements.txt          # opencv-python-headless, faster-whisper, numpy, pillow
python3 -I tools/analyze_video.py VIDEO.mp4 --out /tmp/.../V05 [--whisper small|medium] [--lang pt]
python3 -I tools/kb.py check "bananeira cacho"   # tema já publicado/analisado/sugerido/produzido?
python3 -I tools/kb.py status                    # resumo da base
python3 -I tools/kb.py next-id                   # próximo ID livre de vídeo (V..) e ideia (I...)
python3 -I tools/kb.py import-export posts.csv   # importa exportação do Meta Business Suite/CSV para o inventário
```
`analyze_video.py` → `analysis.json`, `timeline_draft.md`, `transcript.json`, `frames.csv`, `frames/`, `sheets/`
(contact sheets com timestamp). FFmpeg/ffprobe são obrigatórios. Se o Whisper não baixar o modelo (Hugging Face bloqueado),
use `--whisper none` e transcreva pela API de speech-to-text do ElevenLabs (se conectada) ou peça a transcrição.

## Mapa da base (`database/`)
- `reference-videos.md` — registro de vídeos analisados (ID, arquivo, tema, duração, link do relatório)
- `reports/Vxx.md` (+ `reports/Vxx/` com dados medidos) — relatório individual
- `analyzed-patterns.md` — padrões entre vídeos: ganchos, estruturas, edição, retenção, CTA, visual (OBS e HIP separados)
- `published-topics.md` — inventário editorial do perfil de referência (com fonte e data de verificação de cada item)
- `suggested-ideas.md` — toda ideia já sugerida (com status) · `produced-content.md` — o que virou produção
- `projects/` — pacotes completos gerados por DESENVOLVER IDEIA

## Padrão visual
3D low-poly profissional (personagens blocados, flat shading, luz de sol quente, sombras longas) — padrão observado nas
referências e pedido pelo usuário. **Conflito conhecido:** o `STYLE_GUIDE.md` deste repositório define personagem **2D**
dentro de cenário 3D. Ao produzir cenas Remotion neste repo, siga o STYLE_GUIDE e aponte o conflito ao usuário até ele decidir;
o roteiro/storyboard desta skill descreve o que acontece em cena e serve para qualquer um dos dois estilos.
Para renderizar, entregue o pacote ao pipeline do projeto (`CLAUDE.md`) ou a uma skill de produção 3D disponível.
