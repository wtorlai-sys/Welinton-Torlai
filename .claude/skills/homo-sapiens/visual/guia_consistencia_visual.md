# Guia de consistência visual — Homo Sapiens ("Macro Clínico HS")

> **v2, 14/12/2026:** por decisão do usuário, o visual fica **próximo das referências**: 3D estilizado-realista de partes do corpo em macro. A v1 (low poly com personagens de corpo inteiro) foi aposentada.
> Vale para **todo** vídeo da operação. Se uma cena não cabe aqui, mude a cena, não o guia.
> Se o vídeo for produzido **dentro deste repositório Remotion**, lembre que o `STYLE_GUIDE.md` do repo é do formato "E se…?" e **não** vale para Homo Sapiens. Combine pasta e guia com o usuário antes de escrever código de cena.

## 0. O que herdamos das referências e o que é nosso
| Herdado (linguagem do gênero) | Nosso (para não copiar a identidade deles) |
|---|---|
| Parte do corpo isolada em macro, num estúdio infinito | Fundo **verde-água → azul-gelo** (eles usam azul-céu) |
| Três escalas: exterior, POV interno, corte anatômico | **Mergulho** animado da câmera entre escalas (eles só cortam) |
| Pele lisa com SSS, metal espelhado, cortes de livro didático | **Consistência rígida** do modelo entre planos (nas referências, objetos mudam de tamanho) |
| Instrumentos entrando pela lateral | **Cartões de dado** com números e **rima visual** no final |
| Legenda palavra a palavra | Legenda com **palavra-foco em coral**; sem marca d'água grande |

## 1. Estilo de render
- **3D estilizado-realista** ("ilustração médica premium"): superfícies limpas e levemente brilhantes, formas simplificadas, sem sujeira nem ruído fotográfico.
- Pele com **subsurface scattering**, poros e linhas finas sutis, penugem só em close extremo. Nunca textura de foto real.
- Proporções anatômicas corretas, levemente "limpas" (sem rugas fortes, manchas ou pelos em excesso).
- **Sem gore:** sangue mínimo e estilizado (vermelho-vinho, pouco volume); pus/cera/secreções com aparência "satisfatória" (translúcidas e brilhantes), nunca repulsivas por excesso.
- Proibido: low poly, cartoon chapado, anime, fotografia real, hiper-realismo de cirurgia real.

## 2. Materiais
| Material | Regra |
|---|---|
| Pele | SSS quente, roughness 0,45–0,55, especular suave; inflamação = rosa-avermelhado difuso (não mancha dura) |
| Metal (instrumentos) | Aço espelhado, roughness 0,15–0,25, reflete o estúdio; bordas com brilho fino |
| Plástico médico | Translúcido (seringas, ponteiras), refração leve, graduação legível |
| Luvas | Nitrilo azul `#5B8DEF`, fosco |
| Fluidos | Água: transparente com cáusticas; secreções: amarelo-âmbar translúcido; colírio/soro: transparente com brilho |
| Interior (POV) | Mucosa rosa-avermelhada úmida, brilho especular, pelos finos onde houver (canal do ouvido, nariz) |
| Corte anatômico | Cores de livro: epiderme `#F4B6A0`, derme `#E98C7A`, gordura `#F6D36B` em glóbulos, músculo `#C8524A`, artéria `#D9443A`, veia `#4F7BD9`, nervo `#F2E6A0`, osso esponjoso `#EAD9B8` |

## 3. Paleta
| Uso | Cor |
|---|---|
| **Estúdio infinito** (topo → base, claro no centro) | `#8EDBD0` → `#EAF7FA` |
| Pele (padrão; ver ficha do episódio) | 2 tons: luz/sombra, com SSS |
| Células de defesa | branco-perolado `#F7F3EC` |
| Bactérias/ameaça | verde-oliva `#7FA650` ou roxo `#7A4FD1` (um por vídeo) |
| Laser/luz de instrumento | ciano `#7FE7FF` ou verde `#6CFF8C` (emissivo, com bloom) |
| **Coral** `#FF5A3C` | **Só** na palavra-foco da legenda e nos números dos cartões de dado. Nunca pintar objetos de coral (no realismo fica falso) |
| Cartões de dado | fundo `#1E2A33` 90%, texto branco, número coral |

