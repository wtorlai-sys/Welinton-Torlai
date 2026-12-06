# Destrinchando as 5 melhores oportunidades

**Data:** 06/12/2026 · Continuação de [`radar-oportunidades-2026-12.md`](./radar-oportunidades-2026-12.md)

Legenda: **[FATO]** dado com fonte · **[ESTIMATIVA]** conta minha com premissas explícitas · **[OPINIÃO]** julgamento.
Câmbio usado nas contas: **US$ 1 = R$ 5,40** (premissa; ajuste ao câmbio do dia).

> **Correção ao relatório anterior:** eu disse que GEO "quase não existe" no Brasil. Estava errado. Já existem agências dedicadas (GeoStack, desde 2023; Conversion lançou serviço para médias e grandes marcas; Citável publica preços). O espaço vazio é mais estreito: **pequenos negócios locais**, que essas agências não atendem. Ajustei a seção 5 abaixo.

---

## Visão geral: as 5 lado a lado

| | 1. Agente WhatsApp (nicho) | 2. Estúdio de vídeo por código | 3. Dublagem de canais | 4. Criativos IA TikTok Shop | 5. GEO local |
|---|---|---|---|---|---|
| **Quem paga** | Clínica / negócio com agenda | Infoprodutor, escola, SaaS, marca | Criador do YouTube (EUA/BR) | Lojista do TikTok Shop | Negócio local |
| **Ticket mensal [ESTIMATIVA]** | R$ 450–900 | R$ 1.500–4.000 | US$ 400–1.200 | R$ 900–1.800 | R$ 400–900 |
| **Margem bruta [ESTIMATIVA]** | 70–85% | 80–90% | 55–75% | 70–85% | 85–95% |
| **Tempo até o 1º real** | 2–4 semanas | 2–3 semanas | 3–6 semanas | 1–3 semanas | 2–4 semanas |
| **Maior risco** | Meta melhorar o agente grátis | Geradores de vídeo IA melhorarem | Dublagem automática grátis do YouTube melhorar | Público rejeitar avatar IA | Difícil provar resultado |
| **Usa o que você já tem** | Pouco (só vídeo de demonstração) | **Muito** (seu pipeline) | Médio (ElevenLabs já conectado) | **Muito** | Pouco |
| **Moeda** | R$ | R$ e US$ | **US$** | R$ | R$ |

---

## 1. Agente de IA no WhatsApp para um nicho

### 1.1 Qual nicho [OPINIÃO com dados]
**Recomendação: clínicas odontológicas** (e, como segunda opção, estética e harmonização).
- **Tamanho:** ~99 mil clínicas e consultórios odontológicos registrados no CFO (ago/2026), 27 mil só em SP; ~468 mil dentistas ativos [FATO, dado do CFO via blog comercial — confirmar no CFO].
- **Dor medida:** faltas. Pesquisa Doctoralia/Feegow 2026: 34% das clínicas têm mais de 11% de faltas; Linx: ~24% de fev. a nov. e até ~40% em dez./jan. [FATO, fontes do setor].
- **Ticket alto por paciente** → poucas consultas recuperadas já pagam o serviço.
- Harmonização orofacial cresce rápido (dentistas especializados em estética facial triplicaram em 2 anos) [FATO].

### 1.2 A oferta (o que você vende, em uma frase)
> **"Sua clínica responde em menos de 1 minuto, 24 horas por dia, confirma toda consulta e recupera orçamentos parados — sem contratar ninguém."**

| Entregável | Plano Essencial | Plano Agenda Cheia | Plano Crescimento |
|---|---|---|---|
| Responde texto e **áudio** 24h (preço, convênio, endereço, procedimentos) | ✅ | ✅ | ✅ |
| Passa para um humano com resumo da conversa | ✅ | ✅ | ✅ |
| Marca consulta direto na agenda (Google Agenda ou sistema da clínica) | — | ✅ | ✅ |
| Confirma consulta 24–48h antes + remarca automaticamente | — | ✅ | ✅ |
| Follow-up de orçamento não fechado (D+2, D+7, D+30) | — | — | ✅ |
| Reativação de pacientes sumidos (campanha mensal) | — | — | ✅ |
| Relatório mensal: consultas marcadas, faltas evitadas, orçamentos recuperados | simples | ✅ | ✅ |
| **Implantação (única vez)** | R$ 500 | R$ 900 | R$ 1.500 |
| **Mensalidade** | R$ 390 | R$ 690 | R$ 990 |

