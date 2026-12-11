import json

from rutas import BASE
from sistemas.estado import EstadoJuego

CARPETA = BASE / "saves"
ARCHIVO = CARPETA / "partida.json"


def guardar(capitulo, indice, estado):
    """Guarda capítulo, línea actual y estado. Devuelve los datos escritos."""
    CARPETA.mkdir(parents=True, exist_ok=True)
    datos = {
        "capitulo": int(capitulo),
        "indice": max(0, int(indice)),
        "estado": estado.to_dict(),
    }
    ARCHIVO.write_text(
        json.dumps(datos, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return datos


def cargar():
    """Devuelve {'capitulo', 'indice', 'estado'} o None si no hay partida válida."""
    try:
        datos = json.loads(ARCHIVO.read_text(encoding="utf-8"))
        return {
            "capitulo": max(1, int(datos.get("capitulo", 1))),
            "indice": max(0, int(datos.get("indice", 0))),
            "estado": EstadoJuego.from_dict(datos.get("estado")),
        }
    except (OSError, ValueError, TypeError):
        return None


def hay_partida():
    return ARCHIVO.exists()


def borrar():
    try:
        ARCHIVO.unlink()
    except OSError:
        pass
