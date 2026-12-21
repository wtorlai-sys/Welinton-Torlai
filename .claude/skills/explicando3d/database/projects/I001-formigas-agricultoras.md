# Projeto I001 — "Formigas que nunca comem as folhas que carregam"

> Pacote gerado na execução de teste de DESENVOLVER IDEIA (2026-12-21). Revisar fatos marcados antes de produzir.

## Ficha
| Campo | Valor |
|---|---|
| Ideia | I001 (`suggested-ideas.md`) |
| Arquitetura | S2 Mistério em camadas (V02) com virada de escala temporal |
| Técnicas herdadas | fato contraintuitivo no frame 0 (V02) · "mas…" que abre a lacuna em 3 s (V02) · nomes/profissões como mini-recompensas (V02, V03) · pergunta retórica curta "Pra quê?" (V01 "Sim.") · sinalizador "E aqui vem o mais curioso" a ~70% (V02) · fecho que retoma o gancho (V01, V02) · rótulos com semântica de cor (todos) · CTA de sugestão de pauta (V02) |
| Duração alvo | ~66 s · 183 palavras a ~180 ppm |
| Formato | 1080×1920 · 30 fps · H.264 |
| Estilo | 3D low-poly (formigas facetadas, folhas flat-shaded, solo em camadas). **Se renderizar neste repo:** o `STYLE_GUIDE.md` exige personagem 2D em cenário 3D — aqui não há humanos, as formigas podem ser modelos 3D de cenário; confirmar com o usuário |

## Conceito
Um mistério cotidiano (formigas carregando folhas) vira a revelação de uma fazenda subterrânea com profissões, defesa e
remédio — e termina com a virada de que elas são agricultoras há 50 milhões de anos, muito antes de nós.

## Gancho
Frame 0: close baixo, ao nível do chão, de uma fila de saúvas carregando pedaços de folha verde sob sol de fim de tarde
(sombras longas). Legenda "ESSAS" já no frame 0. Aos 2,6 s, uma formiga passa diante de uma folha intacta e não toca nela;
pílula vermelha "NUNCA COMEM".
`[HIP]` Contradição visível + bicho familiar = lacuna imediata ("então pra que carregam?").

## Narração final (para TTS)
Marcações: **negrito** = palavra destacada · `/` micro-pausa · `//` pausa 0,4 s
```
Essas formigas carregam **folhas** o dia inteiro… / mas **nunca** comem nenhuma. //
A **saúva** corta um pedaço de folha maior que ela e leva pra baixo da **terra**.
Lá dentro, ela mastiga a folha até virar uma **pasta**… / e **planta**. //
Planta um **fungo**.
É esse fungo que alimenta a colônia inteira. As saúvas são **agricultoras**.
E a fazenda é **gigante**.
Um formigueiro adulto tem **milhões** de operárias e túneis que descem vários **metros**.
E cada uma tem a sua **profissão**.
As grandes **cortam**. As médias **carregam**.
E as pequenininhas vão de **carona** em cima da folha.
Pra quê? //
Pra espantar uma **mosca** que tenta botar ovos nas carregadeiras.
Lá embaixo, outras cuidam da **horta**: tiram o lixo e protegem o fungo com um **antibiótico** produzido por bactérias no próprio corpo. //
E aqui vem o mais **curioso**.
As formigas fazem agricultura há uns **50 milhões** de anos.
Os humanos começaram há uns **12 mil**. //
Ou seja: quando você vê uma saúva carregando uma folha… / está vendo a agricultora mais **antiga** do planeta.
Qual **bicho** a gente explica em seguida? Comenta aqui e **segue** o perfil.
```
Voz: masculina ou feminina calma-explicativa, 175–185 ppm, sem pausas além das marcadas (padrão A8).

## Mapa narrativo
| Bloco | Tempo | Função | Lacuna |
|---|---|---|---|
| 1 | 0–4,2 | GANCHO + contradição | abre: "pra que carregam?" |
| 2 | 4,2–15,5 | INVESTIGAÇÃO → revelação do fungo | fecha a 1ª; abre "como é essa fazenda?" |
| 3 | 15,5–26,2 | REVELAÇÃO: agricultoras + escala | fecha |
| 4 | 26,2–39,2 | PROFISSÕES + pergunta "Pra quê?" | abre e fecha em 4 s |
| 5 | 39,2–46,8 | HORTA + antibiótico | mini-recompensa |
| 6 | 46,8–55,2 | VIRADA (50 mi × 12 mil anos) | sinalizador de recompensa |
| 7 | 55,2–61,7 | FECHO que retoma o gancho | fecha tudo |
| 8 | 61,7–66,2 | CTA | abre pauta futura |