Referências de preço [FATO, fontes de fornecedores]: chatbots de WhatsApp custam de R$ 99 a R$ 2.500/mês; um chatbot de lembrete para clínica aparece a R$ 299/mês. Você cobra mais que a ferramenta que o dono configura sozinho e muito menos que uma recepcionista. O que justifica o preço é a **integração com a agenda e o resultado medido**.

### 1.3 Quanto custa atender cada cliente [ESTIMATIVA]
Premissas: clínica média com 600 conversas/mês, 350 confirmações, 150 mensagens de reativação.

| Item | Base | Custo/mês |
|---|---|---|
| Mensagens de confirmação (categoria "utilidade") | 350 × ~US$ 0,0068 | ~R$ 13 |
| Reativação (categoria "marketing") | 150 × ~US$ 0,0625 | ~R$ 51 |
| Respostas a quem chamou primeiro (serviço) | geralmente grátis ou muito barato dentro da janela de 24h — **confirmar na tabela da Meta** | R$ 0–20 |
| Taxa do provedor oficial da API (BSP) | 10–30% sobre a Meta, ou mensalidade do provedor | R$ 0–100 |
| Modelo de IA (LLM) + transcrição de áudio | ~6.000 trocas de mensagem, modelo pequeno/médio | R$ 30–80 |
| Servidor (VPS + n8n), dividido entre clientes | | R$ 10–20 |
| **Total** | | **~R$ 105–285** |

Preços da Meta por mensagem no Brasil (tabela de 1º/10/2026, via fornecedores): marketing ~US$ 0,0625; utilidade, autenticação e serviço ~US$ 0,0068. As fontes em reais divergem entre si — **use a página oficial da Meta** antes de fechar preço.
→ No Plano Agenda Cheia (R$ 690), sobram **~R$ 400–580 por cliente/mês**.

### 1.4 O argumento de venda em números (use na conversa) [ESTIMATIVA]
> Clínica com 300 consultas/mês × 15% de faltas = **45 faltas**. A R$ 250 por consulta = **R$ 11.250/mês perdidos**.
> Se a confirmação automática evitar só **1 em cada 4 faltas** → R$ 2.800/mês recuperados. **O plano custa R$ 690.**

(Um fornecedor de chatbot afirma que a confirmação automática corta as faltas pela metade; usei 1/4 para ser conservador.)

### 1.5 Ferramentas
- **API oficial do WhatsApp** por um provedor oficial (BSP). **Não use API não oficial (ex.: Evolution API) com cliente pagante:** a Meta baniu 6,8 milhões de contas no 1º semestre de 2025, e soluções fora da API oficial podem levar a banimento permanente [FATO]. Para *demo* e testes internos ela serve.
- **n8n** (self-hosted) para orquestração · **Claude** via API · **Whisper** para áudio · Google Agenda ou API do sistema da clínica · Supabase ou Planilhas para histórico · Metabase ou planilha para o relatório.

### 1.6 Concorrentes e onde você ganha
| Concorrente | Fraqueza que você explora |
|---|---|
| **Meta Business AI** (grátis, no app WhatsApp Business) | Só responde perguntas; não marca na agenda, não confirma, não faz follow-up, não mede resultado |
| Plataformas (Blip, Zenvia, SleekFlow, Respond.io, Digisac) | O dono precisa configurar sozinho; caro ou complexo para clínica pequena |
| Softwares de agenda odontológica com lembrete | Lembrete fixo, sem conversa, sem reativação |
| "Agências de chatbot" genéricas | Não entendem odonto; sem número de resultado |

### 1.7 Prospecção — mensagens prontas
**Passo 0 (teste do cliente oculto):** mande, às 21h, "Oi, quanto custa clareamento?" para 50 clínicas. Anote quem respondeu e em quanto tempo.

**Mensagem 1 (WhatsApp ou Instagram, no dia seguinte):**
> Oi, Dr(a). [Nome]! Ontem às 21h mandei uma mensagem pra clínica perguntando sobre clareamento e a resposta chegou [hoje às 10h / não chegou]. Não é crítica: quase todas as clínicas que testei estão assim. Eu monto um atendente de IA que responde na hora, marca na agenda e confirma as consultas. Posso te mandar um vídeo de 1 minuto mostrando funcionando com os dados da sua clínica?

