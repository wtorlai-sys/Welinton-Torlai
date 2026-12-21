# Workflow — Engenharia reversa (interpretação + relatório)

Pré-requisito: `video-analysis.md` concluído para o vídeo.

## 1. Desmontar o roteiro (responder as 10 perguntas, com tempo)
1 Como começa · 2 gancho · 3 curiosidade · 4 problema/mistério · 5 como revela · 6 evolução · 7 surpresas ·
8 renovação de interesse (a cada quantos segundos algo novo acontece?) · 9 conclusão · 10 CTA.
Dar a **função narrativa** de cada trecho: GANCHO, PROMESSA, CONTEXTO, PROBLEMA, PASSO, REVELAÇÃO, VIRADA, PAYOFF, LOOP, CTA.

## 2. Som
Narração (ppm, pausas medidas, entonação `[INF]`), trilha (nível medido), SFX (impactos fora da fala × eventos visuais),
sincronia (a palavra-chave cai no corte? o rótulo aparece na palavra?), picos de intensidade.

## 3. Retenção
Para cada item, separar OBS → INF → HIP:
parar a rolagem (frame 0 e 1º segundo) · lacunas abertas e quando fecham · informação retida · expectativas ·
recompensas (payoffs) e seus tempos · como o final puxa comentário/compartilhamento/loop.

## 4. Escrever o relatório
Copie `templates/video-analysis-template.md` para `database/reports/Vxx.md` e preencha **tudo**.
A tabela cronológica cobre o vídeo inteiro, em batidas de 2–6 s (ou por plano, se os planos forem maiores).

## 5. Atualizar a base (sempre)
- `database/reference-videos.md`: nova linha.
- `database/analyzed-patterns.md`: para cada padrão do vídeo, incrementar a contagem/IDs se já existe; criar se novo.
  Padrão só vira "recorrente" com ≥2 vídeos. OBS na seção de observações, HIP na seção de hipóteses.
- `database/published-topics.md`: se houver evidência de que o vídeo é do perfil de referência (CTA, marca), registrar o tema
  com fonte "vídeo fornecido Vxx".
- Commit: `git add .claude/skills/viral-intelligence-engine && git commit -m "VIE: análise Vxx"`.

## 6. Responder ao usuário
Resumo por vídeo (tema, duração, estrutura em 1 linha, 3 técnicas-chave), padrões novos/confirmados, limites da análise
(o que foi amostrado, o que não deu para medir), caminho dos relatórios.
