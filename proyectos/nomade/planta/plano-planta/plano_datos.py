"""Datos del plano de planta: cajas medidas en el modelo (envolventes-ok.json) y lugar de cada nombre y cota."""
import json

E = json.load(open(r"C:\ingenieria\planta-20261230\envolventes-ok.json", encoding="utf-8"))
rgb = lambda r, g, b: r + 256 * g + 65536 * b
AZ, VE, RO, NA, VI, MA, TU, GR = rgb(20, 80, 170), rgb(20, 120, 50), rgb(190, 30, 30), rgb(205, 95, 0), rgb(120, 40, 150), rgb(120, 70, 20), rgb(0, 125, 135), rgb(90, 90, 90)
CARPA, ANCLAJES = (40066.0, 31455.0), (60066.0, 41455.0)
#      sistema: (clave de la medida, color, tipo de línea (0 continua, 1 trazos, 2 trazo y dos puntos), simétrico en Z)
S = {
    "10.05 Antecámara": ("10.05-Antecámara-1", RO, 0, 0),
    "10.09 Chilindrina": ("10.09 - Chilindrina-1", VE, 0, 0),
    "10.10.01 Container control": ("10.10.01 - Container control-1", GR, 0, 0),
    "10.10.02 Container ventilación": ("10.10.02 - Container ventilación-1", GR, 0, 0),
    "10.07.03 CT Colectora": ("10.07.03 - CT Colectora-1", NA, 0, 0),
    "10.07.01 CT Puente": ("10.07.01 - CT Puente-1", VI, 0, 0),
    "10.08 Elevador": ("10.08 - Elevador a Cangilones-1", TU, 0, 0),
    "10.02 Torre": ("10.02-Torre CT Puente-1", MA, 0, 0),
    "10.00.01 Acopio de arena": ("10.00.01-Acopio de Arena-1", rgb(200, 160, 60), 1, 1),
    "Arco 1": ("Arco_altura10500_col1800_liviano - pieza-1", rgb(110, 110, 110), 0, 1),
    "Arco 2": ("Arco_altura10500_col1800_liviano - pieza-2", rgb(110, 110, 110), 0, 1),
    "10.03 Puente": ("medio", AZ, 0, 1),
    "Vía del puente": ("vias", AZ, 3, 1),
    "10.07.02 CT Móvil": ("ctmovil", NA, 1, 0),
    "10.04 Carro": ("carro", RO, 1, 0),
}
CAJA = {n: tuple(round(v, 2) for v in E[k][0]) for n, (k, *_) in S.items()}
sis = {n: dict(caja=CAJA[n], aux=bool(t), simetrico=bool(m)) for n, (_, c, t, m) in S.items()}
AUX = ("Vía del puente", "10.07.02 CT Móvil", "10.04 Carro")              # van adentro de 10.03: informan, no mandan

cotas = []
L, A = CARPA[0] / 2, CARPA[1] / 2
La, Aa = ANCLAJES[0] / 2, ANCLAJES[1] / 2


def c(nombre, x, y, *entre, oculta=False):
    cotas.append(dict(nombre=nombre, en=(x, y), entre=entre, oculta=oculta))


PASO = 1500.0
c("Carpa - largo", 6000, -Aa - 7.2 * PASO, ("carpa", "abajo"))
c("Anclajes - largo", 0, -Aa - 8.2 * PASO, ("anclajes", "abajo"))
c("Carpa - ancho", La + 5.2 * PASO, 0, ("carpa", "der"))
c("Anclajes - ancho", La + 6.4 * PASO, 0, ("anclajes", "der"))


def posicion_x(orden, y0, signo):
    for i, n in enumerate(orden):
        x0 = CAJA[n][0]
        c(f"{n} - X", (x0 - L) / 2 if x0 + L > 3000 else -L - 1800, y0 + signo * i * PASO, ("carpa", "izq"), (n, "izq"))


def posicion_z(orden, x0, signo, lado):
    """Distancia desde la pared de arriba (Z mínima) o de abajo hasta el lado más cercano del sistema."""
    for i, n in enumerate(orden):
        z0, z1 = CAJA[n][1], CAJA[n][3]
        if lado == "arriba":
            c(f"{n} - Z", x0 + signo * i * PASO, (A + -z0) / 2, ("carpa", "arriba"), (n, "arriba"))
        else:
            c(f"{n} - Z", x0 + signo * i * PASO, (-A - z1) / 2, ("carpa", "abajo"), (n, "abajo"))


