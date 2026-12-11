"""Genera fondos atmosféricos para Omega.

Los PNG resultantes son marcadores de posición editables: están pensados para
dar ambiente (perspectiva, niebla, siluetas, grano) sin depender de arte externo.
Ejecutar desde la raíz del proyecto:

    python herramientas/generar_fondos.py
"""

from pathlib import Path
import math
import random

from PIL import Image, ImageDraw, ImageFilter

ANCHO, ALTO = 1600, 1000
DESTINO = Path(__file__).resolve().parent.parent / "assets" / "fondos"


def gradiente(arriba, abajo):
    img = Image.new("RGB", (1, ALTO))
    for y in range(ALTO):
        t = y / max(1, ALTO - 1)
        color = tuple(int(arriba[i] * (1 - t) + abajo[i] * t) for i in range(3))
        img.putpixel((0, y), color)
    return img.resize((ANCHO, ALTO))


def ruido(img, fuerza=18):
    capa = Image.effect_noise((ANCHO, ALTO), fuerza).convert("RGB")
    return Image.blend(img, capa, 0.06)


def vineta(img, fuerza=1.0):
    mascara = Image.new("L", (ANCHO, ALTO), 0)
    d = ImageDraw.Draw(mascara)
    d.ellipse(
        (-ANCHO * 0.22, -ALTO * 0.25, ANCHO * 1.22, ALTO * 1.25),
        fill=255,
    )
    mascara = mascara.filter(ImageFilter.GaussianBlur(190))
    negro = Image.new("RGB", (ANCHO, ALTO), (4, 2, 7))
    if fuerza < 1.0:
        img = Image.blend(img, negro, 1.0 - fuerza)
    return Image.composite(img, negro, mascara)


def niebla(img, color, nubes, alpha=0.22, blur=70):
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for x, y, rx, ry in nubes:
        d.ellipse(
            (x - rx, y - ry, x + rx, y + ry),
            fill=color + (int(255 * alpha),),
        )
    capa = capa.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")


def brillo(img, puntos, color, alpha=0.55, blur=45):
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for x, y, r in puntos:
        d.ellipse((x - r, y - r, x + r, y + r), fill=color + (int(255 * alpha),))
    capa = capa.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")


def lineas_rasgadas(img, color=(150, 130, 170), cantidad=50, alpha=30):
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(cantidad):
        x1 = random.randint(0, ANCHO)
        y1 = random.randint(0, ALTO)
        x2 = x1 + random.randint(-120, 120)
        y2 = y1 + random.randint(-40, 40)
        d.line((x1, y1, x2, y2), fill=color + (alpha,), width=random.randint(1, 2))
    return Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")


def casa(d, x, base, ancho, alto, inclinacion=0.0, color=(8, 5, 12)):
    techo_x = x + inclinacion * alto
    d.polygon(
        [
            (x, base),
            (x, base - alto),
            (techo_x, base - alto - ancho * 0.35),
            (x + ancho, base - alto),
            (x + ancho, base),
        ],
        fill=color,
    )
    d.line((x, base, x, base - alto), fill=(28, 18, 34), width=3)


def muneca(d, x, y, escala=1.0, color=(10, 6, 14)):
    cabeza = 16 * escala
    d.ellipse((x - cabeza, y - 3.4 * cabeza, x + cabeza, y - 1.2 * cabeza), fill=color)
    d.polygon(
        [
            (x - 2.7 * cabeza, y),
            (x + 2.7 * cabeza, y),
            (x + 1.7 * cabeza, y + 3.6 * cabeza),
            (x - 1.7 * cabeza, y + 3.6 * cabeza),
        ],
        fill=color,
    )


def marioneta(d, x, y, escala=1.0, color=(8, 5, 12)):
    muneca(d, x, y, escala, color)
    d.line((x, y - 4.2 * 16 * escala, x, y - 7.0 * 16 * escala), fill=(52, 38, 60), width=2)
    d.line((x - 28 * escala, y - 7.0 * 16 * escala, x + 28 * escala, y - 7.0 * 16 * escala), fill=(52, 38, 60), width=2)


