from historia.objetos import obtener


class Inventario:
    """Objetos que Mirela lleva encima. No hay cantidades: importa lo que recuerda."""

    def __init__(self, claves=None):
        self._claves = []
        for clave in claves or []:
            self.agregar(clave)

    def agregar(self, clave):
        if clave and clave not in self._claves:
            self._claves.append(clave)
            return True
        return False

    def quitar(self, clave):
        if clave in self._claves:
            self._claves.remove(clave)
            return True
        return False

    def tiene(self, clave):
        return clave in self._claves

    def vacio(self):
        return not self._claves

    def listar(self):
        """Lista de fichas completas, en el orden en que se obtuvieron."""
        resultado = []
        for clave in self._claves:
            ficha = dict(obtener(clave))
            ficha["clave"] = clave
            resultado.append(ficha)
        return resultado

    def claves(self):
        return list(self._claves)

    def to_list(self):
        return list(self._claves)

    @classmethod
    def from_list(cls, claves):
        return cls(claves or [])

    def __len__(self):
        return len(self._claves)

    def __contains__(self, clave):
        return clave in self._claves

    def __repr__(self):
        return f"Inventario({self._claves!r})"