**Mensagem 2 (se disser sim):** vídeo de 60s **personalizado** (nome e procedimentos da clínica) — feito no seu pipeline Remotion.

**Mensagem 3 (oferta do piloto):**
> Proponho 14 dias grátis. No fim te mostro quantas conversas fora do horário ele respondeu, quantas consultas marcou e quantas faltas evitou. Se não fizer sentido, desligo e você não paga nada.

### 1.8 Objeções → respostas
| Objeção | Resposta |
|---|---|
| "O WhatsApp já tem IA grátis" | "Tem, e ela responde perguntas. A minha marca na agenda, confirma e cobra o retorno do orçamento. É aí que está o dinheiro." |
| "Paciente não gosta de robô" | "Ele avisa que é assistente, passa para a recepção quando o assunto fica sensível, e a recepção vê tudo." |
| "E a LGPD? Dado de saúde…" | "Contrato com cláusula de tratamento de dados, só guardo o necessário para agendar, e nada de prontuário." (Faça isso de verdade: dado de saúde é dado sensível.) |
| "Tá caro" | "Quantas faltas vocês tiveram no mês passado? Se ele evitar 3, já se pagou." |

### 1.9 Números para acompanhar
Por clínica: tempo médio da primeira resposta · % de conversas resolvidas sem humano · consultas marcadas pelo agente · taxa de faltas antes × depois · orçamentos recuperados · cancelamentos (churn) mensais.
**Meta do negócio:** churn < 5%/mês; implantação ≤ 4h por cliente a partir do 5º cliente.

### 1.10 Cenários [ESTIMATIVA]
| | Clientes | Ticket médio | Receita/mês | Lucro bruto/mês |
|---|---|---|---|---|
| Conservador (3 meses) | 3 | R$ 550 | R$ 1.650 | ~R$ 1.100 |
| Realista (9 meses) | 12 | R$ 690 | R$ 8.280 | ~R$ 6.000 |
| Otimista (18 meses) | 35 | R$ 750 | R$ 26.250 | ~R$ 19.000 (já com 1 pessoa de suporte) |

---

## 2. Estúdio de vídeo animado feito por código

### 2.1 Por que você tem vantagem
Seu repositório já tem cenário 3D low-poly, personagem 2D, paleta, legendas e render determinístico. Isso permite fazer **séries** com identidade visual fixa, **versões em vários idiomas** e **variações A/B** com custo marginal perto de zero. Um animador tradicional refaz tudo à mão.
**Licença:** o Remotion é **grátis para pessoa física e empresas de até 3 pessoas, inclusive para uso comercial e automações** [FATO, documentação do Remotion]. Acima disso: US$ 25 por assento/mês, ou o plano Automators (US$ 0,01 por render, mínimo de US$ 100/mês). Na versão 5.0 a licença vai mudar um pouco — acompanhe.

### 2.2 Três produtos com preço fechado
| Produto | Para quem | Entrega | Preço BR [ESTIMATIVA] | Preço exterior [ESTIMATIVA] |
|---|---|---|---|---|
| **Série de shorts com personagem** | Infoprodutor, escola, perfil educativo | 8 shorts/mês de 30–60s, personagem fixo da marca, legenda, 2 idiomas | R$ 2.400/mês | US$ 900/mês |
| **Explainer de produto** | SaaS, app, startup | 1 vídeo de 60–90s + 3 cortes de 15s | R$ 1.800 por projeto | US$ 600–1.200 |
| **Pacote de anúncios** | E-commerce, marca D2C | 10 variações de anúncio de 15–30s (ganchos diferentes) | R$ 1.500/mês | US$ 500/mês |

Referências [FATO, fontes de mercado com grande variação]: freelancers cobram de US$ 950 a US$ 5.000 por minuto de explainer 2D; estúdios, mediana de ~US$ 9.700 por explainer de 60s; no Fiverr, a média de explainer 2D é ~US$ 211 por projeto. **[OPINIÃO]** Posicione-se no meio: mais barato que estúdio, mais consistente que o Fiverr, e vendendo **assinatura** em vez de vídeo avulso.

### 2.3 Custo por vídeo [ESTIMATIVA]
Narração ElevenLabs (~R$ 2–10 por vídeo) + render local (R$ 0) + música licenciada (R$ 0–50/mês em biblioteca) + seu tempo. **A variável que decide o lucro é o tempo:** a meta é ≤ 2h por short a partir do 3º mês, criando templates por cliente.

