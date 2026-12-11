# Guion de Omega: La Casa de las Cerraduras.
#
# Cada línea es un diccionario. Tipos:
#   "linea"    (por defecto) texto normal.
#   "eleccion" pregunta con opciones.
#   "etiqueta" marca invisible a la que saltan las opciones.
#   "salto"    salta a una etiqueta sin mostrar nada.
#   "efecto"   aplica un objeto/fractura/bandera sin mostrar texto.
#   "fin"      termina el capítulo (se usa para cerrar cada final).
#
# Campos de una línea normal:
#   "personaje": nombre en la placa ("" = narrador).
#   "texto":     lo que se escribe.
#   "fondo":     cambia el fondo desde esta línea (si el PNG existe).
#   "objeto":    añade un objeto al inventario.
#   "quitar":    elimina un objeto.
#   "fractura":  suma (o resta) puntos de Fractura.
#   "bandera":   marca una decisión para el futuro.
#
# Campos de una opción:
#   "texto", "destino", y los mismos efectos de arriba.
#   "requiere", "requiere_todos", "requiere_alguno".


def n(texto, **extra):
    linea = {"personaje": "", "texto": texto}
    linea.update(extra)
    return linea


def d(personaje, texto, **extra):
    linea = {"personaje": personaje, "texto": texto}
    linea.update(extra)
    return linea


def elegir(texto, opciones, **extra):
    linea = {
        "personaje": "",
        "texto": texto,
        "tipo": "eleccion",
        "opciones": opciones,
    }
    linea.update(extra)
    return linea


def opcion(texto, destino=None, **efectos):
    datos = {"texto": texto}
    if destino:
        datos["destino"] = destino
    datos.update(efectos)
    return datos


def etiqueta(nombre):
    return {"tipo": "etiqueta", "etiqueta": nombre}


def salto(nombre):
    return {"tipo": "salto", "destino": nombre}


def efecto(**datos):
    return {"tipo": "efecto", **datos}


def fin():
    return {"tipo": "fin"}


# ---------------------------------------------------------------------------
# INTRODUCCIÓN
# ---------------------------------------------------------------------------

INTRODUCCION = [
    n(
        "Antes de abrir esta puerta: hay duelo, culpa, fuego y una niña que no quiere ser olvidada.",
        fondo="assets/fondos/clinica.png",
    ),
    n(
        "Hay casas que no se construyen con ladrillos. Se construyen con las cosas que no nos atrevemos a decir."
    ),
    n(
        "Hollowmere ardía la noche en que Mirela Voss cumplió doce años. O quizá fue la noche en que dejó de cumplirlos."
    ),
    n(
        "Tres semanas después, los bomberos la encontraron frente a las ruinas del orfanato: las manos quemadas, la mirada vacía y un llavero apretado contra el pecho."
    ),
    n("No recordaba haberlo tenido. Tampoco recordaba el rostro de su hermana."),
    n(
        "La clínica Saint Aldrich no tiene ventanas. Tiene puertas. Cada una con una cerradura distinta: bronce, hueso, dientes, memoria."
    ),
    d(
        "Doctor Finch",
        "Tu memoria está protegiéndote. A veces, olvidar es la forma más misericordiosa de sobrevivir.",
    ),
    n(
        "Mirela tiene diecinueve años. Lleva tres semanas internada. Y esta noche, la cerradura de su habitación ha empezado a respirar.",
        fondo="assets/fondos/clinica_habitacion.png",
    ),
    n("Una llave cuelga de su cuello. En la placa de metal hay una letra grabada: Ω."),
    n("Al otro lado de la puerta, alguien canta con la voz de una niña."),
    elegir(
        "La llave está fría. La voz de la niña no. ¿Qué haces?",
        [
            opcion(
                "Acercar la llave a la cerradura.",
                destino="intro_abre",
                fractura=5,
                bandera="abrio_sola",
            ),
            opcion(
                "Esconder la llave y llamar a Finch.",
                destino="intro_espera",
                bandera="llamo_finch",
            ),
        ],
    ),
    etiqueta("intro_abre"),
    n(
        "La llave entra sin resistencia. El metal se contrae como una pupila. Al otro lado, la clínica ya no es una clínica."
    ),
    n(
        "Mirela retrocede, pero la puerta se abre sola. Hacia una plaza donde el cielo está cosido con hilo rojo."
    ),
    n("—Llegas tarde —dice una voz de niña."),
    n("Es la voz de Lía."),
    salto("intro_encuentro"),
    etiqueta("intro_espera"),
    n(
        "Finch llega antes de que pueda golpear la puerta. Ve la llave. Por primera vez, su sonrisa se quiebra."
    ),
    d("Doctor Finch", "Entonces todavía no recuerdas lo suficiente."),
    n(
        "Esa noche, la cerradura se abre sola. La llave sigue colgada del cuello de Mirela, pero la puerta ya no está en la pared."
    ),
    n("Al otro lado, una plaza. Una voz. Lía."),
    etiqueta("intro_encuentro"),
    n("Mirela cruza el umbral. La puerta se cierra a su espalda."),
    n("La primera cerradura ya está abierta."),
]


