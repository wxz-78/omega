from sistemas.inventario import Inventario

INVENTARIO_INICIAL = ("llavero_omega", "voz_madre")


class EstadoJuego:
    """Todo lo que cambia durante la partida: objetos, fractura y banderas."""

    def __init__(self):
        self.inventario = Inventario(INVENTARIO_INICIAL)
        self.fractura = 0
        self.banderas = {}
        self.ultimo_objeto = None

    def tiene(self, clave):
        return self.inventario.tiene(clave)

    def aplicar(self, efecto):
        """Aplica un efecto de línea o de opción. Devuelve la lista de cambios."""
        if not efecto:
            return []

        cambios = []

        for clave in _claves(efecto.get("objeto")) + _claves(efecto.get("objetos")):
            if self.inventario.agregar(clave):
                self.ultimo_objeto = clave
                cambios.append(("objeto", clave))

        for clave in _claves(efecto.get("quitar")) + _claves(efecto.get("quitar_objetos")):
            if self.inventario.quitar(clave):
                cambios.append(("quitar", clave))

        if "fractura" in efecto:
            delta = int(efecto["fractura"])
            antes = self.fractura
            self.fractura = max(0, min(100, self.fractura + delta))
            if self.fractura != antes:
                cambios.append(("fractura", self.fractura - antes))

        if "bandera" in efecto and efecto["bandera"]:
            self.banderas[efecto["bandera"]] = True
            cambios.append(("bandera", efecto["bandera"]))

        for nombre, valor in (efecto.get("banderas") or {}).items():
            self.banderas[nombre] = valor
            cambios.append(("bandera", nombre))

        return cambios

    def to_dict(self):
        return {
            "inventario": self.inventario.to_list(),
            "fractura": self.fractura,
            "banderas": dict(self.banderas),
        }

    @classmethod
    def from_dict(cls, datos):
        estado = cls()
        datos = datos or {}
        if "inventario" in datos:
            estado.inventario = Inventario.from_list(datos["inventario"])
        estado.fractura = max(0, min(100, int(datos.get("fractura", 0))))
        estado.banderas = dict(datos.get("banderas") or {})
        return estado


def _claves(valor):
    if not valor:
        return []
    if isinstance(valor, str):
        return [valor]
    return list(valor)
