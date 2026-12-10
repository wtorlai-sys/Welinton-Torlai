# Lombriga — "A água sanitária não mata o ovo" (estrutura B, ângulo novo)

Ângulo diferente da referência 1 (que tratava do verme saindo pela boca e do ciclo no corpo):
aqui o foco é o **ovo** e o hábito de deixar a alface de molho na água sanitária.

## Narração (ElevenLabs) — ~190 palavras, ~77 s
```
Você deixa a alface de molho na água sanitária, mas o ovo da lombriga pode sair dali vivo.
E isso tem explicação.
Esse ovo é menor que a espessura de um fio de cabelo, e tem uma casca de várias camadas.
Por dentro, uma camada de gordura funciona como uma capa, e a água sanitária quase não passa.
Por fora, a casca é rugosa e grudenta, e prende o ovo na folha.
Por isso, quem tira o ovo não é o produto. É a sua mão.
Lave folha por folha, em água corrente, esfregando os dois lados.
Só depois deixe de molho, que é pras bactérias.
Agora, o mais estranho.
Esse ovo não fica pronto na hora. Ele precisa passar semanas na terra.
E depois, na terra úmida e na sombra, pode continuar vivo por anos.
Mas ele tem um ponto fraco: calor.
Água fervendo e comida bem cozida matam o ovo.
Se tem criança brincando na terra, cuidado.
O ovo gruda embaixo da unha e vai direto pra boca.
Então: mão lavada, unha curta, e salada lavada folha por folha.
Aí sim, a água sanitária termina o serviço.
Você lava folha por folha? Comenta aqui.
```

## Fatos a confirmar antes de publicar [CHECAR]
1. Ovo fértil de Ascaris ≈ 45–75 µm (CDC/DPDx) — fio de cabelo ≈ 50–100 µm.
2. Casca em camadas com camada lipídica interna que dá resistência a químicos, incluindo cloro.
3. Camada externa proteica/mamilonada e adesiva (gruda em superfícies).
4. Precisa de cerca de 18 dias a algumas semanas no solo para ficar infectante (CDC).
5. Pode permanecer viável no solo por anos.
6. Calor (fervura/cozimento) inativa os ovos.
7. Orientação de higienização de hortaliças: lavar folha a folha em água corrente e depois imersão em solução clorada (Anvisa/Ministério da Saúde).

## Publicação no Facebook
- Título: "Água sanitária não mata o ovo da lombriga 😳"
- Hashtags: #lombriga #saude #vocesabia #curiosidades #dicasdesaude #higiene #alface #reels

## Narração gravada (ElevenLabs, voz Jonas)
- Original: 69,7 s, 197 palavras, 2,83 palavras/s, −20,8 LUFS, pico −1,3 dBFS. Texto idêntico ao roteiro.
- Montagem: `public/audio/lombriga-ovo.mp3` (normalizado para −17,9 LUFS, pico −1,7 dBFS, +1 s de respiro = 70,7 s).
- Legenda palavra a palavra: `public/timestamps/lombriga-ovo.json` (faster-whisper; "lumbriga" corrigido).

## Plano de cenas com os tempos reais
| # | In–Out (s) | Fala | Imagem | Pílula/título | Ícone / gatilho |
|---|---|---|---|---|---|
| 1 | 0,00–5,40 | Você deixa a alface… sair dali vivo | ★ Cozinha: tigela de vidro com alface de molho, garrafa de água sanitária; círculo de lupa mostra um ovo dourado inteiro preso na folha (já no frame 0) | SOBREVIVE À ÁGUA SANITÁRIA? + OVO DE LOMBRIGA | — |
| 2 | 5,40–7,40 | e isso tem explicação | Mesmo plano, flash 3 fr, lupa aproxima | TEM EXPLICAÇÃO | — |
| 3 | 7,40–13,10 | Esse ovo é menor… várias camadas | Macro: fio de cabelo gigante ao lado do ovo; ovo se abre em corte mostrando camadas | MENOR QUE UM FIO DE CABELO | "camadas" 12,2 |
| 4 | 13,10–18,80 | Por dentro… quase não passa | Corte do ovo: camada interna amarela brilha; gotas verde-claras de cloro batem e escorrem | CAPA DE GORDURA | ✗ nas gotas em "passa" 18,2 |
| 5 | 18,80–23,35 | Por fora… prende o ovo na folha | Casca rugosa; ovo gruda na nervura da folha | CASCA GRUDENTA | — |
| 6 | 23,35–27,20 | Por isso… É a sua mão | Mãos (personagem 2D) esfregando a folha; ovo se solta e vai embora | QUEM TIRA É A MÃO (verde) | ✓ em "mão" 26,6 |
| 7 | 27,20–31,65 | Lave folha por folha… dois lados | Torneira, folha virando dos dois lados | FOLHA POR FOLHA (verde) | — |
| 8 | 31,65–34,75 | Só depois deixe de molho… bactérias | ★ Tigela de molho; bolinhas verdes (bactérias) somem | MOLHO = BACTÉRIAS (azul) | ✓ 33,9 |
| 9 | 34,75–36,85 | Agora, o mais estranho | Zoom num ovo caído na terra | O MAIS ESTRANHO (amarelo) | — |
| 10 | 36,85–41,70 | Esse ovo não fica pronto… semanas na terra | Corte do solo; larva enrolada se forma dentro do ovo; contador de semanas | SEMANAS NA TERRA | — |
| 11 | 41,70–46,20 | E depois… vivo por anos | Solo úmido na sombra; céu passa dia/noite rápido; contador vira ANOS | VIVO POR ANOS | — |
| 12 | 46,20–49,05 | Mas ele tem um ponto fraco: calor | Ovo + chama surgindo | PONTO FRACO: CALOR (verde) | chama em "calor" 48,3 |
| 13 | 49,05–52,70 | Água fervendo… matam o ovo | Panela fervendo; ovos se desfazem | FERVURA E COZIMENTO MATAM | ✗ sobre o ovo 51,5 |
| 14 | 52,70–55,00 | Se tem criança… cuidado | Quintal; criança 2D brincando na terra | CUIDADO (salmão) | ⚠ em "cuidado" 54,8 |
| 15 | 55,00–58,80 | O ovo gruda embaixo da unha… boca | Close na unha com ovo (foco em `PALETTE.accent`); mão sobe até a boca | EMBAIXO DA UNHA | — |
| 16 | 58,80–64,00 | Então: mão lavada… folha por folha | Três ações em sequência: lavar mãos (59,7), cortar unha (60,8), lavar folha (61,8) | MÃO LAVADA / UNHA CURTA / FOLHA POR FOLHA (verde) | ✓ em cada |
| 17 | 64,00–67,00 | Aí sim, a água sanitária termina o serviço | ↺ Mesmo plano da cena 1; a lupa agora mostra folha limpa | AGORA SIM (verde) | ✓ 66,2 |
| 18 | 67,00–70,71 | Você lava folha por folha? Comenta aqui | Personagem 2D na cozinha olha para a câmera | VOCÊ LAVA FOLHA POR FOLHA? → COMENTA AQUI 👇 (68,9) | — |

Cortes nas pausas entre frases. Flash branco só nas cenas 2 e 9. Sem música.
