# Projeto I007 — "Não é a parede que segura esse prédio"

## Ficha
| Campo | Valor |
|---|---|
| Ideia | I007 (`suggested-ideas.md`, relatório `idea-reports/2026-12-21b.md`) |
| Arquitetura | S1 Resultado → desmontar → reconstruir (V01) + objeção no último terço (V01) + fecho de segurança |
| Técnicas herdadas | resultado no frame 0 (V01, V03) · "Olha só" como sinalizador (V01) · rótulos com cor semântica (todos) · nome técnico revelado com título (V01 "Poço de Luz") · pergunta retórica + resposta seca "Não." (V01 "Sim.") · revelação "por dentro" no meio (bio do perfil) · último plano = primeiro (V01) |
| Duração alvo | ~62 s · 171 palavras a ~180 ppm (narração final pode esticar para 64–66 s com as pausas marcadas) |
| Formato | 1080×1920 · 30 fps · H.264 |
| Estilo | 3D low-poly: prédio residencial de 4 andares, concreto cinza, tijolo cerâmico laranja, aço avermelhado. **Se renderizar neste repo:** o `STYLE_GUIDE.md` pede personagem 2D em cenário 3D. Aqui o único humano é o figurante da cena 13 — decidir se vai ser 2D (STYLE_GUIDE) ou 3D low-poly |

## Conceito
O espectador acha que as paredes seguram a casa. Mostramos o prédio de pé sem nenhuma parede, revelamos o caminho do peso
(laje → viga → pilar → sapata → chão) e o segredo do aço dentro do concreto. Na virada, desmontamos a conclusão perigosa: existem
prédios em que a parede **é** a estrutura, e por fora não dá para saber. O fecho manda chamar um engenheiro, o que é útil, responsável
e bom para comentários.

## Gancho
Frame 0: prédio residencial pronto ao sol do fim da tarde, aéreo 3/4 (mesmo enquadramento do fim). Legenda "NÃO" já no frame 0.
Entre 2,9 e 6,8 s as paredes de tijolo ficam translúcidas e somem uma a uma. Sobra o esqueleto cinza de pé, com um vaso de planta
ainda na sacada (gag).
`[HIP]` Uma afirmação que contraria o senso comum + uma imagem "impossível" no 1º segundo.

## Narração final (para TTS)
`**negrito**` = palavra destacada · `/` micro-pausa · `//` pausa ~0,4 s · `[tom]`
```
Não é a **parede** que segura esse prédio. //
Olha só: / dá pra tirar **todas**… / e ele continua de **pé**.
Quem segura é o **esqueleto**.
Todo o peso começa lá em cima, na **laje**.
A laje empurra o peso pras **vigas**.
As vigas passam pros **pilares**.
Os pilares descem tudo até a fundação, / a **sapata**, / que espalha o peso no **chão**. //
E por dentro desse concreto tem um **segredo**: / **aço**.
O concreto aguenta ser **esmagado**, / mas **racha** quando é esticado.
Quando a viga entorta, / a parte de **baixo** estica.
Por isso as barras de aço ficam justamente **embaixo**. //
Então pra que serve a parede?
Pra **fechar**. Ela separa os cômodos, segura o vento e o barulho. / Não o prédio. //
[tom: dúvida] Então eu posso derrubar **qualquer** parede? //
[seco] **Não.**
Em muitas casas e prédios, a parede é a própria estrutura. / Se chama **alvenaria estrutural**.
Tira uma dessas… / e tudo pode vir **abaixo**. //
Por fora, as duas parecem **iguais**.
Por isso, antes de quebrar qualquer parede, / chama um **engenheiro**.
Você já reformou alguma casa? **Comenta** aqui.
```
Voz calma e segura, 175–185 ppm (padrão A8). Única pausa longa (~0,6 s): antes do "Não." (eco da pausa de 0,88 s antes da objeção do V01).