# ---------------------------------------------------------------------------
# CAPÍTULO 1 — LA CERRADURA
# ---------------------------------------------------------------------------

CAP1 = [
    n(
        "Clínica Saint Aldrich. Habitación 12. La lluvia golpea el vidrio como si quisiera entrar.",
        fondo="assets/fondos/clinica.png",
    ),
    n(
        "Mirela se despierta con el sabor metálico de un sueño. En el bolsillo de su bata hay una caja de cerillas húmeda."
    ),
    elegir(
        "Las cerillas huelen a Hollowmere. ¿Qué haces con ellas?",
        [
            opcion(
                "Guardarlas.",
                destino="c1_guardar",
                objeto="cerillas",
                fractura=5,
                bandera="guardo_cerillas",
            ),
            opcion(
                "Dejarlas en la mesita.",
                destino="c1_dejar",
                bandera="dejo_cerillas",
            ),
        ],
    ),
    etiqueta("c1_guardar"),
    n(
        "Mirela las guarda bajo la almohada. El cartón está tibio, como si alguien acabara de sostenerlo."
    ),
    salto("c1_puerta"),
    etiqueta("c1_dejar"),
    n(
        "Las deja en la mesita. Cuando aparta la mano, la caja está del otro lado, junto a la puerta."
    ),
    n("No recuerda haberla movido."),
    salto("c1_puerta"),
    etiqueta("c1_puerta"),
    d(
        "Doctor Finch",
        "Mirela. Despierta. Estás a salvo aquí. Nadie va a obligarte a recordar lo que no quieras.",
        fondo="assets/fondos/clinica_pasillo.png",
    ),
    d("Mirela", "No es un recuerdo, doctor. La cerradura está brillando."),
    d(
        "Doctor Finch",
        "Entonces mírame a mí, no a la puerta. Podemos borrar ese dolor. Dejarlo cerrado para siempre.",
    ),
    n(
        "El llavero en su cuello se calienta. Entre las llaves numeradas, una que no reconoce vibra con un pulso tibio."
    ),
    d("Mirela", "Esta llave no es mía... y aun así siento que la conozco."),
    n("Al otro lado de la puerta, alguien canta. La canción tiene la voz de Lía."),
    elegir(
        "La cerradura respira. La voz de tu hermana te llama por un nombre que Finch dice que ya no usas. ¿Qué haces?",
        [
            opcion(
                "Abrir la puerta.",
                destino="c1_abre",
                fractura=10,
                bandera="abrio_puerta",
            ),
            opcion(
                "Cerrar los ojos y contar hasta diez.",
                destino="c1_cierra",
                fractura=5,
                bandera="contó_hasta_diez",
            ),
        ],
    ),
    etiqueta("c1_abre"),
    n("La llave encaja. El metal gira. La habitación 12 deja de ser una habitación."),
    salto("c1_reverso"),
    etiqueta("c1_cierra"),
    n("Uno. Dos. Tres. Al cuatro, la puerta se abre sola."),
    n("Al diez, Mirela ya está del otro lado."),
    salto("c1_reverso"),
    etiqueta("c1_reverso"),
    n("No hay pasillo. Hay una plaza.", fondo="assets/fondos/plaza_munecas.png"),
    n(
        "El cielo es una sábana cosida con hilo rojo. Las casas se inclinan unas sobre otras como dientes podridos."
    ),
    n(
        "En el centro, docenas de muñecas sin boca están sentadas en bancos, mirando al frente."
    ),
    n("Una de ellas levanta la cabeza."),
    d("Pip", "Llegas tarde."),
    n("La voz es de una niña. La voz es de Lía."),
    n(
        "Mirela cierra la puerta de golpe. Durante horas oye golpes al otro lado.",
        fondo="assets/fondos/clinica_habitacion.png",
    ),
    n("Al amanecer, Finch encuentra la llave sobre su mesa de noche."),
    d("Doctor Finch", "¿Has abierto algo?"),
    d("Mirela", "No."),
    n("El doctor observa la Ω. Por primera vez, su sonrisa se quiebra."),
    d("Doctor Finch", "Entonces todavía no recuerdas lo suficiente."),
]


