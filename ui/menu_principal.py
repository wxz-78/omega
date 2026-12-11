import random
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox

# Requiere Pillow:  pip install pillow
try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None

from rutas import ruta

RUTA_FONDO = ruta("assets/fondos/fondo.png")

# ---------- Paleta ----------
NEGRO = "#07040b"
MORADO_OSC = "#1c0f29"
VIOLETA = "#b79cf0"
VIOLETA_APAGADO = "#7a5fb8"
BRONCE = "#a8895a"
VINO = "#a0305a"
HUESO = "#e6dcef"
GRIS = "#8a7a9e"

# Fuentes pixeladas (usa la primera que tengas instalada)
FUENTES = ["Press Start 2P", "Pixelify Sans", "VT323", "Consolas", "Courier New"]


class Menu(tk.Tk):
    OPCIONES = ("Nueva Partida", "Continuar", "Opciones", "Créditos", "Salir")

    def __init__(self):
        super().__init__()
        self.title("Omega: La Casa de las Cerraduras")
        self.geometry("1024x768")
        self.minsize(640, 480)

        self.canvas = tk.Canvas(self, highlightthickness=0, bg=NEGRO)
        self.canvas.pack(fill="both", expand=True)

        disponibles = set(tkfont.families())
        familia = next((f for f in FUENTES if f in disponibles), "Courier")
        self.f_titulo = tkfont.Font(family=familia, weight="bold")
        self.f_item = tkfont.Font(family=familia, weight="bold")
        self.f_pequena = tkfont.Font(family=familia)

        self.img_original = None
        if Image:
            try:
                self.img_original = Image.open(RUTA_FONDO).convert("RGB")
            except Exception:
                pass

        self.sel = 0
        self.items = []
        self.particulas = []
        self.fondo_tk = None

        self._resize_job = None
        self.canvas.bind("<Configure>", self._al_redimensionar)
        self.bind("<Up>", lambda e: self.mover(-1))
        self.bind("<Down>", lambda e: self.mover(1))
        self.bind("<Return>", lambda e: self.activar())
        self.bind("<Escape>", lambda e: self.destroy())

        self.animar()

    def _al_redimensionar(self, evento=None):
        # espera a que termine el arrastre para no reconstruir el fondo en cada píxel
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(80, self._redibujar)

    def _redibujar(self):
        self._resize_job = None
        self.dibujar()

    # ---------- Fondo ----------
    def construir_fondo(self, w, h):
        """Recorta la imagen para cubrir la ventana y oscurece la izquierda
        (donde van las opciones) y la parte de abajo."""
        if self.img_original is None:
            return None
        iw, ih = self.img_original.size
        s = max(w / iw, h / ih)
        nw, nh = int(iw * s) + 1, int(ih * s) + 1
        img = self.img_original.resize((nw, nh), Image.BICUBIC)
        l, t = (nw - w) // 2, (nh - h) // 2
        img = img.crop((l, t, l + w, t + h))

        negro = Image.new("RGB", (w, h), (7, 4, 11))

        # degradado horizontal: muy oscuro a la izquierda, transparente a la derecha
        fila = Image.new("L", (w, 1))
        fila.putdata([int(240 * max(0, 1 - x / (w * 0.7)) ** 1.5) for x in range(w)])
        img = Image.composite(negro, img, fila.resize((w, h)))

        # viñeta inferior
        col = Image.new("L", (1, h))
        col.putdata([int(170 * (y / h) ** 3) for y in range(h)])
        img = Image.composite(negro, img, col.resize((w, h)))

        return ImageTk.PhotoImage(img)

    def dibujar(self, evento=None):
        c = self.canvas
        w, h = c.winfo_width(), c.winfo_height()
        c.delete("all")
        self.items = []
        self.particulas = []

        self.fondo_tk = self.construir_fondo(w, h)
        if self.fondo_tk:
            c.create_image(0, 0, image=self.fondo_tk, anchor="nw")
        else:
            c.create_rectangle(0, 0, w, h, fill=MORADO_OSC, outline="")

        self.crear_particulas(w, h)
        self.dibujar_titulo(w, h)
        self.dibujar_menu(w, h)

        self.f_pequena.configure(size=max(8, int(h / 70)))
        c.create_text(
            w * 0.08,
            h - 24,
            anchor="w",
            font=self.f_pequena,
            fill=GRIS,
            text="↑ ↓  mover      ENTER  elegir",
        )
        self.resaltar()

    # ---------- Partículas (brasas moradas) ----------
    def crear_particulas(self, w, h):
        colores = (VIOLETA, VIOLETA_APAGADO, VINO)
        for _ in range(45):
            s = random.choice((2, 3, 4))
            x, y = random.randint(0, w), random.randint(0, h)
            pid = self.canvas.create_rectangle(
                x, y, x + s, y + s, outline="", fill=random.choice(colores)
            )
            self.particulas.append(
                {
                    "id": pid,
                    "vx": random.uniform(-0.3, 0.3),
                    "vy": random.uniform(-1.1, -0.3),
                    "s": s,
                }
            )

    def animar(self):
        # si el menú está oculto (se está leyendo la historia) no gastamos CPU
        if not self.canvas.winfo_ismapped():
            self.after(200, self.animar)
            return
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        for p in self.particulas:
            self.canvas.move(p["id"], p["vx"], p["vy"])
            coords = self.canvas.coords(p["id"])
            if len(coords) != 4:
                continue
            x1, y1, x2, y2 = coords
            if y2 < 0:
                nx = random.randint(0, w)
                self.canvas.coords(p["id"], nx, h, nx + p["s"], h + p["s"])
        self.after(40, self.animar)

    # ---------- Título ----------
    def texto_sombra(self, x, y, texto, fuente, color, anchor="w"):
        self.canvas.create_text(
            x + 3, y + 3, text=texto, font=fuente, fill=NEGRO, anchor=anchor
        )
        return self.canvas.create_text(
            x, y, text=texto, font=fuente, fill=color, anchor=anchor
        )

    def dibujar_titulo(self, w, h):
        x, y = w * 0.08, h * 0.13
        self.f_titulo.configure(size=max(16, int(w / 42)))
        self.f_pequena.configure(size=max(8, int(h / 60)))
        salto = self.f_titulo.metrics("linespace") * 1.25

        self.texto_sombra(
            x, y - salto * 0.8, "Ω  NOVELA VISUAL", self.f_pequena, BRONCE
        )
        self.texto_sombra(x, y + salto * 0.2, "LA CASA DE LAS", self.f_titulo, HUESO)
        self.texto_sombra(x, y + salto * 1.2, "CERRADURAS", self.f_titulo, VIOLETA)

    # ---------- Opciones ----------
    def dibujar_menu(self, w, h):
        c = self.canvas
        self.f_item.configure(size=max(14, int(w / 52)))
        x0, y0 = w * 0.09, h * 0.55
        paso = self.f_item.metrics("linespace") * 2.0

        for i, texto in enumerate(self.OPCIONES):
            y = y0 + i * paso
            tag = f"op{i}"
            sombra = c.create_text(
                x0 + 3,
                y + 3,
                text=texto.upper(),
                font=self.f_item,
                fill=NEGRO,
                anchor="w",
                tags=tag,
            )
            txt = c.create_text(
                x0,
                y,
                text=texto.upper(),
                font=self.f_item,
                fill=GRIS,
                anchor="w",
                tags=tag,
            )
            mx = x0 - 34
            marcador = c.create_polygon(
                mx,
                y - 10,
                mx + 16,
                y,
                mx,
                y + 10,
                fill=VIOLETA,
                outline=BRONCE,
                width=2,
                tags=tag,
            )
            self.items.append(
                {"sombra": sombra, "txt": txt, "marcador": marcador, "x": x0, "y": y}
            )
            c.tag_bind(tag, "<Button-1>", lambda e, i=i: self.activar(i))
            c.tag_bind(
                tag,
                "<Enter>",
                lambda e, i=i: (self.elegir(i), c.config(cursor="hand2")),
            )
            c.tag_bind(tag, "<Leave>", lambda e: c.config(cursor=""))

    def resaltar(self):
        c = self.canvas
        for i, it in enumerate(self.items):
            activo = i == self.sel
            desp = 22 if activo else 0  # la opción activa se desplaza a la derecha
            c.coords(it["txt"], it["x"] + desp, it["y"])
            c.coords(it["sombra"], it["x"] + desp + 3, it["y"] + 3)
            c.itemconfig(it["txt"], fill=HUESO if activo else GRIS)
            c.itemconfig(it["marcador"], state="normal" if activo else "hidden")

    def elegir(self, i):
        if i != self.sel:
            self.sel = i
            self.resaltar()

    def mover(self, d):
        if not self.canvas.winfo_ismapped():   # el menú no está visible
            return
        self.elegir((self.sel + d) % len(self.OPCIONES))

    def activar(self, i=None):
        if not self.canvas.winfo_ismapped():   # evita Enter "fantasma" durante la historia
            return
        i = self.sel if i is None else i
        opcion = self.OPCIONES[i]
        if opcion == "Nueva Partida":
            self.jugar()
        elif opcion == "Continuar":
            self.continuar()
        elif opcion == "Opciones":
            messagebox.showinfo(
                "Opciones",
                "Controles\n\n"
                "Historia: clic, Enter, Espacio o → para avanzar.\n"
                "Decisiones: teclas 1-5 o clic sobre la opción.\n"
                "Inventario: I.\n"
                "Menú: Escape.\n\n"
                "La partida se guarda automáticamente al avanzar.",
                parent=self,
            )
        elif opcion == "Créditos":
            messagebox.showinfo(
                "Créditos",
                "OMEGA: LA CASA DE LAS CERRADURAS\n\n"
                "Novela visual de terror psicológico.\n"
                "Hecha con Python, tkinter y Pillow.\n\n"
                "Texto y dirección: tu historia original.\n"
                "Sistemas, guion ampliado y fondos: edición del proyecto.",
                parent=self,
            )
        elif opcion == "Salir":
            self.destroy()

    def jugar(self):
        pass  # main.py lo reemplaza para iniciar la historia

    def continuar(self):
        pass  # main.py lo reemplaza para cargar la partida guardada


if __name__ == "__main__":
    Menu().mainloop()
