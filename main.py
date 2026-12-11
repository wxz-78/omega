from ui.menu_principal import Menu
from ui.interfaz_dialogos import VisorHistoria
from historia.capitulos import CAPITULOS


def main():
    menu = Menu()
    estado = {"visor": None}

    def cerrar_visor():
        if estado["visor"] is not None:
            estado["visor"].destroy()
            estado["visor"] = None

    def volver_al_menu():
        cerrar_visor()
        menu.canvas.pack(fill="both", expand=True)
        menu.canvas.focus_set()

    def mostrar_capitulo(n):
        cerrar_visor()            # quita el visor anterior, si hay

        cap = CAPITULOS.get(n)
        if cap is None:           # ya no hay más capítulos
            volver_al_menu()
            return

        menu.canvas.pack_forget()
        visor = VisorHistoria(menu, cap["dialogos"], fondo=cap["fondo"],
                              al_terminar=lambda: mostrar_capitulo(n + 1),
                              al_salir=volver_al_menu)   # Escape = volver al menú
        visor.pack(fill="both", expand=True)
        visor.focus_set()
        estado["visor"] = visor

    def jugar():
        if estado["visor"] is None:   # evita abrir la historia dos veces
            mostrar_capitulo(1)

    menu.jugar = jugar                # el botón "Nueva Partida" del menú llama a esto
    menu.mainloop()


if __name__ == "__main__":
    main()
