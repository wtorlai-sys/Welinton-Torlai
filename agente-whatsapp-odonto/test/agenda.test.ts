import { test } from "node:test";
import assert from "node:assert/strict";
import { Agenda, ErroAgenda } from "../src/agenda.ts";
import { carregarClinica } from "../src/clinica.ts";
import { localParaDate } from "../src/tempo.ts";

const clinica = carregarClinica();
// Terça, 08/12/2026, 14:30 (horário de Brasília)
const relogio = () => localParaDate("2026-12-08T14:30", clinica.fuso_utc);
const nova = () => new Agenda(clinica, relogio);
const TEL = "5511999990001";

test("não oferece horário no passado nem com menos de 1h de antecedência", () => {
  const h = nova().horariosLivres({ procedimento: "avaliacao" });
  assert.equal(h[0].inicio, "2026-12-08T15:30");
});

test("respeita almoço e fim do expediente", () => {
  const h = nova().horariosLivres({ procedimento: "limpeza", a_partir_de: "2026-12-09", dias: 1, limite: 12 });
  const inicios = h.map((x) => x.inicio.slice(11));
  assert.ok(!inicios.includes("11:30"), "limpeza de 60 min às 11:30 invadiria o almoço");
  assert.ok(!inicios.includes("12:00"));
  assert.ok(inicios.includes("13:00"));
});

test("domingo e feriado não têm horário", () => {
  const ag = nova();
  assert.equal(ag.horariosLivres({ procedimento: "avaliacao", a_partir_de: "2026-12-13", dias: 1 }).length, 0); // domingo
  assert.equal(ag.horariosLivres({ procedimento: "avaliacao", a_partir_de: "2026-12-25", dias: 1 }).length, 0); // Natal
});

test("filtra por período", () => {
  const h = nova().horariosLivres({ procedimento: "avaliacao", a_partir_de: "2026-12-10", periodo: "noite", dias: 1 });
  assert.ok(h.length > 0 && h.every((x) => x.inicio.slice(11) >= "18:00")); // quinta vai até 20h
});

test("só oferece dentista que faz o procedimento", () => {
  const h = nova().horariosLivres({ procedimento: "implante", limite: 12 });
  assert.ok(h.every((x) => x.dentista === "bruno"));
  assert.throws(() => nova().horariosLivres({ procedimento: "implante", dentista: "ana" }), ErroAgenda);
});

test("agendar ocupa o horário e evita conflito", () => {
  const ag = nova();
  const c = ag.agendar({ telefone: TEL, paciente: "Maria Souza", procedimento: "limpeza", dentista: "ana", inicio: "2026-12-09T09:00" });
  assert.equal(c.id, "C0001");
  assert.throws(() => ag.agendar({ telefone: "5511888880000", paciente: "João", procedimento: "avaliacao", dentista: "ana", inicio: "2026-12-09T09:30" }), ErroAgenda);
  // Sem dentista definido, cai no outro que faz avaliação
  const c2 = ag.agendar({ telefone: "5511888880000", paciente: "João Lima", procedimento: "avaliacao", inicio: "2026-12-09T09:30" });
  assert.equal(c2.dentista, "bruno");
});

test("paciente só mexe na própria consulta", () => {
  const ag = nova();
  const c = ag.agendar({ telefone: TEL, paciente: "Maria Souza", procedimento: "avaliacao", inicio: "2026-12-09T10:00" });
  assert.throws(() => ag.cancelar(c.id, "5511000000000"), ErroAgenda);
  assert.equal(ag.cancelar(c.id, TEL).status, "cancelada");
  assert.throws(() => ag.confirmar(c.id, TEL), ErroAgenda); // já cancelada
});

test("remarcar libera o horário antigo e cancelar libera o slot", () => {
  const ag = nova();
  const c = ag.agendar({ telefone: TEL, paciente: "Maria Souza", procedimento: "limpeza", dentista: "ana", inicio: "2026-12-09T09:00" });
  ag.remarcar(c.id, TEL, "2026-12-10T14:00");
  assert.equal(ag.proximasDoTelefone(TEL)[0].inicio, "2026-12-10T14:00");
  const livres = ag.horariosLivres({ procedimento: "limpeza", dentista: "ana", a_partir_de: "2026-12-09", dias: 1, limite: 12 });
  assert.ok(livres.some((x) => x.inicio === "2026-12-09T09:00"));
});

test("rejeita horário em formato errado ou no passado", () => {
  const ag = nova();
  assert.throws(() => ag.agendar({ telefone: TEL, paciente: "X Y", procedimento: "avaliacao", inicio: "amanhã 9h" }), /Formato/);
  assert.throws(() => ag.agendar({ telefone: TEL, paciente: "X Y", procedimento: "avaliacao", inicio: "2026-12-08T09:00" }), /passou/);
});

test("lembretes: só consultas do dia, não confirmadas e sem lembrete", () => {
  const ag = nova();
  const a = ag.agendar({ telefone: TEL, paciente: "Maria Souza", procedimento: "avaliacao", inicio: "2026-12-09T08:00" });
  const b = ag.agendar({ telefone: "5511777770000", paciente: "Ana Paula", procedimento: "avaliacao", inicio: "2026-12-09T08:30" });
  ag.agendar({ telefone: "5511666660000", paciente: "Rui Alves", procedimento: "avaliacao", inicio: "2026-12-10T08:00" });
  ag.confirmar(b.id, "5511777770000");
  assert.deepEqual(ag.paraLembrete("2026-12-09").map((c) => c.id), [a.id]);
  ag.marcarLembrete(a.id);
  assert.equal(ag.paraLembrete("2026-12-09").length, 0);
});
