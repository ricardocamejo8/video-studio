# Video Studio

Estudio de edición de video que se maneja desde Claude Code y renderiza en esta computadora. Quien lo usa puede no saber nada de edición: explícale en palabras simples, propón antes de hacer y muestra antes de entregar.

No uses APIs de generación de video salvo que se pida.

## Primera vez (si no está instalado)

Si `~/.claude/skills/ghost-editor` o `~/.venvs/estudio` no existen, o `bash instalar/doctor.sh` reporta faltantes: ofrece instalar con **"Lee INSTALAR.md e instala el estudio paso a paso"**. Si `marcas/` solo tiene `_ejemplo/`, ofrece crear la primera marca (ver "Crear una marca").

Si quien lo usa no sabe por dónde empezar, o pregunta qué puede hacer, qué tipos de video o qué estilos hay: lee `CATALOGO.md` y muéstraselo resumido (formatos primero, luego estilos), pregúntale qué quiere lograr y recomiéndale 2 o 3 opciones. Pídele siempre un video de referencia (`referencias/videos/`) y ofrece el demo: `bash ejemplo/demo-animado/hacer_demo.sh`.

## Carpetas

```
marcas/<marca>/            una por marca o canal; cada una es un mundo aparte
  CLAUDE.md                ficha de la marca (tono, público, redes, reglas propias)
  kit/                     brand.md, MOTION.md, brand.json, logo/, fuentes/, musica/
  personajes/<p>/ficha.md  personajes recurrentes (series animadas)
  estilos/<e>/             estilo.md + referencia.mp4
  prompts/                 prompts reutilizables
  proyectos/AAAA-MM-DD_tema/   brief.md, guion.md, tomas.md, assets/{grabaciones,voz,ia,imagenes}/, trabajo/
  listos/<red>/            entregables: reels/ shorts/ youtube/ tiktok/ linkedin/
referencias/               material para estudiar estilos (videos/, imagenes/, audio/); ver referencias/README.md
recetas/                   cómo se hace cada tipo de video: léela antes de empezar uno
CATALOGO.md                todos los tipos de video y estilos que se pueden pedir
herramientas/              voz_ia.py, palabras.py, animar_por_voz.py (corren con ~/.venvs/estudio/bin/python)
_plantillas/               brief, estilo, ficha, tomas, serie, episodios
```

Nombre de cada entregable: `AAAA-MM-DD_tema_red.mp4` en `marcas/<marca>/listos/<red>/`.

## Multimarca

- Trabaja siempre dentro de **una** marca. Si el pedido no dice cuál y hay más de una, pregunta antes de hacer nada (salvo mantenimiento: instalar, plantillas).
- Nunca uses archivos de una marca en otra.
- Antes de editar o generar, lee: `brief.md` del proyecto, el `CLAUDE.md` de la marca, `kit/brand.md`, `kit/MOTION.md`, las fichas de personajes que nombre el brief y el `estilo.md` indicado.
- Pasa a ffmpeg-skill siempre `--brand marcas/<marca>/kit/brand.json`, y sus colores y fuentes a motion-broll y HyperFrames.
- ghost-editor aprende gustos en un perfil único (`taste.json`). Si hay varias marcas, pregunta en cuál debe aprender y no lo actualices en las demás.

### Crear una marca

1. `cp -R marcas/_ejemplo marcas/<nombre-sin-espacios>`
2. Corre **brand-intake** con su logo, colores y 3 a 5 fotogramas de referencia: llena `kit/brand.md` y `kit/MOTION.md`.
3. Escribe `kit/brand.json` con esos colores y fuentes (formato en `marcas/_ejemplo/kit/brand.json`).
4. Completa `marcas/<marca>/CLAUDE.md` preguntando tono, público y redes.

## Flujo de cada video

1. **Probe primero.** Mide duración, resolución, fps, color (HDR o SDR) y audio antes de decidir.
2. **Propón el plan** en una tabla corta (formato, duración, estilo, módulos) y espera el OK.
3. **Edita** en `marcas/<marca>/proyectos/<video>/`. Lo intermedio va en `trabajo/`.
4. **Vista previa** (baja resolución o una hoja de fotogramas) antes del render final; espera aprobación.
5. **Revisa** con `check.py <archivo> --platform <red>` y una hoja de fotogramas con zonas seguras (`look.py`).
6. **Entrega** en `listos/<red>/` con un informe corto: duración, resolución, fps, LUFS y checks.

