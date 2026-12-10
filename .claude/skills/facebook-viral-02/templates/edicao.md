# Instruções de edição — [título]

## Especificação
- 1080×1920 (ou 720×1280), 30 fps, H.264, áudio AAC 48 kHz, −17 LUFS integrado, pico ≤ −1 dBTP.
- Duração final: ___ s (narração + ~1 s de respiro final).

## Linha de edição
| Tempo | Corte/transição | Câmera | Legenda (chaves amarelas) | Pílula/título (entrada) | Ícone | SFX (opcional) |
|---|---|---|---|---|---|---|
| | corte seco / flash 3 fr / callback | push 4 % / pull / reenquadra | | pop-in 7 fr, +0,2 s | | |

## Regras
- Corte no fim da frase (no meio da pausa de 0,25–0,4 s). Exceção: corte no meio da frase para suspense numérico.
- Legenda: 1 palavra, sincronizada pelo timestamp da palavra (faster-whisper ou alinhamento ElevenLabs),
  extra-bold branco + sombra, chaves em amarelo; posição ~65 % da altura.
- Pílula: pop-in de escala 0→110→100 % em ~7 frames; troca a cada ideia; sai por corte.
- Ícone ✓/✗/⚠: pop-in na palavra-gatilho.
- Flash branco (2–4 frames, opacidade ~60 %): no máximo 3, nas viradas.
- Música: nenhuma (padrão). Teste A/B opcional com trilha a −30 dB.
- SFX: opcional e sutil (pop em ícones, whoosh no flash) — não observado nas referências.
- Respiro final: ~1 s de imagem após a última palavra.