# ---------------------------------------------------------------------------
# CAPÍTULO 2 — LA PLAZA DE LAS MUÑECAS MUDAS
# ---------------------------------------------------------------------------

CAP2 = [
    n(
        "La siguiente puerta apareció detrás del armario.",
        fondo="assets/fondos/plaza_munecas.png",
    ),
    n("Mirela la abrió porque oyó cantar a Lía."),
    n(
        "La Plaza de las Muñecas Mudas olía a algodón húmedo y ceniza. Las muñecas llevaban vestidos de cumpleaños, todos idénticos al que Lía había usado la noche del incendio. En sus manos sostenían velas apagadas."
    ),
    n(
        "Al fondo de la plaza, una marioneta colgaba de un árbol sin hojas. Tenía la cara pintada de blanco y el cabello de lana amarilla."
    ),
    d("Pip", "Miri."),
    n("Mirela sintió que algo dentro de su pecho se partía."),
    d("Mirela", "¿Lía?"),
    n("La marioneta sonrió con una boca dibujada."),
    d("Pip", "Me prometiste que no abrirías la puerta."),
    n(
        "La plaza cambió. Las muñecas giraron sus cabezas. En sus rostros aparecieron ojos, luego lágrimas de cera. Una mesa surgió de la tierra. Sobre ella había un pastel de chocolate con seis velas."
    ),
    n("Mirela recordó unas manos pequeñas, una risa, el olor de las cerillas."),
    n("Recordó también que había discutido con Lía."),
    d("Lía", "No debiste entrar en mi cuarto."),
    d("Mirela", "Sólo quería mi muñeca."),
    d("Lía", "¡Vete!"),
    n("El recuerdo se interrumpió. Pip inclinó la cabeza."),
    d("Pip", "Puedes decir que no ocurrió."),
    n("Una puerta apareció detrás de Mirela. Sobre ella había dos palabras: NEGAR."),
    elegir(
        "La puerta de NEGAR brilla. Pip espera. La mesa espera. ¿Qué haces?",
        [
            opcion(
                "Negar el recuerdo y atravesar la puerta.",
                destino="c2_niega",
                fractura=20,
                bandera="nego_plaza",
            ),
            opcion(
                "Escuchar a Pip hasta el final.",
                destino="c2_escucha",
                fractura=5,
                objeto="muñeca_lia",
                bandera="escucho_pip",
            ),
            opcion(
                "Arrancarle la muñeca a Pip.",
                destino="c2_arranca",
                fractura=10,
                objeto="muñeca_lia",
                bandera="arranco_muneca",
            ),
        ],
    ),
    etiqueta("c2_niega"),
    n(
        "La plaza se volvió alegre. Las muñecas comenzaron a aplaudir. El cielo se aclaró. Pip bailó sobre sus hilos."
    ),
    n("Mirela atravesó la puerta sin mirar atrás."),
    n(
        "Pero cuando regresó a la clínica, las paredes estaban cubiertas de pequeñas manos ennegrecidas."
    ),
    n("Su medidor de Fractura subió. En algún lugar, Lía dejó de cantar."),
    salto("c2_fin"),
    etiqueta("c2_escucha"),
    d("Pip", "No querías la muñeca. Querías que Lía te mirara a ti."),
    n(
        "Mirela no respondió. La marioneta abrió sus manos de madera. En ellas había una muñeca de trapo con un vestido de cumpleaños."
    ),
    d("Pip", "Tómala. Es lo único que queda de ella que no duele."),
    n("Mirela la guardó. La muñeca pesaba como una niña dormida."),
    salto("c2_fin"),
    etiqueta("c2_arranca"),
    n(
        "Mirela arrancó la muñeca de las manos de Pip. La marioneta se quedó quieta, como si le hubieran cortado los hilos."
    ),
    d("Pip", "Eso también lo hiciste antes."),
    n("La muñeca de trapo tenía el vestido de cumpleaños de Lía. Estaba tibia."),
    salto("c2_fin"),
    etiqueta("c2_fin"),
    n("Cuando Mirela regresó a la clínica, Finch la esperaba con una jeringa."),
    d(
        "Doctor Finch",
        "Puedes dejar de sufrir. Sólo tienes que aceptar que algunas cosas no necesitan ser recordadas.",
    ),
    d("Mirela", "¿Qué sabes de Hollowmere?"),
    d("Doctor Finch", "Yo trabajaba allí."),
    n("El pasillo se inclinó."),
    d("Mirela", "¿Como qué?"),
    n("Finch guardó la jeringa."),
    d("Doctor Finch", "Como alguien que intentaba cerrar puertas."),
]