### 2.4 Onde achar clientes
- **Brasil:** Biblioteca de Anúncios da Meta — busque infoprodutores com anúncios ativos e criativos fracos; escolas e cursinhos; perfis educativos com 10–200 mil seguidores.
- **Exterior:** Upwork/Contra ("animated explainer", "faceless channel animation", "educational shorts"); e-mail direto para SaaS pequenos do Product Hunt.
- **Prova:** seu canal "E se…?" é o portfólio. Cada episódio publicado é uma peça de venda.

**Mensagem pronta (infoprodutor):**
> Vi seu anúncio do [curso]. Fiz uma versão animada de 20 segundos dele, com um personagem da sua marca, pra você ver como fica — segue o link. Faço séries assim toda semana, em português e espanhol. Quer que eu monte 3 variações para você testar no tráfego?

### 2.5 Cenários [ESTIMATIVA]
| | Clientes | Receita/mês |
|---|---|---|
| Conservador | 2 BR | R$ 3.000–4.800 |
| Realista | 3 BR + 2 exterior | ~R$ 7.200 + US$ 1.500 ≈ R$ 15.300 |
| Otimista | Produto vira "envie o texto, receba o vídeo" (SaaS) | Escala sem limite de horas |

**Riscos:** geradores de vídeo com IA ficarem bons e baratos o bastante para o cliente fazer sozinho → defesa: estilo próprio, consistência de personagem e operação inteira (roteiro + entrega + variações), não só "fazer vídeo".

---

## 3. Dublagem e localização de canais (receita em dólar)

### 3.1 O mercado em números
- Faixas de preço com revisão humana: **US$ 3–18/min** (3Play Media), **US$ 11–26/min** (Voquent); estúdios humanos **US$ 15–40/min** [FATO, preços de fornecedores].
- Seu custo de máquina: API ElevenLabs **Dubbing v1 US$ 0,33/min** (29 idiomas) ou **v2 US$ 2,20/min** (92 idiomas) [FATO, página de preços da ElevenLabs — conferir antes].
- Espanhol e português estão entre os idiomas de dublagem mais pedidos, por serem baratos e terem grande alcance [FATO, Voquent].
- **Concorrente grátis:** a dublagem automática do YouTube. Seu produto precisa ser visivelmente melhor: voz clonada do criador, tradução **adaptada** (piadas, unidades, referências), revisão humana nativa, título, descrição e miniatura localizados.

### 3.2 Oferta
| Plano | Entrega | Preço [ESTIMATIVA] |
|---|---|---|
| **Faixa de áudio** | Dublagem PT-BR (ou ES) com voz clonada + revisão, enviada como faixa extra no mesmo vídeo | US$ 8/min |
| **Canal localizado** | Você opera um canal separado em PT/ES (upload, títulos, miniaturas, Shorts) | US$ 600/mês fixo **ou** 40% da receita do canal |
| **Brasileiro → inglês/espanhol** | O mesmo, para criadores brasileiros | R$ 30–45/min |

### 3.3 Conta de um cliente [ESTIMATIVA]
Canal com 8 vídeos de 12 min/mês = 96 min.
- Receita: 96 × US$ 8 = **US$ 768** (~R$ 4.150)
- Máquina: 96 × US$ 2,20 = US$ 211 (pior caso, v2) ou US$ 32 (v1)
- Revisão humana nativa (se terceirizar): ~US$ 10–25 por vídeo → US$ 80–200
- **Margem: ~US$ 370–650/mês por canal**, mais o seu tempo de controle de qualidade.

### 3.4 Clientes-alvo
Canais americanos de **100 mil a 1 milhão de inscritos**, em nichos de RPM alto e conteúdo que não envelhece: finanças pessoais, ciência/educação, tecnologia, culinária, documentários. **Evite o infantil:** tem regras de monetização e de dados mais rígidas.
Filtro rápido: o canal **não** tem faixa de áudio em português, e os comentários têm brasileiros pedindo legenda.

**E-mail pronto (em inglês):**
> Subject: Your video "[título]" in Brazilian Portuguese (sample inside)
> Hi [nome], Brazil is one of YouTube's largest audiences and your channel has no Portuguese track yet. I dubbed 2 minutes of "[título]" in your own cloned voice, human-reviewed by a native speaker — link here. YouTube reports that creators using multi-language audio get over 25% of watch time from other languages. Happy to do your next video for free so you can compare the numbers with the auto-dub.

