#!/usr/bin/env bash
# Revisa que el estudio esté completo. Cada FALTA dice cómo arreglarlo. No cambia nada.
#   bash instalar/doctor.sh
set -uo pipefail
ESTUDIO="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS="$HOME/.claude/skills"
VENV="$HOME/.venvs/estudio"
OS="$(uname -s)"
[ "$OS" = Darwin ] && command -v brew >/dev/null && export PATH="$(brew --prefix)/opt/ffmpeg-full/bin:$PATH"
FALTA=0; OPC=0
ok()    { printf '  ok     %s\n' "$1"; }
falta() { printf '  FALTA  %s\n         -> %s\n' "$1" "$2"; FALTA=$((FALTA+1)); }
opc()   { printf '  opc    %s\n         -> %s\n' "$1" "$2"; OPC=$((OPC+1)); }

echo "Sistema"
[[ "$ESTUDIO" == *" "* ]] && falta "la ruta del estudio tiene espacios" "renombra la carpeta sin espacios"
for c in ffmpeg ffprobe node npx git jq; do
  command -v $c >/dev/null && ok "$c" || falta "$c" "bash instalar/instalar.sh"
done
FILTROS="$(ffmpeg -hide_banner -filters 2>/dev/null)"
for f in subtitles drawtext zscale; do
  grep -q " $f " <<<"$FILTROS" && ok "ffmpeg: filtro $f" \
    || falta "ffmpeg sin el filtro $f" "Mac: brew install ffmpeg-full y abre una terminal nueva (el PATH lo pone instalar.sh)"
done
command -v whisper-cli >/dev/null && ok "whisper-cli" || opc "whisper-cli (transcripción de ffmpeg-skill)" "Mac: viene con ffmpeg-full"
[ -s "$HOME/.cache/whisper.cpp/ggml-small.bin" ] && ok "modelo whisper.cpp small" || falta "modelo de whisper.cpp" "bash instalar/instalar.sh"

echo; echo "Python del estudio"
if [ -x "$VENV/bin/python" ]; then
  "$VENV/bin/python" -c "import PIL, numpy" 2>/dev/null && ok "pillow y numpy" || falta "pillow/numpy" "$VENV/bin/pip install pillow numpy"
  if "$VENV/bin/python" -c "import mlx_whisper" 2>/dev/null; then ok "transcripción: mlx-whisper (GPU)"
  elif "$VENV/bin/python" -c "import faster_whisper" 2>/dev/null; then ok "transcripción: faster-whisper"
  else falta "motor de transcripción" "bash instalar/instalar.sh"; fi
  "$VENV/bin/python" -c "import piper" 2>/dev/null && ok "voces IA locales: piper" \
    || opc "voces IA locales (piper)" "bash instalar/instalar.sh --con-piper"
else
  falta "entorno $VENV" "bash instalar/instalar.sh"
fi
[ "$OS" = Darwin ] && ok "voces IA del sistema: say" 
if [ -f "$ESTUDIO/.env" ] && grep -q '^ELEVENLABS_API_KEY=.\+' "$ESTUDIO/.env"; then ok "ElevenLabs configurado"
else opc "voz IA de pago (ElevenLabs)" "copia .env.ejemplo a .env y pon tu key"; fi

echo; echo "Skills de Claude Code ($SKILLS)"
for s in ffmpeg-skill ghost-editor claude-shorts motion-broll sound-effects brand-intake title-sequence-3d \
         animated-chart milestone-reveal vox-explainer hyperframes hyperframes-cli hyperframes-registry media-use \
         reverse-any-video style-sampling figma slideshow remotion-to-hyperframes; do
  [ -f "$SKILLS/$s/SKILL.md" ] && ok "$s" || falta "skill $s" "bash instalar/instalar.sh"
done
ROOTS="$SKILLS/ghost-editor/library/me/roots.json"
if [ -f "$ROOTS" ]; then
  grep -qE 'Pictures|Movies|Photos|Fototeca' "$ROOTS" && falta "ghost-editor busca B-roll fuera del estudio" "deja en $ROOTS solo [\"$ESTUDIO/marcas\"]" \
    || ok "ghost-editor solo busca B-roll dentro del estudio"
fi
[ -d "$SKILLS/ghost-editor/library/sfx" ] && [ -n "$(ls -A "$SKILLS/ghost-editor/library/sfx" 2>/dev/null)" ] \
  && ok "biblioteca de sonidos de ghost-editor" || falta "biblioteca de sonidos de ghost-editor" "python3 $SKILLS/ghost-editor/scripts/library_restore.py"
[ -d "$SKILLS/claude-shorts/remotion/node_modules" ] && ok "claude-shorts: Remotion" \
  || falta "claude-shorts sin Remotion" "cd $SKILLS/claude-shorts && bash setup.sh"
[ -d "$HOME/.shorts-skill" ] && ok "claude-shorts: venv" || falta "claude-shorts sin su venv" "cd $SKILLS/claude-shorts && bash setup.sh"

echo; echo "Máquina"
if [ "$OS" = Darwin ]; then
  RAM=$(( $(sysctl -n hw.memsize) / 1073741824 ))
  [ $RAM -ge 16 ] && ok "RAM ${RAM} GB" || opc "RAM ${RAM} GB: el render de motion graphics puede trabarse" "ver recetas/09-render-sin-trabas.md"
  LIBRE=$(df -g "$ESTUDIO" | awk 'NR==2{print $4}')
  [ "$LIBRE" -ge 20 ] && ok "disco libre ${LIBRE} GB" || opc "solo ${LIBRE} GB libres" "los proyectos de video ocupan mucho; deja 20 GB o más"
fi

echo
echo "Resultado: $FALTA faltan · $OPC opcionales"
[ -x "$SKILLS/ghost-editor/scripts/doctor.sh" ] && echo "Para el detalle de ghost-editor: bash $SKILLS/ghost-editor/scripts/doctor.sh"
[ $FALTA -eq 0 ]