def engranaje(d, cx, cy, radio, dientes=16, color=(20, 28, 24)):
    puntos = []
    for i in range(dientes * 2):
        angulo = math.tau * i / (dientes * 2)
        r = radio * (1.14 if i % 2 == 0 else 0.96)
        puntos.append((cx + math.cos(angulo) * r, cy + math.sin(angulo) * r))
    d.polygon(puntos, fill=color, outline=(44, 56, 46))
    d.ellipse(
        (cx - radio * 0.34, cy - radio * 0.34, cx + radio * 0.34, cy + radio * 0.34),
        fill=(8, 10, 9),
        outline=(44, 56, 46),
        width=3,
    )


def clinica_pasillo():
    random.seed(7)
    img = gradiente((10, 20, 24), (2, 4, 7))
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)

    vx, vy = ANCHO * 0.52, ALTO * 0.44
    # Perspectiva del pasillo.
    for x in (-100, 0, ANCHO - 200, ANCHO + 100):
        d.line((x, ALTO + 60, vx, vy), fill=(42, 58, 58, 180), width=4)
    for y in (0, 90, ALTO // 2, ALTO - 20):
        d.line((0, y, vx, vy), fill=(34, 46, 48, 150), width=2)
        d.line((ANCHO, y, vx, vy), fill=(34, 46, 48, 150), width=2)

    # Puertas que se encogen hacia el fondo.
    for i, escala in enumerate((1.0, 0.72, 0.52, 0.37, 0.26)):
        alto = 380 * escala
        ancho = 120 * escala
        y = ALTO * 0.56 - alto * 0.42
        x_izq = 30 + i * 150
        x_der = ANCHO - 30 - i * 150 - ancho
        for x in (x_izq, x_der):
            d.rectangle((x, y, x + ancho, y + alto), fill=(8, 14, 16, 230), outline=(52, 72, 70, 180), width=2)
            d.rectangle(
                (x + ancho * 0.62, y + alto * 0.48, x + ancho * 0.70, y + alto * 0.55),
                fill=(120, 100, 60, 210),
            )

    # Luces fluorescentes del techo.
    for i, escala in enumerate((1.0, 0.76, 0.56, 0.40)):
        y = 70 + i * 58
        ancho = 250 * escala
        x = vx - ancho / 2
        d.rectangle((x, y, x + ancho, y + 12 * escala), fill=(180, 220, 210, 110))

    img = Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")
    img = brillo(img, [(ANCHO * 0.52, ALTO * 0.30, 220)], (130, 200, 190), 0.25, 90)
    img = niebla(
        img,
        (90, 130, 125),
        [
            (ANCHO * 0.48, ALTO * 0.72, 700, 130),
            (ANCHO * 0.58, ALTO * 0.85, 500, 100),
        ],
        0.18,
        90,
    )
    img = lineas_rasgadas(img, (130, 180, 170), 60, 22)
    return vineta(ruido(img, 16), 0.92)


def clinica_habitacion():
    random.seed(11)
    img = gradiente((18, 14, 30), (4, 3, 8))
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)

    # Ventana con lluvia.
    vx1, vy1, vx2, vy2 = ANCHO * 0.16, ALTO * 0.16, ANCHO * 0.50, ALTO * 0.58
    d.rectangle((vx1, vy1, vx2, vy2), fill=(22, 30, 44, 255), outline=(62, 76, 92, 220), width=4)
    d.line(((vx1 + vx2) / 2, vy1, (vx1 + vx2) / 2, vy2), fill=(48, 62, 78, 220), width=3)
    d.line((vx1, (vy1 + vy2) / 2, vx2, (vy1 + vy2) / 2), fill=(48, 62, 78, 220), width=3)
    for _ in range(70):
        x = random.uniform(vx1 + 5, vx2 - 5)
        y = random.uniform(vy1 + 5, vy2 - 50)
        largo = random.uniform(18, 70)
        d.line((x, y, x - 4, y + largo), fill=(110, 140, 170, 110), width=1)

    # Cama.
    bx1, by1 = ANCHO * 0.52, ALTO * 0.62
    d.rectangle((bx1, by1, bx1 + 520, by1 + 220), fill=(10, 8, 16, 255), outline=(46, 36, 58), width=3)
    d.rectangle((bx1 + 30, by1 - 70, bx1 + 250, by1 + 10), fill=(30, 24, 42, 255), outline=(58, 46, 72), width=2)
    d.rectangle((bx1 + 300, by1 + 40, bx1 + 500, by1 + 150), fill=(24, 18, 34, 255), outline=(52, 40, 66), width=2)

    # Puerta con ranura.
    dx1, dy1 = ANCHO * 0.78, ALTO * 0.22
    d.rectangle((dx1, dy1, dx1 + 260, dy1 + 520), fill=(8, 6, 12, 255), outline=(54, 42, 64), width=3)
    d.rectangle((dx1 + 118, dy1 + 220, dx1 + 142, dy1 + 300), fill=(120, 96, 54, 220))
    d.ellipse((dx1 + 190, dy1 + 330, dx1 + 210, dy1 + 350), fill=(120, 96, 54, 200))

    # Suero.
    d.line((ANCHO * 0.63, ALTO * 0.16, ANCHO * 0.63, ALTO * 0.62), fill=(80, 90, 96, 220), width=4)
    d.rectangle((ANCHO * 0.615, ALTO * 0.10, ANCHO * 0.655, ALTO * 0.24), fill=(70, 100, 100, 160), outline=(120, 150, 150, 180), width=2)

    img = Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")
    img = brillo(img, [(ANCHO * 0.33, ALTO * 0.36, 260)], (95, 125, 160), 0.22, 100)
    img = niebla(
        img,
        (70, 70, 105),
        [(ANCHO * 0.4, ALTO * 0.82, 750, 140), (ANCHO * 0.7, ALTO * 0.9, 450, 100)],
        0.16,
        100,
    )
    img = lineas_rasgadas(img, (120, 105, 145), 45, 24)
    return vineta(ruido(img, 16), 0.9)


