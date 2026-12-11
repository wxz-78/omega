from historia.dialogos import CAP1, CAP2, CAP3, CAP4, CAP5, INTRODUCCION

# La clave es el orden del capítulo. Al terminar uno, main.py pasa al siguiente.
CAPITULOS = {
    1: {
        "titulo": "Introducción",
        "fondo": "assets/fondos/clinica.png",
        "dialogos": INTRODUCCION,
    },
    2: {
        "titulo": "La Cerradura",
        "fondo": "assets/fondos/clinica.png",
        "dialogos": CAP1,
    },
    3: {
        "titulo": "La Plaza de las Muñecas Mudas",
        "fondo": "assets/fondos/plaza_munecas.png",
        "dialogos": CAP2,
    },
    4: {
        "titulo": "La Costurera",
        "fondo": "assets/fondos/taller_costurera.png",
        "dialogos": CAP3,
    },
    5: {
        "titulo": "La Biblioteca Que Se Quema Sola",
        "fondo": "assets/fondos/biblioteca.png",
        "dialogos": CAP4,
    },
    6: {
        "titulo": "El Relojero Sin Rostro",
        "fondo": "assets/fondos/torre_relojero.png",
        "dialogos": CAP5,
    },
}
