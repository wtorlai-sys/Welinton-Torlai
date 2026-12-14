# Perfil de referência — @homosapienstv (TikTok)

> Investigação feita em 14/12/2026. **Leia a seção "Limitações" antes de usar qualquer número.**

## 1. Limitações da coleta (o que foi e o que NÃO foi verificado)

| Fonte | Resultado |
|---|---|
| `tiktok.com/@homosapienstv` (perfil, oEmbed) | **Bloqueado** pela rede desta sessão (DNS não resolve). Não foi possível abrir o perfil nem ver contagem de views. |
| Agregadores (urlebird, tokranks) | **Bloqueados** pela mesma razão. |
| Busca web (índice de títulos/snippets do TikTok) | **Funcionou.** Títulos, legendas e alguns números de curtidas/comentários aparecem nos snippets. |
| IDs dos vídeos | **Verificado.** O ID do TikTok carrega o timestamp de publicação (`id >> 32` = segundos Unix). As datas abaixo foram calculadas assim. |
| 3 vídeos enviados pelo usuário | **Fonte primária.** Analisados quadro a quadro, com transcrição e medição de cortes (ver `analise_video_0X.md`). |

Consequência: **não há dados confiáveis de visualização por vídeo**. Os números de curtidas abaixo vêm de snippets de busca (data de captura desconhecida). Seguidores: um snippet diz ~1,6 mi seguidores / 32,1 mi curtidas; o título de uma página do tokranks diz 4,9 mi seguidores. São capturas de datas diferentes — **não usar como fato**.

Para refazer esta investigação com acesso real, ver `workflows/engenharia_reversa.md` §1 (o que pedir ao usuário: liberar `www.tiktok.com` na rede do ambiente ou mandar prints/exports).

## 2. Identidade do perfil (verificado)
- Handle: `@homosapienstv`. Nome exibido nos snippets: "homosapiens" / "homosapiensoficial".
- Idioma: **espanhol** (público hispano-americano). A marca d'água nos vídeos é **"SAPIENS"** (texto branco translúcido logo abaixo da legenda).
- Hashtags fixas nas legendas: `#sabiasque #homosapienstv` (às vezes `#viral`, `#curiosidades`).
- Padrão de legenda do post: **a pergunta do gancho + 1–2 emojis de choque** (😳, 😱, 🤕, 💀) + hashtags.

## 3. Linha do tempo (datas pelo ID) — evidência de pivô de formato

