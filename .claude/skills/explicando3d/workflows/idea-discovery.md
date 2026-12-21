# Workflow — NOVAS IDEIAS

Nunca responda de cabeça: execute as 5 etapas e mostre o que foi verificado.

## Etapa 1 — Consultar o perfil de referência
Siga a escada de `config/reference-sources.md`. Registre o resultado no log de acesso.
- Conseguiu: atualizar `database/published-topics.md` (um item por vídeo visível: título/legenda, data, URL, métricas
  visíveis ou "não visível", tema, formato). Marcar itens novos com a data de hoje.
- Não conseguiu: dizer ao usuário logo no início: "Não consegui acessar o perfil hoje (motivo). As ideias abaixo foram
  cruzadas só com a base local (N temas conhecidos, última verificação: DATA)." Propor o desbloqueio (cartão de rede,
  navegador autenticado ou exportação CSV).

## Etapa 2 — Cruzar com a base
```bash
python3 -I tools/kb.py status
python3 -I tools/kb.py check "palavras do tema"     # para cada candidato
```
Fontes cruzadas: publicados no perfil · vídeos de referência · ideias já sugeridas · conteúdos produzidos · lacunas anotadas.
Um candidato que bate em tema existente só segue se tiver **novo ângulo justificado** (nova descoberta, pergunta, história ou
estrutura — não só título).

## Etapa 3 — Encontrar oportunidades (gerar 15–25 candidatos, mostrar os melhores 5–8)
- **A. Inéditos**: temas fora do inventário, mas dentro do território que funciona (ver `analyzed-patterns.md` §Território).
- **B. Relacionados**: vizinhos de temas que funcionaram (mesma lógica, outro objeto). Ex.: bananeira → outra planta com ciclo
  estranho.
- **C. Novos ângulos**: tema conhecido + mecanismo narrativo diferente (ex.: "como construir" → "o erro que todo mundo comete
  ao construir").
Fontes de inspiração legítimas: perguntas reais do público (comentários, se acessíveis), conhecimento técnico verificável
(agronomia, construção, biologia, física do dia a dia), pesquisa web quando disponível. Todo fato usado no roteiro precisa ser
verdadeiro; se não tiver certeza, marque "checar fato" na ideia.

## Etapa 4 — Avaliar
Rubrica de `config/analysis-standards.md` (8 critérios, /40). Sem previsão de views. Descarte <24/40.

## Etapa 5 — Apresentar (ordem de prioridade) — usar `templates/idea-report-template.md`
Para cada ideia: título provisório · assunto · por que produzir · relação com referências (IDs) · diferença do publicado ·
gancho (frase + imagem do 1º frame) · resumo da narrativa · CTA · potencial de animação · nota por critério.

## Depois
- Registrar cada ideia apresentada em `database/suggested-ideas.md` (ID `Innn`, data, tipo A/B/C, nota, status `sugerida`).
- Commit. Perguntar qual desenvolver (→ DESENVOLVER IDEIA).
