# Biblioteca de técnicas visuais

## 1. Estilo
- 3D estilizado limpo (cartoon/low-poly suave), materiais foscos, luz difusa com sombras suaves,
  sem texturas realistas. Personagens simples de rosto cartoon. Nas referências, render 3D original
  (alta confiança) — **não** IA de imagem nem banco.
- Neste repositório: personagem **2D** em cenário 3D (STYLE_GUIDE.md). A fórmula funciona igual porque
  depende de *literalidade* e *legibilidade*, não do tipo de personagem.
- **Cenário-base recorrente** (corpo raio-X; quarto/fachada). Retorne a ele ≥ 3 vezes.

## 2. Tradução do invisível (núcleo do estilo)
| Conceito | Representação observada |
|---|---|
| Organismo/partícula em trajeto | Ponto amarelo brilhante + linha vermelha desenhada (V1) |
| Calor | Bokeh/brilho laranja tomando o ambiente; objeto "acende" laranja (V2) |
| Luz do sol | Setas amarelas com brilho atravessando vidro (V2) |
| Ar quente / fresco | Traços/partículas laranja / azuis em fluxo (V2) |
| Gás tóxico | Fumaça roxa (V2) |
| Contaminação | Esferas amarelas (ovos) pulando para objetos (V1) |
| Quantidade enorme | Multidão instanciada; bola de vermes crescendo (V1) |
| Tamanho | Objeto sobre régua (V1) |
| Febre | Termômetro gigante com mercúrio subindo (V1) |

## 3. Enquadramento e composição (9:16)
- Assunto no **terço central**, legenda no terço inferior (~62–70 % da altura), pílulas no topo (5–12 %).
- Corpo em perfil (V1) ou cena em 3/4 elevado (V2); vistas **isométricas em corte** para explicar fluxos.
- Comparação: dois objetos lado a lado no mesmo plano aberto, cada um com pílula de cor oposta.

## 4. Câmera
- **Pull-back revelador** no gancho (V2: do close na pessoa ao quarto inteiro + dado).
- **Push-in lento** constante (~3–8 % de escala por plano) para manter movimento.
- **Push-in forte** no pior caso até encher a tela (V1, bola de vermes).
- Reenquadramento contínuo dentro do plano para seguir um trajeto (V1 torso→cabeça; V2 quarto→janela).
- Nunca câmera totalmente parada e nunca tremida/handheld.

## 5. Texto na tela
- **Legenda**: 1 palavra por vez sincronizada à fala, sans extra-bold (tipo Montserrat/Poppins Black),
  branco com sombra escura; palavras-chave em amarelo (#FFD21F aprox.). ~6–7 % da largura de altura de letra.
- **Título de topo** (opcional, V1): 2–4 palavras CAIXA ALTA, cor pela função; abaixo, **pílula** escura
  arredondada com 3–7 palavras em branco.
- **Pílula de dado** (V2): fundo escuro, texto colorido (31 °C vermelho, 26 °C azul, FORA verde/DENTRO vermelho).
- Entrada: **pop-in de escala** (0 → 110 → 100 % em ~6–8 frames). Troca a cada nova ideia.
- Marca d'água pequena, baixa opacidade, logo abaixo da legenda.

### Código de cores (observado)
| Cor | Uso |
|---|---|
| Amarelo | Fato neutro / pergunta ("SAI PELA BOCA?", "ÁSCARIS", "A PARTE ESTRANHA") |
| Vermelho/salmão | Perigo, erro, quente ("É REAL", "BOLA DE VERMES", "31 °C", "SOMBRA DENTRO", ✗) |
| Verde | Solução, ação certa ("LAVE AS MÃOS", "VIRA ADULTA", "SOMBRA FORA", ✓) |
| Azul | Água, frio, dado positivo ("ÁGUA TRATADA", "26 °C", "FORA 23 °C") |
| Roxo | Tóxico |
> No repositório "E se…?": vermelho só via `PALETTE.accent` e só no foco da piada — usar laranja/salmão
> para alertas secundários e reservar o vermelho ao elemento-foco.

## 6. Ícones de veredito
✓ verde, ✗ vermelho, ⚠ amarelo — pop-in sobre o objeto julgado, no instante da palavra ("apoiado", "pendurado").

## 7. Transições
- Corte seco no fim de frase (padrão).
- **Flash branco** de 2–4 frames para marcar "isso é real"/virada (V1, 3×).
- **Callback**: corte seco para o plano idêntico ao do gancho.
- Evitar wipes, zooms digitais bruscos, glitch.

## 8. Paleta por fase
Problema/ameaça = quente (laranja, rosa-carne, vermelho) · Explicação = azul/neutro · Solução = verde/azul/branco limpo.
A mudança de paleta sinaliza ao espectador que a história mudou de fase.

## 9. Áudio
- Narração única, uniforme, −17 LUFS integrado, LRA ≈ 1 LU (compressão forte), pausas 0,25–0,4 s.
- Sem música nas referências. Se quiser testar música, A/B: versão sem × versão com trilha a −30 dB sob a voz.
- SFX não detectados; opcional (pop sutil nos ícones, whoosh nos flashes) — isso é extensão, não padrão.

## 10. Prompts de geração (quando não for código)
Base: `stylized clean 3D render, soft diffuse lighting, matte materials, simple cartoon proportions,
vertical 9:16, centered subject, empty top 12% and bottom 35% for text, no text, no watermark`
+ `[assunto literal da frase]` + `[cor-código do conceito invisível]`.
Mantenha a mesma descrição de cenário-base em todos os prompts para consistência.
