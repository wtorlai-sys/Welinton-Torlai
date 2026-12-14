# Guia de consistência visual — Homo Sapiens (Low poly de estúdio)

> Vale para **todo** vídeo da operação. Se uma cena não cabe aqui, mude a cena, não o guia.
> Se o vídeo for produzido **dentro deste repositório Remotion**, note que o `STYLE_GUIDE.md` do repo é do formato "E se…?" (personagem 2D). Ele **não** se aplica a episódios Homo Sapiens; antes de escrever código de cena, confirme com o usuário onde o episódio vai morar (ex.: `src/homo-sapiens/`) e que este guia é a fonte da verdade dele.

## 1. Modelagem
| Item | Regra |
|---|---|
| Estilo | Low poly facetado, `flat shading`, faces visíveis. Bevel de 1–2 segmentos só nas arestas de silhueta. |
| Densidade | Personagem 1.500–4.000 tris; props 50–800 tris; órgãos/macro 800–3.000 tris. Mesma densidade em tudo do mesmo vídeo. |
| Orgânico vs duro | Orgânico (pele, órgãos) = facetas irregulares grandes; duro (metal, plástico) = facetas regulares e arestas retas. |
| Proibido | Subdivisão suave (vira outro estilo), texturas fotográficas, normal map de poros, mistura de low poly com asset realista. |

## 2. Materiais e texturas
- **Cor chapada por face** + leve variação de valor (±4%) entre faces vizinhas (vertex color ou noise de baixa frequência). Nada de tiling.
- Pele: roughness 0,7, sem specular forte; **SSS falso** com rim-light quente.
- Metal (instrumentos): roughness 0,25, metalness 1, reflete o estúdio — é o único material brilhante.
- Fluidos (água, pus, veneno, sangue): low poly **translúcido** (transmission 0,6) com facetas; sangue sempre estilizado (vermelho-vinho, nunca gore).
- Interior anatômico: camadas como fatias facetadas — epiderme `#F4B6A0`, derme `#E98C7A`, gordura `#F6D36B`, músculo `#C8524A`, veia `#4F7BD9`, artéria `#D9443A`, nervo `#F2E6A0`.

## 3. Paleta
| Uso | Cor |
|---|---|
| Estúdio infinito (topo → base) | `#7FD3C7` → `#E9F6F1` |
| Mundo — céu | `#8FD0E8` → `#F3EEDF` |
| Mundo — vegetação | `#5FAF5A` / `#9CCB5C` |
| Mundo — chão/terra | `#D8B98A` / asfalto `#59606B` |
| Pele (elenco) | ver fichas; sempre 2 tons (luz/sombra) |
| **Foco (coral)** | `#FF5A3C` — **um** elemento por plano, o que a narração nomeia |
| Ameaça secundária | roxo `#7A4FD1` (veneno, bactéria). O coral **segue o foco da frase**: se o foco do plano é a ameaça, ela é roxa e nada fica coral; se o foco é um objeto, ele é coral e a ameaça some ou fica neutra. Nunca dois focos no mesmo plano. |
| Defesa do corpo | branco quente `#FFF6E8` (células de defesa como icosaedros) |
| Cartões de texto | fundo `#1E2A33` 90%, texto branco, número em coral |

## 4. Iluminação (preset "Estúdio HS")
- **Key** quente `#FFE9CF`, 45° lateral, 35° de elevação, sombra suave (raio 3–4).
- **Fill** céu frio `#CFEFFF` a 35% da key.
- **Rim** quente atrás do assunto (separa do fundo) — obrigatório em personagens e na parte do corpo em macro.
- **AO** ligado; sombra de contato sob tudo que toca o chão.
- Interior do corpo: key vem "de dentro" (luz rosada suave) + rim azul-frio, fog rosado leve para profundidade.
- Bloom só em emissivos (laser, luz de otoscópio, faísca). Nunca na pele ou no texto.
- Color grade final: contraste +10, saturação +8, sombras levemente azuis.

