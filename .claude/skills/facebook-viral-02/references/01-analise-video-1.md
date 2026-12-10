# Vídeo 1 — "Verme que sai pela boca" (Áscaris / lombriga)

Arquivo analisado: `FDownloader.Net_AQMQj99...720p_HD.mp4` (md5 `16f8d285…`). Marca d'água: `@explicando3d`.

Método: `ffprobe`; detecção de cena (`select=gt(scene,0.12)` em 180 px); folhas de contato 2 fps com
timecode (6 folhas, 142 quadros, todos inspecionados); transcrição faster-whisper `small` PT com
timestamps por palavra; `silencedetect` e `volumedetect` nas pausas; `ebur128`.
Legenda: **[V]** = verificado nos arquivos · **[H]** = hipótese, com confiança.

---

## 1. Ficha técnica
| Item | Achado |
|---|---|
| Duração | 71,0 s [V] |
| Resolução / proporção | 720×1280, 9:16, 30 fps, H.264 + AAC 48 kHz estéreo [V] (versão baixada em 720p; o original pode ter sido 1080p [H]) |
| Planos | ≈20 planos/estados visuais distintos [V]; o detector achou 18 cortes acima do limiar + 1 corte em ~61,0 s que ele perdeu |
| Duração média por plano | ≈3,6 s (mín. ~1,3 s "E AS VERDURAS"; máx. ~6,4 s subida até a garganta) [V] |
| Ritmo de informação | 183 palavras em 71 s = **2,58 palavras/s (~155 ppm)**; 1 fato novo a cada ~3,5 s [V] |
| Estilo visual | 3D estilizado limpo: corpo em "raio-X" azul translúcido, intestino rosado com anéis, personagens 3D simples de rosto cartoon [V] |
| Narrativa | Explicativa em 3ª pessoa com interpelação em 2ª ("sua garganta", "o que você come") [V] |
| Narração | Sim, voz única contínua; loudness muito estável (LRA 1,3 LU, −17,2 LUFS) [V]. Voz sintética (TTS tipo ElevenLabs) [H, confiança média] |
| Diálogos | Nenhum [V] |
| Trilha musical | **Não detectada**: pausas entre frases caem a −60/−73 dB de média [V] |
| Efeitos sonoros | Nenhum detectável nas pausas; não é possível descartar SFX muito baixos sob a voz [V/H] |
| Legendas | Queimadas, **1 palavra por vez**, centradas a ~70 % da altura, branco extra-bold com sombra; palavras-chave em **amarelo** (Verme, Régua, Garganta, Boca, Real, Áscaris, Lombriga, Milhões, Fêmea, Intestino, Duzentos, Ovos, Fezes, Larva, Sangue, Pulmões, Garganta, Engolida, Adulta, Entupir, Febre, Remédios, Verme, Subir, Verduras, Água, Vermífugo, Profissional, Comenta) [V] |
| Texto de topo | Título CAIXA ALTA colorido + pílula escura com subtítulo, trocando a cada ideia; entra com **pop-in de escala** (visível em 7,5 s, 39,5 s e 68,0 s, onde aparece minúsculo e cresce) [V] |
| Animações | Verme ondulando e saindo da boca; verme esticando sobre régua; partículas de comida; ovos amarelos caindo; ovos "pulando" para verdura/mão; ponto luminoso seguindo um traçado vermelho; bola de vermes crescendo; termômetro subindo; água e espuma; personagem acenando [V] |
| Câmera | Push-ins lentos, reenquadramento vertical (torso → cabeça em 39,6 s), aproximação forte na bola de vermes (46–50 s) [V] |
| Transições | Corte seco na maioria; **flash/clareamento rápido** em ~5,5 s, ~36,0 s e ~56,0 s (quadro lavado de branco) [V] |
| Elementos recorrentes | Corpo raio-X azul (4 retornos), tubo intestinal rosa (3 retornos), ponto amarelo brilhante como "personagem" da larva, marca d'água sob a legenda [V] |
| Origem das imagens | Render 3D original (Blender ou engine/código) [H, alta]: geometria e personagens idênticos entre planos, texto perfeito, multidão com o mesmo modelo recolorido (instancing). Não parece IA generativa de imagem (sem deformações, consistência total) nem banco de imagens. |

