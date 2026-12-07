// Simulador no terminal: conversa com o agente como se fosse o WhatsApp.
//   npm run chat
// Comandos: /agenda (mostra a agenda), /liberar (devolve a conversa ao agente),
//           /novo (outro paciente), /sair

import { createInterface } from "node:readline/promises";
import { stdin, stdout } from "node:process";
import { montarApp } from "./app.ts";
import { descrever } from "./tempo.ts";

if (!process.env.ANTHROPIC_API_KEY && !process.env.ANTHROPIC_AUTH_TOKEN) {
  console.error("Defina ANTHROPIC_API_KEY (ou faça `ant auth login`) para conversar com o agente.");
}

const app = montarApp({ aoTransferir: (t) => console.log(`\n  ⚠️  [recepção avisada${t.urgente ? " — URGENTE" : ""}] ${t.motivo}: ${t.resumo}\n`) });
const rl = createInterface({ input: stdin, output: stdout });
let telefone = process.argv[2] ?? "5511999990001";

console.log(`\n${app.clinica.nome} — simulador de WhatsApp (paciente +${telefone})`);
console.log("Comandos: /agenda  /liberar  /novo  /sair\n");

for (;;) {
  const texto = (await rl.question("você › ")).trim();
  if (!texto) continue;
  if (texto === "/sair") break;
  if (texto === "/agenda") {
    for (const c of app.agenda.todas())
      console.log(`  ${c.id}  ${descrever(c.inicio)}  ${c.procedimento.padEnd(12)} ${app.agenda.nomeDentista(c.dentista).padEnd(16)} ${c.paciente} (+${c.telefone}) [${c.status}]`);
    continue;
  }
  if (texto === "/liberar") {
    app.conversas.liberar(telefone, app.relogio());
    console.log("  (conversa devolvida ao agente)");
    continue;
  }
  if (texto === "/novo") {
    telefone = String(Number(telefone) + 1);
    console.log(`  (agora você é o paciente +${telefone})`);
    continue;
  }
  const inicio = Date.now();
  const r = await app.atendente.responder(telefone, texto, { nomeContato: "Paciente Teste" });
  const seg = ((Date.now() - inicio) / 1000).toFixed(1);
  console.log(r.resposta ? `\nclínica › ${r.resposta}\n  (${seg}s)\n` : "  (a recepção está com a conversa; o agente não respondeu)\n");
}
rl.close();
