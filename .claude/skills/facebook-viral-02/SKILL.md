---
name: facebook-viral-02
description: Motor de Reels verticais de 70–80 s para o Facebook no formato "explicador 3D narrado" (engenharia reversa de 2 vídeos virais do @explicando3d - lombriga e ventilador/calor). Usar para analisar uma referência viral, escolher tema, escrever gancho e roteiro, narração ElevenLabs, storyboard, plano de cenas 3D, legendas palavra a palavra, edição, CTA e QC antes de publicar.
---

# facebook-viral-02 — Explicador 3D de alta retenção para Facebook Reels

## Objetivo
Produzir vídeos **originais** que reproduzem a *engenharia* (não o conteúdo) de dois Reels virais:
uma explicação narrada em que **cada frase vira uma imagem 3D literal**, com legenda palavra a palavra,
um rótulo-pílula por ideia, um gancho que apresenta uma promessa concreta e uma **volta à imagem do
gancho** perto do fim.

A fórmula em uma linha (detalhe em `references/08-formula-producao.md`):

> **Afirmação concreta e visual sobre o corpo/casa "de você" → nome/prova → escada de fatos com número →
> sinalizador ("E aqui vem a parte estranha" / "Agora, o X") → pior caso ou virada contraintuitiva →
> callback à imagem do gancho que fecha a pergunta → ação prática → (pergunta-CTA opcional).**

## Quando usar
- O usuário quer um Reel/Short educativo de curiosidade, corpo humano, saúde, casa, "por que X acontece",
  "você está fazendo X errado", física do cotidiano, natureza.
- Pedir qualquer etapa: ideia, gancho, roteiro, narração, storyboard, cenas, prompts, edição, legendas, QC.
- Analisar um novo vídeo de referência e atualizar esta skill (ver "Modo análise").

Não usar para: humor/sketch, histórias de personagem com diálogo, vlog, listas "top 10" — a fórmula
depende de **uma pergunta central** resolvida por **causa → efeito visual**.

## Arquivos
| Arquivo | Quando abrir |
|---|---|
| `references/01-analise-video-1.md` | Ver a desmontagem completa do vídeo "lombriga" (gancho-resultado, ciclo, CTA) |
| `references/02-analise-video-2.md` | Ver a desmontagem do vídeo "ventilador" (gancho-problema, mito→correção, sem CTA) |
| `references/03-comparacao.md` | Matriz, padrões essenciais × adaptáveis × acidentais |
| `references/04-biblioteca-ganchos.md` | Escrever os primeiros 5 s |
| `references/05-estruturas-narrativas.md` | Escolher o esqueleto (A "Mistério do corpo" ou B "Você está fazendo errado") |
| `references/06-tecnicas-visuais.md` | Estilo 3D, pílulas, legendas, cores, câmera, transições |
| `references/07-manual-retencao.md` | Microganchos, sinalizadores, ritmo, onde a atenção cai |
| `references/08-formula-producao.md` | O passo a passo de 13 etapas + modelos reutilizáveis |
| `references/09-psicologia-e-distribuicao.md` | Gatilhos comprovados × hipóteses, Facebook Reels, métricas |
| `templates/*.md` | Preencher a cada vídeo novo (briefing → roteiro → storyboard → cenas → edição → checklist) |
| `scripts/analisar_referencia.sh` | Extrair metadados, cortes, folhas de contato, silêncio/música e transcrição de um MP4 |
| `examples/teste-raio-no-mar.md` | Vídeo de teste completo produzido com a skill + autoavaliação |

## Processo de criação (execute nesta ordem)
1. **Briefing** → copie `templates/briefing.md`. Defina tema, pergunta central, estrutura A ou B, público.
   Rode o *teste do tema* (ref. 08, etapa 1–2). Se reprovar, troque o tema antes de escrever.
2. **Gancho** → 2–3 opções pela `references/04-biblioteca-ganchos.md`. O gancho precisa ter: objeto
   concreto + "você/sua" + resultado ou contradição + uma informação retida (o *porquê*).
   Escolha uma e escreva também a **imagem do frame 0** (já com a ação acontecendo, nunca tela vazia).
   Se o tema não envolve o corpo/casa do espectador, o "você" pode ficar fora do gancho, mas tem de
   aparecer até 10 s (aprendizado do teste).
3. **Roteiro** → `templates/roteiro-narrado.md`. 150–220 palavras, 14–18 frases, 70–80 s.
   Uma ideia por frase. Pelo menos 2 sinalizadores verbais, 3+ números concretos, 1 callback ao gancho,
   1 ressalva de segurança quando o tema for saúde/casa.
3b. **Verificação de fatos** → para cada número, anote a fonte primária no briefing. Sem fonte, troque o
   número ou corte a frase. Nada de `[CHECAR]` pendente antes da narração.
