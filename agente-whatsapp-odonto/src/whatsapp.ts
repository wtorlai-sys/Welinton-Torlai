// Integração com a API oficial do WhatsApp (WhatsApp Cloud API, da Meta).
// Não use APIs não oficiais com clientes pagantes: risco de banimento do número.

import { createHmac, timingSafeEqual } from "node:crypto";

const versao = () => process.env.GRAPH_API_VERSION ?? "v26.0";
const base = () => `https://graph.facebook.com/${versao()}`;

function exigir(nome: string): string {
  const v = process.env[nome];
  if (!v) throw new Error(`Variável de ambiente ${nome} não configurada`);
  return v;
}

export interface MensagemRecebida {
  id: string;
  de: string; // número do paciente, ex.: 5511999990000
  nome?: string;
  tipo: "texto" | "audio" | "botao" | "outro";
  texto?: string;
  audioId?: string;
  timestamp: number;
}

/** Extrai as mensagens de um webhook da Cloud API (ignora status de entrega/leitura). */
export function lerWebhook(corpo: unknown): MensagemRecebida[] {
  const saida: MensagemRecebida[] = [];
  const entradas = (corpo as { entry?: unknown[] })?.entry ?? [];
  for (const entrada of entradas as { changes?: { value?: Record<string, unknown> }[] }[]) {
    for (const mudanca of entrada.changes ?? []) {
      const v = mudanca.value ?? {};
      const contatos = (v.contacts as { wa_id: string; profile?: { name?: string } }[] | undefined) ?? [];
      for (const m of (v.messages as Record<string, any>[] | undefined) ?? []) {
        const nome = contatos.find((c) => c.wa_id === m.from)?.profile?.name;
        const comum = { id: String(m.id), de: String(m.from), nome, timestamp: Number(m.timestamp) };
        if (m.type === "text") saida.push({ ...comum, tipo: "texto", texto: String(m.text?.body ?? "") });
        else if (m.type === "audio") saida.push({ ...comum, tipo: "audio", audioId: String(m.audio?.id) });
        else if (m.type === "button") saida.push({ ...comum, tipo: "botao", texto: String(m.button?.text ?? "") });
        else if (m.type === "interactive")
          saida.push({ ...comum, tipo: "botao", texto: String(m.interactive?.button_reply?.title ?? m.interactive?.list_reply?.title ?? "") });
        else saida.push({ ...comum, tipo: "outro" });
      }
    }
  }
  return saida;
}

/** Confere a assinatura X-Hub-Signature-256 que a Meta manda em cada webhook. */
export function assinaturaValida(corpoBruto: Buffer, cabecalho: string | undefined, segredoApp: string): boolean {
  if (!cabecalho?.startsWith("sha256=")) return false;
  const esperado = Buffer.from("sha256=" + createHmac("sha256", segredoApp).update(corpoBruto).digest("hex"));
  const recebido = Buffer.from(cabecalho);
  return esperado.length === recebido.length && timingSafeEqual(esperado, recebido);
}

async function postar(corpo: object) {
  const r = await fetch(`${base()}/${exigir("WHATSAPP_PHONE_NUMBER_ID")}/messages`, {
    method: "POST",
    headers: { Authorization: `Bearer ${exigir("WHATSAPP_TOKEN")}`, "Content-Type": "application/json" },
    body: JSON.stringify({ messaging_product: "whatsapp", ...corpo }),
  });
  if (!r.ok) throw new Error(`WhatsApp ${r.status}: ${await r.text()}`);
  return r.json();
}

export function enviarTexto(para: string, texto: string) {
  return postar({ to: para, type: "text", text: { body: texto, preview_url: false } });
}

/** Mensagem de modelo (template) aprovada pela Meta — obrigatória para iniciar conversa
 *  depois de 24h sem mensagem do paciente (ex.: lembrete de consulta). */
export function enviarTemplate(para: string, nome: string, parametros: string[], idioma = "pt_BR") {
  return postar({
    to: para,
    type: "template",
    template: {
      name: nome,
      language: { code: idioma },
      components: [{ type: "body", parameters: parametros.map((text) => ({ type: "text", text })) }],
    },
  });
}

export async function marcarComoLida(mensagemId: string) {
  await postar({ status: "read", message_id: mensagemId }).catch(() => undefined);
}

/** Baixa o áudio de uma mensagem (a URL da Meta vale só 5 minutos). */
export async function baixarMidia(midiaId: string): Promise<{ dados: Buffer; tipo: string }> {
  const auth = { Authorization: `Bearer ${exigir("WHATSAPP_TOKEN")}` };
  const info = await fetch(`${base()}/${midiaId}?phone_number_id=${exigir("WHATSAPP_PHONE_NUMBER_ID")}`, { headers: auth });
  if (!info.ok) throw new Error(`Mídia ${midiaId}: ${info.status} ${await info.text()}`);
  const { url, mime_type } = (await info.json()) as { url: string; mime_type: string };
  const arq = await fetch(url, { headers: auth });
  if (!arq.ok) throw new Error(`Download da mídia: ${arq.status}`);
  return { dados: Buffer.from(await arq.arrayBuffer()), tipo: mime_type };
}
