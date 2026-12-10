"""Transcreve OUT/a.wav (16 kHz mono) com timestamps por palavra.
Uso: python3 -I transcrever.py pasta_saida [modelo]
Gera transcript.txt (por frase), words.json (por palavra) e stats.txt (palavras/s)."""
import json, sys, wave
import numpy as np
from faster_whisper import WhisperModel

out = sys.argv[1]
model = sys.argv[2] if len(sys.argv) > 2 else "small"
w = wave.open(f"{out}/a.wav")
dur = w.getnframes() / w.getframerate()
# decodifica aqui para não depender da versão do PyAV usada pelo faster-whisper
audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel(model, device="cpu", compute_type="int8")
segs, info = m.transcribe(audio, language="pt", word_timestamps=True)
data, n = [], 0
with open(f"{out}/transcript.txt", "w") as f:
    for s in segs:
        f.write(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}\n")
        words = [[x.start, x.end, x.word] for x in (s.words or [])]
        n += len(words)
        data.append({"start": s.start, "end": s.end, "text": s.text, "words": words})
json.dump(data, open(f"{out}/words.json", "w"), ensure_ascii=False)
with open(f"{out}/stats.txt", "w") as f:
    f.write(f"duracao={dur:.2f}s palavras={n} palavras_por_s={n/dur:.2f} ppm={n/dur*60:.0f}\n")
print(open(f"{out}/stats.txt").read())
