# DNA criativo — Homo Sapiens

> Síntese da engenharia reversa (`comparacao_dos_videos.md`) + identidade própria.
> **Regra mestra:** herdamos a *estrutura* (pergunta, processo, ponte, corte seco). Não herdamos *aparência* nem *conteúdo*.

## 0. Aviso de diferença em relação às referências
As referências **não são low poly**: são renders 3D estilizados-realistas de partes do corpo isoladas, sem personagens de corpo inteiro. O pedido da operação é **3D low poly com personagens que andam e agem**. Isso é ótimo para originalidade, mas muda a linguagem: perdemos o "realismo nojento" e ganhamos **ação de personagem, humor físico leve e clareza de diagrama**. As regras abaixo compensam essa troca.

## 1. Identidade visual — "Low poly de estúdio"
- **Geometria low poly facetada** (flat shading, faces visíveis), mas **acabamento premium**: bevel pequeno nas arestas principais, oclusão ambiente, sombras suaves, profundidade de campo leve. Nunca "jogo de 2005".
- **Personagens 3D de corpo inteiro**, proporção estilizada (~5 cabeças de altura), mãos grandes e legíveis, rosto simples com olhos, sobrancelhas e boca **de geometria** (expressões por troca de forma). Elenco fixo em `visual/fichas_personagens.md`.
- **Três escalas por vídeo (herdado):** (1) **mundo** — personagem inteiro num cenário low poly; (2) **macro** — a parte do corpo em close, ainda low poly; (3) **interior** — corte anatômico/"por dentro" em estilo diagrama low poly (camadas como fatias de bolo facetadas).
- **Fundo-assinatura:** cenário real low poly nas cenas de mundo; nas cenas macro/interior, **estúdio infinito verde-água → creme** (não azul-céu).
- **Cor de foco:** coral `#FF5A3C` só no elemento que a narração está nomeando (a farpa, o ferrão, o anzol). Ver paleta em `visual/guia_consistencia_visual.md`.
- **9:16, 1080×1920, 30 fps**, assunto na coluna central, nada essencial nos 14% de cima, 20% de baixo e 10% da direita (área segura do Facebook, ver `workflows/adaptacao_facebook.md`).

## 2. Identidade narrativa
1. **Gancho = pergunta-título + imagem-clímax no quadro 1.** Pergunta em ≤ 12 palavras, ≤ 3 s.
2. **Resposta parcial em até 8 s** — o espectador ganha algo cedo.
3. **Uma frase = uma ação visível = um plano.** Se a frase não pode ser animada, ela sai.
4. **Escalada:** cada passo é mais intenso, mais interno ou mais surpreendente que o anterior.
5. **Ponte a 40–50%** (escolher 1): *caso parecido* ("Algo parecido acontece quando…"), *caso mais extremo* ("Mas tem um caso ainda mais estranho…"), *o porquê por dentro* ("E o motivo está aqui dentro…").
6. **Uma quebra de expectativa obrigatória:** o erro comum, o mito desmentido ou o corpo fazendo algo inesperado.
7. **Final:** advertência útil OU tranquilização OU fato-número que volta para o espectador → **corte seco ≤ 0,5 s**.
8. **CTA:** nunca genérica na narração. Se houver, é **contextual** e curta, e vai preferencialmente na legenda do post (ver `workflows/adaptacao_facebook.md`).
9. **Linguagem:** PT-BR de conversa, "você", frases de 6–14 palavras, termo técnico só com tradução colada ("a córnea, a janelinha da frente do olho").
10. **Ritmo:** 165–180 palavras/min; 160–200 palavras para 55–70 s.

## 3. Identidade editorial
**Núcleo (herdado e validado pela referência):** corpo humano sob agressão, procedimentos médicos vistos por dentro, corpo estranho no corpo, "o que acontece se…".
**Expansão (identidade própria):**
- *Bicho vs corpo* — picadas, ferrões, parasitas, mordidas (forte apelo BR: carrapato, escorpião, água-viva, bicho-de-pé).
- *Por dentro dos objetos* — panela de pressão, airbag, extintor, micro-ondas, para-raios.
- *Limites do corpo* — calor, frio, pressão, altitude, força G, jejum.
- *Antes de existir* — o que se usava antes do sabão, da anestesia, da geladeira.
- *Fenômenos do dia a dia* — dedo enrugado na água, soluço, câimbra, "choque" na maçaneta.
- *Profissões por dentro* — o que o bombeiro/dentista/mergulhador faz em X.
**Proibido:** conselho médico de dose/receita, procedimento caseiro arriscado mostrado como tutorial, sensacionalismo que distorça o fato, temas de tragédia real com vítimas identificáveis.

## 4. Assinaturas Homo Sapiens (o que nos diferencia)
1. **O "Zé" (homem comum low poly)** sofre a situação no mundo antes de mergulharmos no corpo — a referência não tem isso.
2. **Transição-mergulho:** câmera atravessa a pele por um "portal" de facetas que se abrem (troca de escala animada em 10–15 quadros), em vez de só cortar. Usar no máximo 2× por vídeo.
3. **Contador/legenda de dado** em cartão low poly (ex.: "2 segundos") quando houver número.
4. **Paleta verde-água + coral** em vez de azul-céu.
5. **Final com rima visual:** o último plano repete o enquadramento do primeiro, já resolvido.
