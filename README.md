# Video Studio para Claude Code

Un estudio de edición de video completo que manejas hablándole a [Claude Code](https://claude.com/claude-code), en español, y que renderiza todo en tu propia computadora.

Le dices *"edita este video como reel"* o *"hazme un video animado con esta voz"*, y Claude elige la herramienta, te propone un plan, te muestra una vista previa y te entrega el archivo listo para subir a cada red.

## Qué puede hacer

| Quieres… | Lo hace |
|---|---|
| Un **Reel / Short / TikTok** de ti hablando a cámara: mejores tomas, sin pausas, subtítulos que no tapan tu cara, estilos | ghost-editor |
| **Cortar, subtítulos, quitar silencios y muletillas, pasar a 9:16, B-roll, música, volumen, exportar y revisar** | ffmpeg-skill |
| **Sacar varios shorts de un video largo**, con reencuadre que sigue la cara o el cursor | claude-shorts |
| Un **video animado con voz en off** (voz real o IA), con imágenes que entran justo en su palabra | `herramientas/` de este repo + HyperFrames |
| **Voz en off con IA** gratis y local, o de pago (ElevenLabs) | `herramientas/voz_ia.py` |
| **Motion graphics** sincronizados con lo que dices | motion-broll |
| **Efectos de sonido** y mezcla | sound-effects |
| **Intros 3D, gráficos animados, hitos de seguidores, explainer tipo documental** | title-sequence-3d, animated-chart, milestone-reveal, vox-explainer |
| **Copiar el estilo** de un video que te gusta (sin copiar su material) | reverse-any-video, style-sampling, `referencias/` |
| Tu **sistema de marca** (colores, fuentes, logo, cómo se mueve) | brand-intake |

Todo corre en tu máquina. Nada se sube a internet salvo que tú lo pidas (por ejemplo, si eliges una voz de ElevenLabs).

## La forma más fácil: pásale el enlace a tu Claude Code

Abre Claude Code (en cualquier carpeta) y escríbele:

> Instala este estudio de video: https://github.com/ricardocamejo8/video-studio

Tu Claude Code lee esta página, descarga el estudio y te guía paso a paso: te explica qué va a instalar, te pide permiso antes de cada cosa y te avisa cuando necesita algo de ti. Tú solo apruebas.

Cuando termine, abre Claude Code **dentro de la carpeta del estudio** y pregúntale:

> ¿Qué tipos de video puedo hacer con este estudio?

Te muestra el [catálogo](CATALOGO.md) con los formatos y los estilos, y te ayuda a elegir. Funciona mejor si le das un **video de referencia** de lo que quieres lograr: guárdalo en `referencias/videos/` y díselo.

### Para Claude Code: si te dieron solo este enlace

Instrucciones para el asistente que recibe este enlace con un pedido de instalar. Muestra cada paso a la persona y pide su OK antes de correrlo.

1. Pregunta dónde guardar el estudio. Propón `~/video-studio` (la ruta no puede tener espacios).
2. Descárgalo: `git clone https://github.com/ricardocamejo8/video-studio.git ~/video-studio`. Si `git` no existe en una Mac, macOS ofrece instalar las herramientas de línea de comandos: que la persona acepte y vuelva.
3. Lee `~/video-studio/INSTALAR.md` y síguelo paso a paso, con `$ESTUDIO=~/video-studio`.
4. Al terminar, dile a la persona que abra una sesión nueva de Claude Code dentro de `~/video-studio`. Ahí se carga el `CLAUDE.md` del estudio, con sus reglas y su catálogo.

## Requisitos

- **Mac con chip Apple (M1 o más nuevo)**: es la versión oficial y la probada. Recomendado: 16 GB de RAM y 30 GB libres.
- **Windows**: en modo beta, dentro de WSL2. Lee [WINDOWS.md](WINDOWS.md).
- [Claude Code](https://claude.com/claude-code) instalado, con una cuenta de Claude que lo incluya.
- [Homebrew](https://brew.sh) en Mac. Pide tu contraseña, así que lo instalas tú.

## Instalación a mano (3 pasos)

1. **Descarga el repo** en una carpeta **sin espacios** en el nombre:
   ```bash
   git clone https://github.com/ricardocamejo8/video-studio.git ~/video-studio
   ```
   (o botón verde **Code → Download ZIP** y descomprímelo)
2. **Abre Claude Code en esa carpeta**:
   ```bash
   cd ~/video-studio && claude
   ```
3. **Pídele que instale todo**:
   > Lee INSTALAR.md e instala el estudio paso a paso.

Claude te explica cada paso, te avisa cuando necesita algo de ti y al final corre `instalar/doctor.sh` para confirmar que todo está bien. Tarda de 20 a 40 minutos según tu internet (baja unos 5 GB entre modelos y herramientas).

## Cómo se organiza

```
video-studio/
├── marcas/              una carpeta por marca o canal (la "carpeta madre" de tus proyectos)
│   └── _ejemplo/        cópiala y renómbrala: marcas/mi-marca/
│       ├── kit/         brand.md, MOTION.md, brand.json, logo/, fuentes/, musica/
│       ├── personajes/  fichas de personajes (para series animadas)
│       ├── estilos/     estilos aprobados, cada uno con su video de referencia
│       ├── proyectos/   un proyecto por video: AAAA-MM-DD_tema/
│       └── listos/      lo terminado, por red: reels/ shorts/ youtube/ tiktok/ linkedin/
├── referencias/         videos, imágenes y audios que quieres imitar
├── recetas/             guías paso a paso de cada tipo de video
├── herramientas/        voz IA, transcripción palabra por palabra, animación por voz
├── ejemplo/             un video animado de demo para probar que todo funciona
├── _plantillas/         brief, guion, tomas, ficha de personaje, estilo, serie
└── instalar/            instalador, doctor y versiones fijas de cada skill
```

## Tu primer video

1. Crea tu marca: *"Crea mi marca a partir de marcas/_ejemplo y corre brand-intake conmigo."*
2. Pon tu grabación en `marcas/mi-marca/proyectos/2026-12-20_mi-tema/assets/grabaciones/`.
3. Pide: *"Edita este video como reel de 45 segundos."*

¿Quieres probar sin grabar nada? Pide *"Corre el demo animado"*. Eso hace un video de 14 s con voz IA, imágenes, rótulos y subtítulos en `ejemplo/demo-animado/salida/`.

Más ideas en el [catálogo](CATALOGO.md) y en [recetas/](recetas/README.md).

## Privacidad

- El estudio solo lee y escribe dentro de su carpeta. No abre tu Fototeca, ni Películas, ni Documentos.
- Las API keys (opcionales) van en un archivo `.env` que **nunca** se sube a GitHub (ya está en `.gitignore`).
- Antes de mandar material a un servicio en la nube (Gemini, ElevenLabs), Claude te pregunta.

## Créditos

Este estudio une el trabajo de varios autores de código abierto; el instalador baja cada pieza desde su repo original. Mira [CREDITOS.md](CREDITOS.md).

## Licencia

MIT para lo que está en este repo. Cada skill que se instala tiene su propia licencia (ver CREDITOS.md).
