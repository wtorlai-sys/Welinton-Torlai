// Guarda o histórico de cada número. O histórico só cresce (nada é editado ou apagado
// no meio), como a API exige para reaproveitar o raciocínio do modelo entre turnos.
// Depois de um tempo parado, a próxima mensagem começa uma conversa nova.

import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import type Anthropic from "@anthropic-ai/sdk";
import { DIR_RUNTIME } from "./clinica.ts";

export interface Conversa {
  telefone: string;
  nome_contato?: string;
  mensagens: Anthropic.Beta.BetaMessageParam[];
  atualizada_em: string; // ISO
  /** true = recepção assumiu; o agente fica em silêncio até liberar. */
  com_humano: boolean;
  /** Contexto que entra junto da próxima mensagem do paciente (ex.: lembrete enviado). */
  notas_pendentes: string[];
}

export const HORAS_PARA_NOVA_CONVERSA = 12;

export class Conversas {
  constructor(private dir = path.join(DIR_RUNTIME, "conversas")) {}

  private arquivo(telefone: string) {
    return path.join(this.dir, `${telefone.replace(/\D/g, "")}.json`);
  }

  carregar(telefone: string, agora: Date): Conversa {
    const arq = this.arquivo(telefone);
    if (existsSync(arq)) {
      const c = JSON.parse(readFileSync(arq, "utf8")) as Conversa;
      const parada = (agora.getTime() - new Date(c.atualizada_em).getTime()) / 3600_000;
      if (parada < HORAS_PARA_NOVA_CONVERSA || c.com_humano) return c;
      // Conversa antiga: começa outra, mas guarda as notas pendentes.
      return { telefone, nome_contato: c.nome_contato, mensagens: [], atualizada_em: agora.toISOString(), com_humano: false, notas_pendentes: c.notas_pendentes };
    }
    return { telefone, mensagens: [], atualizada_em: agora.toISOString(), com_humano: false, notas_pendentes: [] };
  }

  salvar(c: Conversa) {
    mkdirSync(this.dir, { recursive: true });
    writeFileSync(this.arquivo(c.telefone), JSON.stringify(c, null, 2));
  }

  adicionarNota(telefone: string, nota: string, agora: Date) {
    const c = this.carregar(telefone, agora);
    c.notas_pendentes.push(nota);
    this.salvar(c);
  }

  /** A recepção devolve a conversa para o agente. */
  liberar(telefone: string, agora: Date) {
    const c = this.carregar(telefone, agora);
    c.com_humano = false;
    this.salvar(c);
  }
}
