// Servidor do webhook do WhatsApp.
//   GET  /webhook  -> verificação da Meta
//   POST /webhook  -> mensagens recebidas
//   POST /liberar/<telefone> -> recepção devolve a conversa ao agente (protegido por token)

import { createServer, type IncomingMessage } from "node:http";
import { montarApp } from "./app.ts";
import type { Transferencia } from "./agente.ts";
import { transcrever } from "./transcricao.ts";
import { assinaturaValida, baixarMidia, enviarTexto, lerWebhook, marcarComoLida, type MensagemRecebida } from "./whatsapp.ts";

const NUMERO_RECEPCAO = process.env.NUMERO_RECEPCAO; // recebe aviso das transferências

function avisarRecepcao(t: Transferencia) {
  const texto = `${t.urgente ? "🚨 URGENTE — " : ""}Conversa transferida (${t.motivo})\nPaciente: +${t.telefone}\n${t.resumo}`;
  console.log("[transferência]", texto);
  if (NUMERO_RECEPCAO) enviarTexto(NUMERO_RECEPCAO, texto).catch((e) => console.error("aviso recepção falhou:", e));
}

const app = montarApp({ aoTransferir: avisarRecepcao });

// Uma fila por telefone: mensagens do mesmo paciente são processadas em ordem.
const filas = new Map<string, Promise<void>>();
const vistos = new Set<string>(); // a Meta pode reenviar o mesmo webhook

async function processar(m: MensagemRecebida) {
  if (vistos.has(m.id)) return;
  vistos.add(m.id);
  if (vistos.size > 5000) vistos.delete(vistos.values().next().value!);
  await marcarComoLida(m.id);

  let texto = m.texto ?? "";
  let deAudio = false;
  if (m.tipo === "audio" && m.audioId) {
    try {
      const { dados, tipo } = await baixarMidia(m.audioId);
      texto = await transcrever(dados, tipo);
      deAudio = true;
    } catch (e) {
      console.error("áudio:", e);
      await enviarTexto(m.de, "Não consegui ouvir seu áudio agora 😕 Pode me mandar por escrito?");
      return;
    }
  } else if (m.tipo === "outro") {
    texto = "(o paciente enviou um anexo que não é texto nem áudio)";
  }
  if (!texto.trim()) return;

  const r = await app.atendente.responder(m.de, texto, { nomeContato: m.nome, deAudio });
  if (r.resposta) await enviarTexto(m.de, r.resposta);
}

function enfileirar(m: MensagemRecebida) {
  const anterior = filas.get(m.de) ?? Promise.resolve();
  const proxima = anterior.then(() => processar(m)).catch((e) => console.error(`erro com ${m.de}:`, e));
  filas.set(m.de, proxima);
  proxima.finally(() => filas.get(m.de) === proxima && filas.delete(m.de));
}

function lerCorpo(req: IncomingMessage): Promise<Buffer> {
  return new Promise((ok, falha) => {
    const partes: Buffer[] = [];
    req.on("data", (p) => partes.push(p));
    req.on("end", () => ok(Buffer.concat(partes)));
    req.on("error", falha);
  });
}

const servidor = createServer(async (req, res) => {
  const url = new URL(req.url ?? "/", "http://localhost");
  try {
    if (req.method === "GET" && url.pathname === "/webhook") {
      const ok = url.searchParams.get("hub.mode") === "subscribe" && url.searchParams.get("hub.verify_token") === process.env.WHATSAPP_VERIFY_TOKEN;
      res.writeHead(ok ? 200 : 403).end(ok ? url.searchParams.get("hub.challenge") ?? "" : "proibido");
      return;
    }
    if (req.method === "POST" && url.pathname === "/webhook") {
      const bruto = await lerCorpo(req);
      const segredo = process.env.WHATSAPP_APP_SECRET;
      if (segredo && !assinaturaValida(bruto, req.headers["x-hub-signature-256"] as string | undefined, segredo)) {
        res.writeHead(401).end();
        return;
      }
      res.writeHead(200).end(); // responde já; a Meta reenvia se demorar
      for (const m of lerWebhook(JSON.parse(bruto.toString("utf8")))) enfileirar(m);
      return;
    }
    const liberar = /^\/liberar\/(\d+)$/.exec(url.pathname);
    if (req.method === "POST" && liberar) {
      if (!process.env.TOKEN_RECEPCAO || req.headers.authorization !== `Bearer ${process.env.TOKEN_RECEPCAO}`) {
        res.writeHead(401).end();
        return;
      }
      app.conversas.liberar(liberar[1], app.relogio());
      res.writeHead(200).end("ok");
      return;
    }
    if (url.pathname === "/") {
      res.writeHead(200).end(`${app.clinica.nome}: atendente no ar`);
      return;
    }
    res.writeHead(404).end();
  } catch (e) {
    console.error(e);
    if (!res.headersSent) res.writeHead(500).end();
  }
});

const porta = Number(process.env.PORT ?? 3000);
servidor.listen(porta, () => console.log(`Webhook ouvindo em http://localhost:${porta}/webhook`));