4. **Storyboard + plano de cenas** → `templates/storyboard.md` e `templates/plano-cenas.md`.
   Uma cena por frase (≈ 16–20 planos, 3–5 s cada). Cada cena = 1 imagem literal da frase + 1 pílula.
5. **Narração** → bloco ElevenLabs (ver `templates/roteiro-narrado.md`): uma frase por linha, pontuação de
   respiração, alvo 2,6–2,8 palavras/s.
6. **Edição** → `templates/edicao.md`: cortes no fim da frase, legenda palavra a palavra com palavra-chave
   amarela, pílula pop-in 0,2 s depois do início da frase, sem trilha musical (ou trilha a −30 dB, ver ref. 06).
7. **QC** → `templates/checklist-publicacao.md`. Não entregue com item crítico reprovado.

Se o vídeo for implementado **neste repositório** (Remotion + R3F), o `STYLE_GUIDE.md` continua mandando
no visual (personagem 2D em cenário 3D, vermelho só via `PALETTE.accent`). Esta skill manda na
**narrativa, ritmo, legendas e estrutura**. Aponte conflitos antes de implementar (ex.: as referências usam
vermelho em vários rótulos de alerta; aqui o vermelho fica só no elemento-foco).

## Regras de qualidade (inegociáveis)
1. **Frame 0 já mostra a ação** do gancho (resultado ou problema), com título/pílula legível. Sem logo, sem intro.
2. **A pergunta do gancho só é respondida no último terço** (vídeo 1: pergunta em 0 s, resposta em 50 s).
3. **Cada frase da narração tem sua própria imagem literal** — se a frase diz "viaja pelo sangue até os
   pulmões", a tela mostra o caminho até os pulmões com rótulo "PULMÕES".
4. **Números concretos e comparáveis** (régua, 35 cm, 200 mil, 5 °C, 31 → 26 °C). Nunca "muito", "vários".
5. **Sinalizador verbal a cada ~15–20 s** ("E aqui vem a parte estranha", "Agora, o ventilador", "Mas atenção").
6. **Callback visual**: a imagem/termômetro/cena do gancho volta no final, mudada ou explicada.
7. **Responsabilidade**: dica de saúde/segurança com ressalva ("só com orientação profissional", "cuidado se…").
   Fatos verificáveis; marque `[CHECAR]` qualquer número não confirmado e não publique com `[CHECAR]` pendente.
8. **Original**: não reutilize temas, frases, personagens ou cenas das referências.
9. **CTA só se o tema gera pergunta pessoal** (ver ref. 04, "Encerramentos e CTAs"). Vídeo utilitário pode
   terminar no resultado, como o vídeo 2.
10. **Sem afirmações de métrica**: nunca prometer retenção/viralização; as referências não têm dados internos.

## Padrões audiovisuais (resumo — detalhes em ref. 06)
- 9:16, 720×1280 ou 1080×1920, 30 fps, 70–80 s, −17 LUFS integrado (ambas as referências mediram −17,2).
- 3D estilizado limpo (cartoon/low-poly suave, luz difusa), cenário recorrente (raio-X azul, quarto, fachada).
- Legenda: **1 palavra por vez**, centro horizontal, ~60–70 % da altura, branco extra-bold com sombra;
  palavra-chave em **amarelo**. Marca d'água pequena logo abaixo.
- Rótulo no topo: título curto em CAIXA ALTA colorido por função + pílula escura com subtítulo.
  Amarelo = fato, vermelho = perigo/erro, verde = solução/ação, azul = frio/água/dado.
- Ícones de veredito ✓ verde / ✗ vermelho / ⚠ amarelo pop-in sobre o objeto.
- Câmera: push-in lento, pull-back revelador, reenquadramento contínuo; flash branco curto (~2–4 frames)
  como transição de ênfase.
- Áudio: só narração TTS limpa, pausas de 0,25–0,4 s entre frases; **sem trilha musical** nas referências.

## Modo análise (nova referência)
```bash
bash .claude/skills/facebook-viral-02/scripts/analisar_referencia.sh caminho/video.mp4 pasta_saida
```
Gera `info.txt`, `cortes.txt`, `silencios.txt`, `loudness.txt`, `sheets/*.jpg` (2 fps com timecode) e
`transcript.txt` (faster-whisper). Abra **todas** as folhas de contato, monte a tabela no formato de
`references/01-analise-video-1.md` e só então atualize `03-comparacao.md` (padrão só vira "essencial" se
aparecer em todas as referências).

## Saída padrão quando o usuário pede "faz um vídeo sobre X"
Entregue em um arquivo `examples/<slug>.md` (ou onde o usuário pedir) com: 1 Conceito · 2 Gancho ·
3 Roteiro · 4 Storyboard · 5 Narração ElevenLabs · 6 Direção visual · 7 Edição · 8 Mapa de curiosidade ·
9 Final · 10 CTA (ou justificativa de não ter) · 11 Checklist preenchido. Use `examples/teste-raio-no-mar.md`
como modelo de profundidade.
