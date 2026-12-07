// Agenda simples em arquivo JSON. Em produção, troque por Google Agenda ou pela API
// do software da clínica mantendo a mesma interface (os métodos públicos abaixo).

import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import type { Clinica } from "./clinica.ts";
import { dateParaLocal, descrever, diaSemana, hhmm, minutos, somarDias, type Relogio } from "./tempo.ts";

export type StatusConsulta = "agendada" | "confirmada" | "cancelada";

export interface Consulta {
  id: string;
  telefone: string;
  paciente: string;
  procedimento: string;
  dentista: string;
  inicio: string; // local "AAAA-MM-DDTHH:MM"
  duracao_min: number;
  status: StatusConsulta;
  origem: "agente" | "recepcao";
  criada_em: string;
  lembrete_enviado_em?: string;
}

export class ErroAgenda extends Error {}

const PASSO_MIN = 30;
const ANTECEDENCIA_MIN = 60; // não oferece horário que começa em menos de 1h

export class Agenda {
  private consultas: Consulta[] = [];

  constructor(
    private clinica: Clinica,
    private relogio: Relogio,
    private arquivo: string | null = null, // null = só em memória (testes)
  ) {
    if (arquivo && existsSync(arquivo)) this.consultas = JSON.parse(readFileSync(arquivo, "utf8"));
  }

  private salvar() {
    if (!this.arquivo) return;
    mkdirSync(path.dirname(this.arquivo), { recursive: true });
    writeFileSync(this.arquivo, JSON.stringify(this.consultas, null, 2));
  }

  agoraLocal(): string {
    return dateParaLocal(this.relogio(), this.clinica.fuso_utc);
  }

  procedimento(id: string) {
    const p = this.clinica.procedimentos.find((x) => x.id === id);
    if (!p) throw new ErroAgenda(`Procedimento desconhecido: ${id}. Opções: ${this.clinica.procedimentos.map((x) => x.id).join(", ")}`);
    return p;
  }

  private dentistasPara(procedimento: string, dentista?: string) {
    const lista = this.clinica.dentistas.filter((d) => d.especialidades.includes(procedimento));
    if (dentista) {
      const d = lista.find((x) => x.id === dentista);
      if (!d) throw new ErroAgenda(`${dentista} não faz ${procedimento}. Quem faz: ${lista.map((x) => x.id).join(", ") || "ninguém"}`);
      return [d];
    }
    if (!lista.length) throw new ErroAgenda(`Nenhum dentista da clínica faz ${procedimento}.`);
    return lista;
  }

  /** O intervalo [inicio, inicio+duracao) cabe no expediente e não colide com outra consulta do dentista? */
  private livre(dentista: string, inicio: string, duracao: number, ignorarId?: string): boolean {
    const data = inicio.slice(0, 10);
    if (this.clinica.feriados_fechados.includes(data)) return false;
    const ini = minutos(inicio.slice(11, 16));
    const fim = ini + duracao;
    const turnos = this.clinica.horario_funcionamento[diaSemana(data)] ?? [];
    if (!turnos.some(([a, b]) => ini >= minutos(a) && fim <= minutos(b))) return false;
    return !this.consultas.some((c) => {
      if (c.status === "cancelada" || c.dentista !== dentista || c.id === ignorarId) return false;
      if (c.inicio.slice(0, 10) !== data) return false;
      const ci = minutos(c.inicio.slice(11, 16));
      return ini < ci + c.duracao_min && ci < fim;
    });
  }

