# 04 · Voz en off con IA

**Pide:** *"Haz la voz en off de este guion con IA, voz de México, un poco rápida."*
**Herramienta:** `herramientas/voz_ia.py`.

## Tres motores

| Motor | Calidad | Costo | Internet | Dónde |
|---|---|---|---|---|
| `say` | voz de sistema, sirve para borradores y para fijar tiempos | gratis | no | solo Mac |
| `piper` | neuronal, natural | gratis | solo para bajar la voz la primera vez | Mac, Linux, Windows/WSL |
| `elevenlabs` | la más natural, clonación de voz | de pago | sí (el texto va a ElevenLabs) | cualquiera |

```bash
PY=~/.venvs/estudio/bin/python
$PY herramientas/voz_ia.py --listar --motor say
$PY herramientas/voz_ia.py --archivo guion.txt --motor say --voz Paulina -o assets/voz/voz.wav
$PY herramientas/voz_ia.py --archivo guion.txt --motor piper --voz es_MX-claude-high -o assets/voz/voz.wav
$PY herramientas/voz_ia.py --archivo guion.txt --motor elevenlabs --voz <voice_id> --velocidad 1.05 -o assets/voz/voz.wav
```

Voces piper en español: https://huggingface.co/rhasspy/piper-voices/tree/main/es (México, España, Argentina…). Para instalar piper: `bash instalar/instalar.sh --con-piper --sin-brew`.

## Escribir para la voz
- Frases cortas. Un punto donde quieres respirar.
- Números, siglas y marcas como se pronuncian: "tres mil quinientos", "ese e o".
- Prueba un párrafo antes de generar todo el guion.

## Ética
- No clones la voz de nadie sin su permiso.
- Si la voz es IA y la red lo pide, márcalo como contenido generado con IA.

## Voz real
Si alguien graba la voz (tú, un familiar, un locutor), mejor: ponla en `assets/voz/` y salta al paso 3 de la receta 03. Una voz real casi siempre conecta más.
