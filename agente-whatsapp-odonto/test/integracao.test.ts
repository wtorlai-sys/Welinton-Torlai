// Testes que não chamam o Claude: webhook, assinatura, ferramentas, prompt e relatório.

import { test } from "node:test";
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { Agenda } from "../src/agenda.ts";
import { carregarClinica } from "../src/clinica.ts";
import { Conversas } from "../src/conversas.ts";
import type { Evento } from "../src/eventos.ts";
import { executarFerramenta, FERRAMENTAS } from "../src/ferramentas.ts";
import { resumirMes } from "../src/jobs/relatorio.ts";
import { montarSystemPrompt } from "../src/prompt.ts";
import { localParaDate } from "../src/tempo.ts";
import { assinaturaValida, lerWebhook } from "../src/whatsapp.ts";

const clinica = carregarClinica();
const agora = () => localParaDate("2026-12-08T14:30", clinica.fuso_utc);

test("lê texto, áudio e resposta de botão do webhook; ignora status", () => {
  const corpo = {
    entry: [{ changes: [{ value: {
      contacts: [{ wa_id: "5511999990001", profile: { name: "Maria" } }],
      messages: [
        { id: "m1", from: "5511999990001", timestamp: "1765200000", type: "text", text: { body: "Oi, quero marcar" } },
        { id: "m2", from: "5511999990001", timestamp: "1765200001", type: "audio", audio: { id: "AUD1" } },
        { id: "m3", from: "5511999990001", timestamp: "1765200002", type: "button", button: { text: "SIM" } },
      ],
    } }, { value: { statuses: [{ id: "x", status: "read" }] } }] }],
  };
  const ms = lerWebhook(corpo);
  assert.equal(ms.length, 3);
  assert.deepEqual([ms[0].tipo, ms[0].texto, ms[0].nome], ["texto", "Oi, quero marcar", "Maria"]);
  assert.equal(ms[1].audioId, "AUD1");
  assert.equal(ms[2].texto, "SIM");
});

test("assinatura do webhook", () => {
  const corpo = Buffer.from('{"a":1}');
  const assinatura = "sha256=" + createHmac("sha256", "segredo").update(corpo).digest("hex");
  assert.ok(assinaturaValida(corpo, assinatura, "segredo"));
  assert.ok(!assinaturaValida(corpo, assinatura, "outro"));
  assert.ok(!assinaturaValida(corpo, undefined, "segredo"));
});

test("ferramentas: esquemas estritos e válidos", () => {
  for (const f of FERRAMENTAS) {
    const s = f.input_schema as { additionalProperties?: boolean; required?: string[]; properties?: Record<string, unknown> };
    assert.equal(f.strict, true, f.name);
    assert.equal(s.additionalProperties, false, f.name);
    assert.deepEqual([...(s.required ?? [])].sort(), Object.keys(s.properties ?? {}).sort(), `${f.name}: todo campo deve ser obrigatório no modo estrito`);
  }
});

test("ferramentas usam o telefone da conversa, não um informado pelo modelo", async () => {
  const agenda = new Agenda(clinica, agora);
  const eventos: Evento[] = [];
  let transferido = false;
  const ctx = (telefone: string) => ({ telefone, agenda, fusoUtc: -3, agora, registrar: (e: Evento) => eventos.push(e), aoTransferir: () => (transferido = true) });

  const h = await executarFerramenta("consultar_horarios", { procedimento: "avaliacao", dentista: null, a_partir_de: null, periodo: "manha" }, ctx("1"));
  const inicio = JSON.parse(h.conteudo)[0].inicio;
  const ag = await executarFerramenta("agendar_consulta", { paciente: "Maria Souza", procedimento: "avaliacao", dentista: null, inicio }, ctx("5511999990001"));
  assert.equal(ag.erro, false);
  const id = JSON.parse(ag.conteudo).consulta_id;

  const deOutro = await executarFerramenta("cancelar_consulta", { consulta_id: id }, ctx("5511000000000"));
  assert.equal(deOutro.erro, true);
  const minhas = await executarFerramenta("minhas_consultas", {}, ctx("5511999990001"));
  assert.match(minhas.conteudo, new RegExp(id));

  await executarFerramenta("transferir_para_humano", { motivo: "urgencia", resumo: "Dor forte", urgente: true }, ctx("5511999990001"));
  assert.ok(transferido);
  assert.deepEqual(eventos.map((e) => e.tipo), ["consulta_agendada", "transferido_humano"]);
});

test("conversa nova depois de 12h parada, mas mantém a recepção no controle", () => {
  const dir = mkdtempSync(path.join(tmpdir(), "conv-"));
  const conv = new Conversas(dir);
  const t0 = new Date("2026-12-08T12:00:00Z");
  const c = conv.carregar("5511999990001", t0);
  c.mensagens.push({ role: "user", content: "oi" });
  conv.salvar(c);
  assert.equal(conv.carregar("5511999990001", new Date("2026-12-08T20:00:00Z")).mensagens.length, 1);
  assert.equal(conv.carregar("5511999990001", new Date("2026-12-09T13:00:00Z")).mensagens.length, 0);
});

test("prompt traz dados da clínica e não tem data (para ficar no cache)", () => {
  const p = montarSystemPrompt(clinica);
  assert.match(p, /Clínica Sorriso Vivo/);
  assert.match(p, /avaliacao/);
  assert.doesNotMatch(p, /2026-12-08|agora:/);
});

test("relatório do mês", () => {
  const ev = (tipo: Evento["tipo"], local: string, dados?: Record<string, unknown>, telefone = "1"): Evento => ({ tipo, em: "", local, telefone, dados });
  const r = resumirMes(
    [
      ev("mensagem_recebida", "2026-12-08T21:00", { dentro_do_horario: false, audio: true }),
      ev("mensagem_recebida", "2026-12-09T10:00", { dentro_do_horario: true }, "2"),
      ev("resposta_enviada", "2026-12-09T10:00", { segundos: 4 }),
      ev("resposta_enviada", "2026-12-09T10:00", { segundos: 6 }),
      ev("consulta_agendada", "2026-12-09T10:00"),
      ev("transferido_humano", "2026-12-09T10:00", { urgente: true }),
      ev("consulta_agendada", "2026-11-30T10:00"),
    ],
    "2026-12",
  );
  assert.equal(r.pacientes_atendidos, 2);
  assert.equal(r.fora_do_horario, 1);
  assert.equal(r.audios, 1);
  assert.equal(r.tempo_medio_resposta_s, 5);
  assert.equal(r.consultas_agendadas, 1);
  assert.equal(r.transferencias_urgentes, 1);
});
