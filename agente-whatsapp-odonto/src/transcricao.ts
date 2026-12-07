// Transcrição dos áudios do WhatsApp com a API de Speech-to-Text da ElevenLabs.
// Confira o modelo atual em elevenlabs.io/docs (variável STT_MODELO).

export async function transcrever(audio: Buffer, mimeType = "audio/ogg"): Promise<string> {
  const chave = process.env.ELEVENLABS_API_KEY;
  if (!chave) throw new Error("ELEVENLABS_API_KEY não configurada");
  const form = new FormData();
  form.append("model_id", process.env.STT_MODELO ?? "scribe_v2");
  form.append("language_code", "por");
  form.append("file", new Blob([new Uint8Array(audio)], { type: mimeType }), "audio.ogg");
  const r = await fetch("https://api.elevenlabs.io/v1/speech-to-text", {
    method: "POST",
    headers: { "xi-api-key": chave },
    body: form,
  });
  if (!r.ok) throw new Error(`Transcrição falhou: ${r.status} ${await r.text()}`);
  const json = (await r.json()) as { text?: string };
  return (json.text ?? "").trim();
}