## Qué módulo hace qué

Cada tarea tiene un solo dueño. Si un pedido calza con varias skills, usa esta tabla.

| Tarea | Dueño | Receta |
|---|---|---|
| Reel o Short a cámara (mejor toma, subtítulos, estilos) | ghost-editor | recetas/01 |
| Cortes, silencios, muletillas, 9:16, B-roll, música, volumen, exportar, revisar | ffmpeg-skill | recetas/01, 10 |
| Shorts desde un video largo, reencuadre que sigue cara o cursor | claude-shorts (`/shorts`) | recetas/02 |
| Video animado guiado por la voz (imágenes + cámara + rótulos + subtítulos) | herramientas/animar_por_voz.py | recetas/03 |
| Animación más rica (HTML, transiciones, 3D, kinetic type) | hyperframes (+ registry) | recetas/03, 05 |
| Voz en off con IA | herramientas/voz_ia.py | recetas/04 |
| Motion graphics sincronizados a las palabras | motion-broll | recetas/05 |
| Efectos de sonido y mezcla | sound-effects | recetas/05 |
| Intros 3D, gráficos animados, hitos, explainer documental | title-sequence-3d, animated-chart, milestone-reveal, vox-explainer | recetas/06 |
| Copiar el estilo de un video de referencia | reverse-any-video, style-sampling | recetas/07 |
| Serie animada con personajes | _plantillas/serie.md + ficha.md + recetas/03 | recetas/08 |
| Sistema de marca (brand.md, MOTION.md) | brand-intake | arriba |
| Exportar una pieza a vertical | ffmpeg-skill (no reel-export) | recetas/10 |

## Reglas

- Idioma por defecto: español. Transcribe con idioma `es` y corrige nombres propios mal transcritos.
- En pantalla solo va lo que se dijo o lo que está en el brief. No inventes cifras, precios, citas ni resultados.
- Subtítulos y textos siempre dentro de la zona segura de cada red; nunca sobre la cara.
- Entrega estándar: H.264, AAC, -14 LUFS, SDR. Verticales 1080×1920, YouTube 1920×1080 (4K si la fuente es 4K), LinkedIn 1080×1080.
- Reels de 90 a 180 s: el check de ffmpeg-skill avisa por duración (usa un límite antiguo de 90 s); ese aviso se puede ignorar hasta 180 s.
- HDR del iPhone: convierte a SDR antes de editar (`color.py --to-sdr`).
- No publiques nada en redes: los archivos se suben a mano.
- Si una herramienta falla: corre su `doctor` (o `bash instalar/doctor.sh`), di qué falta y cómo se arregla. No improvises con `ffmpeg` crudo.
- **Render pesado** (ghost-editor, HyperFrames, motion-broll renderizan cuadro a cuadro en un Chrome headless): pide cerrar Google Chrome antes y usa el modo baja memoria. Detalle en `recetas/09-render-sin-trabas.md`.

## Privacidad

- Solo lee y escribe dentro de esta carpeta. No abras la Fototeca, `~/Movies`, `~/Desktop`, `~/Documents`, Mail ni otras carpetas personales.
- ghost-editor `own_footage.py`: solo con los roots de `~/.claude/skills/ghost-editor/library/me/roots.json`, que apuntan a `marcas/`. Nunca uses `--root` hacia otras carpetas ni `--describe` sin permiso explícito.
- Servicios en la nube (Gemini, ElevenLabs, HeyGen): son opcionales. Pregunta antes de **cada** uso que suba material. Con la cuota gratuita de Gemini, Google puede usar ese material para mejorar sus productos: dilo.
- API keys: nunca en el chat ni en archivos del estudio que se suben a git. Van en `.env` (raíz del estudio, ya ignorado por git) o en el `.env` de cada skill.
- No actualices las skills (`git pull`, `npx … @latest`) sin que se pida: las versiones están fijadas en `instalar/versiones.env`.
