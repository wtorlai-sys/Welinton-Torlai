#!/usr/bin/env python3
"""
Viral Intelligence Engine — análise audiovisual técnica de um vídeo.

Gera DADOS MEDIDOS (nada de interpretação) para a engenharia reversa:
  * metadados (ffprobe)
  * métricas de TODOS os frames (diferença, histograma, fluxo óptico em baixa resolução)
  * detecção de cortes secos, transições graduais e flashes
  * movimento de câmera por plano (pan/tilt/zoom in/zoom out/estático) via fluxo óptico
  * amostragem adaptativa de frames (mais densa onde há movimento) + contact sheets
  * áudio: loudness (RMS) a cada 100 ms, silêncios/pausas, picos de impacto (onsets)
  * transcrição palavra a palavra (faster-whisper) e velocidade de fala

Uso:
  python3 -I analyze_video.py VIDEO.mp4 --out DIR [--whisper small|medium|none] [--lang pt]
                                         [--max-frames 400] [--sheet-cols 6]

Saída em DIR:
  analysis.json        tudo que foi medido
  timeline_draft.md    tabela por plano (tempo, duração, câmera, narração sobreposta)
  frames/              frames extraídos (nome = segundos com 3 casas)
  sheets/              contact sheets com timestamp em cada miniatura
  audio.wav            áudio 16 kHz mono

Limites honestos: a câmera é ESTIMADA pelo fluxo óptico (zoom digital, câmera 3D e movimento
de personagem em primeiro plano podem se confundir). OCR não é feito: textos na tela são lidos
olhando os frames/contact sheets. Música x SFX não são separados automaticamente.
"""
import argparse, json, math, os, re, subprocess, sys

import numpy as np

try:
    import cv2
except ImportError:
    sys.exit("Falta OpenCV: pip install -r requirements.txt")

from PIL import Image, ImageDraw, ImageFont


# ---------------------------------------------------------------- util
def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    num, den = v["r_frame_rate"].split("/")
    return {
        "file": os.path.basename(path),
        "duration_s": round(float(d["format"]["duration"]), 3),
        "width": int(v["width"]), "height": int(v["height"]),
        "fps": round(float(num) / float(den), 3),
        "aspect": f'{v["width"]}x{v["height"]}',
        "video_codec": v.get("codec_name"),
        "audio": None if a is None else {"codec": a.get("codec_name"), "sample_rate": int(a["sample_rate"]),
                                           "channels": a.get("channels")},
        "size_mb": round(int(d["format"]["size"]) / 1e6, 2),
    }