# ---------------------------------------------------------------------------
# CAPÍTULO 3 — LA COSTURERA
# ---------------------------------------------------------------------------

CAP3 = [
    n(
        "En el Reverso, la Costurera vivía en un taller formado por habitaciones cosidas entre sí.",
        fondo="assets/fondos/taller_costurera.png",
    ),
    n(
        "Tenía dedos largos, cubiertos de alfileres, y un velo que ocultaba su rostro."
    ),
    d(
        "La Costurera",
        "Todo recuerdo tiene un agujero. Si quieres cruzarlo, tendrás que pagar.",
    ),
    d("Mirela", "¿Con qué?"),
    d("La Costurera", "Con otro recuerdo."),
    n(
        "La Costurera extendió la mano. En su palma había una aguja negra y un carrete de hilo rojo."
    ),
    elegir(
        "La Costurera espera. ¿Qué recuerdo le entregas?",
        [
            opcion(
                "La voz de tu madre.",
                destino="c3_voz",
                requiere="voz_madre",
                quitar="voz_madre",
                objeto="hilo_rojo",
                fractura=5,
                bandera="pago_voz",
            ),
            opcion(
                "La risa de Lía.",
                destino="c3_risa",
                objeto="hilo_rojo",
                fractura=10,
                bandera="pago_risa",
            ),
            opcion(
                "No pagar nada.",
                destino="c3_nada",
                fractura=20,
                bandera="no_pago",
            ),
        ],
    ),
    etiqueta("c3_voz"),
    n(
        "Mirela le entregó la voz de su madre. No la había visto en años, pero recordaba cómo pronunciaba su nombre."
    ),
    n("Cuando el recuerdo salió de su garganta, el silencio tuvo forma de mujer."),
    n("La Costurera lo cosió en una grieta del aire y le tendió el hilo rojo."),
    salto("c3_lore"),
    etiqueta("c3_risa"),
    n(
        "Mirela le entregó la risa de Lía. Era pequeña, brillante, y sonaba como una cuchara contra un vaso."
    ),
    n(
        "La Costurera la guardó en un dedal. Por un instante, el taller entero se quedó sin eco."
    ),
    n("Luego le tendió el hilo rojo."),
    salto("c3_lore"),
    etiqueta("c3_nada"),
    n("—No —dijo Mirela—. No voy a pagar con lo que me queda de ella."),
    n(
        "La Costurera no se enfadó. Eso fue lo peor. Le cosió una sombra a los tobillos y la dejó pasar."
    ),
    d("La Costurera", "Entonces camina con lo que no has querido mirar."),
    salto("c3_lore"),
    etiqueta("c3_lore"),
    d(
        "La Costurera",
        "Finch está congelando la noche del incendio. El Relojero Sin Rostro le da cuerda al Reverso. Mientras el reloj no avance, nadie tendrá que llegar al final.",
    ),
    d("Mirela", "¿Quién es el Relojero?"),
    n("La Costurera señaló una torre al otro lado de la ciudad."),
    d("La Costurera", "Alguien que teme lo mismo que tú."),
    n("Antes de irse, Mirela oyó un hilo tensarse detrás de ella."),
    n(
        "En la pared, la Costurera había cosido una puerta nueva. Sobre ella, con hilo rojo, estaba escrito su nombre."
    ),
]


# ---------------------------------------------------------------------------
# CAPÍTULO 4 — LA BIBLIOTECA QUE SE QUEMA SOLA
# ---------------------------------------------------------------------------