def plaza_munecas():
    random.seed(23)
    img = gradiente((34, 8, 20), (6, 3, 9))
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)

    # Cielo cosido con hilo rojo.
    for i in range(12):
        puntos = []
        base_y = 40 + i * 25
        for x in range(-50, ANCHO + 60, 25):
            y = base_y + math.sin(x / 95 + i) * 14 + math.sin(x / 37 + i * 2) * 5
            puntos.append((x, y))
        d.line(puntos, fill=(150, 20, 45, 120), width=2)

    # Casas torcidas alrededor de la plaza.
    for x, ancho, alto, incl in [
        (30, 230, 430, 0.25),
        (230, 210, 360, -0.2),
        (1280, 260, 470, -0.3),
        (1160, 230, 370, 0.18),
        (500, 160, 250, 0.12),
        (960, 190, 290, -0.16),
    ]:
        casa(d, x, ALTO * 0.68, ancho, alto, incl, (10, 5, 12, 245))

    # Suelo y bancos.
    d.rectangle((0, ALTO * 0.68, ANCHO, ALTO), fill=(9, 5, 11, 255))
    for fila, (y, escala) in enumerate([(0.70, 1.0), (0.80, 1.25), (0.91, 1.55)]):
        for x in range(80, ANCHO, 190):
            d.rectangle((x, ALTO * y, x + 150 * escala, ALTO * y + 18 * escala), fill=(15, 9, 18, 255), outline=(46, 30, 45), width=2)
            muneca(d, x + 35 * escala, ALTO * y - 12 * escala, 0.72 * escala)

    # Árbol sin hojas y marioneta.
    tx = ANCHO * 0.50
    d.line((tx, ALTO * 0.62, tx, ALTO * 0.25), fill=(24, 14, 22, 255), width=18)
    for dx, dy in [(-100, -90), (90, -120), (-60, -180), (130, -50), (-150, -30)]:
        d.line((tx, ALTO * 0.34, tx + dx, ALTO * 0.34 + dy), fill=(24, 14, 22, 255), width=8)
    marioneta(d, tx + 20, ALTO * 0.38, 1.15, (12, 7, 14))

    img = Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")
    img = brillo(img, [(ANCHO * 0.5, ALTO * 0.16, 500)], (140, 25, 55), 0.20, 100)
    img = niebla(
        img,
        (110, 45, 75),
        [
            (ANCHO * 0.35, ALTO * 0.74, 650, 140),
            (ANCHO * 0.68, ALTO * 0.88, 600, 120),
        ],
        0.20,
        90,
    )
    img = lineas_rasgadas(img, (160, 70, 100), 60, 28)
    return vineta(ruido(img, 20), 0.86)


