// Envia o lembrete das consultas de amanhã. Rode 1x por dia (ex.: 10h, via cron).
//   npm run confirmacoes            -> só mostra o que enviaria (simulação)
//   npm run confirmacoes -- --enviar -> envia de verdade pelo WhatsApp
//
// O template precisa estar aprovado na Meta (categoria "Utilidade"). Sugestão de texto
// com 4 variáveis — {{1}} nome, {{2}} dia e hora, {{3}} dentista, {{4}} endereço:
//   "Olá, {{1}}! Lembrete da sua consulta na Clínica Sorriso Vivo: {{2}}, com {{3}}.
//    Endereço: {{4}}. Você confirma presença? Responda SIM ou, se precisar, peça para remarcar."

import { montarApp } from "../app.ts";
import { registrar } from "../eventos.ts";
import { dateParaLocal, descrever, somarDias } from "../tempo.ts";
import { enviarTemplate } from "../whatsapp.ts";

const enviar = process.argv.includes("--enviar");
const { clinica, agenda, conversas, relogio } = montarApp();
const agora = relogio();
const amanha = somarDias(dateParaLocal(agora, clinica.fuso_utc), 1);
const template = process.env.TEMPLATE_CONFIRMACAO ?? "confirmacao_consulta";
const lista = agenda.paraLembrete(amanha);

console.log(`${lista.length} consulta(s) em ${amanha} para lembrar${enviar ? "" : " (simulação; use --enviar)"}`);
for (const c of lista) {
  const primeiroNome = c.paciente.split(" ")[0];
  const params = [primeiroNome, descrever(c.inicio), agenda.nomeDentista(c.dentista), clinica.endereco];
  console.log(`- ${c.id} +${c.telefone}: ${params.join(" | ")}`);
  if (!enviar) continue;
  try {
    await enviarTemplate(c.telefone, template, params);
    agenda.marcarLembrete(c.id);
    // Quando o paciente responder, o agente recebe este contexto junto da mensagem.
    conversas.adicionarNota(c.telefone, `a clínica enviou lembrete da consulta ${c.id} (${descrever(c.inicio)}) pedindo confirmação`, agora);
    registrar({ tipo: "lembrete_enviado", em: agora.toISOString(), local: dateParaLocal(agora, clinica.fuso_utc), telefone: c.telefone, dados: { id: c.id } });
  } catch (e) {
    console.error(`  falhou: ${(e as Error).message}`);
  }
}
