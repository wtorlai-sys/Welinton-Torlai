// Ferramentas que o agente pode usar. O telefone do paciente NUNCA vem do modelo:
// ele é injetado pelo servidor, então ninguém consegue mexer na consulta de outra pessoa.

import type Anthropic from "@anthropic-ai/sdk";
import { Agenda, ErroAgenda } from "./agenda.ts";
import { dateParaLocal, descrever } from "./tempo.ts";
import type { Evento } from "./eventos.ts";

export interface ContextoFerramenta {
  telefone: string;
  agenda: Agenda;
  fusoUtc: number;
  agora: () => Date;
  registrar: (e: Evento) => void;
  /** Chamado quando a conversa deve passar para a recepção. */
  aoTransferir: (motivo: string, resumo: string, urgente: boolean) => void;
}

export const FERRAMENTAS: Anthropic.Beta.BetaTool[] = [
  {
    name: "consultar_horarios",
    description:
      "Lista horários livres para um procedimento. Use antes de oferecer qualquer horário; nunca invente horário. Ofereça ao paciente no máximo 3 opções da lista.",
    strict: true,
    input_schema: {
      type: "object",
      properties: {
        procedimento: { type: "string", description: "id do procedimento (ex.: avaliacao, limpeza)" },
        dentista: { type: ["string", "null"], description: "id do dentista, ou null para qualquer um" },
        a_partir_de: { type: ["string", "null"], description: "data AAAA-MM-DD a partir da qual buscar, ou null para hoje" },
        periodo: { type: "string", enum: ["manha", "tarde", "noite", "qualquer"] },
      },
      required: ["procedimento", "dentista", "a_partir_de", "periodo"],
      additionalProperties: false,
    },
  },
  {
    name: "agendar_consulta",
    description:
      "Marca a consulta. Só chame depois que o paciente escolheu um horário que veio de consultar_horarios e informou o nome completo.",
    strict: true,
    input_schema: {
      type: "object",
      properties: {
        paciente: { type: "string", description: "nome completo do paciente" },
        procedimento: { type: "string" },
        dentista: { type: ["string", "null"], description: "id do dentista do horário escolhido, ou null" },
        inicio: { type: "string", description: "AAAA-MM-DDTHH:MM, exatamente como veio de consultar_horarios" },
      },
      required: ["paciente", "procedimento", "dentista", "inicio"],
      additionalProperties: false,
    },
  },
  {
    name: "minhas_consultas",
    description: "Lista as próximas consultas do paciente que está conversando (identificado pelo número do WhatsApp).",
    strict: true,
    input_schema: { type: "object", properties: {}, required: [], additionalProperties: false },
  },
  {
    name: "remarcar_consulta",
    description: "Muda o horário de uma consulta do paciente. Antes, use minhas_consultas e consultar_horarios.",
    strict: true,
    input_schema: {
      type: "object",
      properties: {
        consulta_id: { type: "string" },
        novo_inicio: { type: "string", description: "AAAA-MM-DDTHH:MM, como veio de consultar_horarios" },
      },
      required: ["consulta_id", "novo_inicio"],
      additionalProperties: false,
    },
  },
  {
    name: "cancelar_consulta",
    description: "Cancela uma consulta do paciente. Antes de cancelar, ofereça remarcar.",
    strict: true,
    input_schema: {
      type: "object",
      properties: { consulta_id: { type: "string" } },
      required: ["consulta_id"],
      additionalProperties: false,
    },
  },
  {
    name: "confirmar_presenca",
    description: "Registra que o paciente confirmou que vai à consulta (ex.: respondeu 'sim' ao lembrete).",
    strict: true,
    input_schema: {
      type: "object",
      properties: { consulta_id: { type: "string" } },
      required: ["consulta_id"],
      additionalProperties: false,
    },
  },
  {
    name: "transferir_para_humano",
    description:
      "Passa a conversa para a recepção. Use em urgência, reclamação, pedido para falar com pessoa, assunto clínico que exige dentista, negociação de preço, ou quando não souber responder.",
    strict: true,
    input_schema: {
      type: "object",
      properties: {
        motivo: { type: "string", enum: ["urgencia", "pedido_do_paciente", "reclamacao", "duvida_clinica", "financeiro", "nao_sei_responder", "outro"] },
        resumo: { type: "string", description: "resumo de 1 a 3 frases para a recepção, com o que o paciente quer" },
        urgente: { type: "boolean" },
      },
      required: ["motivo", "resumo", "urgente"],
      additionalProperties: false,
    },
  },
];

