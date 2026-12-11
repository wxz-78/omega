from pathlib import Path

# Carpeta raíz del proyecto. Así los assets se encuentran sin importar
# desde qué carpeta ejecutes el juego (terminal, VS Code, doble clic...).
BASE = Path(__file__).resolve().parent


def ruta(relativa):
    """Convierte 'assets/fondos/fondo.png' en una ruta absoluta dentro del proyecto."""
    return str(BASE / relativa)