## Mapa narrativo
| Bloco | Tempo | Função | Lacuna |
|---|---|---|---|
| 1 | 0–8,8 | GANCHO + imagem impossível | abre: "então quem segura?" |
| 2 | 8,8–22,0 | REVELAÇÃO: caminho do peso | fecha a 1ª |
| 3 | 22,0–35,3 | "POR DENTRO": aço no concreto | mini-lacuna "segredo" aberta e fechada em 13 s |
| 4 | 35,3–42,8 | Pra que serve a parede | fecha a crença inicial |
| 5 | 42,8–53,8 | OBJEÇÃO + VIRADA (alvenaria estrutural) | reabre a tensão aos 69% |
| 6 | 53,8–59,7 | FECHO responsável | resolve |
| 7 | 59,7–62,2 | CTA + loop visual | abre comentários |

## Storyboard
| # | Tempo | Dur | Narração | Visual | Câmera | Animação / VFX | Texto/rótulo | SFX | Transição |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0,0–2,9 | 2,9 | "Não é a parede que segura esse prédio." | Prédio de 4 andares pronto: tijolo rebocado bege, janelas, sacadas com plantas; rua e árvores low-poly; sol baixo e sombras longas | Aéreo 3/4 a ~25 m, órbita lenta de 8° | Leve balanço das árvores | Legenda palavra a palavra, **PAREDE** amarelo; pílula vermelha "PAREDE?" apontando a fachada | trilha entra; vento | — |
| 2 | 2,9–6,8 | 3,9 | "Olha só: dá pra tirar todas… e ele continua de pé." | As paredes ficam translúcidas e somem andar por andar, de cima para baixo; sobra o esqueleto cinza; **gag:** o vaso da sacada continua em cima da laje | Mesma órbita, push-in 6% | Dissolve das paredes em "tijolos voando para fora" (pop-out); poeira leve | Pílula verde "CONTINUA DE PÉ" em "pé" | whoosh ×4 (um por andar) + "tum" grave | Câmera contínua |
| 3 | 6,8–8,8 | 2,0 | "Quem segura é o esqueleto." | Esqueleto isolado em fundo levemente escurecido | Recuo rápido mostrando o prédio inteiro | Contorno amarelo pulsa nos pilares e vigas | Título amarelo grande "O ESQUELETO" | "plim" de revelação | Whip para cima |
| 4 | 8,8–12,0 | 3,2 | "Todo o peso começa lá em cima, na laje." | Topo do prédio: laje com caixa d'água, móveis e pessoas low-poly (peso visível) | Aéreo mais alto, tilt para baixo | Pesos (blocos "kg") caem sobre a laje; a laje acende em vermelho | Pílula azul "LAJE" | impactos leves | Contínua |
| 5 | 12,0–14,6 | 2,6 | "A laje empurra o peso pras vigas." | Corte de um andar: laje apoiada nas vigas | Médio, ângulo 3/4 de baixo | Setas vermelhas de carga correm da laje para as vigas | Pílula azul "VIGA" | fluxo/zumbido curto | Contínua (câmera desce) |
| 6 | 14,6–16,5 | 1,9 | "As vigas passam pros pilares." | Junção viga-pilar | Câmera desce acompanhando a seta | Setas viram fluxo descendo pelo pilar | Pílula azul "PILAR" | fluxo | Contínua |
| 7 | 16,5–22,0 | 5,5 | "Os pilares descem tudo até a fundação, a sapata, que espalha o peso no chão." | A câmera atravessa o piso e entra no solo em corte: sapata (bloco alargado) sob o pilar | Mergulho vertical no corte do terreno | O fluxo vermelho se espalha num leque sobre o solo ao chegar na sapata | Pílula azul "SAPATA" → verde "ESPALHA O PESO" | whoosh descendo + grave | Câmera contínua |
| 8 | 22,0–25,2 | 3,2 | "E por dentro desse concreto tem um segredo: aço." | Close de um pilar; o concreto fica transparente e aparece a armação de aço (barras + estribos) | Close, órbita de 20° | Raio-X: o concreto desaparece em varredura | Título amarelo "AÇO" em "aço" | "shhk" metálico | Corte seco |
| 9 | 25,2–28,8 | 3,6 | "O concreto aguenta ser esmagado, mas racha quando é esticado." | Dois cubos de concreto lado a lado: um prensado (aguenta), outro puxado (racha) | Médio frontal, estático | Prensa desce e o cubo resiste; garras puxam o outro e ele trinca | Pílula verde "ESMAGAR ✓" · vermelha "ESTICAR ✗" | prensa; craque | Corte seco |
| 10 | 28,8–32,1 | 3,3 | "Quando a viga entorta, a parte de baixo estica." | Viga isolada sob carga, deformação exagerada (em curva) | Lateral, nível da viga | Metade de cima comprime (azul), metade de baixo estica (vermelho) e trincas aparecem embaixo | Setas "ESTICA" embaixo | rangido | Contínua |
| 11 | 32,1–35,3 | 3,2 | "Por isso as barras de aço ficam justamente embaixo." | Mesma viga com raio-X: barras grossas embaixo; a viga volta a ficar reta e as trincas somem | Push-in lento | Barras acendem; trincas se fecham | Pílula verde "AÇO EMBAIXO" | "clic" satisfatório | Flash branco |
| 12 | 35,3–42,8 | 7,5 | "Então pra que serve a parede? Pra fechar. Ela separa os cômodos, segura o vento e o barulho. Não o prédio." | De volta ao esqueleto; as paredes voltam a se montar tijolo por tijolo entre os pilares (tempo-lapso); três beats: cômodos separados → vento batendo na fachada → ondas de som barradas | Três mini-planos de ~2,5 s (médio → externo → interno) | Tijolos encaixando; partículas de vento; ondas de som | Pílulas azuis "FECHAR", "VENTO", "BARULHO" | tijolos ploc-ploc; vento; abafado | Cortes secos |
| 13 | 42,8–45,7 | 2,9 | "Então eu posso derrubar qualquer parede? Não." | Interior de apartamento: morador low-poly com marreta diante de uma parede; ícone "?" | Médio ao nível do personagem | Em "Não.", a imagem congela e fica levemente dessaturada | Pílula vermelha "QUALQUER PAREDE?" → "NÃO" grande em vermelho | trilha corta (silêncio de 0,4 s) + impacto seco | Corte seco |
| 14 | 45,7–50,9 | 5,2 | "Em muitas casas e prédios, a parede é a própria estrutura. Se chama alvenaria estrutural." | Outro prédio sem pilares; as paredes de bloco ficam translúcidas e mostram aço e graute dentro dos furos dos blocos | Órbita 3/4 lenta | Setas de carga vermelhas descendo pelas próprias paredes | Título amarelo "ALVENARIA ESTRUTURAL" | "plim" grave | Corte seco |
| 15 | 50,9–53,8 | 2,9 | "Tira uma dessas… e tudo pode vir abaixo." | Simulação: uma parede some e trincas se espalham pela laje de cima; a estrutura afunda alguns centímetros e **congela** antes de cair (sem catástrofe explícita) | Close na trinca + shake curto de 8 frames | Trincas em rede; poeira | Pílula vermelha "PERIGO" | rachadura + rumble | Rebobinar (⏪ rápido, a parede volta) |
| 16 | 53,8–56,1 | 2,3 | "Por fora, as duas parecem iguais." | Os dois prédios lado a lado, rebocados e idênticos | Frontal, estático, simétrico | Sinal "=" entre eles (comparação do V02) | Pílula "?" sobre cada um | "tóim" | Corte seco |
| 17 | 56,1–59,7 | 3,6 | "Por isso, antes de quebrar qualquer parede, chama um engenheiro." | Engenheira low-poly com capacete e prancheta ao lado da parede; marreta pousada no chão | Médio | Ícone de capacete pop | Pílula verde "CHAMA UM ENGENHEIRO" | pop | Corte seco |
| 18 | 59,7–62,2 (+~1,5 s de respiro) | 2,5 | "Você já reformou alguma casa? Comenta aqui." | **Mesmo enquadramento do plano 1** (loop): prédio inteiro ao sol | Mesma órbita do início | Balão branco "COMENTA AQUI" + botão vermelho "+ SEGUIR" | — | pops ×2; trilha resolve | Fim seco (loop para o frame 0) |