CAP4 = [
    n(
        "La Biblioteca Que Se Quema Sola estaba llena de libros húmedos. Cada volumen ardía sin consumirse.",
        fondo="assets/fondos/biblioteca.png",
    ),
    n(
        "Sobre un atril, un cuchillo negro esperaba. La hoja no reflejaba la luz; la bebía."
    ),
    efecto(objeto="cuchillo_sombras"),
    n("Mirela tomó un libro con su nombre."),
    n(
        "Las páginas mostraban a Finch en Hollowmere, años atrás, enseñando a los niños a clasificar recuerdos. Les hablaba de puertas interiores, de culpas encerradas, de cómo una mente podía convertirse en una casa."
    ),
    n("En la última página, Mirela se vio a sí misma."),
    n(
        "Tenía doce años. Lía estaba atrapada en una habitación del orfanato. El humo entraba por debajo de la puerta. Mirela golpeaba el pomo, llorando. Finch corría por el pasillo."
    ),
    d("Doctor Finch", "¡La llave! ¡Mirela, usa la llave!"),
    n(
        "Ella la tenía. Pero Lía había cerrado la puerta desde dentro, asustada por una discusión. En la mano de Mirela ardía una cerilla."
    ),
    elegir(
        "La página te quema los dedos. ¿Qué haces?",
        [
            opcion(
                "Leer hasta el final.",
                destino="c4_lee",
                fractura=10,
                bandera="leyo_verdad",
            ),
            opcion(
                "Cerrar el libro.",
                destino="c4_cierra",
                fractura=15,
                bandera="cerro_libro",
            ),
            opcion(
                "Quemar la página con las cerillas.",
                destino="c4_quema",
                requiere="cerillas",
                fractura=5,
                objeto="ceniza_lia",
                bandera="quemo_pagina",
            ),
        ],
    ),
    etiqueta("c4_lee"),
    n("Mirela leyó. Y el recuerdo se quebró."),
    d("Mirela", "No..."),
    salto("c4_sombras"),
    etiqueta("c4_cierra"),
    n("Mirela cerró el libro. Las páginas siguieron ardiendo entre sus manos."),
    n("El recuerdo no necesitaba que lo leyera. Ya estaba dentro de ella."),
    salto("c4_sombras"),
    etiqueta("c4_quema"),
    n(
        "La cerilla encendió la página. El fuego fue blanco, frío, y no consumió el papel: consumió la mentira."
    ),
    n(
        "Cuando las llamas se apagaron, quedó un puñado de ceniza tibia en la palma de Mirela."
    ),
    n("La ceniza tenía la forma de una niña pequeña."),
    salto("c4_sombras"),
    etiqueta("c4_sombras"),
    n("La biblioteca rugió."),
    n(
        "Los libros se abrieron y de sus páginas salieron figuras hechas de humo: sus miedos, sus negaciones, sus frases incompletas."
    ),
    n(
        "Mirela sacó el cuchillo negro. La hoja no cortaba carne. Cortaba sombras."
    ),
    n("Cada golpe separaba una mentira de su cuerpo."),
    n("No fue mi culpa. Corte."),
    n("Finch podía salvarla. Corte."),
    n("Lía nunca tuvo miedo de mí. Corte."),
    n("La última sombra era una niña con una cerilla."),
    n("Mirela bajó el cuchillo."),
    d("Mirela", "Yo encendí el fuego."),
    n("La criatura se deshizo en ceniza."),
    n(
        "La aguja de su muñeca se elevó hasta el límite. La clínica apareció sobre la biblioteca: camas entre los estantes, enfermeros sin ojos, luces fluorescentes palpitando como corazones."
    ),
    n("El Reverso y el mundo real comenzaron a mezclarse."),
    n("Entonces sonó un reloj."),
]


# ---------------------------------------------------------------------------
# CAPÍTULO 5 — EL RELOJERO SIN ROSTRO
# ---------------------------------------------------------------------------

