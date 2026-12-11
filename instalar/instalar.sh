#!/usr/bin/env bash
# Instala el estudio completo. Se puede correr varias veces: lo que ya está, lo salta.
#
#   bash instalar/instalar.sh               instalación completa
#   bash instalar/instalar.sh --con-piper   además, voces IA locales (piper)
#   bash instalar/instalar.sh --sin-brew    no toca Homebrew (si ya tienes todo)
#
# No pide contraseñas ni API keys. Lo que necesita tu contraseña (Homebrew) lo haces tú.
# Pensado para Mac con chip Apple. En Linux/WSL2 (Windows) funciona en modo beta: ver WINDOWS.md.
set -uo pipefail

ESTUDIO="$(cd "$(dirname "$0")/.." && pwd)"
source "$ESTUDIO/instalar/versiones.env"
SKILLS="$HOME/.claude/skills"
REPOS="$ESTUDIO/_repos"
VENV="$HOME/.venvs/estudio"
CON_PIPER=0; SIN_BREW=0
for a in "$@"; do
  case "$a" in --con-piper) CON_PIPER=1 ;; --sin-brew) SIN_BREW=1 ;; *) echo "Opción desconocida: $a"; exit 2 ;; esac
done

OS="$(uname -s)"; ARCH="$(uname -m)"
paso() { printf '\n\033[1m== %s\033[0m\n' "$*"; }
ok()   { printf '   ok  %s\n' "$*"; }
aviso(){ printf '   !!  %s\n' "$*"; }
FALLOS=()

if [[ "$ESTUDIO" == *" "* ]]; then
  aviso "La ruta del estudio tiene espacios: $ESTUDIO"
  aviso "Algunos scripts de terceros fallan con espacios. Renombra la carpeta sin espacios y vuelve a correr."
  exit 1
fi

mkdir -p "$SKILLS" "$REPOS"

# ---------------------------------------------------------------- 1. sistema
paso "1. Herramientas del sistema (ffmpeg completo, node, git, python, uv)"
if [ "$OS" = Darwin ]; then
  if ! command -v brew >/dev/null; then
    aviso "Falta Homebrew. Instálalo desde https://brew.sh (pide tu contraseña) y vuelve a correr este script."
    exit 1
  fi
  if [ $SIN_BREW = 0 ]; then
    brew install ffmpeg-full node git jq python@3.12 uv || FALLOS+=("brew install")
  fi
  PREFIX="$(brew --prefix)"
  LINEA='export PATH="'"$PREFIX"'/opt/ffmpeg-full/bin:'"$PREFIX"'/opt/python@3.12/libexec/bin:$PATH"'
  if ! grep -qs "opt/ffmpeg-full/bin" "$HOME/.zprofile"; then
    printf '\n# Video Studio: ffmpeg completo y python 3.12 primero\n%s\n' "$LINEA" >> "$HOME/.zprofile"
    ok "añadí ffmpeg-full y python 3.12 al PATH en ~/.zprofile"
  fi
  export PATH="$PREFIX/opt/ffmpeg-full/bin:$PREFIX/opt/python@3.12/libexec/bin:$PATH"
else
  aviso "Linux/WSL (beta). Necesitas: ffmpeg con libass y drawtext, node 20+, git, jq, python3.11+, uv."
  aviso "En Ubuntu: sudo apt install ffmpeg nodejs npm git jq python3-venv && curl -LsSf https://astral.sh/uv/install.sh | sh"
fi
FILTROS="$(ffmpeg -hide_banner -filters 2>/dev/null)"
for f in subtitles drawtext zscale; do
  grep -q " $f " <<<"$FILTROS" && ok "ffmpeg tiene $f" || { aviso "ffmpeg sin el filtro $f"; FALLOS+=("ffmpeg $f"); }
done

# ---------------------------------------------------------------- 2. python del estudio
paso "2. Entorno de Python del estudio ($VENV)"
PYBIN="$(command -v python3.12 || command -v python3)"
[ -x "$VENV/bin/python" ] || "$PYBIN" -m venv "$VENV" || FALLOS+=("venv estudio")
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q "pillow>=10.1" numpy || FALLOS+=("pillow/numpy")
if [ "$OS" = Darwin ] && [ "$ARCH" = arm64 ]; then
  "$VENV/bin/pip" install -q mlx-whisper && ok "mlx-whisper (transcripción con la GPU del Mac)" || FALLOS+=("mlx-whisper")
else
  "$VENV/bin/pip" install -q faster-whisper && ok "faster-whisper" || FALLOS+=("faster-whisper")
fi
if [ $CON_PIPER = 1 ]; then
  "$VENV/bin/pip" install -q piper-tts && ok "piper (voces IA locales)" || FALLOS+=("piper-tts")
fi

# ---------------------------------------------------------------- 3. modelo whisper.cpp
paso "3. Modelo de transcripción para ffmpeg-skill (whisper.cpp, ~470 MB)"
MODELO="$HOME/.cache/whisper.cpp/ggml-small.bin"
if [ -s "$MODELO" ]; then ok "ya está"; else
  mkdir -p "$(dirname "$MODELO")"
  curl -fL --retry 5 --retry-all-errors --retry-delay 2 -C - -o "$MODELO" "$WHISPER_CPP_MODEL_URL" || FALLOS+=("modelo whisper")
fi

