import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export type DiaSemana = "dom" | "seg" | "ter" | "qua" | "qui" | "sex" | "sab";
export const DIAS: DiaSemana[] = ["dom", "seg", "ter", "qua", "qui", "sex", "sab"];

export interface Clinica {
  nome: string;
  assistente: string;
  endereco: string;
  estacionamento?: string;
  telefone_humano: string;
  fuso_utc: number;
  horario_funcionamento: Record<DiaSemana, [string, string][]>;
  feriados_fechados: string[];
  dentistas: { id: string; nome: string; especialidades: string[] }[];
  procedimentos: { id: string; nome: string; duracao_min: number; preco: string; observacao?: string }[];
  convenios: string[];
  pagamento: string;
  politicas: string[];
  perguntas_frequentes: { p: string; r: string }[];
  urgencia: { sinais: string[]; orientacao_fora_do_horario: string };
}

const raiz = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const DIR_DADOS = process.env.DIR_DADOS ?? path.join(raiz, "data");
export const DIR_RUNTIME = path.join(DIR_DADOS, "runtime");

export function carregarClinica(arquivo = path.join(DIR_DADOS, "clinica.json")): Clinica {
  return JSON.parse(readFileSync(arquivo, "utf8")) as Clinica;
}
