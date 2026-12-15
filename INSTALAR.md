# Instalar el Video Studio

Guía para que Claude Code instale el estudio. Se abre con: **"Lee INSTALAR.md e instala el estudio paso a paso."**

## Instrucciones para Claude Code

- Antes de cada paso, explica en una línea qué vas a instalar y para qué sirve, en palabras simples.
- Pide permiso antes de usar `sudo`, de guardar una API key o de instalar algo que no esté en esta guía.
- Si un paso falla, corre `bash instalar/doctor.sh` (o el `doctor` de esa skill), aplica el arreglo que indica y sigue.
- Instala **exactamente las versiones** de `instalar/versiones.env`. No actualices nada que no se pida.
- Si macOS pide acceso a Fotos, Contactos, Calendario, Mail u otras carpetas personales, di que lo rechace: el estudio solo necesita su carpeta.
- Si una skill ya existe en `~/.claude/skills/`, no la pises: avisa y sigue.
- Al final entrega un resumen: qué quedó instalado, qué es opcional y qué falta.

`$ESTUDIO` = la carpeta donde está este archivo.

## 0. Revisiones previas

- **Sistema:** `uname -sm`. Mac con chip Apple (`Darwin arm64`) es lo oficial. Mac Intel: avisa que no está probado. Linux o WSL: sigue [WINDOWS.md](WINDOWS.md). Windows sin WSL: no se puede; explica cómo activar WSL2 (WINDOWS.md).
- **Ruta sin espacios:** si `$ESTUDIO` tiene espacios, pide renombrar la carpeta antes de seguir.
- **Homebrew (Mac):** si `brew` no existe, pide que lo instale desde https://brew.sh (necesita su contraseña) y que vuelva cuando termine.
- **Espacio:** hacen falta unos 10 GB libres para instalar y 20 GB o más para trabajar.

## 1. Instalación base (automática)

```bash
cd "$ESTUDIO" && bash instalar/instalar.sh
```

Corre en segundo plano (tarda de 15 a 30 minutos) y cuenta qué va haciendo. Instala:

1. `ffmpeg-full` (el ffmpeg normal no trae subtítulos, drawtext ni zscale), node, git, jq, Python 3.12 y uv, y los pone primero en el PATH (`~/.zprofile`).
2. El Python del estudio en `~/.venvs/estudio` (Pillow, numpy y el motor de transcripción: mlx-whisper en Mac con chip Apple, faster-whisper en lo demás).
3. El modelo de transcripción de whisper.cpp (~470 MB).
4. Las skills, en las versiones fijas: ffmpeg-skill, ghost-editor, claude-shorts (+ su `setup.sh`), motion-broll, sound-effects, brand-intake, title-sequence-3d, animated-chart, milestone-reveal, vox-explainer y todas las skills de HyperFrames (incluye figma, slideshow y remotion-to-hyperframes).
5. Limita la búsqueda de B-roll propio de ghost-editor a `$ESTUDIO/marcas` (`roots.json`). Por defecto buscaría en la Fototeca y en `~/Movies`.

Si termina con problemas, corre `bash instalar/doctor.sh` y arregla lo que diga.

## 2. Voces IA locales (recomendado)

Pregunta si quiere voces IA gratis que suenan mejor que las del sistema (~60 MB por voz, sin internet después):

```bash
bash instalar/instalar.sh --con-piper --sin-brew
~/.venvs/estudio/bin/python herramientas/voz_ia.py "Hola, esta es mi voz de prueba." --motor piper -o /tmp/prueba_voz.wav
```

Reproduce la prueba con `afplay /tmp/prueba_voz.wav` (Mac). En Mac, el motor `say` ya funciona sin instalar nada.

## 3. ghost-editor: su propia instalación

ghost-editor trae una guía escrita para agentes. Sigue `~/.claude/skills/ghost-editor/docs/INSTALL.md` desde el paso 2 (el repo ya está clonado):

- El loop de `bash ~/.claude/skills/ghost-editor/scripts/doctor.sh` hasta `0 missing`.
- `python3 ~/.claude/skills/ghost-editor/scripts/library_restore.py` (sonidos, música y emoji animados de licencia libre, ~60 MB).
- **Key de Gemini:** no la pidas ahora. Explica qué hace (revisa el B-roll y sube esos fotogramas a Google) y que se puede agregar después. Sin ella todo funciona.
- **Reglas de personas:** déjalas vacías salvo que pida alguna.
- **No toques `library/me/roots.json`**: ya apunta a `$ESTUDIO/marcas`.

## 4. Extras para tenerlo todo (opcionales, pregunta uno por uno)

| Extra | Para qué | Tamaño | Comando |
|---|---|---|---|
| Looks de cine (LUTs) | colores tipo película en ghost-editor | ~1 GB | `bash ~/.claude/skills/ghost-editor/scripts/setup_looks.sh` |
| Recorte de persona (matte) | texto por detrás de quien habla | ~2.4 GB | `bash ~/.claude/skills/ghost-editor/scripts/setup_matte.sh` |
| Audio-QA | pausas en audio ruidoso, mejorar la voz | ~1.9 GB | `bash ~/.claude/skills/ghost-editor/scripts/setup_audioqa.sh` |
| Quitar ruido | limpiar la voz | ~1 GB, solo al primer uso | se instala solo al usar `denoise.sh` |
| Gemini | revisión de B-roll, copiar el look de un reel | — | key en `~/.claude/skills/ghost-editor/.env` |
| ElevenLabs | la voz IA más natural (de pago) | — | `cp .env.ejemplo .env` y poner la key |

Con las keys, pide que la pegue **él mismo** en el archivo `.env` (abre el archivo con `open -e .env`). No la pidas por el chat.

## 5. Prueba de humo

```bash
bash ejemplo/demo-animado/hacer_demo.sh
```

Hace un video de 14 s con voz IA, 4 imágenes, rótulos y subtítulos. Ábrelo (`open ejemplo/demo-animado/salida/video.mp4`) y pásalo por ffmpeg-skill: `check.py --platform reels` y `look.py --tiles 3x2`. Muestra la hoja de fotogramas.

## 6. Cierre

1. `bash instalar/doctor.sh` debe terminar en `0 faltan`.
2. Pide que **reinicie Claude Code** (cerrar y abrir) para que carguen las skills, y que la sesión nueva la abra **dentro de la carpeta del estudio** (`cd $ESTUDIO && claude`, o elegir esa carpeta en la app). Así carga el `CLAUDE.md` del estudio.
3. Dile qué puede pedir en la sesión nueva:
   - *"¿Qué tipos de video puedo hacer?"*: muestra el catálogo ([CATALOGO.md](CATALOGO.md)).
   - *"Crea mi marca"*: arma su kit de colores, fuentes y logo (`CLAUDE.md` → "Crear una marca").
   - *"Corre el demo animado"*: hace un video de prueba en un minuto.