# ---------------------------------------------------------------- utilidades
clonar() {  # clonar URL COMMIT DESTINO [carpeta-sola]
  # Con carpeta-sola baja solo esa carpeta (sparse) y sin archivos LFS: sirve para repos grandes.
  local url="$1" commit="$2" dest="$3" sola="${4:-}"
  if [ -d "$dest/.git" ]; then
    local limpio=1
    [[ "$dest" == "$REPOS"/* ]] && [ -n "$(git -C "$dest" status --porcelain 2>/dev/null | grep -v '^??' | head -1)" ] && limpio=0
    if [ "$(git -C "$dest" rev-parse HEAD 2>/dev/null)" = "$commit" ] && [ $limpio = 1 ]; then
      ok "$(basename "$dest") ya estaba"; return 0
    fi
    if [[ "$dest" == "$REPOS"/* ]]; then rm -rf "$dest"; aviso "$(basename "$dest") estaba incompleto: lo bajo de nuevo"
    else aviso "$dest no está en la versión fijada ($(git -C "$dest" rev-parse --short HEAD)): lo dejo como está"; return 0; fi
  elif [ -e "$dest" ]; then aviso "$dest existe y no es un repo: no lo toco"; return 0; fi
  if [ -n "$sola" ]; then
    GIT_LFS_SKIP_SMUDGE=1 git clone -q --filter=blob:none --no-checkout "$url" "$dest" \
      && git -C "$dest" sparse-checkout set "$sola" \
      && GIT_LFS_SKIP_SMUDGE=1 git -C "$dest" checkout -q "$commit"
  else
    GIT_LFS_SKIP_SMUDGE=1 git clone -q "$url" "$dest" && GIT_LFS_SKIP_SMUDGE=1 git -C "$dest" checkout -q "$commit"
  fi && ok "$(basename "$dest") @ ${commit:0:7}" || { FALLOS+=("clonar $url"); return 1; }
}
copiar_skill() {  # copiar_skill ORIGEN
  local src="$1" nombre; nombre="$(basename "$1")"
  if [ -e "$SKILLS/$nombre" ]; then ok "skill $nombre ya estaba (no la piso)"; return 0; fi
  cp -R "$src" "$SKILLS/" && ok "skill $nombre"
}

# ---------------------------------------------------------------- 4. skills
paso "4. ffmpeg-skill $FFMPEG_SKILL_VERSION (la base: cortes, subtítulos, audio, exportar, revisar)"
if [ -e "$SKILLS/ffmpeg-skill" ]; then ok "ya estaba"; else npx -y "ffmpeg-skill@$FFMPEG_SKILL_VERSION" || FALLOS+=("ffmpeg-skill"); fi

paso "5. ghost-editor (reels a cámara: mejores tomas, subtítulos, estilos)"
clonar "$GHOST_EDITOR_REPO" "$GHOST_EDITOR_COMMIT" "$SKILLS/ghost-editor"
mkdir -p "$SKILLS/ghost-editor/library/me"
ROOTS="$SKILLS/ghost-editor/library/me/roots.json"
if [ ! -s "$ROOTS" ]; then printf '["%s"]\n' "$ESTUDIO/marcas" > "$ROOTS"; ok "B-roll propio limitado a $ESTUDIO/marcas"; fi

paso "6. claude-shorts (shorts desde videos largos, reencuadre que sigue la cara)"
if clonar "$CLAUDE_SHORTS_REPO" "$CLAUDE_SHORTS_COMMIT" "$SKILLS/claude-shorts"; then
  [ -d "$SKILLS/claude-shorts/remotion/node_modules" ] || (cd "$SKILLS/claude-shorts" && bash setup.sh) || FALLOS+=("claude-shorts setup")
fi

paso "7. Motion graphics y sonido (motion-broll, sound-effects)"
clonar "$BARTY_REPO" "$BARTY_COMMIT" "$REPOS/barty-motion-graphics"
for s in motion-broll sound-effects; do copiar_skill "$REPOS/barty-motion-graphics/skills/$s"; done

paso "8. Marca, intros 3D, gráficos animados, hitos, explainer documental"
clonar "$CHARLIE_REPO" "$CHARLIE_COMMIT" "$REPOS/charlie947-motion"
for s in brand-intake title-sequence-3d animated-chart milestone-reveal vox-explainer; do
  copiar_skill "$REPOS/charlie947-motion/skills/$s"
done

paso "9. HyperFrames (motor de animación HTML -> video y sus skills)"
clonar "$HYPERFRAMES_REPO" "$HYPERFRAMES_COMMIT" "$REPOS/hyperframes" skills
for d in "$REPOS/hyperframes/skills"/*/; do [ -f "$d/SKILL.md" ] && copiar_skill "${d%/}"; done

# ---------------------------------------------------------------- cierre
paso "Listo"
if [ ${#FALLOS[@]} -gt 0 ]; then
  aviso "Hubo problemas en: ${FALLOS[*]}"
  aviso "Corre: bash instalar/doctor.sh  (dice qué falta y cómo arreglarlo)"
  exit 1
fi
echo "   Falta lo que hace Claude Code: el doctor de ghost-editor y su biblioteca de sonidos (ver INSTALAR.md, paso 3)."
echo "   Luego: bash instalar/doctor.sh  y reinicia Claude Code para que cargue las skills."