CAP5 = [
    n(
        "El Relojero Sin Rostro esperaba en la torre.",
        fondo="assets/fondos/torre_relojero.png",
    ),
    n(
        "Llevaba un traje negro y una máscara lisa donde debería haber estado su cara. En su pecho había una esfera de reloj, detenida a las 23:59."
    ),
    d("El Relojero Sin Rostro", "Sólo falta un minuto."),
    d("Mirela", "¿Para qué?"),
    d("El Relojero Sin Rostro", "Para que el incendio termine."),
    n("Le ofreció una llave blanca."),
    d(
        "El Relojero Sin Rostro",
        "Finch puede borrarlo todo. El dolor. La culpa. Tu hermana. El fuego. Podrás dormir.",
    ),
    n("Mirela miró a Pip, que estaba sentado sobre una viga."),
    d("Mirela", "¿Tú eres Lía?"),
    n("La marioneta tardó en responder."),
    d("Pip", "Soy lo que recuerdas de ella."),
    d("Mirela", "Entonces no eres ella."),
    n(
        "Los hilos de Pip se tensaron. Por un instante, su rostro de madera se abrió y mostró una boca llena de dientes."
    ),
    d("Pip", "Si te vas, me dejas sola."),
    n("Mirela lloró, pero no retrocedió."),
    d("Mirela", "Ya estabas sola. Yo sólo tardé en entenderlo."),
    n(
        "El Relojero levantó una mano. La torre entera comenzó a girar. La noche del incendio reapareció alrededor de Mirela: las llamas, los gritos, el humo, Lía al otro lado de la puerta."
    ),
    n("Esta vez, Mirela vio todo."),
    n(
        "Había encendido la cerilla para asustarla. Sólo quería recuperar su muñeca. El fuego alcanzó las cortinas. Cuando Lía empezó a gritar, Mirela intentó abrir la puerta, pero la llave cayó entre las tablas. Finch llegó, la encontró y trató de sacarla."
    ),
    n("Mirela pudo haberle entregado la llave."),
    n("No lo hizo."),
    n("Creyó que Finch la castigaría. Creyó que el incendio desaparecería si corría."),
    n("Corrió. Y el incendio se quedó con todo lo que ella dejó atrás."),
    n("El Relojero extendió la llave blanca. En la otra mano sostenía el reloj detenido."),
    elegir(
        "El reloj late en su pecho. Tú puedes decidir qué se rompe primero. ¿Qué haces?",
        [
            opcion(
                "Arrancarle el reloj detenido.",
                destino="c5_reloj",
                objeto="reloj_detenido",
                fractura=10,
                bandera="tomo_reloj",
            ),
            opcion(
                "No tocarlo. Escuchar la verdad.",
                destino="c5_verdad",
                bandera="escucha_verdad",
            ),
        ],
    ),
    etiqueta("c5_reloj"),
    n(
        "Mirela arrancó el reloj del pecho del Relojero. La máscara lisa se agrietó, pero no apareció ningún rostro."
    ),
    n("En sus manos, las manecillas temblaron. Siguieron marcando las 23:59."),
    salto("c5_decision"),
    etiqueta("c5_verdad"),
    n(
        "Mirela dejó el reloj en su sitio. El Relojero inclinó la cabeza, como si respetara una puerta que acababa de cerrarse."
    ),
    salto("c5_decision"),
    etiqueta("c5_decision"),
    n(
        "La torre se abrió en dos. Al fondo, una puerta negra esperaba. Detrás de ella, Lía seguía gritando."
    ),
    n("Finch apareció en la escalera, sin jeringa, sin sonrisa."),
    d("Doctor Finch", "Mirela. Todavía puedes elegir no recordar."),
    n(
        "El Relojero le ofreció la llave blanca. Pip le ofreció la muñeca. La puerta negra no ofrecía nada."
    ),
    elegir(
        "¿Cómo termina la noche del incendio?",
        [
            opcion(
                "Aceptar la llave blanca de Finch.",
                destino="final_dormir",
                objeto="llave_blanca",
                fractura=15,
                bandera="final_dormir",
            ),
            opcion(
                "Dejar que el reloj avance.",
                destino="final_ceniza",
                fractura=10,
                bandera="final_ceniza",
            ),
            opcion(
                "Abrir la puerta con la llave Ω y decir la verdad.",
                destino="final_puerta",
                fractura=0,
                bandera="final_puerta",
            ),
            opcion(
                "Coser la puerta con el hilo rojo y devolverle a Lía lo que queda de ella.",
                destino="final_verdadero",
                requiere_todos=["hilo_rojo"],
                requiere_alguno=["muñeca_lia", "ceniza_lia"],
                fractura=-10,
                bandera="final_verdadero",
            ),
            opcion(
                "Romper el reloj detenido.",
                destino="final_relojera",
                requiere="reloj_detenido",
                fractura=10,
                bandera="final_relojera",
            ),
        ],
    ),
    etiqueta("final_dormir"),
    n("Mirela aceptó la llave blanca."),
    n("El dolor se fue primero. Luego la culpa. Luego el rostro de Lía."),
    n(
        "Finch la encontró dormida en la habitación 12, con una sonrisa tranquila y un llavero sin llave entre las manos."
    ),
    n("La clínica celebró su recuperación. Nadie volvió a mencionar Hollowmere."),
    n(
        "A veces, en sueños, Mirela oye una puerta respirar. Pero ya no sabe qué hay detrás."
    ),
    n("— FIN: EL SUEÑO SIN PUERTAS —"),
    fin(),
    etiqueta("final_ceniza"),
    n("Mirela dejó que el reloj avanzara."),
    n(
        "El minuto 23:59 se rompió como un vaso. El incendio terminó. Las llamas se apagaron sobre las ruinas de Hollowmere, tres semanas tarde."
    ),
    n("Lía dejó de gritar."),
    n(
        "Mirela despertó en la clínica, sola, con la llave Ω fundida en la palma de la mano."
    ),
    n(
        "No había Reverso. No había marioneta. Sólo una habitación blanca y el olor a humo que nunca se iría."
    ),
    n("— FIN: CENIZA —"),
    fin(),
    etiqueta("final_puerta"),
    n("Mirela introdujo la llave Ω en la puerta negra."),
    n(
        "—Yo encendí la cerilla —dijo—. Yo cerré la puerta. Yo no te entregué la llave."
    ),
    n("La puerta se abrió."),
    n(
        "Al otro lado no había una niña. Había una habitación vacía, un vestido de cumpleaños y una muñeca sin boca."
    ),
    n(
        "Mirela entró. Se sentó en el suelo y lloró todo lo que Finch había intentado borrar."
    ),
    n(
        "Cuando salió, el Reverso empezaba a deshacerse. Las muñecas cerraban los ojos. Pip ya no estaba."
    ),
    n(
        "En el mundo real, Mirela despertó con la llave en el cuello y el nombre de Lía en la boca."
    ),
    n("No estaba curada. Estaba despierta."),
    n("— FIN: LA PUERTA ABIERTA —"),
    fin(),
    etiqueta("final_verdadero"),
    n("Mirela cosió la puerta con el hilo rojo y puso en el umbral lo que quedaba de Lía."),
    n(
        "—Lía —dijo—. No vengo a pedirte que me perdones. Vengo a devolverte lo que te quité."
    ),
    n("La figura en el umbral abrió los ojos."),
    n(
        "Las paredes del Reverso se descosieron. Las muñecas mudas se levantaron de los bancos, una por una, y caminaron hacia la puerta. Cada una llevaba el rostro de un niño que Finch había encerrado en su propia memoria."
    ),
    n("Pip fue la última."),
    d("Pip", "¿Ahora sí te vas?"),
    d("Mirela", "No. Ahora me quedo hasta que todos puedan irse."),
    n(
        "El hilo rojo se tensó. La torre cayó. El cielo cosido se abrió en una herida de luz."
    ),
    n(
        "Cuando Mirela despertó, la clínica ardía. Pero no era Hollowmere: era Saint Aldrich, y las puertas se abrían solas."
    ),
    n(
        "Finch estaba de rodillas en el pasillo, rodeado de expedientes. En cada uno había un nombre de niño y una cerradura dibujada."
    ),
    n(
        "Mirela salió a la calle con la muñeca en los brazos. El mundo era grande, ruidoso y estaba lleno de puertas."
    ),
    n("Esta vez, no cerró ninguna."),
    n("— FIN VERDADERO: LA CASA DE LAS CERRADURAS —"),
    fin(),
    etiqueta("final_relojera"),
    n("Mirela rompió el reloj detenido."),
    n(
        "El tiempo entró en la torre como una inundación. Los engranajes se detuvieron. Las manecillas cayeron."
    ),
    n("El Relojero se deshizo. Bajo la máscara no había un rostro, sino una cerradura."),
    n(
        "Mirela comprendió, demasiado tarde, que alguien tenía que darle cuerda al Reverso."
    ),
    n(
        "Se sentó en el trono de la torre. El reloj volvió a latir en su pecho, marcando las 23:59."
    ),
    n("Pip se sentó a sus pies."),
    d("Pip", "¿Y ahora?"),
    d("Mirela", "Ahora esperamos a que alguien abra la puerta."),
    n(
        "En la clínica, Finch anotó en un expediente nuevo: «Paciente 13. No recuerda su nombre. Teme las cerraduras»."
    ),
    n("— FIN: LA NUEVA CERRADURA —"),
    fin(),
]
