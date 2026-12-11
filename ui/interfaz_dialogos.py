import tkinter as tk
from tkinter import font as tkfont

from historia.objetos import obtener
from rutas import ruta
from sistemas.decisiones import motivo_bloqueo, opcion_disponible
from sistemas.estado import EstadoJuego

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
GRIS = "#8a7a9e"
ROJO = "#d04a6a"


RUTA_PERSONAJES = {
    "Mirela": "assets/personajes/mirela.png",
    "Doctor Finch": "assets/personajes/doctor_finch.png",
    "Pip": "assets/personajes/pip.png",
    "Lía": "assets/personajes/pip.png",
    "La Costurera": "assets/personajes/costurera.png",
    "El Relojero Sin Rostro": "assets/personajes/relojero.png",
}


class VisorHistoria(tk.Canvas):
    """Muestra el guion, las decisiones, el inventario y la Fractura."""

    VELOCIDAD = 22  # milisegundos por letra (efecto máquina de escribir)

    def __init__(
        self,
        master,
        dialogos,
        fondo=None,
        al_terminar=None,
        al_salir=None,
        titulo="",
        estado=None,
        indice_inicial=0,
        reaplicar_inicial=True,
        al_guardar=None,
    ):
        super().__init__(master, highlightthickness=0, bg=NEGRO)

        self.dialogos = dialogos
        self.al_terminar = al_terminar
        self.al_salir = al_salir
        self.al_guardar = al_guardar
        self.titulo = titulo
        self.estado = estado if estado is not None else EstadoJuego()

        self.indice_inicial = max(0, min(int(indice_inicial), len(dialogos) - 1))
        self.indice = self.indice_inicial - 1
        self._reaplicar_inicial = reaplicar_inicial
        self._efectos_aplicados = set()
        self._empezado = False
        self.terminado = False

        self._dibujado = False
        self._resize_job = None
        self._cache_fondo = None
        self._cache_retratos = {}

        self.linea_actual = None
        self.nombre_actual = ""
        self.completo = ""
        self.pos = 0
        self.escribiendo = False
        self.job = None
        self.sig_job = None
        self.sig_activo = False
        self._pulso = 0

        self.modo_eleccion = False
        self.opciones_actuales = []
        self._rects_opciones = []

        self.mostrar_inventario = False
        self._toast_texto = ""
        self._toast_job = None

        self.img_orig = None
        self.fondo_actual = None
        if fondo and Image:
            try:
                self.img_orig = Image.open(ruta(fondo)).convert("RGB")
                self.fondo_actual = fondo
            except Exception:
                self.img_orig = None
        self.fondo_tk = None
        self.retratos_orig = {}
        self.retrato_tk = None

        self.f_texto = tkfont.Font(family="Georgia")
        self.f_nombre = tkfont.Font(family="Georgia", weight="bold")
        self.f_sig = tkfont.Font(family="Georgia", weight="bold")
        self.f_opcion = tkfont.Font(family="Georgia")
        self.f_hud = tkfont.Font(family="Courier New", weight="bold")
        self.f_inv = tkfont.Font(family="Georgia", weight="bold")

        self.bind("<Configure>", self._al_redimensionar)
        self.bind("<Button-1>", self._clic)
        for tecla in ("<Return>", "<space>", "<Right>"):
            self.bind(tecla, self._tecla)
        self.bind("<Escape>", self._escape)
        self.bind("<i>", self._toggle_inventario)
        self.bind("<I>", self._toggle_inventario)
        for numero in range(1, 10):
            self.bind(str(numero), self._numero)
        self.focus_set()

    # ---------- Entrada ----------
    def _clic(self, evento=None):
        if self.mostrar_inventario:
            self.mostrar_inventario = False
            self.dibujar()
            return "break"

        if self.modo_eleccion:
            self._elegir_desde_click(evento)
            return "break"

        self.avanzar()
        return "break"

    def _tecla(self, evento=None):
        if self.mostrar_inventario or self.modo_eleccion:
            return "break"
        self.avanzar()
        return "break"

    def _numero(self, evento=None):
        if self.mostrar_inventario or not self.modo_eleccion or evento is None:
            return "break"
        try:
            numero = int(evento.char) - 1
        except (TypeError, ValueError):
            return "break"
        for _x1, _y1, _x2, _y2, indice, disponible in self._rects_opciones:
            if indice == numero and disponible:
                self._elegir(numero)
                break
        return "break"

    def _escape(self, evento=None):
        if self.mostrar_inventario:
            self.mostrar_inventario = False
            self.dibujar()
            return "break"
        if self.al_salir:
            self.al_salir()
        return "break"

    def _toggle_inventario(self, evento=None):
        self.mostrar_inventario = not self.mostrar_inventario
        self.dibujar()
        return "break"

    def _al_redimensionar(self, evento=None):
        if not self._dibujado:
            self.dibujar()
            return
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(80, self._redibujar)

    def _redibujar(self):
        self._resize_job = None
        self.dibujar()

    # ---------- Imágenes ----------
    def construir_fondo(self, w, h):
        if self.img_orig is None:
            return None
        if self._cache_fondo and self._cache_fondo[:3] == (self.fondo_actual, w, h):
            return self._cache_fondo[3]

        iw, ih = self.img_orig.size
        escala = max(w / iw, h / ih)
        img = self.img_orig.resize(
            (int(iw * escala) + 1, int(ih * escala) + 1),
            Image.BICUBIC,
        )
        izq = (img.width - w) // 2
        arr = (img.height - h) // 2
        img = img.crop((izq, arr, izq + w, arr + h))

        # Oscurece la parte baja para que la caja de texto se lea bien.
        col = Image.new("L", (1, h))
        col.putdata(
            [int(190 * max(0, (y / h - 0.45) / 0.55) ** 1.4) for y in range(h)]
        )
        img = Image.composite(
            Image.new("RGB", (w, h), (7, 4, 11)),
            img,
            col.resize((w, h)),
        )
        foto = ImageTk.PhotoImage(img)
        self._cache_fondo = (self.fondo_actual, w, h, foto)
        return foto

    def _cargar_fondo(self, relativa):
        """Cambia el fondo si el archivo existe."""
        if not relativa or relativa == self.fondo_actual or not Image:
            return
        try:
            self.img_orig = Image.open(ruta(relativa)).convert("RGB")
        except Exception:
            return
        self.fondo_actual = relativa
        self._cache_fondo = None

    def _retrato_original(self, nombre):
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
        img = self._retrato_original(self.nombre_actual)
        if img is None:
            return None
        max_h = int(h * 0.62)
        max_w = int(w * 0.32)
        clave = (self.nombre_actual, max_w, max_h)
        if clave in self._cache_retratos:
            return self._cache_retratos[clave]

        iw, ih = img.size
        escala = min(max_w / iw, max_h / ih)
        tam = (max(1, int(iw * escala)), max(1, int(ih * escala)))
        foto = ImageTk.PhotoImage(img.resize(tam, Image.LANCZOS))
        self._cache_retratos[clave] = foto
        return foto

    # ---------- Dibujo ----------
    def _caja(self, w, h):
        return w * 0.06, h * 0.68, w * 0.94, h * 0.94

    def dibujar(self, evento=None):
        if not self.winfo_exists():
            return
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50:
            return

        self._dibujado = True
        self.delete("all")
        self._rects_opciones = []

        self.fondo_tk = self.construir_fondo(w, h)
        if self.fondo_tk:
            self.create_image(0, 0, image=self.fondo_tk, anchor="nw")

        self.f_texto.configure(size=max(12, int(h / 40)))
        self.f_nombre.configure(size=max(11, int(h / 46)))
        self.f_sig.configure(size=max(9, int(h / 58)))
        self.f_opcion.configure(size=max(9, int(h / 58)))
        self.f_hud.configure(size=max(8, int(h / 62)))
        self.f_inv.configure(size=max(13, int(h / 32)))

        x1, y1, x2, y2 = self._caja(w, h)

        # Retrato del personaje (si hay).
        self.retrato_tk = self.construir_retrato(w, h)
        if self.retrato_tk:
            self.create_image(w * 0.78, y1 + 10, image=self.retrato_tk, anchor="s")

        # Caja de diálogo.
        self.create_rectangle(x1 + 5, y1 + 6, x2 + 5, y2 + 6, fill=NEGRO, outline="")
        self.create_rectangle(x1, y1, x2, y2, fill=CAJA, outline=BRONCE, width=2)
        self.create_rectangle(x1 + 6, y1 + 6, x2 - 6, y2 - 6, outline=BRONCE_OSC)

        # Placa del nombre.
        self.placa = self.create_rectangle(0, 0, 0, 0, fill=VINO, outline=BRONCE, width=2)
        self.t_nombre = self.create_text(
            x1 + 36, y1 - 4, text="", font=self.f_nombre, fill=HUESO, anchor="w"
        )
        if self.nombre_actual:
            self.itemconfig(self.t_nombre, text=self.nombre_actual.upper())
            caja_nombre = self.bbox(self.t_nombre)
            if caja_nombre:
                self.coords(
                    self.placa,
                    caja_nombre[0] - 14,
                    caja_nombre[1] - 6,
                    caja_nombre[2] + 14,
                    caja_nombre[3] + 6,
                )
        else:
            self.itemconfig(self.t_nombre, state="hidden")
            self.itemconfig(self.placa, state="hidden")

        # Texto y señal de siguiente.
        self.t_texto = self.create_text(
            x1 + 26,
            y1 + 26,
            text="",
            font=self.f_texto,
            fill=HUESO,
            anchor="nw",
            width=(x2 - x1) - 52,
        )
        self.t_sig = self.create_text(
            x2 - 22,
            y2 - 16,
            text="SIGUIENTE ▶",
            font=self.f_sig,
            fill=VIOLETA,
            anchor="se",
        )

        self._dibujar_hud(w, h)
        self._render_texto()

        if self.modo_eleccion:
            self._dibujar_opciones()
        elif not self.escribiendo:
            self._iniciar_sig()

        if self._toast_texto:
            self._dibujar_toast(w, h)

        if self.mostrar_inventario:
            self._dibujar_inventario(w, h)

        if not self._empezado:
            self._empezado = True
            self.after_idle(self.avanzar)

    def _render_texto(self):
        if not hasattr(self, "t_texto"):
            return
        visible = self.completo[: self.pos] if self.escribiendo else self.completo
        self.itemconfig(self.t_texto, text=visible)

        if self.escribiendo or self.modo_eleccion:
            self.itemconfig(self.t_sig, state="hidden")
        else:
            self.itemconfig(self.t_sig, state="normal")

    def _dibujar_hud(self, w, h):
        # Título del capítulo.
        titulo = f"Ω  {self.titulo.upper()}" if self.titulo else "Ω  OMEGA"
        self.create_text(
            w * 0.04,
            h * 0.035,
            text=titulo,
            anchor="w",
            font=self.f_hud,
            fill=BRONCE,
        )

        # Medidor de Fractura.
        x2 = w * 0.96
        x1 = x2 - max(130, w * 0.16)
        y = h * 0.038
        self.create_text(x1, y, text="FRACTURA", anchor="w", font=self.f_hud, fill=GRIS)
        barra_y = y + 18
        self.create_rectangle(
            x1, barra_y, x2, barra_y + 8, outline=BRONCE_OSC, fill=NEGRO
        )
        valor = self.estado.fractura
        if valor:
            color = VIOLETA if valor < 60 else ROJO
            ancho = (x2 - x1 - 2) * valor / 100
            self.create_rectangle(
                x1 + 1,
                barra_y + 1,
                x1 + 1 + ancho,
                barra_y + 7,
                fill=color,
                outline="",
            )
        self.create_text(
            x2,
            barra_y + 20,
            text=f"{valor}/100",
            anchor="e",
            font=self.f_hud,
            fill=ROJO if valor >= 60 else GRIS,
        )

        self.create_text(
            w * 0.04,
            h * 0.965,
            text="I  inventario   ·   1-5 / clic  elegir",
            anchor="w",
            font=self.f_hud,
            fill=GRIS,
        )

    def _dibujar_toast(self, w, h):
        self.create_text(
            w / 2,
            h * 0.115,
            text=self._toast_texto,
            anchor="center",
            font=self.f_nombre,
            fill=BRONCE,
            tags="toast",
        )

    def _dibujar_opciones(self):
        w, h = self.winfo_width(), self.winfo_height()
        if not self.opciones_actuales:
            return

        self.delete("opciones")
        self._rects_opciones = []
        _x1, y1, _x2, _y2 = self._caja(w, h)
        n = len(self.opciones_actuales)

        fila = max(26, int(h / 27))
        alto_total = n * fila + 18
        limite = y1 - h * 0.10
        if alto_total > limite and n:
            fila = max(20, int((limite - 18) / n))
            alto_total = n * fila + 18

        ancho = min(w * 0.68, 760)
        px1 = (w - ancho) / 2
        px2 = px1 + ancho
        py2 = y1 - 14
        py1 = max(h * 0.08, py2 - alto_total)

        self.create_rectangle(
            px1 - 8,
            py1 - 8,
            px2 + 8,
            py2 + 8,
            fill="#0a0610",
            outline=BRONCE_OSC,
            width=2,
        )
        self.create_text(
            w / 2,
            py1 - 18,
            text="ELIGE",
            anchor="s",
            font=self.f_hud,
            fill=VIOLETA,
            tags="opciones",
        )

        y = py1
        for i, opcion in enumerate(self.opciones_actuales):
            disponible = opcion_disponible(opcion, self.estado)
            texto = f"{i + 1}.  {opcion.get('texto', '')}"
            if not disponible:
                texto += f"   ·   {motivo_bloqueo(opcion, self.estado)}"

            self.create_rectangle(
                px1,
                y,
                px2,
                y + fila,
                fill="#1a1024" if disponible else "#0d0813",
                outline=BRONCE if disponible else BRONCE_OSC,
                width=1,
                tags="opciones",
            )
            self.create_text(
                px1 + 14,
                y + fila / 2,
                text=texto,
                anchor="w",
                font=self.f_opcion,
                fill=HUESO if disponible else "#6b5c7d",
                width=px2 - px1 - 28,
                tags="opciones",
            )
            self._rects_opciones.append((px1, y, px2, y + fila, i, disponible))
            y += fila

    def _dibujar_inventario(self, w, h):
        self.create_rectangle(0, 0, w, h, fill="#050208", outline="")
        x1, y1, x2, y2 = w * 0.10, h * 0.08, w * 0.90, h * 0.92
        self.create_rectangle(x1, y1, x2, y2, fill=CAJA, outline=BRONCE, width=2)
        self.create_rectangle(
            x1 + 6, y1 + 6, x2 - 6, y2 - 6, outline=BRONCE_OSC
        )
        self.create_text(
            x1 + 30,
            y1 + 28,
            text="INVENTARIO",
            anchor="w",
            font=self.f_inv,
            fill=VIOLETA,
        )
        self.create_text(
            x2 - 30,
            y1 + 28,
            text=f"FRACTURA {self.estado.fractura}/100",
            anchor="e",
            font=self.f_hud,
            fill=ROJO if self.estado.fractura >= 60 else GRIS,
        )

        items = self.estado.inventario.listar()
        if not items:
            self.create_text(
                w / 2,
                h / 2,
                text="No llevas nada. Ni siquiera recuerdas cómo llegaste aquí.",
                font=self.f_texto,
                fill=GRIS,
            )
        else:
            columnas = 2 if len(items) > 4 else 1
            col_w = (x2 - x1 - 50) / columnas
            inicio_y = y1 + 76
            fila_h = 62 if h > 560 else 52
            for i, ficha in enumerate(items):
                col = i % columnas
                fila = i // columnas
                cx = x1 + 30 + col * col_w
                cy = inicio_y + fila * fila_h
                if cy + fila_h > y2 - 30:
                    break
                self.create_text(
                    cx,
                    cy,
                    text=f"• {ficha['nombre']}",
                    anchor="w",
                    font=self.f_nombre,
                    fill=HUESO,
                )
                self.create_text(
                    cx + 16,
                    cy + 20,
                    text=ficha.get("descripcion", ""),
                    anchor="nw",
                    font=self.f_texto,
                    fill=GRIS,
                    width=col_w - 48,
                )

        self.create_text(
            w / 2,
            y2 - 28,
            text="I / Esc para cerrar",
            anchor="center",
            font=self.f_hud,
            fill=BRONCE,
        )

    # ---------- Lógica de la historia ----------
    def avanzar(self):
        if not self.winfo_exists() or self.terminado:
            return
        if self.mostrar_inventario:
            self.mostrar_inventario = False
            self.dibujar()
            return
        if self.modo_eleccion:
            return
        if self.escribiendo:
            self.terminar_texto()
            return
        self._ir_siguiente()

    def _ir_siguiente(self):
        i = self.indice + 1
        while i < len(self.dialogos):
            linea = self.dialogos[i]
            tipo = linea.get("tipo", "linea")

            if tipo == "etiqueta":
                i += 1
                continue

            if tipo == "efecto":
                if i not in self._efectos_aplicados:
                    self._efectos_aplicados.add(i)
                    self._aplicar_efectos(linea)
                i += 1
                continue

            if tipo == "salto":
                destino = self._buscar_etiqueta(linea.get("destino"))
                if destino is None:
                    i += 1
                else:
                    i = destino + 1
                continue

            if tipo == "fin":
                self.indice = i
                self.terminado = True
                if self.al_terminar:
                    self.al_terminar()
                return

            self.indice = i
            self.poner_linea()
            return

        self.indice = len(self.dialogos)
        self.terminado = True
        if self.al_terminar:
            self.al_terminar()

    def _buscar_etiqueta(self, nombre):
        for i, linea in enumerate(self.dialogos):
            if linea.get("tipo") == "etiqueta" and linea.get("etiqueta") == nombre:
                return i
        return None

    def _ir_a_etiqueta(self, nombre):
        indice = self._buscar_etiqueta(nombre)
        if indice is None:
            self._ir_siguiente()
            return
        self.indice = indice
        self._ir_siguiente()

    def _elegir_desde_click(self, evento):
        if evento is None:
            return
        for x1, y1, x2, y2, indice, disponible in self._rects_opciones:
            if x1 <= evento.x <= x2 and y1 <= evento.y <= y2:
                if disponible:
                    self._elegir(indice)
                return

    def _elegir(self, indice):
        if not (0 <= indice < len(self.opciones_actuales)):
            return
        opcion = self.opciones_actuales[indice]
        if not opcion_disponible(opcion, self.estado):
            return

        self._aplicar_efectos(opcion)
        self.modo_eleccion = False
        self.opciones_actuales = []
        self._rects_opciones = []
        self.delete("opciones")

        destino = opcion.get("destino")
        if destino:
            self._ir_a_etiqueta(destino)
        else:
            self._ir_siguiente()

    def _aplicar_efectos(self, datos):
        cambios = self.estado.aplicar(datos)
        for tipo, valor in cambios:
            if tipo == "objeto":
                self._mostrar_toast(f"Has obtenido: {obtener(valor)['nombre']}")
            elif tipo == "quitar":
                self._mostrar_toast(f"Has perdido: {obtener(valor)['nombre']}")

    def _mostrar_toast(self, texto):
        self._toast_texto = texto
        if self._toast_job:
            self.after_cancel(self._toast_job)
        self._toast_job = self.after(2800, self._ocultar_toast)

    def _ocultar_toast(self):
        self._toast_job = None
        self._toast_texto = ""
        if self.winfo_exists():
            self.dibujar()

    def poner_linea(self):
        if not (0 <= self.indice < len(self.dialogos)):
            return

        linea = self.dialogos[self.indice]
        self.linea_actual = linea
        self.nombre_actual = linea.get("personaje", "")
        self.completo = linea.get("texto", "")
        self.pos = 0
        self.escribiendo = True
        self.modo_eleccion = False
        self.opciones_actuales = []
        self._rects_opciones = []

        if linea.get("fondo"):
            self._cargar_fondo(linea["fondo"])

        if self.indice not in self._efectos_aplicados:
            self._efectos_aplicados.add(self.indice)
            if self._reaplicar_inicial or self.indice != self.indice_inicial:
                self._aplicar_efectos(linea)
            else:
                # Al cargar una partida guardada, los efectos de la línea ya están
                # dentro del estado. No los aplicamos dos veces.
                self._reaplicar_inicial = True

        self.cancelar()
        self.dibujar()
        self.escribiendo = True
        self._escribir()

        if self.al_guardar:
            self.al_guardar(self)

        if not self.completo:
            self.terminar_texto()

    def _escribir(self):
        if not self.escribiendo or not self.winfo_exists():
            return
        self.pos += 1
        if hasattr(self, "t_texto"):
            self.itemconfig(self.t_texto, text=self.completo[: self.pos])
        if self.pos >= len(self.completo):
            self.terminar_texto()
        else:
            self.job = self.after(self.VELOCIDAD, self._escribir)

    def terminar_texto(self):
        self.cancelar()
        self.escribiendo = False
        self.pos = len(self.completo)
        if hasattr(self, "t_texto"):
            self.itemconfig(self.t_texto, text=self.completo)

        if self.linea_actual and self.linea_actual.get("opciones"):
            self.mostrar_opciones()
        else:
            self.itemconfig(self.t_sig, state="normal")
            self._iniciar_sig()

    def mostrar_opciones(self):
        self.modo_eleccion = True
        self.opciones_actuales = list((self.linea_actual or {}).get("opciones", []))
        if hasattr(self, "t_sig"):
            self.itemconfig(self.t_sig, state="hidden")
        self._dibujar_opciones()

    def _iniciar_sig(self):
        if self.sig_activo or self.escribiendo or self.modo_eleccion:
            return
        if not hasattr(self, "t_sig"):
            return
        self.sig_activo = True
        self._animar_sig()

    def _animar_sig(self):
        if not self.sig_activo or not self.winfo_exists():
            return
        if self.escribiendo or self.modo_eleccion:
            self.sig_activo = False
            return
        self._pulso = (self._pulso + 1) % 2
        color = VIOLETA if self._pulso else HUESO
        try:
            self.itemconfig(self.t_sig, fill=color, state="normal")
        except Exception:
            return
        self.sig_job = self.after(450, self._animar_sig)

    def cancelar(self):
        if self.job:
            self.after_cancel(self.job)
            self.job = None
        if self.sig_job:
            self.after_cancel(self.sig_job)
            self.sig_job = None
        self.sig_activo = False

    def destroy(self):
        self.cancelar()
        if self._resize_job:
            self.after_cancel(self._resize_job)
            self._resize_job = None
        if self._toast_job:
            self.after_cancel(self._toast_job)
            self._toast_job = None
        super().destroy()