## Storyboard
| # | Tempo | Dur | Narração | Visual | Câmera | Animação / VFX | Texto/rótulo | SFX | Transição |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0,0–2,6 | 2,6 | "Essas formigas carregam folhas o dia inteiro…" | Fila de saúvas low-poly (vermelho-ferrugem) com folhas verdes, solo de terra, grama em 1º plano desfocado | Nível do chão, 50 mm equiv., push-in lento 8% | Formigas em loop de caminhada; folhas balançando | Legenda palavra a palavra; **folhas** amarelo | ambiente de mato + trilha começa | — |
| 2 | 2,6–4,2 | 1,6 | "mas nunca comem nenhuma." | Uma formiga passa por uma folha inteira no chão e ignora | Mesmo plano, leve órbita 10° | Ícone "?" 2D pop sobre a formiga | Pílula vermelha "NUNCA COMEM" na palavra "nunca" | pop | Corte seco |
| 3 | 4,2–7,0 | 2,8 | "A saúva corta um pedaço de folha maior que ela…" | Macro: mandíbulas recortando meia-lua na folha | Close extremo, câmera lateral | Recorte progressivo da folha; partículas verdes | Pílula amarela "SAÚVA" | crec-crec (corte) | Corte seco |
| 4 | 7,0–9,8 | 2,8 | "…e leva pra baixo da terra." | Formiga com folha entra no buraco do formigueiro | Câmera segue e **mergulha** na terra | Corte transversal: solo em camadas aparece (cutaway) | — | whoosh descendo | Câmera contínua (mergulho) |
| 5 | 9,8–13,3 | 3,5 | "Lá dentro, ela mastiga a folha até virar uma pasta…" | Câmara subterrânea iluminada por luz quente de "lanterna" ambiente | Médio, push-in | Folha → bolinhas de pasta verde (morph) | Pílula "PASTA" | mastigação suave | Corte seco |
| 6 | 13,3–15,5 | 2,2 | "e planta. Planta um fungo." | Pasta colocada sobre esponja branca; fungo cresce em tempo-lapso | Close, leve tilt para cima | Crescimento rápido do fungo (esponja branca/creme) | Título amarelo grande "UM FUNGO" | "plim" de revelação | Corte seco |
| 7 | 15,5–19,8 | 4,3 | "É esse fungo que alimenta a colônia inteira. As saúvas são agricultoras." | Larvas e formigas comendo nódulos do fungo | Recuo revelando a câmara inteira | Formigas se alimentando | Pílula verde "COMIDA DA COLÔNIA" → título "AGRICULTORAS" | impacto leve | Whip para cima |
| 8 | 19,8–26,2 | 6,4 | "E a fazenda é gigante. Um formigueiro adulto tem milhões de operárias e túneis que descem vários metros." | Corte transversal do formigueiro inteiro: dezenas de câmaras ligadas por túneis; um humano low-poly na superfície para escala | Grande recuo (pull-back) + tilt para baixo acompanhando os túneis | Câmaras acendem uma a uma; contador sobe | Pílulas amarelas "MILHÕES DE OPERÁRIAS", régua "VÁRIOS METROS" | whoosh longo + grave | Corte seco |
| 9 | 26,2–28,8 | 2,6 | "E cada uma tem a sua profissão." | Superfície de novo: 3 tamanhos de formiga lado a lado | Médio frontal, câmera parada | Formigas "posam" em fila | — | pop ×3 | Corte seco |
| 10 | 28,8–31,1 | 2,3 | "As grandes cortam. As médias carregam." | Grande cortando / média carregando | Dois mini-planos de 1,1 s | — | Pílulas azuis "CORTADEIRA", "CARREGADEIRA" | crec / passos | Cortes secos |
| 11 | 31,1–34,7 | 3,6 | "E as pequenininhas vão de carona em cima da folha." | Formiga minúscula sentada em cima da folha que outra carrega | Close, câmera acompanhando (travelling) | Pequena balança com o movimento | Pílula azul "CARONISTA" | trilha dá uma "piscada" (humor) | — |
| 12 | 34,7–39,2 | 4,5 | "Pra quê? Pra espantar uma mosca que tenta botar ovos nas carregadeiras." | Mosquinha low-poly se aproxima; caronista ergue as patas e a mosca foge | Close, câmera reage com micro-shake | "?" em 34,7; mosca em voo zig-zag | Pílula vermelha "MOSCA PARASITA" → verde "DEFESA" | zumbido + "tóim" | Corte por flash branco |
| 13 | 39,2–46,8 | 7,6 | "Lá embaixo, outras cuidam da horta: tiram o lixo e protegem o fungo com um antibiótico produzido por bactérias no próprio corpo." | De volta à câmara: formigas levando restos para uma câmara-lixeira; close do corpo de uma formiga com "pó" branco brilhando | Três beats: médio (lixo) → whip → macro (corpo) | Brilho/partículas no corpo; manchas cinzas sumindo do fungo | Pílulas "LIXEIRA", "ANTIBIÓTICO NATURAL" | whoosh, brilho | Whip |
| 14 | 46,8–49,0 | 2,2 | "E aqui vem o mais curioso." | Câmera sobe rapidamente pela terra até a superfície ao entardecer | Grua vertical rápida | Linhas de velocidade | — | riser (subida) | Contínua |
| 15 | 49,0–55,2 | 6,2 | "As formigas fazem agricultura há uns 50 milhões de anos. Os humanos começaram há uns 12 mil." | Linha do tempo 3D no chão: longa faixa até "50 MILHÕES"; minúscula marca final "12 MIL" com um agricultor humano low-poly | Travelling lateral rápido ao longo da faixa, termina em close na marca minúscula | Faixa se desenrola; dinossauros/silhuetas passam no fundo (sem texto) | Títulos amarelos "50 MILHÕES DE ANOS" e "12 MIL"; comparação de escala | impacto grave na palavra "50" | Corte seco |
| 16 | 55,2–61,7 | 6,5 | "Ou seja: quando você vê uma saúva carregando uma folha… está vendo a agricultora mais antiga do planeta." | **Mesmo enquadramento do plano 1** (loop), agora com luz dourada | Push-in lento | Formiga com folha passa em primeiro plano | Título "A AGRICULTORA MAIS ANTIGA DO PLANETA" | trilha resolve | — |
| 17 | 61,7–66,2 | 4,5 | "Qual bicho a gente explica em seguida? Comenta aqui e segue o perfil." | Mesmo plano | Estático | Balão branco "COMENTA AQUI" + botão vermelho "+ SEGUIR" (pop) | — | pop ×2 | Fim (sem fade, para o loop) |

