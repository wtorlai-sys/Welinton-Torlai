# Workflow — DESENVOLVER IDEIA

Entrada: ID de ideia (`Innn`) ou descrição. Saída: `database/projects/Innn-slug.md` (pacote completo) + base atualizada.

## 1. Carregar contexto
- A ideia em `database/suggested-ideas.md` (se não existir, registre-a primeiro com `kb.py check`).
- `database/analyzed-patterns.md`: escolher **1 arquitetura narrativa** (§Estruturas) e listar as técnicas que serão usadas,
  com os IDs de origem (ex.: "flash-forward + rebobinar — V01").
- Checar fatos: todo número/afirmação do roteiro precisa ser verdadeiro. Marcar fonte ou "conhecimento geral verificado";
  na dúvida, pesquisar ou suavizar a frase.

## 2. Parâmetros padrão (derivados das referências — ajustar se o usuário pedir)
- 9:16, 60–85 s, narração 175–185 ppm com quase nenhuma pausa >0,5 s `[MED V01–V04]`.
- Primeira palavra no frame 0; gancho ≤3 s; algo novo na tela a cada 1,5–3 s (corte, rótulo, objeto, movimento de câmera).
- Legenda palavra a palavra (ou 3–4 palavras) com 1 palavra-chave destacada em amarelo por frase.
- Rótulos-pílula 3D/2D presos aos objetos no momento exato em que a palavra é dita; cor do ponto = semântica
  (vermelho problema · verde solução · azul objeto · amarelo número-chave).
- Trilha contínua ~15–20 dB abaixo da voz; whoosh em transições; pop em rótulos; impacto na virada.
- Final: payoff visual + (loop para o 1º frame **ou** CTA "comenta + segue") — ver `analyzed-patterns.md` §CTA.

## 3. Escrever (usar `templates/viral-script-template.md` e `templates/storyboard-template.md`)
Conceito · gancho · roteiro completo · narração (texto final para TTS, com marcações de ênfase e pausa) · divisão por cenas ·
storyboard (cada cena: tempo, duração, descrição visual, câmera, animação, VFX, SFX, legenda, palavra destacada, rótulos,
transição) · trilha sugerida · CTA.
Contar palavras: duração ≈ palavras ÷ 3 s (a 180 ppm). Ajustar até caber.

## 4. Verificação antes de entregar
- [ ] Gancho funciona sem som (imagem + legenda)?
- [ ] Revelações a cada ≤15 s e uma virada no último terço?
- [ ] Nenhuma cena >3 s sem mudança visual?
- [ ] Nada copiado das referências (roteiro, personagem, cena, marca)?
- [ ] Fatos checados?
- [ ] Cada cena tem função narrativa?
- [ ] Conflito de estilo resolvido (3D low-poly × STYLE_GUIDE 2D-em-3D, se for renderizar neste repo)?

## 5. Entregar ao usuário
**Sempre colar o texto narrado completo (pronto para TTS) na resposta do chat** — pedido permanente do usuário. Junto: duração,
nº de palavras, resumo do storyboard e caminho do arquivo do projeto.

## 6. Registrar
- Salvar o pacote em `database/projects/Innn-slug.md`; status da ideia → `em desenvolvimento`.
- Quando o vídeo for renderizado/publicado → ATUALIZAR BASE (`produced-content.md`).
- Para produzir as cenas: seguir `CLAUDE.md`/`STYLE_GUIDE.md` do repositório (Remotion + R3F) ou entregar a uma skill de
  produção 3D disponível; narração via ElevenLabs se conectado.