## 4. Iluminação ("Estúdio HS")
- **Key** suave e grande, branco-quente `#FFF1E0`, de cima à esquerda (45°/40°).
- **Fill** frio `#DFF6FF` a ~40% da key.
- **Rim** quente atrás do assunto (separa do fundo): obrigatório.
- Sombras macias, sem sombra dura; AO sutil.
- **Interior/POV:** a luz vem **da ponta do instrumento** (otoscópio, endoscópio): cone de luz, vinheta escura nas bordas.
- **Corte anatômico:** luz frontal uniforme e fundo do estúdio atrás da fatia.
- Bloom só em emissivos (laser, ponta de luz). Grade final: contraste +8, saturação +6.

## 5. Câmera e escalas
| Escala | Uso | Valores |
|---|---|---|
| **Contexto** | Mostrar de quem é a parte do corpo (perfil da cabeça, mão inteira, pé) | Lente 50 mm, assunto ocupa 60% |
| **Macro exterior** | O problema e as ferramentas trabalhando | 85–100 mm, DOF raso, assunto ocupa 50–70% |
| **POV interno** | "Entrar" no canal, na garganta, no olho | 18–24 mm, luz do instrumento |
| **Corte anatômico** | Mecanismo (camadas, órgãos) | 50 mm ou ortográfica, corte de frente |
| **Diagrama** | O "porquê" (raios de luz, fluxo) | Corte + elementos emissivos |
- **Câmera nunca parada > 1 s:** push-in 5–10% em 2 s, órbita ≤ 15°, travelling lento acompanhando o gesto. Shake de 4–6 quadros só em impacto ou ruptura.
- **Plano contínuo longo** (até 8 s) é permitido quando acompanha um gesto delicado (ex.: levantar, deslizar, enrolar).
- Ferramentas e mãos do profissional entram **pela direita ou por baixo**.
- **Mergulho** (assinatura): push-in que entra pelo orifício ou atravessa a pele e chega ao POV/corte (12–18 quadros). No máximo 2× por vídeo; o resto é corte seco.

## 6. Pessoas
- **Nada de personagem de corpo inteiro como protagonista.** O protagonista é a parte do corpo.
- Pessoa aparece em **contexto** (perfil da cabeça, rosto parcial, mão, pé) com expressão contida: piscar, franzir, alívio.
- Cada vídeo tem **um paciente fixo** (ficha do episódio): a mesma orelha, mão ou olho em todos os planos (formato, tom de pele, acessórios, lado do corpo).
- Profissional = mãos com luva azul + punho do jaleco. Sem rosto.

## 7. Composição 9:16
- Assunto na coluna central; o objeto-foco no terço médio.
- Nada essencial nos 14% de cima, 20% de baixo e 10% da direita (área segura do Facebook).
- Fundo sempre limpo; no máximo 3 elementos no quadro (parte do corpo, ferramenta, mão).

## 8. Continuidade (checar a cada plano)
1. Mesmo paciente: formato da orelha/dedo/olho, tom de pele, acessório, lado.
2. Mesmo objeto-chave com **a mesma escala** em todos os macros (anotar o fator na ficha).
3. O estado da lesão progride (vermelhidão ↑ até o tratamento, ↓ depois) e nunca regride sem motivo.
4. Mesmo preset de luz por escala.
5. Ferramentas iguais entre planos (mesma pinça, mesma seringa).
6. Regra dos 180° nos contraplanos.

## 9. Legendas
- Palavra a palavra (1–3 palavras), sincronizadas com os timestamps da narração.
- Fonte heavy arredondada (Nunito Black / Montserrat Black), branca, contorno `#1E2A33` de 8 px, sombra de 4 px; **palavra-foco em coral**.
- Altura padrão 62–68%; subir para 30% se a ação estiver embaixo. Nunca cobrir a lesão ou a ferramenta.
- Assinatura "HS" discreta (40% de opacidade) no canto superior esquerdo, fora da área de UI. Não imitar a marca d'água central das referências.

## 10. Linguagens visuais especiais
- **Simulação hipotética** (o erro comum, o que poderia acontecer): versão "fantasma" translúcida (50%) do objeto ou da ação, sobreposta ao real; nunca apresentar o hipotético como real.
- **Rebobinar:** desfoque direcional + SFX de rewind, no máximo 1× por vídeo.
- **Cartão de dado:** bloco escuro com número coral; entra com "pop" de 6 quadros; 1 número por cartão.
- **Rima didática:** quando a ponte liga dois casos pelo mesmo mecanismo, repita o enquadramento do primeiro mecanismo no segundo.
- **Rima final:** o último plano repete o enquadramento do primeiro, já resolvido.