  private noFuturo(inicio: string): boolean {
    if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(inicio)) throw new ErroAgenda(`Formato de horário inválido: "${inicio}". Use AAAA-MM-DDTHH:MM.`);
    const agora = this.agoraLocal();
    if (inicio.slice(0, 10) !== agora.slice(0, 10)) return inicio > agora;
    return minutos(inicio.slice(11, 16)) >= minutos(agora.slice(11, 16)) + ANTECEDENCIA_MIN;
  }

  horariosLivres(opts: {
    procedimento: string;
    dentista?: string;
    a_partir_de?: string; // AAAA-MM-DD
    periodo?: "manha" | "tarde" | "noite" | "qualquer";
    dias?: number;
    limite?: number;
  }): { inicio: string; descricao: string; dentista: string; dentista_nome: string }[] {
    const proc = this.procedimento(opts.procedimento);
    const dentistas = this.dentistasPara(proc.id, opts.dentista);
    const hoje = this.agoraLocal().slice(0, 10);
    const inicioBusca = opts.a_partir_de && opts.a_partir_de > hoje ? opts.a_partir_de : hoje;
    const dias = Math.min(opts.dias ?? 7, 30);
    const limite = Math.min(opts.limite ?? 6, 12);
    const faixa = { manha: [0, 720], tarde: [720, 1080], noite: [1080, 1440], qualquer: [0, 1440] }[opts.periodo ?? "qualquer"];

    const saida: { inicio: string; descricao: string; dentista: string; dentista_nome: string }[] = [];
    for (let i = 0; i < dias && saida.length < limite; i++) {
      const data = somarDias(inicioBusca, i);
      for (let m = 0; m < 24 * 60 && saida.length < limite; m += PASSO_MIN) {
        if (m < faixa[0] || m >= faixa[1]) continue;
        const inicio = `${data}T${hhmm(m)}`;
        if (!this.noFuturo(inicio)) continue;
        const d = dentistas.find((x) => this.livre(x.id, inicio, proc.duracao_min));
        if (d) saida.push({ inicio, descricao: descrever(inicio), dentista: d.id, dentista_nome: d.nome });
      }
    }
    return saida;
  }

  agendar(dados: { telefone: string; paciente: string; procedimento: string; dentista?: string; inicio: string }, origem: Consulta["origem"] = "agente"): Consulta {
    const proc = this.procedimento(dados.procedimento);
    if (!this.noFuturo(dados.inicio)) throw new ErroAgenda("Esse horário já passou ou está perto demais. Ofereça outro.");
    const candidatos = this.dentistasPara(proc.id, dados.dentista);
    const d = candidatos.find((x) => this.livre(x.id, dados.inicio, proc.duracao_min));
    if (!d) throw new ErroAgenda("Esse horário não está mais livre. Consulte os horários de novo e ofereça outro.");
    const c: Consulta = {
      id: this.novoId(),
      telefone: dados.telefone,
      paciente: dados.paciente.trim(),
      procedimento: proc.id,
      dentista: d.id,
      inicio: dados.inicio,
      duracao_min: proc.duracao_min,
      status: "agendada",
      origem,
      criada_em: this.agoraLocal(),
    };
    this.consultas.push(c);
    this.salvar();
    return c;
  }

  private novoId(): string {
    // Sequencial e determinístico: C0001, C0002...
    return `C${String(this.consultas.length + 1).padStart(4, "0")}`;
  }

  private doPaciente(id: string, telefone: string): Consulta {
    const c = this.consultas.find((x) => x.id === id);
    if (!c || c.telefone !== telefone) throw new ErroAgenda(`Consulta ${id} não encontrada para este número.`);
    if (c.status === "cancelada") throw new ErroAgenda(`A consulta ${id} já está cancelada.`);
    return c;
  }

  proximasDoTelefone(telefone: string): Consulta[] {
    const agora = this.agoraLocal();
    return this.consultas
      .filter((c) => c.telefone === telefone && c.status !== "cancelada" && c.inicio >= agora)
      .sort((a, b) => a.inicio.localeCompare(b.inicio));
  }

  remarcar(id: string, telefone: string, novoInicio: string): Consulta {
    const c = this.doPaciente(id, telefone);
    if (!this.noFuturo(novoInicio)) throw new ErroAgenda("O novo horário já passou ou está perto demais.");
    const candidatos = this.dentistasPara(c.procedimento);
    const preferido = candidatos.find((x) => x.id === c.dentista);
    const ordem = preferido ? [preferido, ...candidatos.filter((x) => x !== preferido)] : candidatos;
    const d = ordem.find((x) => this.livre(x.id, novoInicio, c.duracao_min, c.id));
    if (!d) throw new ErroAgenda("O novo horário não está livre. Consulte os horários e ofereça outro.");
    c.inicio = novoInicio;
    c.dentista = d.id;
    c.status = "agendada";
    delete c.lembrete_enviado_em;
    this.salvar();
    return c;
  }

  cancelar(id: string, telefone: string): Consulta {
    const c = this.doPaciente(id, telefone);
    c.status = "cancelada";
    this.salvar();
    return c;
  }

  confirmar(id: string, telefone: string): Consulta {
    const c = this.doPaciente(id, telefone);
    c.status = "confirmada";
    this.salvar();
    return c;
  }

  /** Consultas de uma data que ainda não receberam lembrete (para o job de confirmação). */
  paraLembrete(data: string): Consulta[] {
    return this.consultas.filter((c) => c.inicio.startsWith(data) && c.status === "agendada" && !c.lembrete_enviado_em);
  }

  marcarLembrete(id: string) {
    const c = this.consultas.find((x) => x.id === id);
    if (c) {
      c.lembrete_enviado_em = this.agoraLocal();
      this.salvar();
    }
  }

  todas(): readonly Consulta[] {
    return this.consultas;
  }

  nomeDentista(id: string) {
    return this.clinica.dentistas.find((d) => d.id === id)?.nome ?? id;
  }
}
