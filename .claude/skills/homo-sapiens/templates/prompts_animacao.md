# Template — Prompts de animação

Os prompts servem a dois caminhos de produção. Escreva sempre as duas partes.

| Caminho | Quando | Ferramenta |
|---|---|---|
| **A. 3D de verdade** (preferido) | Personagens recorrentes, continuidade crítica, ações precisas | Blender (low poly + rig simples) ou Three.js/R3F (Remotion) |
| **B. Geração por IA (imagem → vídeo)** | Planos difíceis (fluido, multidão de células), protótipo rápido | Gerador de imagem para o quadro-chave + gerador de vídeo image-to-video |

No caminho B, **sempre** gere primeiro um quadro-chave a partir da ficha do personagem (referência visual fixa) e anime a partir dele. Nunca gere vídeo só por texto para cenas com personagem recorrente — a consistência quebra (a própria referência mostra isso: objetos mudam de tamanho entre planos).

## Estrutura do prompt de geração (inglês — os geradores respondem melhor)
```
[STYLE BLOCK — copiar de visual/fichas_personagens.md]
[CHARACTER BLOCK — copiar da ficha, com expressão da cena]
SCENE: <ambiente da ficha>, <o que está no quadro>, focus object in coral #FF5A3C: <objeto>
ACTION (in order): <verbo 1> → <verbo 2> → <verbo 3>, <duração total>s
CAMERA: <tipo de plano>, <movimento de→para>, <FOV/lente>, eased
LIGHT: Studio HS preset | <variação>
FX: <partículas/fluido/brilho>
COMPOSITION: vertical 9:16, subject in center column, keep lower 30% clear for captions
NEGATIVE: photorealistic, smooth high-poly, skin pores, gore, text, watermark, extra fingers,
          changing outfit, changing hair, inconsistent object size, camera static
```

## Bloco de direção 3D (português — para quem anima/codifica)
```
Rig/poses: <pose inicial> → <pose final>, chaves nos quadros <…>
Objetos: <objeto> parte de <posição> e vai para <posição>, ease <in/out>
Câmera: <posição inicial (x,y,z)> → <final>, alvo <…>, FOV <…>
Simulação: <fluido/partículas> — quantidade, cor, velocidade
Tempo: <n> quadros a 30 fps
```

## Regras
- Um prompt por cena, numerado igual ao storyboard.
- Verbos de ação concretos ("puxa", "gira 90°", "escorre"), nunca "mostra" ou "aparece" sozinhos.
- Mesma descrição de personagem palavra por palavra em todos os prompts (copiar o bloco, não reescrever).
- Duração do clipe gerado = duração da cena + 0,5 s de sobra para o corte.
- Revisar cada clipe gerado contra o checklist de continuidade antes de aceitar.
