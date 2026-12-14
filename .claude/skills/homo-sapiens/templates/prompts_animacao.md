# Template — Prompts de animação

Os prompts servem a dois caminhos de produção. Escreva sempre as duas partes.

| Caminho | Quando | Ferramenta |
|---|---|---|
| **A. Geração por IA (imagem → vídeo)** (padrão na v2) | Quase todas as cenas: macro, POV, corte, fluidos | Gerador de imagem para o quadro-chave + gerador de vídeo image-to-video |
| **B. 3D de verdade** | Cenas que exigem precisão total (diagramas, contagens, rima final idêntica) | Blender ou Three.js/R3F (Remotion) com modelos semi-realistas |

No caminho A, **sempre**: (1) gere primeiro uma **folha de referência do paciente** (a parte do corpo em 3 ângulos, com o objeto-chave na escala da ficha); (2) gere o quadro-chave de cada cena usando essa folha como referência; (3) só então anime (image-to-video). Nunca gere vídeo só por texto: a consistência quebra (nas referências, objetos mudam de tamanho entre planos).

## Estrutura do prompt de geração (inglês — os geradores respondem melhor)
```
[STYLE BLOCK — copiar de visual/fichas_personagens.md]
[PATIENT BLOCK + DOCTOR HANDS — copiar da ficha do episódio]
SCENE: <escala: context | macro | inner POV | cross-section | diagram>, <o que está no quadro>, focus object: <objeto, escala da ficha>
ACTION (in order): <verbo 1> → <verbo 2> → <verbo 3>, <duração total>s
CAMERA: <tipo de plano>, <movimento de→para>, <FOV/lente>, eased
LIGHT: Studio HS preset | <variação>
FX: <partículas/fluido/brilho>
COMPOSITION: vertical 9:16, subject in center column, keep lower 30% clear for captions
NEGATIVE: real photograph, raw surgical footage, gore, heavy blood, low poly, cartoon, anime, text,
          watermark, extra fingers, changing ear/finger shape, wrong side of body,
          inconsistent object size, sky-blue background, camera static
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
- Mesma descrição de paciente palavra por palavra em todos os prompts (copiar o bloco, não reescrever).
- Duração do clipe gerado = duração da cena + 0,5 s de sobra para o corte.
- Revisar cada clipe gerado contra o checklist de continuidade antes de aceitar.
