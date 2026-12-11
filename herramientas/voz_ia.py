#!/usr/bin/env python3
"""Voz en off con IA a partir de un texto. Guarda un WAV de 48 kHz listo para editar.

Uso:
  python voz_ia.py "Hola, esto es una prueba." -o voz.wav
  python voz_ia.py --archivo guion.txt -o voz.wav --motor piper --voz es_MX-claude-high
  python voz_ia.py --listar --motor say

Motores:
  say         Voces del sistema de macOS. Gratis, sin internet, sin instalar nada.
              Voces en español: Paulina (México), Mónica (España) y más (--listar).
              Sirve para borradores y para fijar tiempos; suena a voz de sistema.
  piper       Voces neuronales locales y gratis (Mac, Linux, Windows/WSL). Sin internet
              después de bajar la voz una vez (~60 MB). Ej.: es_MX-claude-high,
              es_ES-davefx-medium, es_AR-daniela-high. Se instala con
              instalar/instalar.sh --con-piper.
  elevenlabs  La más natural. De pago. Necesita ELEVENLABS_API_KEY en el archivo .env
              de la raíz del estudio (nunca en el chat ni en otro archivo).
              --voz es el voice_id de tu cuenta. El texto sale de tu Mac hacia ElevenLabs.

Consejos:
  - Escribe el guion como se habla: frases cortas, puntos donde quieres pausa.
  - Los números y siglas, escríbelos como se dicen ("tres mil", "ce ere eme").
  - Después corre palabras.py sobre el WAV para tener los tiempos de cada palabra.
"""
import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_PIPER = os.path.expanduser(os.environ.get("PIPER_VOICES_DIR", "~/.local/share/piper-voices"))


def a_wav(src, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "48000", "-ac", "1", dst], check=True)


def leer_env():
    ruta = os.path.join(RAIZ, ".env")
    if os.path.exists(ruta):
        for linea in open(ruta, encoding="utf-8"):
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                k, v = linea.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def motor_say(texto, voz, salida, velocidad):
    if platform.system() != "Darwin":
        sys.exit("El motor 'say' solo existe en macOS. Usa --motor piper.")
    with tempfile.TemporaryDirectory() as tmp:
        aiff = os.path.join(tmp, "voz.aiff")
        cmd = ["say", "-v", voz or "Paulina", "-o", aiff]
        if velocidad:
            cmd += ["-r", str(int(175 * velocidad))]
        txt = os.path.join(tmp, "t.txt")
        open(txt, "w", encoding="utf-8").write(texto)
        subprocess.run(cmd + ["-f", txt], check=True)
        a_wav(aiff, salida)


def motor_piper(texto, voz, salida, velocidad):
    voz = voz or "es_MX-claude-high"
    os.makedirs(DIR_PIPER, exist_ok=True)
    py = sys.executable
    if not os.path.exists(os.path.join(DIR_PIPER, voz + ".onnx")):
        print(f"Bajando la voz {voz} (solo la primera vez)…")
        subprocess.run([py, "-m", "piper.download_voices", "--data-dir", DIR_PIPER, voz], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "voz.wav")
        cmd = [py, "-m", "piper", "--data-dir", DIR_PIPER, "-m", voz, "-f", raw]
        if velocidad:
            cmd += ["--length-scale", str(round(1 / velocidad, 3))]
        subprocess.run(cmd, input=texto.encode("utf-8"), check=True)
        a_wav(raw, salida)


def motor_elevenlabs(texto, voz, salida, velocidad):
    leer_env()
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Falta ELEVENLABS_API_KEY en el archivo .env de la raíz del estudio (ver .env.ejemplo).")
    if not voz:
        sys.exit("Indica --voz con el voice_id de tu cuenta de ElevenLabs.")
    body = {"text": texto, "model_id": os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")}
    if velocidad:
        body["voice_settings"] = {"speed": velocidad}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128",
        data=json.dumps(body).encode("utf-8"),
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with tempfile.TemporaryDirectory() as tmp:
        mp3 = os.path.join(tmp, "voz.mp3")
        with urllib.request.urlopen(req, timeout=120) as r, open(mp3, "wb") as fh:
            fh.write(r.read())
        a_wav(mp3, salida)


def listar(motor):
    if motor == "say":
        out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
        print("\n".join(l for l in out.splitlines() if " es_" in l))
    elif motor == "piper":
        print("Lista completa: https://huggingface.co/rhasspy/piper-voices/tree/main/es")
        print("Bajadas en esta máquina:", [f[:-5] for f in os.listdir(DIR_PIPER) if f.endswith(".onnx")]
              if os.path.isdir(DIR_PIPER) else "ninguna")
    else:
        print("Las voces de ElevenLabs están en tu cuenta (Voices → copiar voice_id).")


MOTORES = {"say": motor_say, "piper": motor_piper, "elevenlabs": motor_elevenlabs}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("texto", nargs="?")
    ap.add_argument("--archivo", help="archivo .txt con el guion")
    ap.add_argument("-o", "--salida", default="voz.wav")
    ap.add_argument("--motor", default="say" if platform.system() == "Darwin" else "piper", choices=list(MOTORES))
    ap.add_argument("--voz")
    ap.add_argument("--velocidad", type=float, help="1.0 normal, 1.1 un poco más rápido")
    ap.add_argument("--listar", action="store_true")
    a = ap.parse_args()
    if a.listar:
        return listar(a.motor)
    texto = open(a.archivo, encoding="utf-8").read() if a.archivo else a.texto
    if not texto:
        ap.error("falta el texto (o --archivo)")
    MOTORES[a.motor](texto.strip(), a.voz, a.salida, a.velocidad)
    print(f"Voz lista ({a.motor}) -> {a.salida}")


if __name__ == "__main__":
    main()
