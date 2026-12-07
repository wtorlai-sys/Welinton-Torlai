// Núcleo do atendente: recebe o texto do paciente, conversa com o Claude usando as
// ferramentas de agenda e devolve o texto a enviar no WhatsApp.

import Anthropic from "@anthropic-ai/sdk";
import { Agenda } from "./agenda.ts";
import type { Clinica } from "./clinica.ts";
import { Conversas, type Conversa } from "./conversas.ts";
import { registrar as registrarPadrao, type Evento } from "./eventos.ts";
import { executarFerramenta, FERRAMENTAS } from "./ferramentas.ts";
import { montarSystemPrompt } from "./prompt.ts";
import { dateParaLocal, descrever, type Relogio } from "./tempo.ts";

const MAX_VOLTAS = 8;
type Esforco = "low" | "medium" | "high" | "xhigh" | "max";

export interface Transferencia {
  telefone: string;
  motivo: string;
  resumo: string;
  urgente: boolean;
}

export interface OpcoesAgente {
  clinica: Clinica;
  agenda: Agenda;
  conversas: Conversas;
  relogio: Relogio;
  cliente?: Anthropic;
  modelo?: string;
  esforco?: Esforco;
  registrar?: (e: Evento) => void;
  /** Avisar a recepção (ex.: mensagem num grupo, e-mail). */
  aoTransferir?: (t: Transferencia) => void;
}

export interface Resultado {
  /** null = não responder (a recepção assumiu a conversa). */
  resposta: string | null;
  transferencia?: Transferencia;
}

/** Se a falha aconteceu com ferramentas pedidas e sem resposta, fecha essas chamadas
 *  para o histórico continuar válido quando a conversa voltar para o agente. */
function fecharChamadasPendentes(c: Conversa) {
  const ultima = c.mensagens.at(-1);
  if (ultima?.role !== "assistant" || !Array.isArray(ultima.content)) return;
  const ids = ultima.content.flatMap((b) => (b.type === "tool_use" ? [b.id] : []));
  if (ids.length)
    c.mensagens.push({
      role: "user",
      content: ids.map((id) => ({ type: "tool_result" as const, tool_use_id: id, content: "Falha técnica; conversa passada para a recepção.", is_error: true })),
    });
}

const MENSAGEM_FALHA =
  "Desculpe, tive um problema aqui. Já avisei a recepção e alguém vai te responder por aqui em breve.";

export class Atendente {
  private cliente: Anthropic;
  private modelo: string;
  private esforco: Esforco;
  private system: string;
  private registrar: (e: Evento) => void;

  constructor(private o: OpcoesAgente) {
    this.cliente = o.cliente ?? new Anthropic();
    this.modelo = o.modelo ?? process.env.MODELO ?? "claude-opus-5-5";
    this.esforco = (o.esforco ?? process.env.ESFORCO ?? "low") as Esforco;
    this.system = montarSystemPrompt(o.clinica);
    this.registrar = o.registrar ?? ((e) => registrarPadrao(e));
  }

  private evento(tipo: Evento["tipo"], telefone: string, dados?: Record<string, unknown>) {
    const agora = this.o.relogio();
    this.registrar({ tipo, em: agora.toISOString(), local: dateParaLocal(agora, this.o.clinica.fuso_utc), telefone, dados });
  }

  async responder(telefone: string, texto: string, opts: { nomeContato?: string; deAudio?: boolean } = {}): Promise<Resultado> {
    const agora = this.o.relogio();
    const conversa = this.o.conversas.carregar(telefone, agora);
    if (opts.nomeContato) conversa.nome_contato = opts.nomeContato;
    this.evento("mensagem_recebida", telefone, { dentro_do_horario: this.dentroDoHorario(agora), audio: !!opts.deAudio });

    conversa.mensagens.push({ role: "user", content: this.montarEntrada(conversa, texto, agora, !!opts.deAudio) });
    conversa.notas_pendentes = [];
    conversa.atualizada_em = agora.toISOString();

    if (conversa.com_humano) {
      // A recepção está cuidando; o agente só guarda a mensagem.
      this.o.conversas.salvar(conversa);
      return { resposta: null };
    }

    let transferencia: Transferencia | undefined;
    try {
      const resposta = await this.laco(conversa, (t) => (transferencia = t));
      this.o.conversas.salvar(conversa);
      this.evento("resposta_enviada", telefone, { segundos: (this.o.relogio().getTime() - agora.getTime()) / 1000 });
      return { resposta, transferencia };
    } catch (e) {
      const t: Transferencia = { telefone, motivo: "erro_tecnico", resumo: `Falha ao responder: ${(e as Error).message}`, urgente: false };
      fecharChamadasPendentes(conversa);
      conversa.com_humano = true;
      this.o.conversas.salvar(conversa);
      this.evento("erro", telefone, { mensagem: (e as Error).message });
      this.o.aoTransferir?.(t);
      return { resposta: MENSAGEM_FALHA, transferencia: t };
    }
  }

