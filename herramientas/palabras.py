#!/usr/bin/env python3
"""Transcribe una voz y guarda cada palabra con su tiempo (inicio y fin en segundos).

Es la base de los videos animados: la voz manda y todo lo demás (cortes, rótulos,
subtítulos) se engancha a sus palabras.

Uso:
  python palabras.py voz.wav                      -> voz.palabras.json
  python palabras.py voz.wav -o palabras.json --idioma es --motor auto

Motores (auto elige el primero disponible):
  mlx      mlx-whisper, usa la GPU de los Mac con chip Apple (el más rápido)
  faster   faster-whisper, funciona en Mac, Linux y Windows/WSL
  cpp      whisper-cli (whisper.cpp), viene con ffmpeg-full en Homebrew

Salida:
  {"archivo": "...", "idioma": "es", "motor": "...", "duracion": 12.3,
   "texto": "...", "palabras": [{"texto": "Hola", "inicio": 0.12, "fin": 0.40}, ...]}

Revisa siempre los nombres propios: la transcripción automática los cambia.
Corrígelos en el JSON (solo el campo "texto", nunca los tiempos).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile


def duracion(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    return float(out) if out else 0.0


def con_mlx(path, idioma, modelo):
    import mlx_whisper  # noqa: F401
    repo = modelo or "mlx-community/whisper-small-mlx"
    r = mlx_whisper.transcribe(path, path_or_hf_repo=repo, language=idioma, word_timestamps=True)
    pal = []
    for seg in r.get("segments", []):
        for w in seg.get("words", []):
            pal.append(dict(texto=w["word"].strip(), inicio=round(w["start"], 3), fin=round(w["end"], 3)))
    return pal


def con_faster(path, idioma, modelo):
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo or "small", device="auto", compute_type="int8")
    segs, _ = m.transcribe(path, language=idioma, word_timestamps=True, vad_filter=True)
    pal = []
    for seg in segs:
        for w in seg.words or []:
            pal.append(dict(texto=w.word.strip(), inicio=round(w.start, 3), fin=round(w.end, 3)))
    return pal


def con_cpp(path, idioma, modelo):
    exe = shutil.which("whisper-cli")
    if not exe:
        raise RuntimeError("no está whisper-cli")
    modelo = modelo or os.environ.get("WHISPER_CPP_MODEL") or os.path.expanduser("~/.cache/whisper.cpp/ggml-small.bin")
    if not os.path.exists(modelo):
        raise RuntimeError(f"falta el modelo {modelo} (corre instalar/instalar.sh)")
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "in.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", "16000", "-ac", "1", wav], check=True)
        base = os.path.join(tmp, "out")
        subprocess.run([exe, "-m", modelo, "-l", idioma, "-ml", "1", "-sow", "-oj", "-of", base, "-f", wav],
                       check=True, capture_output=True)
        data = json.load(open(base + ".json", encoding="utf-8"))
    pal = []
    for seg in data.get("transcription", []):
        txt = seg["text"].strip()
        if not txt:
            continue
        off = seg["offsets"]
        pal.append(dict(texto=txt, inicio=round(off["from"] / 1000, 3), fin=round(off["to"] / 1000, 3)))
    return pal


MOTORES = {"mlx": con_mlx, "faster": con_faster, "cpp": con_cpp}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("-o", "--salida")
    ap.add_argument("--idioma", default="es")
    ap.add_argument("--motor", default="auto", choices=["auto", *MOTORES])
    ap.add_argument("--modelo", help="modelo del motor (opcional)")
    a = ap.parse_args()

    orden = list(MOTORES) if a.motor == "auto" else [a.motor]
    errores = []
    for nombre in orden:
        try:
            pal = MOTORES[nombre](a.audio, a.idioma, a.modelo)
            break
        except Exception as e:  # noqa: BLE001
            errores.append(f"{nombre}: {e}")
    else:
        sys.exit("No pude transcribir con ningún motor:\n  " + "\n  ".join(errores) +
                 "\nCorre instalar/doctor.sh para ver qué falta.")

    salida = a.salida or os.path.splitext(a.audio)[0] + ".palabras.json"
    res = dict(archivo=os.path.basename(a.audio), idioma=a.idioma, motor=nombre,
               duracion=round(duracion(a.audio), 3), texto=" ".join(p["texto"] for p in pal), palabras=pal)
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(f"{len(pal)} palabras ({nombre}) -> {salida}")
    print(res["texto"])


if __name__ == "__main__":
    main()
