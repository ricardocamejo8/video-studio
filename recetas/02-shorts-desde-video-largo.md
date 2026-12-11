# 02 · Shorts desde un video largo

**Pide:** `/shorts marcas/<marca>/proyectos/<p>/assets/grabaciones/podcast.mp4`, o *"saca los 5 mejores shorts de este video"*.
**Dueño:** claude-shorts.

## Qué pasa
1. Transcribe todo el video (faster-whisper) en español.
2. Claude puntúa los momentos con más gancho y te muestra **candidatos** con su inicio, fin y por qué.
3. Eliges cuáles. Reencuadra a 9:16 siguiendo la cara (o el cursor en grabaciones de pantalla).
4. Subtítulos y render con Remotion.
5. Revisión (receta 10) y entrega en `listos/shorts/` (y `reels/` o `tiktok/` si los quieres ahí).

## Consejos
- Pide un número concreto y una duración: *"5 clips de 30 a 60 s"*.
- Para tutoriales de pantalla: *"reencuadra siguiendo el cursor"*.
