# Template — Storyboard e planejamento da animação

## Antes de começar
1. Narração final aprovada e com tempos por frase (estimados a 3 palavras/s, ou reais do ElevenLabs).
2. Ficha de episódio preenchida (`visual/fichas_personagens.md`).
3. Regra: **1 frase (ou meia frase longa) = 1 cena**. Cena de 1,5–4 s; até 6 s só se houver ação contínua (gesto delicado, transformação).
4. Escalas: alternar contexto / macro / POV / corte / diagrama a cada 2–3 cenas. Nunca 3 cenas seguidas na mesma escala e mesmo ângulo.
5. Cada cena precisa de: **ação** (algo muda de estado), **movimento de câmera** e **função narrativa**.

## Campos obrigatórios por cena
```
### CENA NN — [nome curto]                       [início → fim] (duração)
Narração: "trecho exato"
Função narrativa: (gancho / resposta / passo N / ponte / virada / clímax / fecho)
Na tela: (o que o espectador vê, em 1–2 frases)
Paciente/mãos: (conforme ficha do episódio: lado, estado da lesão, expressão se aparecer o rosto)
Ambiente: (ficha)
Objetos: (com escala da ficha; marcar o objeto-foco)
Ação dos personagens: (verbos, em ordem, com quadro aproximado: "0–15f: ... 15–40f: ...")
Movimento de câmera: (tipo, de→para, easing, FOV)
Movimento dos objetos:
Iluminação: (preset + variação)
Efeitos visuais: (partículas, fluido, bloom, shake…)
Transição de saída: (corte seco | mergulho | rima visual)
SFX: (eventos sincronizados, quadro)
Legenda: (posição Y; palavra-foco em coral)
Prompt: (ver templates/prompts_animacao.md)
```

## Tabela-resumo (entregar antes das cenas detalhadas)
| # | Tempo | Escala | Narração (resumo) | Ação principal | Câmera | Objeto-foco / escala |
|---|---|---|---|---|---|---|

## Checks do storyboard
- [ ] Toda frase tem imagem literal do que é dito, no mesmo instante.
- [ ] Quadro 1 = imagem-clímax (spoiler) e já tem movimento.
- [ ] Nenhuma cena é "imagem parada com zoom". Toda cena tem ação de personagem ou objeto.
- [ ] Mergulho (assinatura) usado no máximo 2×.
- [ ] Último plano rima com o primeiro.
- [ ] Continuidade: lado da lesão, figurino, escala do objeto-chave.
