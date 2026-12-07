# Atendente de IA no WhatsApp para clínica odontológica (demo)

Demo do **Plano Agenda Cheia** do estudo [`pesquisa/destrinchando-top5.md`](../pesquisa/destrinchando-top5.md):
um atendente que responde 24h (texto e áudio), marca na agenda, confirma consultas,
remarca, cancela e passa para a recepção quando precisa.

> A clínica em `data/clinica.json` é **fictícia**. Para um cliente real, troque esse arquivo.

## O que ele faz

| Função | Como |
|---|---|
| Responde dúvidas (preço, convênio, endereço, horário) | System prompt montado a partir de `data/clinica.json` |
| Mostra horários livres de verdade | ferramenta `consultar_horarios` (respeita expediente, almoço, feriados, duração do procedimento, especialidade do dentista, 1h de antecedência) |
| Marca, remarca, cancela, confirma | ferramentas `agendar_consulta`, `remarcar_consulta`, `cancelar_consulta`, `confirmar_presenca` |
| Lembrete D-1 com pedido de confirmação | `npm run confirmacoes -- --enviar` (template aprovado pela Meta) |
| Entende áudio | baixa o áudio da Meta e transcreve com a ElevenLabs |
| Passa para humano | `transferir_para_humano` em urgência, reclamação, pedido, dúvida clínica, financeiro; avisa a recepção e fica em silêncio até liberar |
| Relatório mensal para o dono | `npm run relatorio` (pacientes, fora do horário, consultas marcadas, confirmações, transferências) |

**Segurança:** o telefone do paciente nunca vem do modelo, vem do WhatsApp. Ninguém consegue
ver ou mexer na consulta de outra pessoa, mesmo pedindo.

## Rodar o simulador (sem WhatsApp)

```bash
cd agente-whatsapp-odonto
npm install
ant auth login        # ou: export ANTHROPIC_API_KEY=...
npm run chat
```

Comandos no simulador: `/agenda` mostra a agenda, `/liberar` devolve a conversa ao agente
depois de uma transferência, `/novo` troca de paciente, `/sair`.
Para gravar o vídeo-demo com data fixa: `DEMO_AGORA=2026-12-08T21:10 npm run chat`.

Testes (não chamam o Claude): `npm test` · Tipos: `npm run typecheck`

## Colocar no ar com um cliente

1. **Número e API oficial.** No Meta for Developers: criar app → produto WhatsApp → adicionar o
   número da clínica → gerar token permanente (usuário de sistema). Ou contratar um provedor
   oficial (BSP). **Não use API não oficial com cliente pagante** (risco de banimento).
   - Se a recepção continuar usando o app WhatsApp Business no mesmo número, veja o modo de
     *coexistência* da Meta; senão, use uma caixa de entrada compartilhada (ex.: Chatwoot)
     para a recepção responder as conversas transferidas.
2. **Template de lembrete** (categoria Utilidade, idioma pt_BR), com 4 variáveis — texto sugerido
   em `src/jobs/confirmacoes.ts`. O nome vai em `TEMPLATE_CONFIRMACAO`.
3. **Servidor.** Qualquer VPS com Node 20+ (R$ 30–60/mês serve vários clientes). Copie `.env.example`
   para `.env`, preencha e rode `npm run server` atrás de HTTPS (Caddy ou Cloudflare Tunnel).
   Webhook: `https://seu-dominio/webhook`, token de verificação = `WHATSAPP_VERIFY_TOKEN`,
   assine o campo `messages`. Preencha `WHATSAPP_APP_SECRET` para validar a assinatura.
4. **Agendamentos.** Cron diário: `npm run confirmacoes -- --enviar` (ex.: 10h) e, no dia 1º,
   `npm run relatorio` para mandar ao dono.
5. **Recepção.** `NUMERO_RECEPCAO` recebe um aviso a cada transferência. Para devolver a conversa
   ao agente: `POST /liberar/<telefone>` com `Authorization: Bearer $TOKEN_RECEPCAO`.
6. **Agenda real.** `src/agenda.ts` guarda em arquivo JSON. Para Google Agenda ou o sistema da
   clínica, reimplemente os métodos públicos da classe `Agenda` (mesma interface).

## Custos por clínica (estimativa, ver o estudo)

- Mensagens da Meta: confirmação (utilidade) ~US$ 0,0068; reativação (marketing) ~US$ 0,0625.
  Confira a tabela oficial da Meta antes de fechar preço.
- Claude: modelo `claude-opus-5-5` com esforço `low` (variáveis `MODELO` e `ESFORCO`). O prompt da
  clínica fica em cache, então cada mensagem paga só a parte nova da conversa. Meça o gasto real
  no piloto antes de definir a mensalidade.
- Transcrição de áudio: por minuto de áudio na ElevenLabs.

## LGPD — o mínimo para vender a clínica

- Contrato com cláusula de operador de dados (você trata dados em nome da clínica).
- O agente só pede nome; não pede CPF nem dados de saúde, e não dá diagnóstico.
- Conversas ficam em `data/runtime/` no seu servidor; defina retenção (ex.: apagar após 90 dias)
  e não copie para outros lugares.
- A primeira resposta se apresenta como assistente virtual.

## Limites desta demo

- Ainda **não foi testada com o Claude de verdade** (sem chave da API no ambiente em que foi
  construída). Antes de mostrar a um cliente, rode os cenários de `cenarios-de-teste.md`.
- Follow-up de orçamento e reativação (Plano Crescimento) ainda não estão aqui.
- Agenda em arquivo: um único servidor por clínica; sem edição pela recepção (use a API real).
- A transcrição usa o modelo `scribe_v2` da ElevenLabs (variável `STT_MODELO`); confira na
  documentação se esse ainda é o atual.

## Estrutura

```
data/clinica.json        dados da clínica (único arquivo a trocar por cliente)
src/agente.ts            laço com o Claude (ferramentas, histórico, transferência, falhas)
src/ferramentas.ts       definição e execução das ferramentas
src/agenda.ts            horários livres, marcar, remarcar, cancelar, confirmar
src/prompt.ts            system prompt a partir do clinica.json
src/conversas.ts         histórico por telefone; conversa nova após 12h parada
src/whatsapp.ts          Cloud API: ler webhook, assinatura, enviar texto/template, baixar áudio
src/transcricao.ts       áudio → texto (ElevenLabs)
src/server.ts            webhook HTTP
src/cli.ts               simulador no terminal
src/jobs/                lembretes D-1 e relatório mensal
test/                    testes sem chamar o Claude
```
