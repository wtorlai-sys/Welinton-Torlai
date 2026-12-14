# Template — Roteiro Homo Sapiens

## Regras de escrita (PT-BR para narração)
- 160–200 palavras → 55–70 s a 165–180 palavras/min. Conte as palavras e informe.
- Frases de 6–14 palavras. Uma ideia por frase. Uma frase = uma ação animável.
- Fala de conversa: "você", "seu dedo", "a pessoa". Termo técnico com tradução colada.
- Sem: "Olá pessoal", "Hoje vamos ver", "Você sabia que…" como abertura, "Não esqueça de seguir", "Incrível, né?", repetições, adjetivos vazios ("muito interessante").
- Pontuação serve à voz: vírgula = micro-pausa; ponto = pausa; reticências só 1× no vídeo (antes da virada).
- Números por extenso se forem falados de jeito ambíguo ("dois segundos", "trinta graus").
- Toda afirmação factual tem fonte na tabela de verificação.

## Estrutura (marcar tempos estimados)
| Bloco | Tempo alvo | Conteúdo |
|---|---|---|
| GANCHO | 0–3 s | Pergunta-título (≤ 12 palavras) |
| RESPOSTA PARCIAL | 3–8 s | "Isso acontece porque…" / "O problema é…" |
| DESENVOLVIMENTO | 8–28 s | Passos em ordem, escalando |
| PONTE | ~28–32 s | Caso parecido / mais extremo / porquê por dentro |
| DESENVOLVIMENTO 2 + VIRADA | 32–55 s | Processo 2 + quebra de expectativa |
| CLÍMAX | dentro do bloco acima | Momento mais forte (revelação ou ação decisiva) |
| CONCLUSÃO | 55–65 s | Advertência / tranquilização / número que volta para o espectador |
| CTA | só no post | Pergunta contextual para comentários |

## Orçamento de palavras (para ~65 s a 170 ppm ≈ 180 palavras)
| Bloco | Palavras |
|---|---|
| Gancho | 8–12 |
| Resposta parcial | 15–25 |
| Desenvolvimento 1 | 40–55 |
| Ponte | 8–12 |
| Desenvolvimento 2 + virada | 50–65 |
| Conclusão | 20–30 |
Escreva já dentro do orçamento; se passar de 200, corte frases inteiras (não comprima a fala). Recalcule o tempo: palavras ÷ 2,9 + 0,3 s por ponto final.

## Formato de entrega
```
# [Título]
Duração estimada: __ s · Palavras: __ · Ritmo alvo: __ ppm
Formato: [1 caso | 2 casos com ponte | procedimento único]

## Narração — pronta para ElevenLabs
(texto corrido, um parágrafo por bloco, sem marcações técnicas além das tags de voz opcionais)

## Narração com blocos e tempos
| Bloco | Tempo | Texto |

## Verificação de fatos
| Afirmação | Fonte | Status (confirmado / qualificado / removido) |

## Legenda do post (Facebook)
Título + 1 linha + pergunta-CTA + 3–5 hashtags
```

## Preparação para ElevenLabs
- Modelo: o mais recente multilíngue disponível na conta (v3 ou superior). Confirme na conta qual modelo e quais *audio tags* são suportadas — não presuma.
- Voz: masculina ou feminina adulta, timbre de documentário, PT-BR nativo. Manter **a mesma voz em todos os episódios** (identidade).
- Configuração inicial sugerida (ajustar de ouvido): estabilidade média, similaridade alta, estilo baixo, velocidade 1,0–1,05.
- Tags de emoção (se o modelo suportar) com parcimônia, no máximo 3 por roteiro: `[curioso]`, `[sério]`, `[aliviado]`. Gere uma versão **sem** tags também.
- Pedir/gerar timestamps por palavra (endpoint com alinhamento ou transcrição posterior) para legenda e corte.
- Revisar pronúncia de termos técnicos e siglas; reescrever foneticamente se necessário ("ânzol" não; teste antes).
