from tkinter import messagebox

from historia.capitulos import CAPITULOS
from sistemas.estado import EstadoJuego
from sistemas.guardado import borrar, cargar, guardar
from ui.interfaz_dialogos import VisorHistoria
from ui.menu_principal import Menu


def main():
    menu = Menu()
    estado = {"visor": None}
    partida = {"capitulo": 1, "indice": 0, "juego": EstadoJuego()}

    def cerrar_visor():
        if estado["visor"] is not None:
            estado["visor"].destroy()
            estado["visor"] = None

    def autoguardar(visor):
        if visor is None:
            return
        try:
            guardar(partida["capitulo"], visor.indice, visor.estado)
        except OSError:
            pass

    def volver_al_menu(guardar_antes=True):
        if guardar_antes and estado["visor"] is not None:
            autoguardar(estado["visor"])
        cerrar_visor()
        menu.canvas.pack(fill="both", expand=True)
        menu.canvas.focus_set()

    def al_terminar_capitulo(numero):
        siguiente = numero + 1
        if siguiente in CAPITULOS:
            partida["capitulo"] = siguiente
            partida["indice"] = 0
            mostrar_capitulo(siguiente, 0, reaplicar=True)
        else:
            # La historia ha terminado: no dejamos una partida a medias.
            borrar()
            volver_al_menu(guardar_antes=False)

    def mostrar_capitulo(numero, indice=0, reaplicar=True):
        cerrar_visor()

        capitulo = CAPITULOS.get(numero)
        if capitulo is None:
            volver_al_menu(guardar_antes=False)
            return

        partida["capitulo"] = numero
        partida["indice"] = max(0, indice)

        menu.canvas.pack_forget()
        visor = VisorHistoria(
            menu,
            capitulo["dialogos"],
            fondo=capitulo["fondo"],
            titulo=capitulo["titulo"],
            estado=partida["juego"],
            indice_inicial=partida["indice"],
            reaplicar_inicial=reaplicar,
            al_terminar=lambda: al_terminar_capitulo(numero),
            al_salir=volver_al_menu,
            al_guardar=autoguardar,
        )
        visor.pack(fill="both", expand=True)
        visor.focus_set()
        estado["visor"] = visor

    def nueva_partida():
        if estado["visor"] is not None:
            return
        partida["juego"] = EstadoJuego()
        partida["capitulo"] = 1
        partida["indice"] = 0
        borrar()
        mostrar_capitulo(1, 0, reaplicar=True)

    def continuar():
        if estado["visor"] is not None:
            return
        datos = cargar()
        if not datos:
            messagebox.showinfo(
                "Continuar",
                "No hay ninguna partida guardada.\nEmpieza una Nueva Partida.",
                parent=menu,
            )
            return
        partida["juego"] = datos["estado"]
        partida["capitulo"] = datos["capitulo"]
        partida["indice"] = datos["indice"]
        mostrar_capitulo(datos["capitulo"], datos["indice"], reaplicar=False)

    menu.jugar = nueva_partida
    menu.continuar = continuar
    menu.mainloop()


if __name__ == "__main__":
    main()
