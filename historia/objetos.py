# Catálogo de objetos del juego.
#
# Cada objeto tiene:
#   nombre:      lo que se muestra en el inventario.
#   descripcion: una línea de sabor, escrita desde la mirada de Mirela.
#
# Las claves se usan en los diálogos:
#   {"objeto": "muñeca_lia"}   añade el objeto
#   {"requiere": "cerillas"}   una opción solo aparece si lo tienes
#   {"quitar": "voz_madre"}    lo elimina del inventario

OBJETOS = {
    "llavero_omega": {
        "nombre": "Llavero Ω",
        "descripcion": "Una sola llave larga, ennegrecida por el humo. La placa pesa más de lo que debería.",
    },
    "voz_madre": {
        "nombre": "Voz de tu madre",
        "descripcion": "No es un objeto. Es la forma en que pronunciaba tu nombre. Pesa menos que una pluma.",
    },
    "cerillas": {
        "nombre": "Caja de cerillas",
        "descripcion": "Cerillas húmedas de Hollowmere. Huelen a cumpleaños y a humo.",
    },
    "muñeca_lia": {
        "nombre": "Muñeca de Lía",
        "descripcion": "La muñeca por la que discutieron. Vestido de cumpleaños y una boca dibujada con tinta.",
    },
    "hilo_rojo": {
        "nombre": "Hilo rojo",
        "descripcion": "Un hilo extraído de un recuerdo. Se mueve solo cuando nadie mira.",
    },
    "cuchillo_sombras": {
        "nombre": "Cuchillo de sombras",
        "descripcion": "No corta carne. Corta las mentiras que se te pegaron a la piel.",
    },
    "ceniza_lia": {
        "nombre": "Ceniza de Lía",
        "descripcion": "Un puñado de ceniza tibia con forma de niña. Nunca termina de apagarse.",
    },
    "llave_blanca": {
        "nombre": "Llave blanca",
        "descripcion": "La llave que Finch ofrece para borrar el dolor. Es fría como una mano dormida.",
    },
    "reloj_detenido": {
        "nombre": "Reloj detenido",
        "descripcion": "Marca las 23:59. Nunca ha sido la hora de terminar.",
    },
}


def obtener(clave):
    """Devuelve la ficha de un objeto (o una ficha mínima si la clave no existe)."""
    return OBJETOS.get(
        clave,
        {"nombre": clave.replace("_", " ").title(), "descripcion": ""},
    )