## Narração gravada (2026-12-21)
- Arquivo: `public/audio/parede-nao-segura.mp3` (ElevenLabs, voz "David – Engaging", 59,32 s, mono 44,1 kHz).
- Legendas palavra a palavra: `public/timestamps/parede-nao-segura.json` (formato `[{text,start,end}]`, lido por
  `src/lib/timestamps.ts`). Texto do roteiro com tempos do faster-whisper (medium): 171/171 palavras, nenhuma divergência.
- Duração final do vídeo: **60,5 s = 1.815 frames**.
- A pausa antes do "Não." saiu com 0,38 s (o roteiro previa 0,6 s). Opcional: inserir 0,25 s de silêncio em 41,52 s na edição
  e deslocar os tempos seguintes.

### Storyboard nos tempos reais
| # | Início (s) | Fim (s) | Frames (30 fps) | Cena | Sincronia |
|---|---|---|---|---|---|
| 1 | 0.00 | 2.24 | 0–66 | Prédio pronto (gancho) | "Não" no frame 0 |
| 2 | 2.24 | 6.10 | 67–182 | Paredes somem andar por andar; esqueleto de pé + vaso na sacada | "todas" 2,98 · "pé" 5,12 |
| 3 | 6.10 | 8.04 | 183–240 | Título O ESQUELETO | "esqueleto" 7,2 |
| 4 | 8.04 | 10.82 | 241–324 | Laje recebe os pesos | "laje" 10,1 |
| 5 | 10.82 | 12.96 | 325–388 | Setas laje → vigas | "vigas" 12,2 |
| 6 | 12.96 | 14.94 | 389–447 | Setas vigas → pilares | "pilares" 14,0 |
| 7 | 14.94 | 19.74 | 448–591 | Mergulho até a sapata; leque no solo | "sapata" ~17,0 · "chão" 19,2 |
| 8 | 19.74 | 23.16 | 592–694 | Raio-X do pilar; título AÇO | "aço" 22,34 (pausa de 0,24 s antes) |
| 9 | 23.16 | 27.00 | 695–809 | Esmagar ✓ / esticar ✗ | "racha" ~25,2 |
| 10 | 27.00 | 29.46 | 810–883 | Viga entorta, trinca embaixo | "estica" ~29,0 |
| 11 | 29.46 | 32.92 | 884–987 | Aço embaixo; trincas fecham; flash | "embaixo" ~31,8 |
| 12 | 32.92 | 39.54 | 988–1185 | Paredes se montam: FECHAR · VENTO · BARULHO | beats 32,92 / 34,50 / 35,44 / 38,46 |
| 13 | 39.54 | 42.56 | 1186–1276 | Morador com marreta → NÃO | "Não." 41,90 (silêncio da trilha 41,5–41,9) |
| 14 | 42.56 | 48.24 | 1277–1446 | ALVENARIA ESTRUTURAL em raio-X | título em 46,02 |
| 15 | 48.24 | 50.90 | 1447–1526 | Trincas, shake, ⏪ | "abaixo" ~50,3 |
| 16 | 50.90 | 53.20 | 1527–1595 | Dois prédios iguais com "=" | "iguais" ~52,5 |
| 17 | 53.20 | 56.96 | 1596–1708 | Engenheira | "engenheiro" ~55,9 |
| 18 | 56.96 | 60.50 | 1709–1814 | Plano 1 de novo + COMENTA AQUI / + SEGUIR | balão em 58,30 · fim 60,5 (1,2 s de respiro) |