## 5. Câmera
| Plano | Uso | Valores |
|---|---|---|
| Mundo aberto | Situação, personagem agindo | Altura 1,4 m, FOV 50°, personagem a 4–6 m |
| Médio | Gesto, reação | Altura do peito, FOV 45°, personagem a 2–3 m |
| Macro | Parte do corpo, ferramenta | FOV 35°, DOF leve (f/4 equivalente), assunto ocupa 50–70% |
| Interior/corte | Mecanismo | Ortográfica ou FOV 30°, corte em fatia de frente |
| POV interno | "Dentro" de canal/vaso | FOV 70°, luz na ponta da ferramenta |
- **Câmera nunca parada > 1 s**: push-in 5–10%/2 s, órbita ≤ 15°, travelling lateral lento. Shake 6–8 quadros em impacto.
- **Transição-mergulho** (assinatura): push-in que atravessa a superfície; as facetas da pele se abrem como pétalas (10–15 quadros). Máx. 2× por vídeo. Fora isso, **corte seco**.
- Ferramentas e mãos de profissionais entram pela **direita ou por baixo** do quadro (leitura consistente).

## 6. Proporções
- Personagem adulto: 1,75 m em cena, **5 cabeças** de altura; mãos 1,3× o tamanho realista (legibilidade de gesto).
- Quando a parte do corpo aparece em macro, ela é **a do personagem do vídeo** (mesmo tom de pele, mesmo acessório) — nunca uma orelha/mão genérica.
- Objetos-chave (anzol, ferrão, farpa) podem ser 1,5–2× maiores que o real nos planos macro, mas **sempre o mesmo fator** no vídeo inteiro.

## 7. Cenários
- Cenário de mundo com 3 camadas de profundidade (frente, meio, fundo) e fog atmosférico.
- No máximo **2 cenários de mundo + estúdio + interior** por vídeo.
- Todo cenário tem 1 elemento que conta a situação sozinho (placa "Pesqueiro", caixa de isca, colmeia).

## 8. Continuidade entre cenas (checar a cada plano)
1. Personagem com a mesma roupa, cabelo, acessório e tom de pele (ficha).
2. Mesmo lado da lesão (ex.: anzol no **indicador direito**, sempre).
3. Estado da lesão progride, nunca regride sem motivo (vermelhidão aumenta → diminui após tratamento).
4. Mesmo preset de luz por bloco; mudança de luz só com mudança de lugar.
5. Mesma escala do objeto-chave.
6. Eixo de câmera respeitado nos contraplanos (regra dos 180°).

## 9. Legendas
- Palavra a palavra (1–3 palavras), sincronizadas com timestamps da narração.
- Fonte heavy arredondada (Nunito Black / Montserrat Black), branco, contorno `#1E2A33` 8 px, sombra 4 px; palavra-foco em **coral**.
- Altura padrão 68%; subir para 30% quando a ação estiver embaixo. Nunca cobrir rosto, lesão ou ferramenta.
- Sem marca d'água grande. Assinatura discreta "HS" opcional no canto superior esquerdo, 40% de opacidade, fora da área de UI.

## 10. Linguagens visuais especiais
- **Simulação hipotética** (o que *poderia* acontecer, sintomas, erro comum): cópia "fantasma" do personagem/objeto em translúcido 50% com contorno claro, ao lado do real. Nunca mostrar o hipotético como se fosse real.
- **Rebobinar** (voltar a ação para mostrar a alternativa): desfoque direcional + SFX de rewind, máx. 1× por vídeo.
- **Cartão de dado**: bloco low poly escuro `#1E2A33` com número coral; aparece com "pop" de 6 quadros; máx. 1 número por cartão.
- **Rima didática**: quando a ponte liga dois casos pelo mesmo mecanismo, repetir o mesmo enquadramento e a mesma linguagem visual nos dois mecanismos (ex.: farpa do anzol × farpa do ferrão).
