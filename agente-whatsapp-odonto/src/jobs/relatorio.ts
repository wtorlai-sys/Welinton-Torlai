// Relatório do mês para mandar ao dono da clínica (é o que justifica a mensalidade).
//   npm run relatorio            -> mês atual
//   npm run relatorio -- 2026-11 -> mês específico

import { carregarClinica } from "../clinica.ts";
import { lerEventos, type Evento } from "../eventos.ts";
import { dateParaLocal, relogioPadrao } from "../tempo.ts";

export function resumirMes(eventos: Evento[], mes: string) {
  const doMes = eventos.filter((e) => e.local.startsWith(mes));
  const conta = (t: Evento["tipo"]) => doMes.filter((e) => e.tipo === t).length;
  const recebidas = doMes.filter((e) => e.tipo === "mensagem_recebida");
  const tempos = doMes.filter((e) => e.tipo === "resposta_enviada").map((e) => Number(e.dados?.segundos ?? 0));
  const transf = doMes.filter((e) => e.tipo === "transferido_humano");
  return {
    mes,
    pacientes_atendidos: new Set(recebidas.map((e) => e.telefone)).size,
    mensagens_recebidas: recebidas.length,
    fora_do_horario: recebidas.filter((e) => e.dados?.dentro_do_horario === false).length,
    audios: recebidas.filter((e) => e.dados?.audio === true).length,
    tempo_medio_resposta_s: tempos.length ? Math.round((tempos.reduce((a, b) => a + b, 0) / tempos.length) * 10) / 10 : null,
    consultas_agendadas: conta("consulta_agendada"),
    consultas_remarcadas: conta("consulta_remarcada"),
    consultas_canceladas: conta("consulta_cancelada"),
    lembretes_enviados: conta("lembrete_enviado"),
    presencas_confirmadas: conta("consulta_confirmada"),
    transferencias: transf.length,
    transferencias_urgentes: transf.filter((e) => e.dados?.urgente === true).length,
    erros: conta("erro"),
  };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const clinica = carregarClinica();
  const mes = process.argv[2] ?? dateParaLocal(relogioPadrao(), clinica.fuso_utc).slice(0, 7);
  const r = resumirMes(lerEventos(), mes);
  console.log(`*Relatório do atendente virtual — ${clinica.nome} — ${mes}*

Pacientes atendidos: ${r.pacientes_atendidos}
Mensagens recebidas: ${r.mensagens_recebidas} (${r.fora_do_horario} fora do horário, ${r.audios} em áudio)
Tempo médio de resposta: ${r.tempo_medio_resposta_s ?? "-"} s
Consultas marcadas pelo atendente: ${r.consultas_agendadas}
Remarcadas: ${r.consultas_remarcadas} · Canceladas: ${r.consultas_canceladas}
Lembretes enviados: ${r.lembretes_enviados} · Presenças confirmadas: ${r.presencas_confirmadas}
Passadas para a recepção: ${r.transferencias} (${r.transferencias_urgentes} urgentes)
Erros técnicos: ${r.erros}`);
}
