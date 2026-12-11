# 08 · Serie animada con personajes

Para episodios con el mismo personaje (una mascota, un avatar de la marca) y continuidad entre capítulos.

## Una vez por serie
1. `marcas/<marca>/serie/serie.md` desde `_plantillas/serie.md`: premisa, mundo, tono, reglas de continuidad.
2. Una ficha por personaje: `marcas/<marca>/personajes/<nombre>/ficha.md` (plantilla `ficha.md`). La **línea de identidad** se pega en cada prompt para que el personaje se vea igual siempre.
3. Poses base del personaje (PNG con fondo transparente) en `personajes/<nombre>/poses/`: feliz, nervioso, de perfil, guiño… Se reutilizan en todos los episodios.
4. `serie/episodios.md` (plantilla `episodios.md`) para llevar la continuidad.

## Cada episodio
1. Guion con escenas de 5 a 10 s (`guion.md`) y tabla de tomas (`tomas.md`): pose, fondo, acción, texto en pantalla, efecto de sonido.
2. Storyboard: una imagen fija por escena para aprobar antes de animar.
3. Voz (receta 04 o grabada) → `palabras.py` → animación (receta 03). Para personajes que se mueven (saltar, parpadear, entrar y salir), HyperFrames con las poses como capas.
4. Música suave + efectos (receta 05), revisión y entrega.

## Consejo
Todo lo que se repite (badge "Cap. N", fondo de marca, cierre con logo) hazlo una vez y guárdalo en `marcas/<marca>/serie/escenarios/`.
