# Windows (beta)

El estudio está hecho y probado en Mac. En Windows funciona **dentro de WSL2** (un Linux que trae Windows 10/11), con estas diferencias. Si lo pruebas, cuéntanos cómo te fue en un *issue*.

## Qué cambia

| En Mac | En Windows (WSL2) |
|---|---|
| Transcripción con la GPU (mlx-whisper) | faster-whisper: más lento sin tarjeta NVIDIA |
| Voz IA del sistema (`say`) | no existe: usa `--motor piper` (gratis, local) o ElevenLabs |
| Homebrew instala todo | `apt` instala lo básico (abajo) |
| Revisión de subtítulos con el reconocimiento de texto de macOS (ghost-editor) | no disponible: ese check se salta |
| Fuentes del sistema (Arial, Futura) | pon tus fuentes en `marcas/<marca>/kit/fuentes/` |

## Instalación

1. **Activa WSL2.** En PowerShell como administrador: `wsl --install -d Ubuntu`, reinicia y crea tu usuario de Ubuntu.
2. **Abre Ubuntu** y instala lo básico:
   ```bash
   sudo apt update && sudo apt install -y ffmpeg nodejs npm git jq python3-venv python3-pip curl fonts-dejavu
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
   Node debe ser 20 o más nuevo (`node -v`). Si es más viejo: https://github.com/nvm-sh/nvm.
3. **Instala Claude Code dentro de Ubuntu** (https://claude.com/claude-code).
4. **Clona el estudio dentro de Linux**, no en `C:\` (es mucho más rápido): `git clone … ~/video-studio && cd ~/video-studio && claude`
5. Pide: *"Lee INSTALAR.md e instala el estudio paso a paso."* Claude usará `bash instalar/instalar.sh --sin-brew --con-piper`.

Tus videos de Windows están en `/mnt/c/Users/<tu-usuario>/…`. Cópialos a la carpeta del proyecto antes de editar.

## Lo que puede fallar

- **ffmpeg de Ubuntu** a veces viene sin `zscale` (lo usa la conversión HDR→SDR). `bash instalar/doctor.sh` te lo dice. Si te falta, usa un build estático completo (https://johnvansickle.com/ffmpeg/).
- **Render de motion graphics:** usa Chrome headless dentro de WSL. Dale a WSL al menos 8 GB de RAM (`.wslconfig`).