## 2. Roteiro reconstruído (transcrição corrigida)
> Um verme do tamanho de uma régua pode subir pela sua garganta e sair pela boca. E isso é real.
> Ele se chama Áscaris, a famosa lombriga, e vive em centenas de milhões de pessoas.
> A fêmea chega a 35 centímetros. Ela mora no intestino, comendo parte do que você come,
> e bota cerca de 200 mil ovos por dia, que saem nas fezes.
> Na terra, os ovos amadurecem e voltam pra outra boca, em verdura mal lavada ou mão suja.
> E aqui vem a parte estranha.
> A larva nasce no intestino, atravessa a parede e viaja pelo sangue até os pulmões.
> Depois, sobe até a garganta, é engolida de novo, e só então vira adulta no intestino.
> Quando são muitas, elas se enrolam numa bola que pode entupir o intestino.
> E por que sair pela boca?
> Quando algo incomoda, como febre alta ou alguns remédios, o verme começa a andar e pode subir.
> Pra evitar, lave bem as mãos e as verduras, beba água tratada, e vermífugo só com orientação de um profissional.
> Você sabia dessa? Comenta aqui e segue o perfil.

16 frases · 183 palavras · 5 números/escalas (régua, centenas de milhões, 35 cm, 200 mil, "de novo").

## 3. Engenharia do roteiro

### A. Gancho (0–6,5 s)
- **Primeira imagem (frame 0):** perfil de cabeça em raio-X azul com um verme rosado já saindo da boca,
  esticando-se. Título amarelo "SAI PELA BOCA?" + pílula "UM VERME DO TAMANHO DE UMA RÉGUA". [V]
- **Primeira informação:** tamanho comparável a um objeto doméstico ("régua") + trajeto no corpo de *você*.
- **Começa pelo resultado** (o verme saindo), não pelo mistério da causa. O mistério é o *porquê/como*.
- **Informação omitida:** por que ele sobe e como chegou lá. Essa lacuna só fecha em 50–58 s.
- **Trava de credibilidade:** "E isso é real." + título muda para "É REAL" (vermelho) com flash. Converte
  "isso é ficção/meme?" em "isso pode acontecer comigo".
- **Emoções:** nojo + ameaça corporal + incredulidade. Gancho **visual + verbal sincronizados** (a palavra
  "Boca" aparece quando o verme está fora da boca).
- **Fórmula exata:** `[criatura/objeto] do tamanho de [objeto comum] + pode [ação invasiva] + [parte do SEU corpo] + "e isso é real"`.

### B. Desenvolvimento (6,5–50 s)
Escada de fatos, cada degrau mais íntimo/pior que o anterior:
1. Nome + popularidade ("a famosa lombriga") → legitima e cria reconhecimento.
2. Escala social (centenas de milhões) → "pode ser comigo".
3. Tamanho real (35 cm, sobre régua) → confirma a promessa do gancho com prova visual.
4. "Comendo parte do que você come" → invasão pessoal.
5. 200 mil ovos/dia → número absurdo.
6. Como volta para outra boca (verdura, mão) → **identificação**: hábito do espectador.
7. **Microgancho explícito:** "E aqui vem a parte estranha." (31,5 s) — anuncia recompensa antes de entregá-la.
8. Ciclo contraintuitivo (intestino → sangue → pulmões → garganta → engolida de novo) — a parte mais
   "inacreditável", mostrada como um ponto luminoso percorrendo um mapa.
9. Pior caso: bola de vermes que entope o intestino (46 s) — pico visual de nojo, plano que enche a tela.

Como evita monotonia: **troca de cenário a cada fato** (corpo → multidão → mesa com régua → túnel
intestinal → solo → horta → corpo), pílula nova a cada frase, nenhum plano parado > 6,5 s.
Cada cena prepara a próxima pelo **objeto em comum** (ovos saem nas fezes → ovos na terra → ovos na
verdura → larva no intestino).

### C. Clímax e resolução (46–58,5 s)
- Maior tensão: bola de vermes (46–50,6 s).
- Pergunta retórica que reabre o gancho: "E por que sair pela boca?" + **callback do plano de abertura**
  (50,6 s, mesmo enquadramento, título "E PELA BOCA?").
- Resolução: "quando algo incomoda (febre alta, alguns remédios), o verme anda e pode subir" — o gancho
  é entregue integralmente. Conecta começo e fim.

### D. Finalização e CTA (58,5–71 s)
- Ação prática em 4 itens rápidos (mãos, verduras, água, vermífugo com orientação) → utilidade e
  responsabilidade; títulos verdes/azuis (troca de "perigo" para "solução").
- **CTA explícito:** "Você sabia dessa? Comenta aqui e segue o perfil." com personagem acenando e
  pílulas "COMENTA AQUI 👇" / "SEGUE @explicando3d". [V]
- Pergunta final binária e fácil (sim/não) → baixa fricção para comentar. Discussão natural: relatos
  pessoais/familiares, nojo, dúvidas sobre vermífugo [H].

