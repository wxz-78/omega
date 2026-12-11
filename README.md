# Omega: La Casa de las Cerraduras

Novela visual de terror psicológico hecha en Python (tkinter + Pillow).

Mirela Voss sobrevivió al incendio del orfanato de Hollowmere, pero no recuerda
el rostro de su hermana. Tres semanas después, internada en una clínica sin
ventanas, una cerradura empieza a respirar. Al otro lado hay una ciudad cosida
con hilo rojo, una marioneta que habla con la voz de Lía y un reloj detenido a
las 23:59.

> Contenido: duelo, culpa, incendio, pérdida y terror psicológico.

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python main.py
```

Requiere Python 3.10+ con tkinter (viene incluido en Windows/macOS; en Linux:
`sudo apt install python3-tk`).

## Controles

- Menú: ↑ ↓ para mover, Enter para elegir.
- Historia: clic, Enter, Espacio o → para avanzar.
- Decisiones: teclas 1-5 o clic sobre la opción.
- Inventario: I.
- Escape: cerrar el inventario o volver al menú.

La partida se guarda automáticamente al avanzar. **Continuar** retoma el
capítulo y la línea exactos. Al terminar cualquiera de los finales se borra la
partida guardada.

## Qué incluye

- Introducción atmosférica y cinco capítulos inspirados en `ideas_e_historia.txt`.
- Decisiones con consecuencias: objetos, Fractura y banderas internas.
- Inventario consultable con descripciones.
- Medidor de Fractura que sube o baja según lo que Mirela acepta recordar.
- Cinco finales, incluido un final verdadero que requiere haber recuperado
  ciertos objetos por el camino.
- Guardado y carga automáticos en `saves/partida.json`.
- Fondos generados por procedimiento para las escenas nuevas.

## Estructura

- `historia/dialogos.py` — guion completo, decisiones y finales.
- `historia/capitulos.py` — orden de capítulos y fondos.
- `historia/objetos.py` — catálogo de objetos y descripciones.
- `sistemas/estado.py` — inventario, Fractura y banderas de la partida.
- `sistemas/inventario.py` — lógica del inventario.
- `sistemas/decisiones.py` — requisitos y efectos de las opciones.
- `sistemas/guardado.py` — guardado/carga en JSON.
- `ui/interfaz_dialogos.py` — visor, máquina de escribir, decisiones e inventario.
- `ui/menu_principal.py` — menú principal.
- `personajes/` — fichas de los personajes.
- `assets/` — fondos y retratos.
- `herramientas/generar_fondos.py` — regenera los fondos atmosféricos.

## Fondos

Los fondos nuevos (`clinica_pasillo`, `clinica_habitacion`, `plaza_munecas`,
`taller_costurera`, `biblioteca`, `torre_relojero`) se generan con Pillow y
sirven como arte provisional editable. Para regenerarlos:

```bash
python herramientas/generar_fondos.py
```