def ts(t):
    m = int(t // 60)
    return f"{m:02d}:{t - 60 * m:06.3f}"


# ---------------------------------------------------------------- vídeo: métricas por frame
def frame_metrics(path, small_w=180):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    prev_g = prev_h = None
    rows = []
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        h, w = fr.shape[:2]
        sm = cv2.resize(fr, (small_w, int(h * small_w / w)), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256])
        cv2.normalize(hist, hist)
        row = {"f": i, "t": round(i / fps, 3), "luma": float(g.mean()), "sat": float(hsv[..., 1].mean())}
        if prev_g is not None:
            row["diff"] = float(cv2.absdiff(g, prev_g).mean())
            row["hist"] = float(cv2.compareHist(prev_h, hist, cv2.HISTCMP_BHATTACHARYYA))
            flow = cv2.calcOpticalFlowFarneback(prev_g, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            fx, fy = flow[..., 0], flow[..., 1]
            H, W = g.shape
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            rx, ry = xx - W / 2, yy - H / 2
            rn = np.sqrt(rx ** 2 + ry ** 2) + 1e-6
            # componente radial média = zoom (positivo = afastando do centro = zoom in)
            radial = (fx * rx + fy * ry) / rn
            row["pan_x"] = float(np.median(fx))
            row["pan_y"] = float(np.median(fy))
            row["zoom"] = float(np.median(radial) / (W / 2) * 100)  # % por frame aprox.
            row["mag"] = float(np.mean(np.sqrt(fx ** 2 + fy ** 2)))
            # coerência: quanto do movimento é global (câmera) vs local (personagem)
            resid = np.sqrt((fx - row["pan_x"]) ** 2 + (fy - row["pan_y"]) ** 2).mean()
            row["coherence"] = float(1 - resid / (row["mag"] + 1e-6)) if row["mag"] > 0.05 else 1.0
        else:
            row.update(diff=0.0, hist=0.0, pan_x=0.0, pan_y=0.0, zoom=0.0, mag=0.0, coherence=1.0)
        rows.append(row)
        prev_g, prev_h = g, hist
        i += 1
    cap.release()
    return rows, fps


def detect_cuts(rows, fps):
    """Corte seco = pico isolado de histograma/diferença; transição = elevação sustentada; flash = salto de luma."""
    hist = np.array([r["hist"] for r in rows])
    diff = np.array([r["diff"] for r in rows])
    luma = np.array([r["luma"] for r in rows])
    n = len(rows)
    med = np.median(hist[1:]) if n > 1 else 0
    mad = np.median(np.abs(hist[1:] - med)) + 1e-6
    thr = max(0.28, med + 8 * mad)
    events = []
    last = -999
    for i in range(1, n):
        lo, hi = max(1, i - 4), min(n, i + 5)
        local = np.delete(hist[lo:hi], i - lo)
        isolated = hist[i] > thr and hist[i] > 2.5 * (np.median(local) + 0.02)
        if isolated and i - last > 3:
            kind = "corte_seco"
            if abs(luma[i] - luma[i - 1]) > 60 and (luma[i] > 200 or luma[i] < 25):
                kind = "corte_flash" if luma[i] > 200 else "corte_preto"
            events.append({"f": i, "t": rows[i]["t"], "type": kind, "score": round(float(hist[i]), 3)})
            last = i
    # transições graduais: janela de >=6 frames com hist moderado constante sem pico isolado
    win = int(max(6, fps * 0.25))
    i = 1
    cut_frames = {e["f"] for e in events}
    while i < n - win:
        seg = hist[i:i + win]
        if seg.min() > max(0.06, med + 3 * mad) and not any(f in cut_frames for f in range(i, i + win)):
            j = i + win
            while j < n and hist[j] > max(0.06, med + 3 * mad):
                j += 1
            events.append({"f": i, "t": rows[i]["t"], "type": "transicao_gradual",
                           "dur_s": round((j - i) / fps, 2), "score": round(float(seg.mean()), 3)})
            i = j
        i += 1
    # whip/swipe e reposicionamento rápido de câmera: rajada curta de movimento forte (com motion blur)
    mag = np.array([r["mag"] for r in rows])
    energy = np.maximum(mag / 3.0, diff / 15.0)
    i = 1
    while i < n:
        if energy[i] > 1:
            j = i
            while j < n and energy[j] > 0.6:
                j += 1
            if 3 <= j - i <= int(fps * 1.2):
                c = i + int(np.argmax(energy[i:j]))
                if not any(abs(e["f"] - c) <= 3 for e in events):
                    events.append({"f": c, "t": rows[c]["t"], "type": "whip_ou_move_rapido",
                                   "dur_s": round((j - i) / fps, 2), "score": round(float(energy[i:j].max()), 2),
                                   "f_end": j})
            i = j + 1
        else:
            i += 1
    # flash branco / mergulho no preto: luma extrema por poucos frames vindo de imagem normal
    i = 1
    while i < n:
        ext = luma[i] > 225 or luma[i] < 22
        if ext and 30 < luma[max(0, i - int(fps * 0.4))] < 215:
            j = i
            while j < n and (luma[j] > 200 if luma[i] > 225 else luma[j] < 40):
                j += 1
            k = i - 1
            while k > 0 and (luma[k] > 200 if luma[i] > 225 else luma[k] < 40):
                k -= 1
            if j - k <= int(fps * 1.5):
                c = (k + j) // 2
                events = [e for e in events if not (k - 3 <= e["f"] <= j + 3 and e["type"] != "transicao_gradual")]
                events.append({"f": c, "t": rows[c]["t"], "type": "flash_branco" if luma[i] > 225 else "dip_preto",
                               "dur_s": round((j - k) / fps, 2), "f_end": j})
            i = j + 1
        else:
            i += 1
    events.sort(key=lambda e: e["f"])
    return events


def classify_motion(rows, a, b):
    seg = rows[a + 1:b] if b - a > 2 else rows[a:b]
    if not seg:
        return {"camera": "estático", "zoom_total_pct": 0, "pan_px": [0, 0], "motion_mean": 0}
    zoom = float(np.sum([r["zoom"] for r in seg]))
    px = float(np.sum([r["pan_x"] for r in seg]))
    py = float(np.sum([r["pan_y"] for r in seg]))
    mag = float(np.mean([r["mag"] for r in seg]))
    coh = float(np.mean([r["coherence"] for r in seg]))
    labels = []
    if zoom > 4:
        labels.append("zoom in/push-in")
    elif zoom < -4:
        labels.append("zoom out/pull-back")
    if abs(px) > 25:
        labels.append("pan p/ " + ("esquerda" if px > 0 else "direita"))  # conteúdo vai p/ direita = câmera p/ esquerda
    if abs(py) > 25:
        labels.append("tilt p/ " + ("cima" if py > 0 else "baixo"))
    shake = np.std([r["pan_x"] for r in seg]) + np.std([r["pan_y"] for r in seg])
    if shake > 1.2 and len(seg) < fps_global * 1.5:
        labels.append("tremor/shake")
    if not labels:
        labels.append("estático" if mag < 0.25 else ("movimento interno (personagem/objeto)" if coh < 0.5 else "deriva leve"))
    return {"camera": ", ".join(labels), "zoom_total_pct": round(zoom, 1), "pan_px": [round(px), round(py)],
            "motion_mean": round(mag, 3), "coherence": round(coh, 2)}


fps_global = 30.0


def build_shots(rows, events, fps):
    BOUND = ("corte_seco", "corte_flash", "corte_preto", "flash_branco", "dip_preto", "whip_ou_move_rapido")
    bounds = sorted({0, len(rows)} | {e["f"] for e in events if e["type"] in BOUND})
    shots = []
    for k in range(len(bounds) - 1):
        a, b = bounds[k], bounds[k + 1]
        if b - a < 1:
            continue
        if b - a < max(3, int(fps * 0.15)) and shots:  # fragmento de transição: anexa ao anterior
            shots[-1]["f1"] = b - 1; shots[-1]["t1"] = round(rows[b - 1]["t"] + 1 / fps, 3)
            shots[-1]["dur_s"] = round((b - shots[-1]["f0"]) / fps, 2)
            continue
        m = classify_motion(rows, a, b)
        start_ev = next((e["type"] for e in events if e["f"] == a), "início")
        shots.append({"idx": len(shots) + 1, "f0": a, "f1": b - 1, "t0": rows[a]["t"],
                      "t1": round(rows[b - 1]["t"] + 1 / fps, 3), "dur_s": round((b - a) / fps, 2), "enters_by": start_ev, **m,
                      "transitions_inside": [e for e in events if e["type"] == "transicao_gradual" and a <= e["f"] < b]})
    return shots


# ---------------------------------------------------------------- amostragem adaptativa
def adaptive_sample(rows, shots, fps, max_frames):
    picks = set()
    for s in shots:
        picks.update({s["f0"], (s["f0"] + s["f1"]) // 2, s["f1"]})
    mags = np.array([r["mag"] + r["diff"] / 10 for r in rows])
    hi = np.percentile(mags, 75)
    step_hi, step_lo = max(3, int(fps / 6)), int(fps)  # 6/s em movimento rápido, 1/s no resto
    i = 0
    while i < len(rows):
        picks.add(i)
        i += step_hi if mags[i] > hi else step_lo
    picks = sorted(picks)
    if len(picks) > max_frames:  # reduz mantendo bordas de plano
        must = sorted({s["f0"] for s in shots} | {s["f1"] for s in shots})
        rest = [p for p in picks if p not in must]
        keep = max_frames - len(must)
        if keep > 0 and rest:
            rest = [rest[int(j * len(rest) / keep)] for j in range(min(keep, len(rest)))]
        picks = sorted(set(must) | set(rest))
    return picks


def extract_frames(path, picks, fps, out_dir, width=540):
    os.makedirs(out_dir, exist_ok=True)
    want = set(picks)
    cap = cv2.VideoCapture(path)
    files = {}
    i = 0
    while want:
        ok, fr = cap.read()
        if not ok:
            break
        if i in want:
            h, w = fr.shape[:2]
            fr = cv2.resize(fr, (width, int(h * width / w)), interpolation=cv2.INTER_AREA)
            name = f"{i / fps:08.3f}s_f{i:05d}.jpg"
            cv2.imwrite(os.path.join(out_dir, name), fr, [cv2.IMWRITE_JPEG_QUALITY, 88])
            files[i] = name
            want.discard(i)
        i += 1
    cap.release()
    return files


def contact_sheets(frames_dir, files, fps, shots, out_dir, cols=6, per_sheet=24, thumb_w=240):
    os.makedirs(out_dir, exist_ok=True)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    shot_of = {}
    for s in shots:
        for f in range(s["f0"], s["f1"] + 1):
            shot_of[f] = s["idx"]
    items = sorted(files.items())
    sheets = []
    for k in range(0, len(items), per_sheet):
        chunk = items[k:k + per_sheet]
        ims = [Image.open(os.path.join(frames_dir, n)) for _, n in chunk]
        th = int(ims[0].height * thumb_w / ims[0].width)
        rows_n = math.ceil(len(ims) / cols)
        sheet = Image.new("RGB", (cols * thumb_w, rows_n * (th + 26)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for j, ((f, _), im) in enumerate(zip(chunk, ims)):
            x, y = (j % cols) * thumb_w, (j // cols) * (th + 26)
            sheet.paste(im.resize((thumb_w, th)), (x, y + 26))
            d.text((x + 4, y + 3), f"{f / fps:.2f}s  P{shot_of.get(f, '?')}", fill=(255, 230, 0), font=font)
        name = f"sheet_{len(sheets) + 1:02d}_{chunk[0][0] / fps:06.2f}-{chunk[-1][0] / fps:06.2f}s.jpg"
        sheet.save(os.path.join(out_dir, name), quality=85)
        sheets.append(name)
    return sheets


# ---------------------------------------------------------------- áudio
def audio_analysis(path, out_dir):
    wav = os.path.join(out_dir, "audio.wav")
    r = run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", wav])
    if r.returncode != 0 or not os.path.exists(wav):
        return None, None
    import wave
    with wave.open(wav) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    hop = sr // 10  # 100 ms
    n = len(x) // hop
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms + 1e-9)
    # silêncios (pausas reais de áudio)
    sil = run(["ffmpeg", "-v", "info", "-i", wav, "-af", "silencedetect=noise=-38dB:d=0.25", "-f", "null", "-"]).stderr
    starts = [float(v) for v in re.findall(r"silence_start: ([\d.]+)", sil)]
    ends = [(float(a), float(b)) for a, b in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", sil)]
    silences = [{"t0": round(s, 2), "t1": round(e, 2), "dur": round(dd, 2)} for s, (e, dd) in zip(starts, ends)]
    # onsets / impactos: fluxo espectral em janelas de 23 ms
    win, hop2 = 512, 256
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop2] * np.hanning(win)
    spec = np.abs(np.fft.rfft(frames, axis=1))
    flux = np.maximum(0, np.diff(np.log1p(spec), axis=0)).sum(axis=1)
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    t_hop = hop2 / sr
    peaks = []
    for i in range(1, len(flux) - 1):
        if flux[i] > 3.0 and flux[i] == flux[max(0, i - 20):i + 20].max():
            peaks.append({"t": round((i + 1) * t_hop, 2), "strength": round(float(flux[i]), 1)})
    # loudness integrada
    lo = run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128", "-f", "null", "-"]).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", lo)
    lra = re.findall(r"LRA:\s+([\d.]+) LU", lo)
    # intensidade por segundo (para achar mudanças de energia)
    per_s = [round(float(db[i:i + 10].mean()), 1) for i in range(0, len(db), 10)]
    return {
        "integrated_lufs": float(lufs[-1]) if lufs else None,
        "loudness_range_lu": float(lra[-1]) if lra else None,
        "db_per_second": per_s,
        "silences": silences,
        "impact_onsets": peaks,
    }, wav


def transcribe(wav, model_size, lang):
    if model_size == "none":
        return None
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return {"error": "faster-whisper não instalado"}
    import wave
    with wave.open(wav) as w:  # decodifica aqui: evita incompatibilidades do PyAV
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    m = WhisperModel(model_size, device="cpu", compute_type="int8")
    segs, info = m.transcribe(pcm, language=lang, word_timestamps=True, vad_filter=False, beam_size=5)
    out, words = [], []
    for s in segs:
        out.append({"t0": round(s.start, 2), "t1": round(s.end, 2), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"t0": round(w.start, 2), "t1": round(w.end, 2), "w": w.word.strip(),
                          "p": round(w.probability, 2)})
    speech_time = sum(w["t1"] - w["t0"] for w in words)
    gaps = [{"t": words[i]["t1"], "gap": round(words[i + 1]["t0"] - words[i]["t1"], 2)}
            for i in range(len(words) - 1) if words[i + 1]["t0"] - words[i]["t1"] >= 0.35]
    span = (words[-1]["t1"] - words[0]["t0"]) if words else 0
    return {"language": info.language, "segments": out, "words": words,
            "word_count": len(words),
            "wpm_overall": round(len(words) / span * 60, 1) if span else None,
            "wpm_articulation": round(len(words) / speech_time * 60, 1) if speech_time else None,
            "pauses_ge_350ms": gaps,
            "first_word_at": words[0]["t0"] if words else None}


def speech_vs_bed(wav, words, onsets):
    """Nível do áudio nas brechas da fala (>=120 ms): se bem acima do piso, há trilha/ambiente por baixo.
    Impactos fora da fala = candidatos a SFX ou batidas de música (confirmar ouvindo)."""
    import wave
    with wave.open(wav) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    def db(a, b):
        seg = x[int(a * sr):int(b * sr)]
        return float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)) if len(seg) else None
    gaps = [(words[i]["t1"] + 0.03, words[i + 1]["t0"] - 0.03) for i in range(len(words) - 1)
            if words[i + 1]["t0"] - words[i]["t1"] >= 0.12]
    gap_db = [d for d in (db(a, b) for a, b in gaps) if d is not None]
    speech_db = [d for d in (db(w["t0"], w["t1"]) for w in words) if d is not None]
    in_speech = lambda t: any(w["t0"] - 0.02 <= t <= w["t1"] + 0.02 for w in words)
    out = [o for o in onsets if not in_speech(o["t"])]
    g = float(np.median(gap_db)) if gap_db else None
    sp = float(np.median(speech_db)) if speech_db else None
    verdict = None
    if g is not None and sp is not None:
        verdict = ("trilha/ambiente contínuo por baixo da voz" if g > -45 else "fundo quase silencioso entre falas")
    return {"speech_median_db": None if sp is None else round(sp, 1),
            "gap_median_db": None if g is None else round(g, 1),
            "voice_to_bed_db": None if (g is None or sp is None) else round(sp - g, 1),
            "bed_verdict": verdict,
            "onsets_outside_speech": out}


# ---------------------------------------------------------------- relatório-rascunho
def timeline_md(meta, shots, events, audio, tr):
    words = tr.get("words", []) if tr and "words" in tr else []
    L = [f"# Timeline técnica — {meta['file']}", "",
         f"Duração {meta['duration_s']} s · {meta['aspect']} · {meta['fps']} fps · "
         f"{len(shots)} planos · duração média do plano {round(meta['duration_s'] / max(1, len(shots)), 2)} s", "",
         "> Dados medidos automaticamente. Coluna 'Câmera' é ESTIMATIVA por fluxo óptico — confirmar nos frames.", "",
         "| # | Início | Fim | Dur (s) | Entra por | Câmera (estimada) | Zoom % | Narração sobreposta |",
         "|---|---|---|---|---|---|---|---|"]
    for s in shots:
        txt = " ".join(w["w"] for w in words if s["t0"] <= (w["t0"] + w["t1"]) / 2 < s["t1"])
        L.append(f"| {s['idx']} | {ts(s['t0'])} | {ts(s['t1'])} | {s['dur_s']} | {s['enters_by']} | {s['camera']} | "
                 f"{s['zoom_total_pct']} | {txt.replace('|', '/')} |")
    grad = [e for e in events if e["type"] != "corte_seco"]
    if grad:
        L += ["", "## Eventos de edição não-corte-seco", ""]
        L += [f"- {ts(e['t'])} {e['type']}" + (f" ({e.get('dur_s')} s)" if e.get('dur_s') else "") for e in grad]
    if audio:
        L += ["", "## Áudio", "", f"- Loudness integrada: {audio['integrated_lufs']} LUFS · LRA {audio['loudness_range_lu']} LU",
              f"- Silêncios ≥250 ms: {len(audio['silences'])} → " +
              ", ".join(f"{s['t0']}s({s['dur']})" for s in audio['silences'][:30]),
              f"- Picos de impacto (onsets fortes): " + ", ".join(f"{p['t']}s" for p in audio['impact_onsets'][:60])]
        if audio.get("bed_verdict"):
            L += [f"- Voz (mediana) {audio['speech_median_db']} dB · brechas da fala {audio['gap_median_db']} dB · "
                  f"diferença {audio['voice_to_bed_db']} dB → {audio['bed_verdict']}",
                  f"- Impactos FORA da fala (candidatos a SFX/batida): " +
                  ", ".join(f"{p['t']}s" for p in audio['onsets_outside_speech'][:40])]
    if tr and "words" in tr:
        L += ["", "## Fala", "", f"- Primeira palavra em {tr['first_word_at']} s · {tr['word_count']} palavras · "
              f"{tr['wpm_overall']} ppm (total) · {tr['wpm_articulation']} ppm (articulação)",
              f"- Pausas ≥350 ms entre palavras: " + ", ".join(f"{g['t']}s({g['gap']})" for g in tr['pauses_ge_350ms']),
              "", "### Transcrição por segmento", ""]
        L += [f"- [{ts(s['t0'])}–{ts(s['t1'])}] {s['text']}" for s in tr["segments"]]
    return "\n".join(L) + "\n"


def main():
    global fps_global
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--whisper", default="small", help="tiny|base|small|medium|large-v3|none")
    ap.add_argument("--lang", default="pt")
    ap.add_argument("--max-frames", type=int, default=400)
    ap.add_argument("--sheet-cols", type=int, default=6)
    ap.add_argument("--retranscribe", action="store_true", help="ignora transcript.json em cache")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import shutil
    for d in ("frames", "sheets"):  # evita misturar frames de execuções antigas
        shutil.rmtree(os.path.join(a.out, d), ignore_errors=True)

    meta = probe(a.video)
    print(f"[1/5] {meta['file']} {meta['duration_s']}s {meta['aspect']}@{meta['fps']}", flush=True)
    rows, fps = frame_metrics(a.video)
    fps_global = fps
    print(f"[2/5] {len(rows)} frames medidos", flush=True)
    events = detect_cuts(rows, fps)
    shots = build_shots(rows, events, fps)
    picks = adaptive_sample(rows, shots, fps, a.max_frames)
    files = extract_frames(a.video, picks, fps, os.path.join(a.out, "frames"))
    sheets = contact_sheets(os.path.join(a.out, "frames"), files, fps, shots, os.path.join(a.out, "sheets"),
                            cols=a.sheet_cols)
    print(f"[3/5] {len(shots)} planos, {len(files)} frames extraídos, {len(sheets)} contact sheets", flush=True)
    audio, wav = audio_analysis(a.video, a.out)
    print("[4/5] áudio medido", flush=True)
    tr_cache = os.path.join(a.out, "transcript.json")
    if os.path.exists(tr_cache) and not a.retranscribe:
        tr = json.load(open(tr_cache))
    else:
        tr = transcribe(wav, a.whisper, a.lang) if wav else None
        if tr and "words" in tr:
            json.dump(tr, open(tr_cache, "w"), ensure_ascii=False, indent=1)
    print("[5/5] transcrição " + ("ok" if tr and "words" in tr else "pulada/erro"), flush=True)

    if audio and tr and tr.get("words"):
        audio.update(speech_vs_bed(wav, tr["words"], audio["impact_onsets"]))
    durs = [s["dur_s"] for s in shots]
    ev_count = {}
    for e in events:
        ev_count[e["type"]] = ev_count.get(e["type"], 0) + 1
    summary = {
        "edit_event_counts": ev_count,
        "shots": len(shots), "cuts_per_min": round(len(shots) / meta["duration_s"] * 60, 1),
        "shot_dur_mean": round(float(np.mean(durs)), 2), "shot_dur_median": round(float(np.median(durs)), 2),
        "shot_dur_min": min(durs), "shot_dur_max": max(durs),
        "first_cut_at": shots[1]["t0"] if len(shots) > 1 else None,
        "motion_by_second": [round(float(np.mean([r["mag"] for r in rows[int(i * fps):int((i + 1) * fps)]])), 2)
                             for i in range(int(math.ceil(len(rows) / fps)))],
        "luma_by_second": [round(float(np.mean([r["luma"] for r in rows[int(i * fps):int((i + 1) * fps)]])))
                           for i in range(int(math.ceil(len(rows) / fps)))],
    }
    result = {"meta": meta, "summary": summary, "shots": shots, "edit_events": events, "audio": audio,
              "transcript": tr, "frames": {str(k): v for k, v in sorted(files.items())}, "sheets": sheets}
    with open(os.path.join(a.out, "analysis.json"), "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    with open(os.path.join(a.out, "frames.csv"), "w") as f:
        keys = ["f", "t", "luma", "sat", "diff", "hist", "mag", "pan_x", "pan_y", "zoom", "coherence"]
        f.write(",".join(keys) + "\n")
        for r in rows:
            f.write(",".join(f"{r[k]:.4g}" if isinstance(r[k], float) else str(r[k]) for k in keys) + "\n")
    with open(os.path.join(a.out, "timeline_draft.md"), "w") as f:
        f.write(timeline_md(meta, shots, events, audio, tr))
    print(json.dumps(summary | {"out": a.out}, ensure_ascii=False)[:600])


if __name__ == "__main__":
    main()
