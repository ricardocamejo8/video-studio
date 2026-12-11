# 07 · Copiar un estilo

**Pide:** *"Quiero que mi próximo reel se vea como `referencias/videos/ejemplo.mp4`."*

## Tres niveles
1. **Estilo escrito** (lo más común). Claude estudia la referencia (ritmo, encuadres, paleta, tipografía, transiciones, sonido) y llena `_plantillas/estilo.md`. Se guarda en `marcas/<marca>/estilos/<nombre>/estilo.md` + `referencia.mp4`. Después: *"haz este video con el estilo <nombre>"*.
2. **Reconstrucción editable** con **reverse-any-video**: rehace el video como proyecto HyperFrames y lo compara cuadro a cuadro con el original. Sirve para entender cómo está hecho y cambiarle el contenido.
3. **Episodio en un estilo probado** con **style-sampling** (collage, finanzas, ciencia, 3D de marca, true crime).

## Lo que no se copia
Audio, música, imágenes, personajes ni logos del original. La referencia enseña el *cómo*, el contenido es tuyo.

## Opcional: análisis con Gemini
ghost-editor puede copiar el look de un reel con Gemini (`reference_study.py`). Eso **sube el video a Google**: Claude debe preguntarte antes.
