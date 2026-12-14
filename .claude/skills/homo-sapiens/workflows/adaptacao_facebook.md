# Workflow — Adaptação para Facebook Reels

> As referências são do TikTok (público hispano). **Não presuma que o desempenho se transfere.** Tudo abaixo que não for especificação técnica é hipótese a testar.

## 1. O que a Meta diz (fontes públicas, verificar periodicamente)
- Jul/2025: anúncio de redução de alcance e monetização para contas que repostam conteúdo não original (TechCrunch, 14/07/2025).
- Mar/2026: atualização das diretrizes de conteúdo original no Feed e Reels — conteúdo próprio é priorizado; "costurar clipes" ou narrar por cima de material alheio sem acrescentar valor tende a ser despriorizado (about.fb.com, "Rewarding Original Creators on Facebook", mar/2026).
- Conteúdo com IA fotorrealista deve seguir as regras de rotulagem da Meta ("AI info"). Nosso estilo (v2) é **semi-realista** e deve ser gerado por IA em boa parte: aplique o rótulo de IA sempre que as regras vigentes da Central de Ajuda pedirem; na dúvida, rotule.
**Consequência:** a operação inteira é de conteúdo 100% original (roteiro, personagens, animação). Nunca usar trechos das referências.

## 2. Especificação técnica
- 1080×1920, 9:16, 30 fps, H.264, áudio AAC 48 kHz, loudness −14 LUFS.
- Legendas **queimadas** (muita gente assiste sem som no feed do Facebook) + arquivo SRT opcional.
- Área segura: os blogs divergem; adote a mais conservadora — nada essencial nos 14% de cima, 20% de baixo e 10% da direita. Legenda entre 55% e 70% da altura. Confirmar com a pré-visualização do próprio app antes de publicar.
- Capa: quadro da imagem-clímax com a pergunta em até 5 palavras.

## 3. Ajustes de linguagem para o público do Facebook (hipóteses)
- Público tende a ser mais velho que o do TikTok: legenda um pouco maior (100–110 px), ritmo de narração 165–172 ppm em vez de 180.
- Temas de **saúde da família, casa, pesca, roça, praia, criança** ganham identificação.
- Compartilhamento: o Facebook é forte em "mandar para alguém". Finais com **aviso útil** ("se acontecer com você, faça isso") são mais compartilháveis que finais só curiosos.
- CTA contextual **no texto do post**, não na narração: pergunta que gera comentário real ("Você já tirou um ferrão com a unha ou com pinça?").
- Texto do post: título-pergunta + 1 frase-promessa + pergunta-CTA + 3–5 hashtags em PT (#curiosidades #saude #corpohumano #vocesabia).

## 4. Plano de testes (um fator por vez)
| Teste | Variante A | Variante B | Métrica principal (Meta Insights) |
|---|---|---|---|
| Duração | 45–50 s (1 caso) | 62–70 s (2 casos com ponte) | Tempo médio assistido e % que assistiu até o fim |
| Gancho | Pergunta + clímax | Clímax mudo 1 s + pergunta | Retenção nos 3 s iniciais |
| Final | Corte seco | Rima visual + 1 s de respiro | Replays / tempo médio |
| Abertura | Macro do problema | Plano de contexto (rosto/mão) → macro | Retenção 3 s |
| Voz | Masculina | Feminina | Tempo médio |
- Mínimo de 3 vídeos por variante antes de concluir; comparar temas de interesse parecido.
- Registrar resultados em `research/testes_facebook.md` (criar no primeiro teste), com data, link e números **tirados do Insights**, nunca estimados.
- Registro interno anterior (skill `curiosidade-3d-shorts` do usuário) cita que vídeos > 60 s tiveram mais views no Facebook do canal. Não foi verificado nesta skill; trate como hipótese a confirmar com o teste de duração.

## 5. Calendário sugerido
3–5 vídeos/semana, sempre no mesmo formato visual; séries com número ("Bicho vs corpo #3") para criar hábito.
