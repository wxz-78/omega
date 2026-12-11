import tkinter as tk
from tkinter import font as tkfont

from rutas import ruta

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None

NEGRO = "#07040b"
CAJA = "#140c1f"
BRONCE = "#a8895a"
BRONCE_OSC = "#5e4a30"
HUESO = "#e6dcef"
VIOLETA = "#b79cf0"
VINO = "#5a1a3a"


RUTA_PERSONAJES = {
    "Noa": "assets/personajes/mirela.png",  # placeholder del protagonista
    "Mirela": "assets/personajes/mirela.png",
    "Doctor Finch": "assets/personajes/doctor_finch.png",
    "Pip": "assets/personajes/pip.png",
    "La Costurera": "assets/personajes/costurera.png",
    "El Relojero Sin Rostro": "assets/personajes/relojero.png",
}


class VisorHistoria(tk.Canvas):
    """Muestra una lista de diálogos. Clic, Enter, Espacio o → avanzan."""

    VELOCIDAD = 25  # milisegundos por letra (efecto máquina de escribir)

    def __init__(self, master, dialogos, fondo=None, al_terminar=None, al_salir=None):
        super().__init__(master, highlightthickness=0, bg=NEGRO)
        self.dialogos = dialogos
        self.al_terminar = al_terminar
        self.al_salir = al_salir      # se llama al pulsar Escape (volver al menú)
        self._dibujado = False        # ya se dibujó al menos una vez
        self._resize_job = None       # para no redibujar en cada píxel al redimensionar
        self._cache_fondo = None      # (w, h, PhotoImage)
        self._cache_retratos = {}     # (nombre, max_w, max_h) -> PhotoImage

        self.indice = -1          # línea actual (-1 = aún no empieza)
        self.completo = ""        # texto completo de la línea actual
        self.pos = 0              # cuántas letras se han mostrado
        self.escribiendo = False
        self.job = None

        self.img_orig = None
        if fondo and Image:
            try:
                self.img_orig = Image.open(ruta(fondo)).convert("RGB")
            except Exception:
                pass
        self.fondo_tk = None
        self.retratos_orig = {}
        self.retrato_tk = None
        self.personaje_actual = ""
        self._saltar_reponer = False
        # Los retratos se cargan la primera vez que se necesitan (ver _retrato_original)

        self.f_texto = tkfont.Font(family="Georgia")
        self.f_nombre = tkfont.Font(family="Georgia", weight="bold")
        self.f_sig = tkfont.Font(family="Georgia", weight="bold")
        self._pulso = 0

        self.bind("<Configure>", self._al_redimensionar)
        self.bind("<Button-1>", self._tecla)
        for t in ("<Return>", "<space>", "<Right>"):
            self.bind(t, self._tecla)
        self.bind("<Escape>", self._escape)
        self.focus_set()

    # ---------- Entrada ----------
    def _tecla(self, evento=None):
        if self._dibujado:      # antes del primer dibujo no hay nada que avanzar
            self.avanzar()
        return "break"  # evita que el evento llegue a la ventana del menú

    def _escape(self, evento=None):
        if self.al_salir:
            self.al_salir()
        return "break"  # Escape en la historia vuelve al menú, no cierra el juego

    def _al_redimensionar(self, evento=None):
        # El primer dibujo es inmediato; los siguientes esperan a que termine el arrastre
        if not self._dibujado:
            self.dibujar()
            return
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(80, self._redibujar)

    def _redibujar(self):
        self._resize_job = None
        self.dibujar()

    # ---------- Dibujo ----------
    def construir_fondo(self, w, h):
        if self.img_orig is None:
            return None
        if self._cache_fondo and self._cache_fondo[:2] == (w, h):
            return self._cache_fondo[2]
        iw, ih = self.img_orig.size
        s = max(w / iw, h / ih)
        img = self.img_orig.resize((int(iw * s) + 1, int(ih * s) + 1), Image.BICUBIC)
        l, t = (img.width - w) // 2, (img.height - h) // 2
        img = img.crop((l, t, l + w, t + h))
        # oscurece la parte baja para que la caja de texto se lea bien
        col = Image.new("L", (1, h))
        col.putdata([int(190 * max(0, (y / h - 0.45) / 0.55) ** 1.4) for y in range(h)])
        img = Image.composite(Image.new("RGB", (w, h), (7, 4, 11)), img, col.resize((w, h)))
        foto = ImageTk.PhotoImage(img)
        self._cache_fondo = (w, h, foto)
        return foto

    def _retrato_original(self, nombre):
        """Carga el PNG del personaje la primera vez que sale en pantalla."""
        if nombre not in self.retratos_orig:
            img = None
            if Image and nombre in RUTA_PERSONAJES:
                try:
                    img = Image.open(ruta(RUTA_PERSONAJES[nombre])).convert("RGBA")
                except Exception:
                    pass
            self.retratos_orig[nombre] = img
        return self.retratos_orig[nombre]

    def construir_retrato(self, w, h):
        img = self._retrato_original(self.personaje_actual)
        if img is None:
            return None
        # retrato a la derecha, escalado a la altura disponible sobre la caja
        max_h = int(h * 0.62)
        max_w = int(w * 0.32)
        clave = (self.personaje_actual, max_w, max_h)
        if clave in self._cache_retratos:
            return self._cache_retratos[clave]
        iw, ih = img.size
        escala = min(max_w / iw, max_h / ih)
        tam = (max(1, int(iw * escala)), max(1, int(ih * escala)))
        foto = ImageTk.PhotoImage(img.resize(tam, Image.LANCZOS))
        self._cache_retratos[clave] = foto
        return foto

    def dibujar(self, evento=None):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50:
            return
        self._dibujado = True
        self._pulso = 0
        self.delete("all")

        self.fondo_tk = self.construir_fondo(w, h)
        if self.fondo_tk:
            self.create_image(0, 0, image=self.fondo_tk, anchor="nw")

        self.f_texto.configure(size=max(12, int(h / 38)))
        self.f_nombre.configure(size=max(11, int(h / 44)))
        self.f_sig.configure(size=max(9, int(h / 56)))

        x1, y1, x2, y2 = w * 0.06, h * 0.68, w * 0.94, h * 0.94

        # retrato del personaje (si hay)
        self.retrato_tk = self.construir_retrato(w, h)
        if self.retrato_tk:
            self.create_image(w * 0.78, y1 + 10, image=self.retrato_tk, anchor="s")

        self.create_rectangle(x1 + 5, y1 + 6, x2 + 5, y2 + 6, fill=NEGRO, outline="")
        self.create_rectangle(x1, y1, x2, y2, fill=CAJA, outline=BRONCE, width=2)
        self.create_rectangle(x1 + 6, y1 + 6, x2 - 6, y2 - 6, outline=BRONCE_OSC)

        # placa con el nombre del personaje
        self.placa = self.create_rectangle(0, 0, 0, 0, fill=VINO, outline=BRONCE, width=2)
        self.t_nombre = self.create_text(x1 + 36, y1 - 4, text="", font=self.f_nombre,
                                         fill=HUESO, anchor="w")

        self.t_texto = self.create_text(x1 + 26, y1 + 26, text="", font=self.f_texto,
                                        fill=HUESO, anchor="nw", width=(x2 - x1) - 52)
        self.t_sig = self.create_text(x2 - 22, y2 - 16, text="SIGUIENTE ▶", font=self.f_sig,
                                      fill=VIOLETA, anchor="se", state="hidden")

        if self.indice == -1:
            self.avanzar()                      # primera línea
        elif self._saltar_reponer:
            self._saltar_reponer = False
        else:
            self.poner_linea(instantaneo=True)  # tras redimensionar

    # ---------- Lógica de la historia ----------
    def avanzar(self):
        if self.escribiendo:                    # si aún escribe, muestra todo el texto
            self.terminar_texto()
            return
        if self.indice + 1 >= len(self.dialogos):
            if self.al_terminar:
                self.al_terminar()
            return
        self.indice += 1
        self.poner_linea()

    def poner_linea(self, instantaneo=False):
        linea = self.dialogos[self.indice]
        nombre = linea.get("personaje", "")
        self.completo = linea["texto"]

        # actualiza el retrato solo cuando cambia el personaje
        if nombre != self.personaje_actual:
            self.personaje_actual = nombre
            self._saltar_reponer = True
            self.dibujar()
            # continúa para escribir la línea nueva con efecto

        if nombre:
            self.itemconfig(self.t_nombre, text=nombre.upper(), state="normal")
            x1, y1, x2, y2 = self.bbox(self.t_nombre)
            self.coords(self.placa, x1 - 14, y1 - 6, x2 + 14, y2 + 6)
            self.itemconfig(self.placa, state="normal")
            self.tag_raise(self.t_nombre)
        else:
            self.itemconfig(self.t_nombre, state="hidden")
            self.itemconfig(self.placa, state="hidden")

        self.cancelar()
        if instantaneo:
            self.terminar_texto()
        else:
            self.pos = 0
            self.escribiendo = True
            self.itemconfig(self.t_sig, state="hidden")
            self._escribir()

    def _escribir(self):
        self.pos += 1
        self.itemconfig(self.t_texto, text=self.completo[:self.pos])
        if self.pos >= len(self.completo):
            self.terminar_texto()
        else:
            self.job = self.after(self.VELOCIDAD, self._escribir)

    def terminar_texto(self):
        self.cancelar()
        self.escribiendo = False
        self.pos = len(self.completo)
        self.itemconfig(self.t_texto, text=self.completo)
        self.itemconfig(self.t_sig, state="normal")
        self._animar_sig()

    def _animar_sig(self):
        # pequeño pulso del indicador "SIGUIENTE" (solo cuando ya terminó de escribir)
        if self.escribiendo or not self.winfo_exists():
            return
        self._pulso = (getattr(self, "_pulso", 0) + 1) % 2
        color = VIOLETA if self._pulso else HUESO
        try:
            self.itemconfig(self.t_sig, fill=color)
        except Exception:
            return
        self.job = self.after(450, self._animar_sig)

    def cancelar(self):
        if self.job:
            self.after_cancel(self.job)
            self.job = None

    def destroy(self):
        self.cancelar()
        if self._resize_job:
            self.after_cancel(self._resize_job)
            self._resize_job = None
        super().destroy()