T = -A                                                                    # pared de abajo en el dibujo
posicion_x(["10.05 Antecámara", "10.09 Chilindrina", "10.10.01 Container control", "10.07.03 CT Colectora"], -Aa - 2.0 * PASO, -1)
posicion_x(["10.07.01 CT Puente", "10.08 Elevador", "10.02 Torre", "10.10.02 Container ventilación", "10.03 Puente", "10.00.01 Acopio de arena", "Arco 1", "Arco 2"], Aa + 1.0 * PASO, 1)
posicion_z(["10.05 Antecámara", "10.09 Chilindrina"], -La - 1.2 * PASO, -1, "abajo")
posicion_z(["10.08 Elevador", "10.07.01 CT Puente", "10.02 Torre"], -La - 1.2 * PASO, -1, "arriba")
posicion_z(["10.10.01 Container control", "10.07.03 CT Colectora"], La + 1.4 * PASO, 1, "abajo")
posicion_z(["10.10.02 Container ventilación"], La + 1.4 * PASO, 1, "arriba")


def medida(n, largo, ancho, oculta=False):
    c(f"{n} - largo X", *largo, (n, "abajo" if largo[1] < -(CAJA[n][1] + CAJA[n][3]) / 2 else "arriba"), oculta=oculta)
    c(f"{n} - largo Z", *ancho, (n, "izq" if ancho[0] < (CAJA[n][0] + CAJA[n][2]) / 2 else "der"), oculta=oculta)


medida("10.05 Antecámara", (-17500, -19600), (-21300, -14800))
medida("10.09 Chilindrina", (-13200, -22400), (-14900, -9000))
medida("10.10.01 Container control", (-5500, -19500), (3000, -16900))
medida("10.07.03 CT Colectora", (16000, -14100), (27000, -11400))
medida("10.07.01 CT Puente", (5000, -5400), (13600, -2600))
medida("10.08 Elevador", (-11100, 1400), (-16200, -1300))
medida("10.02 Torre", (-10700, -7000), (-17600, -2500))
medida("10.00.01 Acopio de arena", (6800, 12300), (17600, 4000))
medida("Arco 2", (10400, 14000), (12600, 7000))
medida("10.03 Puente", (-7800, -7000), (-4900, 6500))
medida("10.10.02 Container ventilación", (-5500, 20000), (3000, 15200))
iguales = [("Arco 2", "Arco 1", "abajo"), ("Arco 2", "Arco 1", "der")]
sobre = {n: ("10.03 Puente", CAJA[n]) for n in AUX}
for n in AUX:
    del sis[n]
textos = []


def t(n, x, y, texto, alto=900, vertical=False, **k):
    textos.append(dict(n=n, x=x, y=y, texto=texto, alto=alto, vertical=vertical, largo=round(0.72 * alto * len(texto) + 200, -2), **k))


t("10.05 Antecámara", -19600, -16900, "10.05", 700)
t("10.05 Antecámara", -19600, -18000, "Antecámara", 700)
t("10.09 Chilindrina", -12900, -13200, "10.09 Chilindrina", 680, True)
t("10.10.01 Container control", -11200, -15000, "10.10.01", 750)
t("10.10.01 Container control", -11200, -16700, "Container control", 750)
t("10.10.02 Container ventilación", -11200, 13700, "10.10.02", 700)
t("10.10.02 Container ventilación", -11200, 12500, "Container ventilación", 700)
t("10.07.03 CT Colectora", 11900, -11800, "10.07.03 CT Colectora")
t("10.07.01 CT Puente", 500, -3000, "10.07.01 CT Puente", 680)
t("10.08 Elevador", -19600, 4300, "10.08")
t("10.08 Elevador", -19600, 3000, "Elevador", guia=("izq", False))
t("10.02 Torre", -19600, -5600, "10.02")
t("10.02 Torre", -19600, -6900, "Torre", guia=("abajo", False))
t("10.00.01 Acopio de arena", 500, 6300, "10.00.01", 800)
t("10.00.01 Acopio de arena", 500, 5000, "Acopio de arena", 800)
t("Arco 1", -250, 1000, "Arco 1", 800, True)
t("Arco 2", 10750, 1000, "Arco 2", 800, True)
t("10.03 Puente", -8100, 700, "10.03 Puente", 850, True)
t("10.07.02 CT Móvil", -6800, 700, "10.07.02 CT Móvil", 700, True)
t("10.04 Carro", -5800, 900, "10.04 Carro", 550, guia=("der", True))
t("Vía del puente", -5900, 9900, "Vía del puente", 450)
D = dict(carpa=CARPA, anclajes=ANCLAJES, sistemas=sis, cotas=cotas, textos=textos, iguales=iguales, sobre=sobre)
