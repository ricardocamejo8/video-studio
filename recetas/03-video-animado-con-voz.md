# 03 · Video animado con voz en off

**Pide:** *"Haz un video animado de 60 s sobre <tema> con esta voz"* (o *"con voz IA"*).
**Dueño:** `herramientas/animar_por_voz.py` para lo esencial; HyperFrames cuando quieres animación más rica.

## La idea: la voz manda
Primero va la voz. De ella salen los tiempos de cada palabra, y todo se engancha ahí: cada imagen entra en la palabra justa, los rótulos aparecen cuando se nombra la idea y los subtítulos se iluminan palabra por palabra. Así el video se siente editado a mano.

## Pasos
1. **Guion** (`guion.md`): frases cortas, una idea por escena. Si es con voz IA, escríbelo como se habla.
2. **Voz:**
   - Grabada: ponla en `assets/voz/`. Limpia y normaliza con ffmpeg-skill (`audio.py --voice`).
   - IA: receta 04.
3. **Palabras con tiempo:**
   ```bash
   ~/.venvs/estudio/bin/python herramientas/palabras.py assets/voz/voz.wav -o trabajo/palabras.json
   ```
   Revisa nombres propios en el JSON (solo el texto, nunca los tiempos).
4. **Imágenes** en `assets/imagenes/`: tus fotos, ilustraciones, capturas o imágenes hechas con IA (con el permiso de quien lo pide si se usa un servicio en la nube). Verticales de 1200×2100 o más, para que la cámara tenga margen.
5. **Plan** (`trabajo/plan.json`, rutas relativas a `trabajo/`, ej. `"voz": "../assets/voz/voz.wav"`): qué imagen, desde qué palabra, con qué movimiento, y qué rótulos. Formato completo al inicio de `herramientas/animar_por_voz.py`; ejemplo en `ejemplo/demo-animado/plan.json`.
6. **Revisar tiempos sin renderizar:**
   ```bash
   ~/.venvs/estudio/bin/python herramientas/animar_por_voz.py trabajo/plan.json timeline
   ~/.venvs/estudio/bin/python herramientas/animar_por_voz.py trabajo/plan.json preview 2 10 25
   ```
7. **Render:** `… plan.json render` → `trabajo/salida/video.mp4` (+ versión sin subtítulos y `.srt`).
8. **Sonido:** música de fondo y efectos con sound-effects o `audio.py --music … --duck`.
9. Revisión (receta 10) y entrega.

## Cuándo usar HyperFrames
Cuando quieres personajes que se mueven, texto cinético, transiciones elaboradas, mapas, 3D o gráficos: HyperFrames anima en HTML y renderiza a video. Usa el mismo `palabras.json` para sincronizar. Pide: *"hazlo con HyperFrames, mira el registry por bloques de transiciones y títulos"*. Antes, lee la receta 09.

## Movimientos de cámara
`fijo`, `zoom_in`, `zoom_out`, `pan_izq`, `pan_der`, `pan_arriba`, `pan_abajo`. `fuerza` entre 0.04 (sutil) y 0.12 (marcado). Alterna movimientos para que no se sienta repetido.
