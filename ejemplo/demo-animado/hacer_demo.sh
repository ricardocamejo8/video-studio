#!/usr/bin/env bash
# Demo de punta a punta: imágenes -> voz IA -> palabras -> video animado.
# Uso: bash ejemplo/demo-animado/hacer_demo.sh   (desde la raíz del estudio)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
PY="${ESTUDIO_PY:-$HOME/.venvs/estudio/bin/python}"
[ -x "$PY" ] || { echo "Falta el entorno de Python del estudio. Corre: bash instalar/instalar.sh"; exit 1; }
MOTOR="${MOTOR_VOZ:-say}"; [ "$(uname)" = Darwin ] || MOTOR="${MOTOR_VOZ:-piper}"

"$PY" "$AQUI/hacer_imagenes.py"
"$PY" "$RAIZ/herramientas/voz_ia.py" --archivo "$AQUI/guion.txt" --motor "$MOTOR" -o "$AQUI/voz.wav"
"$PY" "$RAIZ/herramientas/palabras.py" "$AQUI/voz.wav" -o "$AQUI/palabras.json"
"$PY" "$RAIZ/herramientas/animar_por_voz.py" "$AQUI/plan.json" timeline
"$PY" "$RAIZ/herramientas/animar_por_voz.py" "$AQUI/plan.json" render
echo "Abre: $AQUI/salida/video.mp4"
