# Fichas visuais — paciente, profissional, instrumentos e ambientes

> **v2 (14/12/2026):** estilo "Macro Clínico HS" (ver `guia_consistencia_visual.md`). O protagonista é a **parte do corpo**; não há elenco de corpo inteiro.
> Antes de produzir qualquer cena, preencha a **ficha do episódio** e cole os blocos abaixo, literalmente, em todos os prompts.

## Bloco de estilo (início de TODO prompt de geração)
```
STYLE: stylized semi-realistic 3D medical illustration, clean smooth surfaces, soft subsurface
scattering skin with subtle pores, glossy mirror-steel instruments, soft large studio key light
from upper left, cool fill, warm rim light, soft shadows, shallow depth of field, seamless
infinite studio background gradient teal-mint (#8EDBD0) to ice-blue (#EAF7FA) brighter in the
center, vertical 9:16, subject in center column, clean and satisfying, no gore, no text, no watermark
```

## Ficha 1: PACIENTE (uma por episódio, obrigatória)
| Campo | Exemplo | Por quê |
|---|---|---|
| Parte do corpo protagonista | dedão do pé direito | Âncora de todos os macros |
| Sexo / faixa etária | homem, ~35 anos | Formato e textura da pele |
| Tom de pele | pardo médio `#C68A62` (luz) / `#9E6A48` (sombra) | Igual em todos os planos |
| Traços fixos | unha larga e curta, pele do pé seca nas bordas | Evita o modelo "mudar" de plano para plano |
| Acessórios | nenhum / brinco / aliança... | Continuidade |
| Lado e ponto exato | **lado de dentro** da unha (lado do outro dedo) | Erro clássico de continuidade |
| Expressão (quando aparecer o rosto) | contida: piscar, franzir, alívio | Tom sério e didático |
| Bloco de prompt | `PATIENT: adult man about 35, medium-tan skin #C68A62, RIGHT big toe, short wide toenail, ingrown on the inner edge` | Copiar igual em todos os prompts |

## Ficha 2: PROFISSIONAL (fixa da operação)
- Só **mãos e punhos**: luvas de nitrilo azul `#5B8DEF`, punho de jaleco branco `#F5F5F2`. Sem rosto, sem aliança, sem relógio.
- Gestos calmos e precisos; entram sempre pela **direita** ou por **baixo**.
- Bloco: `DOCTOR HANDS: steady hands in matte blue nitrile gloves (#5B8DEF), white lab-coat cuffs, entering from the right`

## Ficha 3: KIT DE INSTRUMENTOS (reutilizar o mesmo modelo em todos os vídeos)
| Instrumento | Aparência |
|---|---|
| Seringa | Corpo translúcido, graduação preta legível, êmbolo cinza, agulha fina |
| Pinça | Aço espelhado, pontas finas, serrilhado sutil |
| Bisturi | Cabo de aço com textura, lâmina curva n.º 15 |
| Otoscópio/endoscópio | Ponta cônica cinza-grafite com anel de luz branca |
| Aspirador | Cânula de aço fina, ponta arredondada |
| Cotonete | Haste de madeira clara, algodão branco |
| Frasco conta-gotas | Plástico branco-leitoso, tampa branca |

## Ficha 4: FIGURANTES DO INTERIOR
- Células de defesa: esferas branco-perolado `#F7F3EC` com superfície rugosa ("pipoca"), movem-se em enxame.
- Bactérias: bastonetes verde-oliva `#7FA650` (ou roxos, um tipo por vídeo).
- Corpos estranhos (farpa, espinha, pedra): textura realista simplificada, sempre na escala da ficha do episódio.

## Fauna (quando um bicho entra no corpo)
| Bicho | Ficha |
|---|---|
| Inseto genérico | Quitina marrom brilhante, patas finas articuladas, proporções corretas, sem rosto. Tamanho fixo na ficha do episódio |
| Abelha-melífera | Pelos curtos ocre/marrom, asas translúcidas com nervuras, ferrão serrilhado visível em macro |

## Ambientes (escalas)
| Ambiente | Ficha |
|---|---|
| **Estúdio HS** | Infinito verde-água → azul-gelo, sem horizonte, sombra de contato suave |
| **POV interno** | Túnel de mucosa, cone de luz do instrumento, vinheta escura |
| **Corte anatômico** | Fatia frontal com as cores de livro do guia §2, sobre o fundo do estúdio |
| **Diagrama** | Corte + elementos emissivos (raios de luz, setas de fluxo animadas) |

## Ficha de episódio (preencher para cada vídeo)
```
EPISÓDIO: ___
PACIENTE: (bloco completo da Ficha 1)
Lado/ponto exato: ___
Objeto-chave: ___   escala nos macros: ___x   (igual em todos os planos)
Instrumentos usados: ___ (do kit)
Escalas usadas: contexto / macro / POV / corte / diagrama
Estado da lesão por bloco: ___ → ___ → ___
Narração: profissional referido como "o médico", "a médica" ou "o profissional" (combinar com as mãos/ficha)
```