def taller_costurera():
    random.seed(41)
    img = gradiente((24, 12, 18), (5, 3, 7))
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)

    # Paredes cosidas: costuras verticales y parches de tela.
    for x in range(80, ANCHO, 190):
        d.line((x, 0, x + random.randint(-20, 20), ALTO), fill=(58, 38, 46, 150), width=2)
    for _ in range(22):
        x = random.randint(0, ANCHO)
        y = random.randint(0, ALTO)
        w = random.randint(80, 240)
        h = random.randint(60, 180)
        d.rectangle((x, y, x + w, y + h), fill=(18, 10, 16, 80), outline=(62, 40, 48, 90), width=1)

    # Hilos colgantes.
    for _ in range(60):
        x = random.randint(0, ANCHO)
        y = random.randint(0, int(ALTO * 0.55))
        largo = random.randint(120, 520)
        d.line((x, y, x, y + largo), fill=(120, 30, 55, 90), width=1)

    # Maniquíes.
    for x, escala in [(280, 1.1), (1260, 1.3), (980, 0.8)]:
        y = ALTO * 0.66
        d.ellipse((x - 28 * escala, y - 330 * escala, x + 28 * escala, y - 260 * escala), fill=(10, 6, 10, 245))
        d.polygon(
            [
                (x - 90 * escala, y),
                (x + 90 * escala, y),
                (x + 55 * escala, y - 240 * escala),
                (x - 55 * escala, y - 240 * escala),
            ],
            fill=(9, 5, 9, 245),
        )
        d.line((x, y - 240 * escala, x, y), fill=(56, 34, 42, 160), width=2)

    # Mesa de costura.
    d.rectangle((ANCHO * 0.36, ALTO * 0.72, ANCHO * 0.64, ALTO * 0.76), fill=(20, 12, 16, 255), outline=(66, 42, 48), width=3)
    d.rectangle((ANCHO * 0.37, ALTO * 0.76, ANCHO * 0.39, ALTO * 0.94), fill=(14, 8, 12, 255))
    d.rectangle((ANCHO * 0.61, ALTO * 0.76, ANCHO * 0.63, ALTO * 0.94), fill=(14, 8, 12, 255))
    d.ellipse((ANCHO * 0.47, ALTO * 0.68, ANCHO * 0.53, ALTO * 0.73), fill=(30, 18, 24, 255), outline=(100, 58, 64), width=2)

    img = Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")
    img = brillo(img, [(ANCHO * 0.5, ALTO * 0.62, 380)], (140, 55, 70), 0.18, 100)
    img = niebla(
        img,
        (90, 45, 55),
        [(ANCHO * 0.5, ALTO * 0.82, 800, 130)],
        0.18,
        90,
    )
    img = lineas_rasgadas(img, (150, 85, 100), 70, 24)
    return vineta(ruido(img, 18), 0.88)


def biblioteca():
    random.seed(59)
    img = gradiente((28, 14, 8), (5, 3, 5))
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)

    # Estanterías laterales.
    for lado in (0, 1):
        base_x = 20 if lado == 0 else ANCHO - 420
        for estante in range(6):
            y = 80 + estante * 135
            d.rectangle((base_x, y, base_x + 400, y + 120), fill=(12, 7, 6, 230), outline=(60, 36, 20, 180), width=2)
            x = base_x + 16
            while x < base_x + 385:
                ancho = random.randint(12, 30)
                alto = random.randint(70, 108)
                color = random.choice([(48, 22, 16), (60, 30, 14), (36, 20, 22), (72, 40, 20)])
                d.rectangle((x, y + 120 - alto, x + ancho, y + 118), fill=color + (235,))
                x += ancho + 5

    # Pasillo central y atril.
    d.rectangle((ANCHO * 0.31, ALTO * 0.08, ANCHO * 0.69, ALTO * 0.72), fill=(11, 6, 5, 150))
    d.polygon(
        [
            (ANCHO * 0.44, ALTO * 0.72),
            (ANCHO * 0.56, ALTO * 0.72),
            (ANCHO * 0.64, ALTO),
            (ANCHO * 0.36, ALTO),
        ],
        fill=(9, 5, 6, 255),
    )
    d.polygon(
        [
            (ANCHO * 0.45, ALTO * 0.64),
            (ANCHO * 0.55, ALTO * 0.64),
            (ANCHO * 0.57, ALTO * 0.72),
            (ANCHO * 0.43, ALTO * 0.72),
        ],
        fill=(20, 11, 9, 255),
        outline=(80, 48, 26),
    )

    # Libros que arden sin consumirse.
    for _ in range(26):
        x = random.randint(460, ANCHO - 460)
        y = random.randint(90, ALTO - 280)
        w = random.randint(26, 58)
        h = random.randint(36, 74)
        d.rectangle((x, y, x + w, y + h), fill=random.choice([(80, 32, 12), (60, 20, 10), (90, 48, 18)]) + (235,))

    # Arcos al fondo.
    for i, x in enumerate((ANCHO * 0.38, ANCHO * 0.62)):
        d.arc((x - 170, ALTO * 0.12, x + 170, ALTO * 0.55), 180, 360, fill=(70, 44, 24, 160), width=4)

    img = Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")
    puntos = []
    for _ in range(18):
        puntos.append((random.randint(460, ANCHO - 460), random.randint(90, ALTO - 280), random.randint(50, 110)))
    img = brillo(img, puntos, (210, 95, 30), 0.22, 50)
    img = niebla(
        img,
        (130, 60, 25),
        [(ANCHO * 0.5, ALTO * 0.78, 850, 150)],
        0.2,
        100,
    )
    img = lineas_rasgadas(img, (170, 100, 50), 50, 20)
    return vineta(ruido(img, 18), 0.9)


