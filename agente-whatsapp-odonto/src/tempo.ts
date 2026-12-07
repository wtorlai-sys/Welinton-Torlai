// Datas "locais" da clínica são strings "AAAA-MM-DDTHH:MM" no fuso da clínica.
// O Brasil não tem horário de verão desde 2019, então um deslocamento fixo basta.

import { DIAS, type DiaSemana } from "./clinica.ts";

export type Relogio = () => Date;

export const relogioPadrao: Relogio = () =>
  process.env.DEMO_AGORA ? localParaDate(process.env.DEMO_AGORA, -3) : new Date();

const pad = (n: number) => String(n).padStart(2, "0");

export function dateParaLocal(d: Date, fusoUtc: number): string {
  const x = new Date(d.getTime() + fusoUtc * 3600_000);
  return `${x.getUTCFullYear()}-${pad(x.getUTCMonth() + 1)}-${pad(x.getUTCDate())}T${pad(x.getUTCHours())}:${pad(x.getUTCMinutes())}`;
}

export function localParaDate(local: string, fusoUtc: number): Date {
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})$/.exec(local);
  if (!m) throw new Error(`Data/hora inválida: "${local}" (use AAAA-MM-DDTHH:MM)`);
  const [, a, mo, d, h, mi] = m.map(Number);
  return new Date(Date.UTC(a, mo - 1, d, h - fusoUtc, mi));
}

export function diaSemana(dataLocal: string): DiaSemana {
  const [a, m, d] = dataLocal.slice(0, 10).split("-").map(Number);
  return DIAS[new Date(Date.UTC(a, m - 1, d)).getUTCDay()];
}

export function somarDias(dataLocal: string, dias: number): string {
  const [a, m, d] = dataLocal.slice(0, 10).split("-").map(Number);
  const x = new Date(Date.UTC(a, m - 1, d + dias));
  return `${x.getUTCFullYear()}-${pad(x.getUTCMonth() + 1)}-${pad(x.getUTCDate())}`;
}

export const minutos = (hhmm: string) => Number(hhmm.slice(0, 2)) * 60 + Number(hhmm.slice(3, 5));
export const hhmm = (min: number) => `${pad(Math.floor(min / 60))}:${pad(min % 60)}`;

const NOMES_DIA: Record<DiaSemana, string> = {
  dom: "domingo", seg: "segunda", ter: "terça", qua: "quarta", qui: "quinta", sex: "sexta", sab: "sábado",
};

/** "terça, 08/12 às 14:30" */
export function descrever(local: string): string {
  const [, m, d] = local.slice(0, 10).split("-");
  return `${NOMES_DIA[diaSemana(local)]}, ${d}/${m} às ${local.slice(11, 16)}`;
}