## 4. Linha do tempo (cortes reais)
| Tempo | Imagem/Cena | Narração | Função narrativa | Técnica de retenção | Edição |
|---|---|---|---|---|---|
| 0,00–5,67 | Cabeça raio-X de perfil, verme saindo da boca e se alongando. "SAI PELA BOCA?" + "UM VERME DO TAMANHO DE UMA RÉGUA" | "Um verme do tamanho de uma régua pode subir pela sua garganta e sair pela boca" | Gancho-resultado | Choque visual no frame 0; 2ª pessoa; escala doméstica | Plano fixo com animação contínua; legenda palavra a palavra, chaves amarelas |
| 5,67–7,0 | Mesmo plano após flash; título "É REAL" vermelho | "e isso é real." | Trava de credibilidade | Quebra a dúvida "é fake?" | Flash branco curto + troca de título |
| 7,0–10,4 | Mesmo plano; "ÁSCARIS" + "A FAMOSA LOMBRIGA" | "Ele se chama Áscaris, a famosa lombriga," | Nomeação | Reconhecimento (todo mundo já ouviu "lombriga") | Pop-in do título |
| 10,4–13,7 | Multidão 3D de camisetas coloridas. "CENTENAS DE MILHÕES DE PESSOAS NO MUNDO" | "e vive em centenas de milhões de pessoas." | Escala/prevalência | "Pode ser comigo" | Corte seco, leve push-in |
| 13,7–16,6 | Verme sobre régua em mesa de madeira, esticando. "ATÉ 35 cm / A FÊMEA ADULTA" | "A fêmea chega a 35 centímetros." | Prova da promessa | Número + comparação visual | Corte; animação de crescimento |
| 16,6–20,0 | Túnel intestinal, verme enrolado entre partículas de comida. "MORA NO INTESTINO" | "Ela mora no intestino, comendo parte do que você come," | Invasão pessoal | Nojo + 2ª pessoa | Corte; partículas flutuando |
| 20,0–24,9 | Mesmo túnel, verme soltando ovos amarelos. "≈200 MIL OVOS / POR DIA, SAEM NAS FEZES" | "e bota cerca de 200 mil ovos por dia, que saem nas fezes." | Número absurdo | Escalada | Novo ângulo; ovos caindo |
| 24,9–28,2 | Corte do solo com ovos, céu azul. "NA TERRA / OS OVOS AMADURECEM" | "Na terra, os ovos amadurecem e voltam pra outra boca," | Transmissão | Ponte por objeto (ovos) | Corte; ovos pulsando |
| 28,2–31,5 | Alface e mão tocando a terra; ovos sobem neles. "VERDURA MAL LAVADA OU MÃO SUJA" | "em verdura mal lavada ou mão suja." | Identificação (hábito) | Culpa/alerta pessoal | Corte; ovos animados |
| 31,5–36,2 | Torso raio-X com órgãos; ponto amarelo aparece no intestino. "A PARTE ESTRANHA" → "A LARVA NASCE NO INTESTINO" | "E aqui vem a parte estranha. A larva nasce no intestino," | **Microgancho sinalizado** (meio do vídeo) | Promessa de recompensa imediata | Corte; pop-in |
| 36,2–39,6 | Traçado vermelho intestino→pulmões; ponto viaja; rótulo "PULMÕES". "VIAJA PELO SANGUE" | "atravessa a parede e viaja pelo sangue até os pulmões." | Revelação contraintuitiva 1 | Mapa animado, percurso | Flash curto; desenho do caminho |
| 39,6–43,4 | Reenquadra com cabeça; ponto sobe à garganta e desce. "SOBE À GARGANTA E É ENGOLIDA" | "Depois, sobe até a garganta, é engolida de novo," | Revelação 2 (ecoa o gancho: garganta) | Absurdo + eco | Movimento de câmera para cima |
| 43,4–46,0 | Ponto cresce no intestino. "VIRA ADULTA NO INTESTINO" (verde) | "e só então vira adulta no intestino." | Fecha o ciclo | Recompensa parcial | Troca de título |
| 46,0–50,6 | Bola de vermes crescendo até encher a tela. "BOLA DE VERMES / PODE ENTUPIR O INTESTINO" | "Quando são muitas, elas se enrolam numa bola que pode entupir o intestino." | **Clímax** (pior caso) | Pico de nojo; push-in forte | Corte; zoom contínuo |
| 50,6–52,6 | **Callback**: mesmo plano do gancho. "E PELA BOCA?" | "E por que sair pela boca?" | Reabre a pergunta do gancho | Loop aberto há 50 s volta | Corte seco para plano conhecido |
| 52,6–56,2 | Homem deitado, termômetro gigante com bulbo vermelho. "ALGO INCOMODA / FEBRE ALTA OU ALGUNS REMÉDIOS" | "Quando algo incomoda, como febre alta ou alguns remédios," | Causa | Resposta começa | Corte; mercúrio subindo |
| 56,2–59,0 | Raio-X: verme sobe do estômago pelo esôfago e sai pela boca. "O VERME ANDA E PODE SUBIR" | "o verme começa a andar e pode subir." | **Resolução do gancho** | Entrega visual da promessa | Flash curto; animação do percurso |
| 59,0–~61,0 | POV mãos lavando em pia, espuma, ✓ verde. "LAVE AS MÃOS" | "Pra evitar, lave bem as mãos" | Solução | Mudança de cor (verde) = alívio | Corte; ícone pop-in |
| ~61,0–62,3 | Alface sob a torneira. "E AS VERDURAS" | "e as verduras," | Solução | Ritmo acelerado | Corte |
| 62,3–63,9 | Torneira + copo d'água. "ÁGUA TRATADA" (azul) | "beba água tratada," | Solução | Ritmo acelerado | Corte |
| 63,9–67,0 | Mulher segurando caixa de remédio. "VERMÍFUGO / SÓ COM ORIENTAÇÃO PROFISSIONAL" | "e vermífugo só com orientação de um profissional." | Ressalva responsável | Credibilidade | Corte |
| 67,0–71,0 | Menino aponta/acena. "VOCÊ SABIA DESSA?" → "COMENTA AQUI 👇" + "SEGUE @explicando3d" | "Você sabia dessa? Comenta aqui e segue o perfil." | CTA | Pergunta binária | Corte; pop-in de 2 pílulas; ~0,8 s de silêncio final |

