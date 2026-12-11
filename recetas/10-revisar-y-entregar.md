# 10 · Revisar y entregar

Nada se entrega sin pasar por aquí.

## Revisar (ffmpeg-skill)
```bash
check.py final.mp4 --platform reels      # reels, shorts, tiktok, youtube, linkedin
look.py final.mp4 --tiles 3x2            # hoja de fotogramas con zonas seguras
```
- Subtítulos y textos **dentro de la zona segura** y nunca sobre la cara.
- Audio a **-14 LUFS** (`loudness.py`). H.264 + AAC, SDR.
- El aviso de duración en reels de 90 a 180 s se puede ignorar (el check usa un límite antiguo).

## Formatos por red
| Red | Tamaño | Carpeta |
|---|---|---|
| Reels, Shorts, TikTok | 1080×1920 | `listos/reels/`, `shorts/`, `tiktok/` |
| YouTube | 1920×1080 (4K si la fuente es 4K) | `listos/youtube/` |
| LinkedIn | 1080×1080 | `listos/linkedin/` |

Una misma pieza en varias redes: `render.py --template all` o `export.py --preset <red>` (ffmpeg-skill).

## Entregar
- Nombre: `AAAA-MM-DD_tema_red.mp4`.
- Informe corto: duración, resolución, fps, LUFS, resultado de los checks.
- **No se publica nada automáticamente.** Tú subes los archivos a mano.
