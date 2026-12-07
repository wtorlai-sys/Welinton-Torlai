import path from "node:path";
import { Agenda } from "./agenda.ts";
import { Atendente, type Transferencia } from "./agente.ts";
import { carregarClinica, DIR_RUNTIME } from "./clinica.ts";
import { Conversas } from "./conversas.ts";
import { relogioPadrao } from "./tempo.ts";

/** Monta as peças com os arquivos em data/runtime/. */
export function montarApp(opts: { aoTransferir?: (t: Transferencia) => void } = {}) {
  const clinica = carregarClinica();
  const relogio = relogioPadrao;
  const agenda = new Agenda(clinica, relogio, path.join(DIR_RUNTIME, "agenda.json"));
  const conversas = new Conversas();
  const atendente = new Atendente({ clinica, agenda, conversas, relogio, aoTransferir: opts.aoTransferir });
  return { clinica, relogio, agenda, conversas, atendente };
}