**Marcos:** 0–3 s = imagem-resultado + "verme do tamanho de uma régua"; 0–5 s = promessa completa
(subir pela garganta, sair pela boca); 0–10 s = credibilidade ("é real") + nome conhecido. Mudanças
de narrativa em 31,5 s ("parte estranha"), 50,3 s ("E por que…?") e 59 s ("Pra evitar").

## 5. Storyboard textual
```
[1] RAIO-X perfil — verme sai da boca       "SAI PELA BOCA?"
[2] ⚡flash — mesmo plano                    "É REAL" (vermelho) → "ÁSCARIS"
[3] MULTIDÃO colorida                        "CENTENAS DE MILHÕES"
[4] RÉGUA na mesa — verme estica             "ATÉ 35 cm"
[5] TÚNEL intestino — comida flutua          "MORA NO INTESTINO"
[6] TÚNEL — ovos caem                        "≈200 MIL OVOS"
[7] SOLO em corte — ovos                     "NA TERRA"
[8] HORTA — ovos sobem na alface e na mão    "VERDURA MAL LAVADA OU MÃO SUJA"
[9] TORSO raio-X — ponto nasce               "A PARTE ESTRANHA"
[10] ⚡ traçado vermelho → PULMÕES            "VIAJA PELO SANGUE"
[11] câmera sobe — ponto na garganta         "SOBE À GARGANTA E É ENGOLIDA"
[12] ponto cresce no intestino               "VIRA ADULTA" (verde)
[13] BOLA DE VERMES enche a tela             "BOLA DE VERMES" (vermelho)
[14] = [1] callback                          "E PELA BOCA?"
[15] CAMA + termômetro gigante               "ALGO INCOMODA"
[16] ⚡ raio-X — verme sobe e sai             "O VERME ANDA E PODE SUBIR"
[17] PIA — mãos ✓   [18] alface   [19] copo  "LAVE AS MÃOS / E AS VERDURAS / ÁGUA TRATADA"
[20] MULHER + caixa de remédio               "VERMÍFUGO"
[21] MENINO acena                            "COMENTA AQUI 👇 / SEGUE"
```

## 6. Função de cada imagem (resumo)
- Imagens **literais** da frase (régua para "régua", termômetro para "febre"): reduzem esforço cognitivo; o
  espectador entende com som desligado lendo apenas título + legenda.
- Imagens de **escala** (multidão, régua) para números; imagens de **trajeto** (ponto luminoso + linha)
  para processos; imagens de **pior caso** em close extremo para o clímax.
- Paleta por estado emocional: azul-frio (corpo/ciência), rosa-carne (dentro do corpo = nojo), terra/verde
  (transmissão), cinza-claro de pia/cozinha (solução, alívio).
- Pílulas e títulos repetem a ideia-chave da frase em ≤ 5 palavras — legenda e título trabalham juntos.

## 7. Psicologia (o que está realmente presente)
**Observável:** lacuna de informação explícita (pergunta em 0 s, resposta em 56 s); nojo/ameaça corporal;
números absurdos; reconhecimento ("a famosa lombriga"); identificação de hábito (verdura, mão);
recompensa narrativa (callback); utilidade final; CTA com pergunta binária.
**Hipótese:** compartilhamento por "olha que nojo/você sabia?"; comentários de relatos pessoais.
**Ausente:** humor, indignação, personagem com arco emocional, música para emoção.