### 3.5 Cenários [ESTIMATIVA]
| | Canais | Receita/mês |
|---|---|---|
| Conservador | 1 | ~US$ 500 (R$ 2.700) |
| Realista | 4 | ~US$ 2.800 (R$ 15.000) |
| Otimista | 10 + participação na receita de canais localizados | US$ 7.000+ |

**Riscos:** direito de imagem e voz — exija **autorização por escrito** para clonar a voz. Dependência de poucos clientes. A dublagem automática do YouTube melhorando → mitigação: vender **o canal localizado operado** (crescimento), não só o áudio.

---

## 4. Criativos com IA para vendedores do TikTok Shop

### 4.1 O mercado
- Mais de **100 mil vendedores** cadastrados no Brasil; vendas de **R$ 1,58 bi em jun/2026** [FATO, imprensa].
- Moda feminina/lingerie e beleza somam ~30% das vendas; nas lives lideram cosméticos e cozinha [FATO].
- Criadores UGC brasileiros cobram em média **~US$ 82 por vídeo de 30s** (alguns a partir de US$ 24–30); direitos para anúncio pago somam +30–50% [FATO, plataforma Influee — números da própria plataforma].

### 4.2 Escolha de categoria [OPINIÃO]
**Casa, cozinha, utilidades e gadgets de beleza (escovas, aparelhos, organizadores).**
Motivo: o vídeo vende pela **demonstração do produto**, que dá para fazer com o produto real + animação/legenda + narração. **Evite moda e lingerie com avatar de IA:** mostrar roupa num corpo gerado por IA engana o comprador e é exatamente onde o público mais rejeita.

### 4.3 Oferta
| Pacote | Entrega | Preço [ESTIMATIVA] |
|---|---|---|
| **Teste** | 4 vídeos de um produto, 4 ganchos diferentes | R$ 390 |
| **Mensal** | 12 vídeos/mês (3 produtos × 4 ganchos), legendas, versões para anúncio | R$ 1.290/mês |
| **Mensal + afiliados** | O mesmo + recrutar e enviar briefing a 20 afiliados por mês | R$ 1.290 + 3–5% das vendas atribuídas |

Fica **abaixo do UGC humano** por vídeo (R$ 107 × 12 = R$ 1.290 vs. ~R$ 440 por vídeo de um criador médio) e você entrega volume, que é o que o algoritmo pede.

### 4.4 Formato de produção (sem aparecer)
1. Filmagem simples do produto real (o lojista manda 30s de celular ou você recebe uma amostra)
2. Gancho animado nos primeiros 2s (seu pipeline: texto 3D, personagem, contador, "antes/depois")
3. Narração ElevenLabs + legenda palavra a palavra
4. 4 variações de gancho por produto
5. Selo "conteúdo gerado com IA" quando houver (o TikTok rotula automaticamente o que sai do Symphony; siga as regras de divulgação)

### 4.5 Prospecção
Abra o TikTok Shop, filtre a categoria, encontre lojas com **produto bom e poucos vídeos**, ou com vídeos só de foto estática. Faça **2 vídeos grátis do produto delas** e mande:
> Fiz esses 2 vídeos do seu [produto] pra você testar no TikTok Shop. Se algum vender, faço 12 por mês com ganchos diferentes. Pode postar à vontade.

### 4.6 Cenários [ESTIMATIVA]
| | Lojas | Receita/mês |
|---|---|---|
| Conservador | 2 | R$ 2.600 |
| Realista | 6 | R$ 7.700 + comissões |
| Otimista | 15 + operação de afiliados | R$ 20.000+ |

**Riscos:** o lojista culpar o vídeo por um produto ruim → aceite só produtos com avaliação boa. Mudança de regra do TikTok sobre conteúdo de IA. Churn alto em e-commerce pequeno → cobre o teste adiantado e o mensal no Pix Automático.

---

## 5. GEO — fazer a IA recomendar negócios locais

### 5.1 Situação real no Brasil
- Já existem agências dedicadas (GeoStack, Conversion, Citável, Brasil GEO, entre outras), focadas em **médias e grandes marcas** [FATO; os rankings da imprensa parecem conteúdo patrocinado].
- Só **1,2% das empresas brasileiras** teriam alguma otimização estruturada para IA [FATO, número citado num ranking da Band — fonte primária não identificada].
- O tráfego vindo de IAs **ainda é pequeno perto do Google**, mas já gera venda [FATO, debate no Reportei].