## Trilha sonora sugerida
Instrumental "engenharia/curiosidade": pulsos leves de sintetizador + percussão de madeira, 100–110 BPM, contínua, 15–18 dB abaixo da
voz. Corte total de 0,4 s no "Não." (plano 13) e retorno com o grave do plano 14. Master −14 LUFS.

## SFX (resumo)
2,9–6,8 whoosh ×4 + tum · 6,8 plim · 8,8 impactos · 12–19 fluxo · 16,5 whoosh descendo · 22,0 metálico · 25–28 prensa + craque ·
32,1 clic · 35,3 flash · 37–42 tijolos/vento · 45,1 silêncio + impacto · 45,7 plim grave · 50,9 rachadura + rumble · 53,8 tóim ·
56,1 pop · 59,7 pops.

## Legendas
Palavra a palavra (estilo A), branca com contorno preto, ~65% da altura. Subir para ~30% nos planos 7 (o solo fica embaixo) e 9.
1 palavra amarela por frase (negritos). Títulos-conceito ("O ESQUELETO", "AÇO", "ALVENARIA ESTRUTURAL") no terço superior.
O "NÃO" do plano 13 é o único texto vermelho grande do vídeo.

## CTA final
"Você já reformou alguma casa? Comenta aqui." + balão + botão; o último plano repete o primeiro (loop).
`[HIP]` Pergunta de experiência pessoal (modelo V04) + tema de reforma, que costuma ter opinião forte.