  private montarEntrada(c: Conversa, texto: string, agora: Date, deAudio: boolean): string {
    const local = dateParaLocal(agora, this.o.clinica.fuso_utc);
    const linhas = [
      `[agora: ${descrever(local)} — clínica ${this.dentroDoHorario(agora) ? "aberta" : "fechada"}]`,
      ...(c.mensagens.length === 0 && c.nome_contato ? [`[nome no WhatsApp: ${c.nome_contato}]`] : []),
      ...c.notas_pendentes.map((n) => `[contexto: ${n}]`),
      deAudio ? `(áudio transcrito) ${texto}` : texto,
    ];
    return linhas.join("\n");
  }

  dentroDoHorario(agora: Date): boolean {
    const local = dateParaLocal(agora, this.o.clinica.fuso_utc);
    if (this.o.clinica.feriados_fechados.includes(local.slice(0, 10))) return false;
    const dia = (["dom", "seg", "ter", "qua", "qui", "sex", "sab"] as const)[
      new Date(Date.UTC(+local.slice(0, 4), +local.slice(5, 7) - 1, +local.slice(8, 10))).getUTCDay()
    ];
    const hm = local.slice(11, 16);
    return (this.o.clinica.horario_funcionamento[dia] ?? []).some(([a, b]) => hm >= a && hm < b);
  }

  private async laco(conversa: Conversa, aoTransferir: (t: Transferencia) => void): Promise<string> {
    const ctx = {
      telefone: conversa.telefone,
      agenda: this.o.agenda,
      fusoUtc: this.o.clinica.fuso_utc,
      agora: this.o.relogio,
      registrar: this.registrar,
      aoTransferir: (motivo: string, resumo: string, urgente: boolean) => {
        const t = { telefone: conversa.telefone, motivo, resumo, urgente };
        conversa.com_humano = true;
        aoTransferir(t);
        this.o.aoTransferir?.(t);
      },
    };

    for (let volta = 0; volta < MAX_VOLTAS; volta++) {
      const resp = await this.cliente.beta.messages.create({
        model: this.modelo,
        max_tokens: 16000,
        betas: ["server-side-fallback-2026-07-01"],
        fallbacks: "default",
        output_config: { effort: this.esforco },
        system: [{ type: "text", text: this.system, cache_control: { type: "ephemeral" } }],
        tools: FERRAMENTAS,
        cache_control: { type: "ephemeral" },
        messages: conversa.mensagens,
      });

      // Guarda o conteúdo inteiro (inclusive blocos de raciocínio), sem editar.
      conversa.mensagens.push({ role: "assistant", content: resp.content });

      if (resp.stop_reason === "refusal") {
        ctx.aoTransferir("outro", "O modelo recusou responder a esta conversa; precisa de atendimento humano.", false);
        return "Vou passar sua mensagem para a nossa recepção, que continua o atendimento por aqui.";
      }

      const chamadas = resp.content.filter((b): b is Anthropic.Beta.BetaToolUseBlock => b.type === "tool_use");
      if (resp.stop_reason !== "tool_use" || chamadas.length === 0) {
        if (resp.stop_reason === "max_tokens") throw new Error("Resposta cortada por limite de tokens");
        const texto = resp.content
          .filter((b): b is Anthropic.Beta.BetaTextBlock => b.type === "text")
          .map((b) => b.text)
          .join("\n")
          .trim();
        if (!texto) throw new Error(`Resposta sem texto (stop_reason=${resp.stop_reason})`);
        return texto;
      }

      // Executa todas as ferramentas pedidas e devolve os resultados numa única mensagem.
      const resultados: Anthropic.Beta.BetaToolResultBlockParam[] = [];
      for (const c of chamadas) {
        const entrada = typeof c.input === "object" && c.input !== null ? (c.input as Record<string, unknown>) : {};
        const r = await executarFerramenta(c.name, entrada, ctx);
        resultados.push({ type: "tool_result", tool_use_id: c.id, content: r.conteudo, ...(r.erro ? { is_error: true } : {}) });
      }
      conversa.mensagens.push({ role: "user", content: resultados });
    }
    throw new Error(`Passou de ${MAX_VOLTAS} voltas de ferramenta sem terminar`);
  }
}