**[OPINIÃO] Conclusão:** GEO sozinho é difícil de vender para pequeno negócio, porque o resultado é difícil de mostrar. Venda **"Presença local + IA"**: Google Perfil da Empresa (que alimenta as respostas de IA do Google) + avaliações + página de perguntas frequentes + medição mensal nas IAs. É um serviço que o dono entende.

### 5.2 Oferta
| Item | Diagnóstico (R$ 390, ou grátis como isca) | Mensal (R$ 590) |
|---|---|---|
| Teste de 30 perguntas reais ("melhor dentista para implante em [bairro]") no ChatGPT, Gemini, Perplexity e AI Overviews | ✅ | refeito todo mês |
| Comparação com 3 concorrentes | ✅ | ✅ |
| Otimização do Google Perfil da Empresa (categorias, serviços, fotos, posts) | — | ✅ |
| Rotina de pedido de avaliações (pode usar o agente de WhatsApp da ideia 1) | — | ✅ |
| Página de perguntas frequentes e dados estruturados no site | — | ✅ |
| Cadastro em diretórios e guias locais | — | ✅ |
| Relatório: "em quantas das 30 perguntas a IA cita você" | ✅ | ✅ |

### 5.3 Automação
Script (n8n ou Python) que roda as 30 perguntas por API nos modelos disponíveis, guarda as respostas, conta menções a você e aos concorrentes e gera o relatório. Custo: centavos por cliente/mês. **Seu tempo vai para a otimização, não para a medição.**

### 5.4 Combinação com a ideia 1 [OPINIÃO]
Mesmo cliente, mesma conversa de venda: "o agente atende e confirma quem chega; o GEO faz chegar mais gente". Pacote combinado **R$ 1.090/mês** (em vez de R$ 690 + R$ 590) aumenta o ticket e reduz o churn.

### 5.5 Cenários [ESTIMATIVA]
| | Clientes | Receita/mês |
|---|---|---|
| Conservador | 2 | R$ 1.180 |
| Realista | 8 | R$ 4.720 |
| Otimista | 25 + revenda para agências de marketing (white label) | R$ 15.000+ |

**Riscos:** as respostas das IAs variam de um dia para o outro (meça sempre pela média de várias rodadas); prometer posição é antiético e impossível — prometa **processo e medição**.

---

## 6. Como as 5 se encaixam (o "sistema")

```
           Seu pipeline de vídeo (Remotion + IA)
                 │  produz demos, portfólio e anúncios para todos
     ┌───────────┼──────────────────────────────┐
     ▼           ▼                              ▼
 [2] Estúdio  [4] Criativos TikTok Shop   [3] Dublagem (US$)
                                                │
 [1] Agente WhatsApp ◄────── mesmo cliente ────► [5] GEO local
     (receita recorrente em R$; vira micro-SaaS do nicho depois)
```

### Recomendação de sequência [OPINIÃO]
1. **Semanas 1–4:** ideia **1 (odonto)** como motor de R$ recorrente + ideia **3 (dublagem)** como motor de US$. São independentes, uma não come o tempo de venda da outra.
2. **Mês 2:** adicionar a **5** como extra para os clientes da 1.
3. **Mês 2–3:** se a 3 travar, trocar por **2** (estúdio) para o exterior; a **4** entra se a 1 não fechar clientes em 30 dias, porque vende mais rápido.

### Critérios de decisão no dia 30
| Resultado | Decisão |
|---|---|
| ≥ 2 clientes pagantes em uma das ideias | Dobrar o tempo nela, pausar a mais fraca |
| Pilotos aceitos, mas ninguém pagou | O problema é preço ou prova → refazer a oferta com o resultado do piloto |
| < 2 conversas por 50 abordagens | O problema é nicho ou canal → mudar de nicho, não de modelo |

---