type Entrada = Record<string, unknown>;
const str = (v: unknown) => (typeof v === "string" && v.trim() ? v.trim() : undefined);

export async function executarFerramenta(nome: string, entrada: Entrada, ctx: ContextoFerramenta): Promise<{ conteudo: string; erro: boolean }> {
  const evento = (tipo: Evento["tipo"], dados: Record<string, unknown>) =>
    ctx.registrar({ tipo, em: ctx.agora().toISOString(), local: dateParaLocal(ctx.agora(), ctx.fusoUtc), telefone: ctx.telefone, dados });
  try {
    switch (nome) {
      case "consultar_horarios": {
        const lista = ctx.agenda.horariosLivres({
          procedimento: String(entrada.procedimento),
          dentista: str(entrada.dentista),
          a_partir_de: str(entrada.a_partir_de),
          periodo: (str(entrada.periodo) as "manha" | "tarde" | "noite" | "qualquer") ?? "qualquer",
        });
        return { conteudo: lista.length ? JSON.stringify(lista) : "Nenhum horário livre nesse período. Tente outro período ou a partir de outra data.", erro: false };
      }
      case "agendar_consulta": {
        const c = ctx.agenda.agendar({
          telefone: ctx.telefone,
          paciente: String(entrada.paciente),
          procedimento: String(entrada.procedimento),
          dentista: str(entrada.dentista),
          inicio: String(entrada.inicio),
        });
        evento("consulta_agendada", { id: c.id, procedimento: c.procedimento, inicio: c.inicio });
        return { conteudo: JSON.stringify({ ok: true, consulta_id: c.id, quando: descrever(c.inicio), dentista: ctx.agenda.nomeDentista(c.dentista) }), erro: false };
      }
      case "minhas_consultas": {
        const lista = ctx.agenda.proximasDoTelefone(ctx.telefone).map((c) => ({
          consulta_id: c.id,
          procedimento: c.procedimento,
          quando: descrever(c.inicio),
          inicio: c.inicio,
          dentista: ctx.agenda.nomeDentista(c.dentista),
          status: c.status,
        }));
        return { conteudo: lista.length ? JSON.stringify(lista) : "Nenhuma consulta futura para este número.", erro: false };
      }
      case "remarcar_consulta": {
        const c = ctx.agenda.remarcar(String(entrada.consulta_id), ctx.telefone, String(entrada.novo_inicio));
        evento("consulta_remarcada", { id: c.id, inicio: c.inicio });
        return { conteudo: JSON.stringify({ ok: true, consulta_id: c.id, quando: descrever(c.inicio), dentista: ctx.agenda.nomeDentista(c.dentista) }), erro: false };
      }
      case "cancelar_consulta": {
        const c = ctx.agenda.cancelar(String(entrada.consulta_id), ctx.telefone);
        evento("consulta_cancelada", { id: c.id });
        return { conteudo: JSON.stringify({ ok: true, consulta_id: c.id }), erro: false };
      }
      case "confirmar_presenca": {
        const c = ctx.agenda.confirmar(String(entrada.consulta_id), ctx.telefone);
        evento("consulta_confirmada", { id: c.id });
        return { conteudo: JSON.stringify({ ok: true, consulta_id: c.id, quando: descrever(c.inicio) }), erro: false };
      }
      case "transferir_para_humano": {
        const motivo = String(entrada.motivo);
        const resumo = String(entrada.resumo);
        const urgente = entrada.urgente === true;
        ctx.aoTransferir(motivo, resumo, urgente);
        evento("transferido_humano", { motivo, resumo, urgente });
        return { conteudo: "Transferido. Avise o paciente que a recepção vai continuar o atendimento por aqui.", erro: false };
      }
      default:
        return { conteudo: `Ferramenta desconhecida: ${nome}`, erro: true };
    }
  } catch (e) {
    if (e instanceof ErroAgenda) return { conteudo: e.message, erro: true };
    throw e;
  }
}
