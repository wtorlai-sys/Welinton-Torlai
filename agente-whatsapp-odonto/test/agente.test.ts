// Testa a MECÂNICA do laço do agente com um cliente falso (respostas roteirizadas).
// Não mede a qualidade das respostas do Claude: para isso, use `npm run chat`
// e os cenários de cenarios-de-teste.md com uma chave real.

import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import type Anthropic from "@anthropic-ai/sdk";
import { Agenda } from "../src/agenda.ts";
import { Atendente } from "../src/agente.ts";
import { carregarClinica } from "../src/clinica.ts";
import { Conversas } from "../src/conversas.ts";
import type { Evento } from "../src/eventos.ts";
import { localParaDate } from "../src/tempo.ts";

const clinica = carregarClinica();
const relogio = () => localParaDate("2026-12-08T21:10", clinica.fuso_utc); // terça à noite: fechada

type Bloco = Record<string, unknown>;
function clienteFalso(roteiro: { stop_reason: string; content: Bloco[] }[]) {
  const pedidos: any[] = [];
  const cliente = {
    beta: {
      messages: {
        create: async (params: any) => {
          pedidos.push(structuredClone(params));
          const r = roteiro.shift();
          if (!r) throw new Error("roteiro acabou");
          return { id: "msg", type: "message", role: "assistant", model: params.model, usage: {}, stop_details: null, ...r };
        },
      },
    },
  } as unknown as Anthropic;
  return { cliente, pedidos };
}

function montar(roteiro: { stop_reason: string; content: Bloco[] }[]) {
  const { cliente, pedidos } = clienteFalso(roteiro);
  const agenda = new Agenda(clinica, relogio);
  const conversas = new Conversas(mkdtempSync(path.join(tmpdir(), "conv-")));
  const eventos: Evento[] = [];
  const transferencias: unknown[] = [];
  const at = new Atendente({ clinica, agenda, conversas, relogio, cliente, registrar: (e) => eventos.push(e), aoTransferir: (t) => transferencias.push(t) });
  return { at, agenda, conversas, pedidos, eventos, transferencias };
}

test("ferramenta → resultado → resposta, com histórico só crescendo", async () => {
  const { at, agenda, conversas, pedidos } = montar([
    { stop_reason: "tool_use", content: [{ type: "thinking", thinking: "", signature: "s1" }, { type: "tool_use", id: "t1", name: "consultar_horarios", input: { procedimento: "avaliacao", dentista: null, a_partir_de: null, periodo: "manha" } }] },
    { stop_reason: "tool_use", content: [{ type: "tool_use", id: "t2", name: "agendar_consulta", input: { paciente: "Maria Souza", procedimento: "avaliacao", dentista: null, inicio: "2026-12-09T08:00" } }] },
    { stop_reason: "end_turn", content: [{ type: "text", text: "Pronto, Maria! Marcado para *quarta, 09/12 às 08:00*." }] },
  ]);
  const r = await at.responder("5511999990001", "quero marcar avaliação amanhã cedo, sou Maria Souza", { nomeContato: "Maria" });
  assert.equal(r.resposta, "Pronto, Maria! Marcado para *quarta, 09/12 às 08:00*.");
  assert.equal(agenda.proximasDoTelefone("5511999990001").length, 1);

  // A entrada do paciente leva data/hora e situação da clínica
  const primeira = pedidos[0].messages[0].content as string;
  assert.match(primeira, /\[agora: terça, 08\/12 às 21:10 — clínica fechada\]/);
  assert.match(primeira, /\[nome no WhatsApp: Maria\]/);

  // Cada pedido estende o anterior sem alterar nada (prefixo idêntico)
  for (let i = 1; i < pedidos.length; i++)
    assert.deepEqual(pedidos[i].messages.slice(0, pedidos[i - 1].messages.length), pedidos[i - 1].messages);
  // O bloco de raciocínio volta intacto
  assert.equal(pedidos[1].messages[1].content[0].signature, "s1");
  // Parâmetros da chamada
  assert.equal(pedidos[0].model, "claude-opus-5-5");
  assert.equal(pedidos[0].fallbacks, "default");
  assert.equal(pedidos[0].output_config.effort, "low");

  const salva = conversas.carregar("5511999990001", relogio());
  assert.equal(salva.mensagens.length, 6); // user, assistant, tool_result, assistant, tool_result, assistant
});

test("erro de ferramenta volta como is_error para o modelo corrigir", async () => {
  const { at, pedidos } = montar([
    { stop_reason: "tool_use", content: [{ type: "tool_use", id: "t1", name: "agendar_consulta", input: { paciente: "Rui", procedimento: "avaliacao", dentista: null, inicio: "2026-12-08T09:00" } }] },
    { stop_reason: "end_turn", content: [{ type: "text", text: "Esse horário já passou. Posso ver outro?" }] },
  ]);
  await at.responder("5511999990002", "marca hoje 9h");
  const resultado = pedidos[1].messages.at(-1).content[0];
  assert.equal(resultado.is_error, true);
  assert.match(resultado.content, /passou/);
});

test("transferência: avisa a recepção e o agente fica em silêncio até liberar", async () => {
  const { at, conversas, transferencias, pedidos } = montar([
    { stop_reason: "tool_use", content: [{ type: "tool_use", id: "t1", name: "transferir_para_humano", input: { motivo: "urgencia", resumo: "Dente quebrado por pancada", urgente: true } }] },
    { stop_reason: "end_turn", content: [{ type: "text", text: "Já avisei a equipe." }] },
    { stop_reason: "end_turn", content: [{ type: "text", text: "De volta com você!" }] },
  ]);
  const r1 = await at.responder("5511999990003", "caí e quebrei o dente");
  assert.equal(r1.transferencia?.urgente, true);
  assert.equal(transferencias.length, 1);
  const r2 = await at.responder("5511999990003", "alguém aí?");
  assert.equal(r2.resposta, null);
  assert.equal(pedidos.length, 2);
  conversas.liberar("5511999990003", relogio());
  const r3 = await at.responder("5511999990003", "obrigado");
  assert.equal(r3.resposta, "De volta com você!");
  // A mensagem recebida durante o atendimento humano entra junto no próximo pedido
  const ultimas = pedidos[2].messages.slice(-2).map((m: any) => m.content);
  assert.match(ultimas[0], /alguém aí\?/);
  assert.match(ultimas[1], /obrigado/);
});

test("falha da API: mensagem de desculpas, recepção avisada, histórico continua válido", async () => {
  const { at, conversas, transferencias } = montar([
    { stop_reason: "tool_use", content: [{ type: "tool_use", id: "t1", name: "minhas_consultas", input: {} }] },
    // roteiro acaba -> a segunda chamada lança erro
  ]);
  const r = await at.responder("5511999990004", "tenho consulta marcada?");
  assert.match(r.resposta ?? "", /problema/);
  assert.equal(transferencias.length, 1);
  const c = conversas.carregar("5511999990004", relogio());
  const ultima = c.mensagens.at(-1) as any;
  assert.equal(ultima.role, "user");
  assert.equal(ultima.content[0].type, "tool_result"); // nenhum tool_use ficou sem resultado
});

test("recusa do modelo vira transferência", async () => {
  const { at, transferencias } = montar([{ stop_reason: "refusal", content: [] }]);
  const r = await at.responder("5511999990005", "...");
  assert.match(r.resposta ?? "", /recepção/);
  assert.equal(transferencias.length, 1);
});
