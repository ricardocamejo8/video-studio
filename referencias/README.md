# Referencias

Aquí pones lo que quieres **imitar en estilo**: un reel cuyo ritmo te gusta, un explainer animado, una intro, una paleta de colores, un tipo de música.

| Carpeta | Qué va |
|---|---|
| `videos/` | videos de referencia (descárgalos tú; ponles nombre claro: `reel-ritmo-rapido.mp4`) |
| `imagenes/` | capturas, paletas, portadas, personajes de referencia |
| `audio/` | músicas o voces de referencia (solo para entender el estilo) |

## Cómo usarlas

- *"Estudia `referencias/videos/explainer-x.mp4` y crea un estilo para mi marca."* Claude llena `_plantillas/estilo.md` y lo guarda en `marcas/<marca>/estilos/<estilo>/` junto a la referencia.
- *"Haz mi próximo reel con el estilo <estilo>."*
- *"Reconstruye este video como proyecto editable"* usa reverse-any-video (recetas/07).

## Reglas

- La referencia es **solo guía** de ritmo, encuadres, tipografía y recursos. No se reutiliza su audio, música, imágenes ni marcas.
- Este contenido no se sube a git (está en `.gitignore`): los videos de otros no son tuyos para redistribuir.
