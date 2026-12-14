"""Transcreve um áudio/vídeo com tempo por palavra (faster-whisper).
Uso: python3 -I transcrever.py <midia> <saida.json> [modelo=medium]"""
import sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else "medium"
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
segs, info = WhisperModel(model, device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True, beam_size=5)
data = {"lang": info.language, "segs": []}
for s in segs:
    data["segs"].append({"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text.strip(),
                         "w": [(round(w.start, 2), round(w.end, 2), w.word.strip()) for w in s.words]})
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}")
json.dump(data, open(out, "w"), ensure_ascii=False, indent=1)
