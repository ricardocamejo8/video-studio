#!/usr/bin/env python3
"""Video animado a partir de una voz en off e imágenes fijas. La voz manda.

Cada plano es una imagen con movimiento de cámara (zoom o paneo). Los cortes,
los rótulos y los subtítulos caen exactamente en la palabra que tú indiques,
porque los tiempos salen de la voz (palabras.json, hecho con palabras.py).

Uso:
  python animar_por_voz.py plan.json timeline          -> revisa cortes y tiempos (no renderiza)
  python animar_por_voz.py plan.json preview 1.5 8 20  -> PNG de esos segundos en salida/preview/
  python animar_por_voz.py plan.json render            -> salida/video.mp4 (+ video_sin_subs.mp4, .srt, timeline.json)

plan.json (rutas relativas a la carpeta del plan):
{
  "video":   {"ancho": 1080, "alto": 1920, "fps": 30, "cola_s": 1.0, "fundido_cuadros": 8},
  "voz":     "voz.wav",
  "palabras": "palabras.json",
  "fuente":  "",                       # .ttf/.otf opcional; si no, busca una negrita del sistema
  "colores": {"texto": "#FFFFFF", "contorno": "#0C1E42", "acento": "#FF8A1F", "placa": "#0C1E42"},
  "planos": [
    {"imagen": "img/01.png", "corte": null,        "mov": "zoom_in"},
    {"imagen": "img/02.png", "corte": "montañas",  "mov": "pan_der", "fuerza": 0.06},
    {"imagen": "img/03.png", "corte": "por eso",   "mov": "zoom_out"}
  ],
  "rotulos": [
    {"texto": "Título que aparece arriba", "en": "Hola", "hasta": "montañas"}
  ],
  "subtitulos": {"activo": true, "tamano": 66, "max_palabras": 4, "y": 0.74, "resaltar": ["montañas"]}
}

"corte" es la palabra (o dos palabras seguidas) donde empieza el plano; null = al inicio.
Se busca en orden: cada corte se busca después del anterior, así una palabra repetida
no confunde. "mov": fijo, zoom_in, zoom_out, pan_izq, pan_der, pan_arriba, pan_abajo.
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

FUENTES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Futura.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/mnt/c/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def norm(s):
    return s.strip(".,;:¿?¡!\"'«»…").lower()


class Plan:
    def __init__(self, ruta):
        self.dir = os.path.dirname(os.path.abspath(ruta))
        self.p = json.load(open(ruta, encoding="utf-8"))
        v = self.p.get("video", {})
        self.W, self.H, self.FPS = v.get("ancho", 1080), v.get("alto", 1920), v.get("fps", 30)
        self.XF = v.get("fundido_cuadros", 8)
        col = {"texto": "#FFFFFF", "contorno": "#0C1E42", "acento": "#FF8A1F", "placa": "#0C1E42"}
        col.update(self.p.get("colores", {}))
        self.col = {k: hexrgb(c) for k, c in col.items()}

        data = json.load(open(self.ruta(self.p["palabras"]), encoding="utf-8"))
        self.pal = data["palabras"] if isinstance(data, dict) else data
        if not self.pal:
            sys.exit("palabras.json no tiene palabras.")
        self.fin_voz = self.pal[-1]["fin"]
        self.dur = self.fin_voz + v.get("cola_s", 1.0)
        self.NFR = int(math.ceil(self.dur * self.FPS))

        self.fuente = self.p.get("fuente") and self.ruta(self.p["fuente"])
        if not self.fuente or not os.path.exists(self.fuente):
            self.fuente = next((f for f in FUENTES if os.path.exists(f)), None)
        self._fonts = {}
        self._imgs = {}
        self.armar_planos()
        self.armar_rotulos()
        self.armar_subs()

    def ruta(self, r):
        return r if os.path.isabs(r) else os.path.join(self.dir, r)

    def font(self, size):
        if size not in self._fonts:
            self._fonts[size] = (ImageFont.truetype(self.fuente, size) if self.fuente
                                 else ImageFont.load_default(size))
        return self._fonts[size]

    # ------------------------------------------------------------ palabras
    def buscar(self, frase, desde=0):
        """Índice de la primera palabra de `frase` a partir de `desde`."""
        objetivo = [norm(x) for x in frase.split()]
        for i in range(desde, len(self.pal) - len(objetivo) + 1):
            if all(norm(self.pal[i + k]["texto"]) == objetivo[k] for k in range(len(objetivo))):
                return i
        texto = " ".join(p["texto"] for p in self.pal[desde:desde + 40])
        sys.exit(f'No encuentro "{frase}" en la voz (después de la palabra {desde}). Texto: {texto}…')

    def f(self, t):
        return int(round(t * self.FPS))

    # ------------------------------------------------------------ planos
    def armar_planos(self):
        self.planos, idx = [], 0
        for n, pl in enumerate(self.p["planos"]):
            if pl.get("corte"):
                idx = self.buscar(pl["corte"], idx)
                t = self.pal[idx]["inicio"]
                f0 = max(0, self.f(t) - 2)  # el corte entra 2 cuadros antes de la palabra
            else:
                if n:
                    sys.exit(f"El plano {n + 1} no tiene 'corte'. Solo el primero puede empezar sin palabra.")
                t, f0 = 0.0, 0
            self.planos.append(dict(pl, n=n + 1, t=t, f0=f0))
        for a, b in zip(self.planos, self.planos[1:]):
            a["f1"] = b["f0"]
            if a["f1"] <= a["f0"]:
                sys.exit(f'Los planos {a["n"]} y {b["n"]} se pisan: revisa el orden de los cortes.')
        self.planos[-1]["f1"] = self.NFR

    def imagen(self, ruta):
        if ruta not in self._imgs:
            im = Image.open(self.ruta(ruta)).convert("RGB")
            # cubrir el cuadro con 12 % de margen para mover la cámara
            s = max(self.W / im.width, self.H / im.height) * 1.12
            self._imgs[ruta] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        return self._imgs[ruta]

    def render_plano(self, pl, fr):
        im = self.imagen(pl["imagen"])
        u = (fr - pl["f0"]) / max(1, pl["f1"] - pl["f0"])
        u = u * u * (3 - 2 * u)  # suave al entrar y al salir
        fuerza = pl.get("fuerza", 0.08)
        mov = pl.get("mov", "zoom_in")
        base = self.W / im.width * 1.12  # escala a la que la imagen cubre justo el cuadro
        zoom, dx, dy = 1.0, 0.0, 0.0
        if mov == "zoom_in":
            zoom = 1 + fuerza * u
        elif mov == "zoom_out":
            zoom = 1 + fuerza * (1 - u)
        elif mov.startswith("pan_"):
            zoom = 1 + fuerza
            d = (u - 0.5) * fuerza * 1.6
            dx = {"pan_der": d, "pan_izq": -d}.get(mov, 0)
            dy = {"pan_abajo": d, "pan_arriba": -d}.get(mov, 0)
        # ventana visible en coordenadas de la imagen
        vw = im.width / 1.12 / zoom
        vh = vw * self.H / self.W
        cx = im.width / 2 + dx * im.width
        cy = im.height / 2 + dy * im.height
        cx = min(max(cx, vw / 2), im.width - vw / 2)
        cy = min(max(cy, vh / 2), im.height - vh / 2)
        a = vw / self.W
        return im.transform((self.W, self.H), Image.AFFINE, (a, 0, cx - vw / 2, 0, a, cy - vh / 2),
                            resample=Image.BICUBIC)

    def cuadro(self, fr):
        for i, pl in enumerate(self.planos):
            if pl["f0"] <= fr < pl["f1"]:
                img = self.render_plano(pl, fr)
                if i and fr - pl["f0"] < self.XF:  # fundido desde el plano anterior
                    prev = self.render_plano(self.planos[i - 1], fr)
                    img = Image.blend(prev, img, (fr - pl["f0"] + 1) / (self.XF + 1))
                return img
        return self.render_plano(self.planos[-1], fr)

    # ------------------------------------------------------------ rótulos
    def armar_rotulos(self):
        self.rotulos = []
        idx = 0
        for r in self.p.get("rotulos", []):
            idx = self.buscar(r["en"], idx)
            t0 = self.pal[idx]["inicio"]
            t1 = self.pal[self.buscar(r["hasta"], idx)]["inicio"] if r.get("hasta") else None
            self.rotulos.append(dict(texto=r["texto"], t0=t0, t1=t1))
        for a, b in zip(self.rotulos, self.rotulos[1:]):
            a["t1"] = min(a["t1"] or b["t0"], b["t0"])
        if self.rotulos and self.rotulos[-1]["t1"] is None:
            self.rotulos[-1]["t1"] = self.dur

    def dibujar_rotulo(self, img, t):
        for r in self.rotulos:
            if r["t0"] <= t < r["t1"]:
                k = min(1.0, (t - r["t0"]) / 0.35)
                k = 1 - (1 - k) ** 3
                fade = min(1.0, (r["t1"] - t) / 0.25)
                font = self.font(int(self.W * 0.052))
                lineas = self.envolver(r["texto"].split(), font, self.W * 0.78)
                alto_l = font.size * 1.22
                caja_w = max(font.getlength(" ".join(l)) for l in lineas) + font.size * 1.2
                caja_h = alto_l * len(lineas) + font.size * 0.8
                capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
                d = ImageDraw.Draw(capa)
                x0 = (self.W - caja_w) / 2
                y0 = self.H * 0.11 - (1 - k) * 40
                alpha = int(235 * k * fade)
                d.rounded_rectangle([x0, y0, x0 + caja_w, y0 + caja_h], radius=font.size * 0.35,
                                    fill=self.col["placa"] + (alpha,))
                d.rectangle([x0, y0 + caja_h - 8, x0 + caja_w * k, y0 + caja_h], fill=self.col["acento"] + (alpha,))
                for i, l in enumerate(lineas):
                    s = " ".join(l)
                    d.text((self.W / 2, y0 + font.size * 0.4 + i * alto_l), s, font=font, anchor="ma",
                           fill=self.col["texto"] + (int(255 * k * fade),))
                img.paste(capa, (0, 0), capa)

    # ------------------------------------------------------------ subtítulos
    def armar_subs(self):
        cfg = {"activo": True, "tamano": 66, "max_palabras": 4, "y": 0.74, "resaltar": []}
        cfg.update(self.p.get("subtitulos", {}))
        self.cfg_sub = cfg
        self.resaltar = {norm(x) for x in cfg["resaltar"]}
        bloques, actual = [], []
        for i, w in enumerate(self.pal):
            actual.append(w)
            sig = self.pal[i + 1] if i + 1 < len(self.pal) else None
            corta = (len(actual) >= cfg["max_palabras"] or w["texto"][-1:] in ".?!;:,"
                     or (sig and sig["inicio"] - w["fin"] > 0.35) or sig is None)
            if corta:
                bloques.append(actual)
                actual = []
        self.subs = []
        for i, b in enumerate(bloques):
            ini, fin = b[0]["inicio"], b[-1]["fin"]
            if i + 1 < len(bloques) and bloques[i + 1][0]["inicio"] - fin < 0.3:
                fin = bloques[i + 1][0]["inicio"]
            self.subs.append(dict(palabras=b, ini=ini, fin=fin + 0.05))

    def envolver(self, palabras, font, maxw):
        lineas, l = [], []
        for w in palabras:
            prueba = l + [w]
            if l and font.getlength(" ".join(prueba)) > maxw:
                lineas.append(l)
                l = [w]
            else:
                l = prueba
        return lineas + ([l] if l else [])

    def dibujar_subs(self, img, t):
        if not self.cfg_sub["activo"]:
            return
        for s in self.subs:
            if s["ini"] <= t < s["fin"]:
                font = self.font(self.cfg_sub["tamano"])
                d = ImageDraw.Draw(img)
                ws = s["palabras"]
                lineas, l = [], []
                for w in ws:
                    prueba = l + [w]
                    if l and font.getlength(" ".join(x["texto"] for x in prueba)) > self.W * 0.84:
                        lineas.append(l)
                        l = [w]
                    else:
                        l = prueba
                lineas.append(l)
                alto = font.size * 1.18
                y = self.H * self.cfg_sub["y"] - alto * (len(lineas) - 1) / 2
                for linea in lineas:
                    total = font.getlength(" ".join(x["texto"] for x in linea))
                    x = (self.W - total) / 2
                    for w in linea:
                        activa = w["inicio"] <= t < w["fin"] + 0.05
                        color = self.col["acento"] if (activa or norm(w["texto"]) in self.resaltar) else self.col["texto"]
                        d.text((x, y), w["texto"], font=font, fill=color, anchor="lm",
                               stroke_width=max(3, font.size // 11), stroke_fill=self.col["contorno"])
                        x += font.getlength(w["texto"] + " ")
                    y += alto
                return

    # ------------------------------------------------------------ salidas
    def salida(self, *a):
        d = os.path.join(self.dir, "salida", *a[:-1])
        os.makedirs(d, exist_ok=True)
        return os.path.join(d, a[-1])

    def timeline(self):
        tl = dict(
            video=dict(ancho=self.W, alto=self.H, fps=self.FPS, cuadros=self.NFR, duracion_s=round(self.NFR / self.FPS, 3),
                       fin_voz_s=round(self.fin_voz, 3)),
            planos=[dict(n=p["n"], imagen=p["imagen"], corte=p.get("corte") or "inicio", mov=p.get("mov", "zoom_in"),
                         inicio_s=round(p["f0"] / self.FPS, 3), fin_s=round(p["f1"] / self.FPS, 3),
                         duracion_s=round((p["f1"] - p["f0"]) / self.FPS, 2)) for p in self.planos],
            rotulos=[dict(texto=r["texto"], inicio_s=round(r["t0"], 3), fin_s=round(r["t1"], 3)) for r in self.rotulos],
            subtitulos=len(self.subs))
        json.dump(tl, open(self.salida("timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        with open(self.salida("subtitulos.srt"), "w", encoding="utf-8") as fh:
            for i, s in enumerate(self.subs, 1):
                fh.write(f"{i}\n{srt(s['ini'])} --> {srt(s['fin'])}\n{' '.join(w['texto'] for w in s['palabras'])}\n\n")
        return tl

    def frame_final(self, fr, subs=True):
        t = fr / self.FPS
        img = self.cuadro(fr)
        self.dibujar_rotulo(img, t)
        if subs:
            self.dibujar_subs(img, t)
        return img

    def render(self):
        self.timeline()
        voz = self.ruta(self.p["voz"])
        outs = [(self.salida("video.mp4"), True), (self.salida("video_sin_subs.mp4"), False)]
        procs = []
        for path, _ in outs:
            procs.append(subprocess.Popen(
                ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}",
                 "-r", str(self.FPS), "-i", "-", "-i", voz, "-af", "apad", "-t", f"{self.NFR / self.FPS:.3f}",
                 "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", path],
                stdin=subprocess.PIPE))
        for fr in range(self.NFR):
            t = fr / self.FPS
            img = self.cuadro(fr)
            self.dibujar_rotulo(img, t)
            procs[1].stdin.write(img.tobytes())
            self.dibujar_subs(img, t)
            procs[0].stdin.write(img.tobytes())
            if fr % (self.FPS * 5) == 0:
                print(f"cuadro {fr}/{self.NFR}", flush=True)
        for pr in procs:
            pr.stdin.close()
            pr.wait()
        print("listo ->", outs[0][0])


def srt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    plan = Plan(sys.argv[1])
    cmd = sys.argv[2]
    if cmd == "timeline":
        tl = plan.timeline()
        for p in tl["planos"]:
            print(f'plano {p["n"]:2}  {p["inicio_s"]:6.2f}-{p["fin_s"]:6.2f} s  ({p["duracion_s"]:5.2f} s)  '
                  f'corte "{p["corte"]}"  {p["mov"]:9}  {p["imagen"]}')
        for r in tl["rotulos"]:
            print(f'rótulo {r["inicio_s"]:6.2f}-{r["fin_s"]:6.2f} s  {r["texto"]}')
        print(f'duración {tl["video"]["duracion_s"]} s · {tl["video"]["cuadros"]} cuadros · {tl["subtitulos"]} bloques de subtítulos')
    elif cmd == "preview":
        for seg in sys.argv[3:]:
            fr = plan.f(float(seg))
            ruta = plan.salida("preview", f"t{float(seg):06.2f}.png")
            plan.frame_final(fr).save(ruta)
            print(ruta)
    elif cmd == "render":
        plan.render()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