## Trilha sonora sugerida
Instrumental leve "documentário curioso" (pizzicato/marimba + pads), ~95–105 BPM, contínua, 15–18 dB abaixo da voz (padrão A1).
Respiro de 0,5 s no "Pra quê?" e um riser antes de "E aqui vem o mais curioso". Master −14 LUFS.

## SFX
2,6 pop ("?") · 4,2 crec · 7,0 whoosh descendo · 13,3 plim · 15,5 impacto leve · 19,8 whoosh longo + grave · 26,2 pops ×3 ·
28,8 crec · 34,7 zumbido · 36,5 "tóim" · 39,2 flash/whoosh · 44 brilho · 46,8 riser · 49,0 impacto grave · 61,7 pops.

## Legendas
Palavra a palavra (estilo A), fonte heavy arredondada branca com contorno preto, ~65% da altura; subir para ~30% nos planos
8 e 15 (ação na parte de baixo). 1 palavra amarela por frase (negritos da narração). Pílulas sempre no terço superior.

## CTA final
"Qual bicho a gente explica em seguida? Comenta aqui e segue o perfil." + balão + botão; último plano = primeiro (loop).

## Checklist
- [x] Gancho funciona sem som (fila de formigas + "NUNCA COMEM")
- [x] Revelações a cada ≤15 s (fungo 14 s, escala 22 s, profissões 29 s, defesa 36 s, antibiótico 44 s, virada 49 s) e virada no último terço
- [x] Nenhum plano >7,6 s; o mais longo (13) tem 3 beats internos
- [x] Nada copiado das referências (tema, personagens e cenas novos; só a arquitetura)
- [ ] Fatos checados (ver abaixo) — **pendente**
- [x] Cada cena tem função narrativa
- [ ] Conflito de estilo 3D × STYLE_GUIDE — **decisão do usuário**

## Fatos e fontes (checar antes de produzir)
- Saúvas (gênero *Atta*) cortam folhas para cultivar um fungo (*Leucoagaricus gongylophorus*) que alimenta a colônia — conhecimento consolidado em biologia.
- Colônias adultas com milhões de operárias e câmaras a vários metros de profundidade — confirmar ordem de grandeza (fontes Embrapa/literatura).
- Formigas pequenas "caronistas" defendendo contra moscas forídeas parasitas — confirmar.
- Bactérias (*Pseudonocardia*) no corpo das formigas produzem antibiótico contra o fungo parasita *Escovopsis* — confirmar.
- Agricultura das formigas há ~50–60 milhões de anos; agricultura humana há ~10–12 mil anos — confirmar números e arredondar na fala.
