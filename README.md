# Omega: La Casa de las Cerraduras

Novela visual hecha en Python (tkinter + Pillow).

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python main.py
```

Requiere Python 3.10+ con tkinter (viene incluido en Windows/macOS; en Linux: `sudo apt install python3-tk`).

## Controles

- Menú: ↑ ↓ para mover, Enter para elegir.
- Historia: clic, Enter, Espacio o → para avanzar. Escape vuelve al menú.

## Estructura

- `historia/` capítulos y diálogos
- `ui/` menú y visor de diálogos
- `assets/` fondos y retratos
- `rutas.py` resuelve las rutas de assets desde cualquier carpeta