| Data | ID | Título (snippet) | Dado público no snippet |
|---|---|---|---|
| 2021-12-20 | 7043938288020835590 | "Así es el hombre extraterrestre 😵" | — |
| 2022-02-23 | 7068049631791303942 | "Conoce la hidrofobia, miedo al agua 😨💦" | — |
| 2022-03-29 | 7080658414388530438 | "De esta forma puedes quitar la cinta de un papel sin romperlo!" | — |
| 2022-05-21 | 7100329391145749765 | "El traje de Spiderman más realista creado por un fan 🕷️😲" | — |
| 2022-08-30 | 7137811624555056390 | "Tiburón se acerca a marinos en el agua 🦈😰" | — |
| 2022-10-24 | 7158221889452739845 | "Si lo sacas te lo quedas 🤑 #concurso" | — |
| 2022-11-04 | 7162303810298268933 | "Tienes este agujero en la oreja? 😳" | ~16,4 mil curtidas / 1.004 coment. |
| 2023-01-12 | 7187907263267441925 | "Pasta de dientes radiactiva 😳🪥" | — |
| 2024-08-08 | 7400594559773789445 | "30 segundos en un microondas? Te explicamos que pasaría 😳" | ~467,9 mil curtidas / 2.933 coment. |
| 2024-08-15 | 7403400903165988102 | "Cómo quitarse las espinas de un erizo de mar" | — |
| 2024-08-21 | 7405433763557068037 | "Como quitar una grapa de tu dedo?" | — |
| 2024-09-19 | 7416180336670919941 | "Qué pasa si te echas Kola en tu ojo? 😳💀" | ~619,2 mil curtidas / 2.811 coment. |
| 2025-10-28 | 7566421065673493767 | "Que perro tiene la mordedura más fuerte del mundo? 🤔🐕" | ~507,6 mil curtidas |
| 2025-11-12 | 7571638272573590791 | "¿Qué pelota podría ROMPERTE la cabeza? 🤕😳" | — |
| 2025-12-15 | 7584210070683028743 | "Impacto de la Fuerza G en el Cuerpo Humano" | — |
| 2025-12-17 | 7584959996689911058 | "¿Qué tan Fuerte MUERDE un cocodrilo? 😳" | — |
| 2026-01-20 | 7597558499379350802 | "¿Qué pasa si nadas en el Río del Congo? 😳😳" | ~2,3 mi curtidas / 5.509 coment. |
| 2026-03-10 | 7615777432053812488 | "¿Qué pasa si PAGAS para que te congelen al morir? 😳🥶" | ~350,7 mil curtidas / 494 coment. |
| 2026-03-14 | 7617251714969750791 | "¿Qué pasa si SOLO le das Carne Cruda a tu Perro? 🐶" | ~2,1 mi curtidas |
| 2026-03-19 | 7619120159659281685 | "¿Qué usaba la gente ANTES del primer Jabón? 🧼😳" | — |
| 2026-10-09 | 7694819474406477064 | **Vídeo 03** — operação de olho a laser | (enviado pelo usuário) |
| 2026-12-07 | 7716348529169534228 | **Vídeo 01** — "¿Que pasa cuando un piercing empieza a ser tragado por la piel? 😳" | (enviado pelo usuário) |
| 2026-12-11 | 7718198806952561926 | **Vídeo 02** — tampão de cera / inseto no ouvido | (enviado pelo usuário) |

Outros títulos vistos sem ID confiável: "¿Qué pasa si pisas un clavo?", "Qué pasa si te cae una gota de aceite en el ojo?", "¿Qué pasa si comes carne cruda todos los días?", picada de abelha no olho, "¿Cuál es el líquido más caro del cuerpo humano?", "mancha blanca en tu OJO", "¿Qué es ese agujero que tienes en el ojo?", "Así quitan las minas perdidas en la tierra", "¿Cómo se hace el pigmento rojo de los alimentos?", "¿Cómo se forman los huevos de una gallina?".

**Leitura (hipótese, não causalidade):** até 2023 o perfil era um "agregador de curiosidades" genérico (cosplay, animais, desafios). A partir de 2024 aparece o formato pergunta + explicação ("¿Qué pasa si…?", "¿Cómo quitar…?"), e em 2025–2026 o formato fica consistente. Os maiores números de curtidas visíveis estão em títulos de **pergunta com consequência no corpo** (Rio Congo, carne crua, Kola no olho, mordida). Não dá para afirmar que o formato *causou* o alcance — só que ele domina o período com os maiores números visíveis.

## 4. Respostas às 12 perguntas da investigação