## Checklist (workflows/script-production.md §4)
- [x] O gancho funciona sem som (o prédio continua de pé sem paredes)
- [x] Revelações a cada ≤15 s (esqueleto 7 s, caminho do peso 9–22 s, aço 22 s, parede 35 s, virada 45 s) e virada no último terço (69%)
- [x] Nenhum plano passa de 7,5 s; o mais longo (12) tem 3 beats internos
- [x] Nada copiado das referências (o prédio é outro, sem personagens nem cenas do V01; só a arquitetura narrativa)
- [ ] Fatos revisados por um engenheiro ou fonte técnica (ver abaixo) — recomendado antes de publicar
- [x] Cada cena tem função narrativa
- [ ] Conflito de estilo 3D × STYLE_GUIDE — **decisão do usuário** (só afeta os figurantes das cenas 4, 13 e 17)

## Fatos e cuidados
- Estrutura de concreto armado: cargas laje → vigas → pilares → fundação (sapata) → solo; a alvenaria de vedação não tem função
  estrutural. Conceito básico de engenharia civil.
- Concreto resiste bem à compressão e mal à tração; na viga biapoiada a parte de baixo fica tracionada, por isso a armadura principal
  fica embaixo. **Simplificação consciente:** vigas contínuas também têm aço em cima, sobre os apoios. Não afirmar "só embaixo".
- Alvenaria estrutural: as paredes de blocos estruturais são a estrutura (muito usada em conjuntos habitacionais). Remover parede
  pode comprometer o prédio.
- **Segurança:** o roteiro nunca incentiva derrubar parede. A mensagem final é procurar um engenheiro (responsável técnico). Manter
  isso em qualquer edição.

## Cenas montadas (2026-12-21)
- Código: `src/episodes/parede/Video.tsx` (planos, câmeras, rótulos) e `src/episodes/parede/sets.tsx` (prédio de concreto
  com pilares/vigas/lajes/sapatas, paredes de vedação que saltam, armação de aço em raio-X, viga que entorta, prédio de
  alvenaria estrutural, personagens 3D low-poly). Composição `Parede` (1.815 frames, 30 fps, 1080×1920) em `src/Root.tsx`.
- Personagens 3D low-poly (decisão do usuário), usando `src/components/Character.tsx`; isso diverge do STYLE_GUIDE (2D).
- 18 cenas viraram 22 planos: a cena 12 foi dividida em 4 (FECHAR · CÔMODOS · VENTO/BARULHO · "não o prédio")
  e a 14 em 2, para manter cortes a cada 1,5–3 s.
- Rótulos: pílulas ancoradas em pontos 3D e presas à área segura; único texto grande vermelho = "NÃO".
- Render: `npx remotion render Parede out/parede.mp4` (sem trilha nem SFX ainda; só narração).

## Publicação (Facebook)
- Título: **Não é a parede que segura o prédio 🧱 (mas cuidado antes de quebrar uma)**
- Alternativas: "Tirei todas as paredes desse prédio… e ele continuou de pé" · "Você sabe o que realmente segura a sua casa?"
- Hashtags: #construção #engenharia #reforma #obra #curiosidades #comofunciona #explicando3d
- Render corrigido: frames em mosaico ("piscadas") vinham do render com 4 abas em swangle; `remotion.config.ts` agora usa concorrência 1.
- Áudio (2026-12-21): trilha e SFX sintetizados por código (`scripts/gerar_audio_parede.py` → `public/audio/parede-musica.wav`
  e `parede-sfx.wav`), mixados com ducking por `scripts/mixar_parede.sh` → `out/parede_final.mp4` (-14,5 LUFS).
  O ElevenLabs recusou a chave da sessão (invalid_api_key), por isso não foi usado para os efeitos.