## Fontes
- WhatsApp/Meta preços: [Leadsales](https://leadsales.io/pt/blog/whatsapp-business-api-preco/), [AiSensy](https://m.aisensy.com/blog/pt/preco-api-whatsapp/), [ChatMaxima](https://chatmaxima.com/pt-br/whatsapp-api-pricing/brazil/), [eesel](https://www.eesel.ai/pt/blog/precos-whatsapp-business-api), [Message Central](https://www.messagecentral.com/pt-br/blog/whatsapp-business-api-pricing-brazil)
- Preço de chatbots: [SocialHub](https://www.socialhub.pro/blog/quanto-custa-chatbot-whatsapp-2026/), [SleekFlow](https://sleekflow.io/pt-br/blog/quanto-custa-um-chatbot-para-whatsapp), [Digisac](https://digisac.com.br/blog/quanto-custa-um-chatbot-para-whatsapp-e-como-calcular-o-retorno), [Hora de Codar – conta VPS/n8n/tokens](https://horadecodar.com.br/custo-atendimento-ia-whatsapp/), [Asaas – chatbot clínica R$ 299](https://www.asaas.com/c/094698721890)
- Banimento: [Estado de Minas](https://www.em.com.br/mundo-corporativo/2026/02/7361830-banimento-de-numeros-no-whatsapp-dispara-no-brasil.html), [Zenvia](https://zenvia.com/blog/numero-banido-do-whatsapp/)
- Odontologia e faltas: [Scrap.io – dados CFO](https://scrap.io/pt/lista-de-dentistas), [O Hoje](https://ohoje.com/2026/03/02/mercado-estetica-e-odontologia/), [Bem Paraná – estética facial](https://www.bemparana.com.br/bem-estar/saude-e-beleza/com-mercado-superaquecido-triplica-numero-de-dentistas-especializados-em-estetica-facial/), [Acontecendo Aqui – 32% da agenda](https://acontecendoaqui.com.br/empreendedorismo/alerta-falta-de-pacientes-pode-comprometer-ate-32-da-agenda-de-clinicas-no-pais/), [Medicina S/A – faltas nas férias](https://medicinasa.com.br/absenteismo-clinicas/), [Medicina S/A – R$ 144 mil](https://medicinasa.com.br/agendamento-consultas/), [PUC-Rio](https://www.maxwell.vrac.puc-rio.br/32440/32440.PDF)
- Remotion: [Licença – preços](https://www.remotion.dev/docs/license/pricing), [FAQ](https://www.remotion.dev/docs/license/faq)
- Preço de animação: [ManyPixels](https://www.manypixels.co/blog/motion-design/cost), [Yum Yum Videos](https://www.yumyumvideos.com/how-much-does-animation-cost-per-minute-of-video), [ContentBeta](https://www.contentbeta.com/blog/explainer-video-cost/), [Fiverr](https://www.fiverr.com/resources/guides/costs/2d-animation)
- Dublagem: [ElevenLabs API pricing](https://elevenlabs.io/pricing/api), [ElevenLabs – custo de dublagem](https://elevenlabs.io/docs/help-center/product/dubbing/how-much-does-dubbing-cost.md), [3Play Media](https://www.3playmedia.com/plans-pricing/), [Voquent](https://www.voquent.com/blog/?p=5182), [Fluxnote](https://fluxnote.io/guides/ai-video-dubbing-multiple-languages)
- TikTok Shop e UGC: [bpmoney](https://bpmoney.com.br/?p=439352), [NSC Total](https://www.nsctotal.com.br/economia/tiktok-shop-gira-r-19-bilhoes-em-vendas-por-ano-e-aquece-disputa-no-varejo-no-brasil), [Central do Varejo](https://centraldovarejo.com.br/reajuste-do-tiktok-shop-pesa-na-escolha-do-pequeno-lojista-entre-marketplaces/), [Influee – tarifas UGC](https://influee.co/br/blog/ugc-price), [Influee – Brasil](https://influee.co/br/ugc-creator/paises/brasil)
- GEO no Brasil: [Band – agências de GEO](https://www.band.com.br/ciencia-e-tecnologia/as-melhores-agencias-de-geo-do-brasil-em-2026), [Conversion](https://www.conversion.com.br/blog/servico-de-geo), [Meio & Mensagem](https://www.meioemensagem.com.br/comunicacao/como-as-agencias-se-estruturam-para-a-era-do-geo-e-aeo), [Nosso Meio](https://nossomeio.com.br/a-maioria-das-agencias-esta-vendendo-geo-errado-e-os-dados-explicam-por-que/), [RD Station](https://www.rdstation.com/blog/marketing/seo/geo/), [Reportei](https://reportei.com/?p=89507)
