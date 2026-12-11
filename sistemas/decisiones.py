from historia.objetos import obtener


def opcion_disponible(opcion, estado):
    """Comprueba los requisitos declarados por una opción de diálogo."""
    if not opcion:
        return False

    if "requiere" in opcion and not estado.tiene(opcion["requiere"]):
        return False

    requeridos = opcion.get("requiere_todos") or []
    if requeridos and not all(estado.tiene(clave) for clave in requeridos):
        return False

    alternativos = opcion.get("requiere_alguno") or []
    if alternativos and not any(estado.tiene(clave) for clave in alternativos):
        return False

    if "requiere_bandera" in opcion:
        if not estado.banderas.get(opcion["requiere_bandera"]):
            return False

    if "prohibe_bandera" in opcion:
        if estado.banderas.get(opcion["prohibe_bandera"]):
            return False

    return True


def motivo_bloqueo(opcion, estado):
    """Texto corto que explica por qué una opción está bloqueada."""
    if "requiere" in opcion and not estado.tiene(opcion["requiere"]):
        return f"Requiere: {obtener(opcion['requiere'])['nombre']}"

    requeridos = opcion.get("requiere_todos") or []
    faltan = [obtener(clave)["nombre"] for clave in requeridos if not estado.tiene(clave)]
    if faltan:
        return "Requiere: " + " + ".join(faltan)

    alternativos = opcion.get("requiere_alguno") or []
    if alternativos and not any(estado.tiene(clave) for clave in alternativos):
        nombres = " o ".join(obtener(clave)["nombre"] for clave in alternativos)
        return f"Requiere: {nombres}"

    return "Bloqueada"


def aplicar_opcion(opcion, estado):
    """Aplica los efectos de una opción ya elegida."""
    return estado.aplicar(opcion)