def torre_relojero():
    random.seed(73)
    img = gradiente((8, 18, 16), (3, 4, 5))
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)

    # Engranajes de fondo.
    for cx, cy, r, dientes in [
        (260, 700, 180, 18),
        (1380, 230, 220, 20),
        (1200, 760, 140, 16),
        (420, 210, 110, 14),
    ]:
        engranaje(d, cx, cy, r, dientes)

    # Esfera del reloj.
    cx, cy, radio = ANCHO * 0.52, ALTO * 0.40, 260
    d.ellipse((cx - radio, cy - radio, cx + radio, cy + radio), fill=(7, 10, 9, 255), outline=(98, 82, 48), width=8)
    d.ellipse((cx - radio * 0.91, cy - radio * 0.91, cx + radio * 0.91, cy + radio * 0.91), outline=(52, 46, 30), width=3)

    # Marcas horarias.
    for i in range(60):
        angulo = math.tau * i / 60 - math.pi / 2
        r1 = radio * (0.82 if i % 5 == 0 else 0.88)
        r2 = radio * 0.95
        d.line(
            (cx + math.cos(angulo) * r1, cy + math.sin(angulo) * r1, cx + math.cos(angulo) * r2, cy + math.sin(angulo) * r2),
            fill=(120, 100, 58, 220),
            width=3 if i % 5 == 0 else 1,
        )

    # Manecillas: 23:59.
    d.line((cx, cy, cx - 18, cy - 170), fill=(160, 130, 70, 255), width=8)
    d.line((cx, cy, cx + 150, cy - 40), fill=(180, 150, 88, 255), width=5)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(120, 96, 52, 255))

    # Escalinata / arcos.
    for i in range(7):
        y = ALTO * 0.72 + i * 34
        d.line((ANCHO * 0.18 + i * 20, y, ANCHO * 0.82 - i * 20, y), fill=(30, 44, 36, 180), width=4)

    img = Image.alpha_composite(img.convert("RGBA"), capa).convert("RGB")
    img = brillo(img, [(cx, cy, 340)], (75, 140, 105), 0.20, 90)
    img = niebla(
        img,
        (55, 105, 82),
        [(ANCHO * 0.5, ALTO * 0.88, 850, 130)],
        0.18,
        100,
    )
    img = lineas_rasgadas(img, (90, 130, 100), 55, 22)
    return vineta(ruido(img, 18), 0.86)


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    escenas = {
        "clinica_pasillo.png": clinica_pasillo,
        "clinica_habitacion.png": clinica_habitacion,
        "plaza_munecas.png": plaza_munecas,
        "taller_costurera.png": taller_costurera,
        "biblioteca.png": biblioteca,
        "torre_relojero.png": torre_relojero,
    }
    for nombre, funcion in escenas.items():
        print(f"generando {nombre}...")
        imagen = funcion()
        imagen.save(DESTINO / nombre, format="PNG", optimize=True)
    print(f"{len(escenas)} fondos guardados en {DESTINO}")


if __name__ == "__main__":
    main()
