# 09 · Render sin trabas

ghost-editor, HyperFrames, motion-broll y las skills de gráficos dibujan **cada cuadro en un Chrome headless** (un minuto de video a 30 fps = 1.800 cuadros). Eso consume mucha RAM. Con poca memoria libre, la Mac entra en swap y el render se congela o falla.

## Antes de renderizar
- **Cierra Google Chrome** y apps pesadas (WhatsApp, Slack, otras con muchas ventanas). Es lo que más ayuda.
- Itera en la **vista previa 720p**. El master se renderiza solo después del OK.
- Exporta el modo baja memoria de HyperFrames:
  ```bash
  export PRODUCER_LOW_MEMORY_MODE=true
  export PRODUCER_PUPPETEER_PROTOCOL_TIMEOUT_MS=900000
  export PRODUCER_PLAYER_READY_TIMEOUT_MS=180000
  export PRODUCER_ENABLE_CHUNKED_ENCODE=true
  export FFMPEG_ENCODE_TIMEOUT_MS=1800000
  ```
- En ghost-editor, `finals.py` usa 4 workers. Con RAM justa, bájalo con un manifest `--batch` con `"workers": 1` (8 GB) o `2` (16 GB con Chrome cerrado).
- El estilo `pop` de ghost-editor activa el recorte de persona (`matte`). Sin el extra instalado, cae a un método lento (~1 h). Si no usas texto detrás de la persona, pon `"matte": false` en el `reel.json`.

## Referencia
En una MacBook Air M4 de 16 GB con Chrome cerrado, un reel de 55 s tarda unos 2 minutos. Con Chrome abierto fallaba.