| # | Pergunta | O que se observa (evidência) |
|---|---|---|
| 1 | Assuntos mais frequentes | Corpo humano sob agressão (olho, ouvido, pele, dedo), procedimentos médicos, animais perigosos/força de mordida, física aplicada ao corpo (força G, pelota), "e se você fizer X". |
| 2 | Temas que mais provocam curiosidade | Algo **dentro** do corpo que não deveria estar lá (inseto, farpa, piercing, cera); o que um médico faz "por trás da cortina"; consequências de um ato cotidiano levado ao extremo. |
| 3 | Tipos de pergunta | (a) "¿Qué pasa si/cuando…?" — consequência; (b) "¿Cómo quitan/es…?" — procedimento; (c) "¿Qué tan fuerte…?" / "¿Cuál es el más…?" — ranking/medida; (d) "¿Qué usaba la gente antes de…?" — história. Palavra-chave em CAIXA ALTA no título ("PAGAS", "SOLO", "ROMPERTE"). |
| 4 | Como começam | Nos 3 vídeos: a pergunta é a 1ª frase (2,6–3,4 s) e **o 1º quadro já mostra o problema/procedimento em andamento**, nunca uma introdução. |
| 5 | Como a narração é construída | Voz masculina (F0 mediano ≈ 131 Hz nos 3), tom documental calmo, ~172–180 palavras/min, ~185 palavras por vídeo, frases curtas encadeadas por conectores de sequência ("Primero… Después… Luego… Entonces… Cuando termina…"). |
| 6 | Como a informação é apresentada | Cronologia do processo, um passo por frase, com 1 objeto/ferramenta novo por passo. Termos técnicos traduzidos por metáfora ("una especie de tapita"). |
| 7 | Como a animação acompanha | Literalmente: o substantivo dito aparece no quadro (gotas → frasco pingando; láser → feixe; células de defensa → esferas brancas). |
| 8 | Transições | **Corte seco** em todos os casos medidos. Variedade vem de troca de escala (macro externo ↔ corte anatômico ↔ POV interno). |
| 9 | Efeitos sonoros | Não foi possível isolar SFX com segurança. Há leito sonoro contínuo: nas pausas da fala o nível fica ~−28 dBFS contra ~−24 dBFS de média da fala (sem silêncio abaixo de −40 dB em nenhum vídeo). Loudness integrado ≈ −21 LUFS nos 3. |
| 10 | Como terminam | Última frase = ressalva ou tranquilização ("dejarla ahí… más difícil"; "más segura de lo que imaginamos"; "limpian cualquier herida"). O vídeo termina 0–0,6 s depois da última palavra: **corte seco, sem despedida** (favorece replay/loop). |
| 11 | CTAs | **Nenhuma CTA falada ou escrita na tela** nos 3 vídeos. A "CTA" fica na legenda do post (pergunta + emoji + hashtags). |
| 12 | Visual recorrente | Fundo infinito **azul-céu em gradiente**, órgão/parte do corpo isolado em macro, render 3D estilizado-realista brilhante (não é low poly), cortes anatômicos de livro didático, instrumentos metálicos espelhados, legenda branca com contorno preto palavra a palavra a ~70% da altura, marca "SAPIENS". |

## 5. Oportunidades para a operação Homo Sapiens (Brasil / Facebook)
- **Séries possíveis:** "Como os médicos tiram…" (corpo estranho), "O que acontece se…" (ato cotidiano extremo), "Por dentro de…" (procedimento visto de dentro), "Bicho vs corpo" (picadas, mordidas, parasitas), "Antes de existir…" (história dos objetos), "Quanto aguenta…" (limites do corpo: calor, frio, pressão, força G).
- **Adaptação BR:** temas com vivência brasileira — pesca (anzol), praia (água-viva, ouriço), interior (carrapato, bicho-de-pé, escorpião), calor extremo, dengue, comida de rua, cirurgias comuns no SUS (catarata, vesícula, pedra no rim).
- **Pouco explorado pelo perfil (observado nos títulos):** procedimentos odontológicos, transformações em tempo-lapso (cicatrização, osso consolidando), "objetos por dentro" (como funciona uma panela de pressão, um airbag), comparações de escala com personagem inteiro.
- **Diferencial nosso (v2):** mesmo visual de gênero (macro clínico 3D), mas com **consistência rígida do paciente entre planos**, **mergulhos animados** entre escalas, cartões de dado e paleta própria (verde-água em vez de azul-céu). A v1 (low poly com personagens) foi aposentada em 14/12/2026 por decisão do usuário.

## 6. Fontes
- Snippets de busca dos posts listados acima (URLs no formato `https://www.tiktok.com/@homosapienstv/video/<ID>`).
- Página-perfil indexada: `https://www.tiktok.com/@homosapienstv`.
- tokranks (`https://tokranks.com/es/creator/homosapienstv`) — só o título da página foi visto via busca.
