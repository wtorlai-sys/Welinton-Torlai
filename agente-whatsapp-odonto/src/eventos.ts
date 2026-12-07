// Registro de eventos (JSON Lines) para o relatório mensal que vai para o dono da clínica.

import { appendFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { DIR_RUNTIME } from "./clinica.ts";

export type TipoEvento =
  | "mensagem_recebida"
  | "resposta_enviada"
  | "consulta_agendada"
  | "consulta_remarcada"
  | "consulta_cancelada"
  | "consulta_confirmada"
  | "lembrete_enviado"
  | "transferido_humano"
  | "erro";

export interface Evento {
  tipo: TipoEvento;
  em: string; // ISO UTC
  local: string; // data/hora local da clínica
  telefone?: string;
  dados?: Record<string, unknown>;
}

export const ARQUIVO_EVENTOS = path.join(DIR_RUNTIME, "eventos.jsonl");

export function registrar(e: Evento, arquivo = ARQUIVO_EVENTOS) {
  mkdirSync(path.dirname(arquivo), { recursive: true });
  appendFileSync(arquivo, JSON.stringify(e) + "\n");
}

export function lerEventos(arquivo = ARQUIVO_EVENTOS): Evento[] {
  if (!existsSync(arquivo)) return [];
  return readFileSync(arquivo, "utf8")
    .split("\n")
    .filter(Boolean)
    .map((l) => JSON.parse(l) as Evento);
}
