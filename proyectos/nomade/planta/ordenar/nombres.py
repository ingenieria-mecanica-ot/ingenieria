"""Tabla de nombres viejo -> nuevo de las cintas, desde los inventarios. python nombres.py <inv-movil.json> <inv-colectora.json> <salida.csv>
Los códigos 10.07 y 10.08 son propuesta. Falla si alguna pieza queda sin nombre nuevo.
"""
import collections
import csv
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
REGLAS = [(g, re.compile(p, re.I), n) for g, p, n in [
    ("01", r"Estructura bastidor simple 2m", "Bastidor UPN 140 - 2 m"), ("01", r"Estructura bastidor simple 3m", "Bastidor UPN 140 - 3 m"), ("01", r"Estructura bastidor simple", "Bastidor UPN 140 - 6 m"),
    ("01", r"Diagonal bas t simple 2m", "Diagonal - 2 m"), ("01", r"Diagonal bas t simple", "Diagonal"), ("01", r"diagonal p plano", "Diagonal para plano"), ("01", r"placa nodal", "Placa nodal"),
    ("02", r"ANGULO BASE AB800", "Ángulo base"), ("02", r"APOYO BASE", "Apoyo base"), ("02", r"SOPORTE CENTRAL", "Soporte central 30°"), ("02", r"SOPORTE LATERAL", "Soporte lateral 30°"), ("02", r"Refuerzo lateral", "Refuerzo lateral"), ("02", r"Seguro lateral", "Seguro lateral exterior"),
    ("02", r"^Ca.o .88,9", "Rodillo de carga - Caño Ø88,9x286"), ("02", r"^Eje .25 x 320", "Rodillo de carga - Eje Ø25x320"), ("02", r"GUARDAPOLVO", "Guardapolvo eje Ø25"), ("02", r"Tapa metalica", "Tapa metálica Ø84xØ25"), ("02", r"4362000", "4362000 (origen a confirmar)"),
    ("03", r"Soporte retorno", "Soporte de retorno"), ("03", r"Rod Ret.*Tapa", "Rodillo de retorno - Tapa"), ("03", r"Rod Ret.*Eje", "Rodillo de retorno - Eje"), ("03", r"Rod Ret.*Ca.o", "Rodillo de retorno - Caño Ø127"),
    ("04", r"est cab mando", "Estructura cabezal motriz"), ("04", r"Cobertor mando", "Cobertor motriz"), ("04", r"poncho", "Poncho UPN motores"), ("04", r"Traves.o UPNs", "Travesaño UPN"), ("04", r"Plegado sop motor", "Soporte motor plegado"), ("04", r"UPN 100 - eje 100", "UPN 100 soporte motores"), ("04", r"mando eje 100 - Platina", "Tambor motriz - Platina y maza"), ("04", r"mando eje 100 - Ca.o", "Tambor motriz - Caño"), ("04", r"mando eje 100 - eje", "Tambor motriz - Eje Ø100"), ("04", r"Sim.*Cobertor acople", "Cobertor acople simétrico"), ("04", r"Cobertor acople", "Cobertor acople"), ("04", r"pata 8 - cabezal", "Soporte rienda pata 8 - cabezal"),
    ("05", r"est cab tensor", "Estructura cabezal tensor"), ("05", r"Cobertor tensor", "Cobertor tensor"), ("05", r"tensor - Planchuela", "Tambor tensor - Planchuela"), ("05", r"tensor - Maza", "Tambor tensor - Maza"), ("05", r"tensor - +plat lat", "Tambor tensor - Platina lateral"), ("05", r"tensor - plat central", "Tambor tensor - Platina central"), ("05", r"tensor - Cono", "Tambor tensor - Cono"), ("05", r"tensor - +ca.o", "Tambor tensor - Caño"), ("05", r"de tensor - Eje", "Tambor tensor - Eje"), ("05", r"varilla tensor", "Varilla tensora"),
    ("06", r"PlacaUnion2", "Placa de empalme 45-45"), ("06", r"PlacaUnion6", "Placa de empalme 45-40"), ("06", r"placa empalme recto", "Placa de empalme recto"), ("06", r"emplame quiebre 2", "Placa de empalme quiebre 2"), ("06", r"Placa refuerzo empalme", "Refuerzo empalme cabezal"), ("06", r"Sim.*Plegado empalme", "Plegado empalme cabezal simétrico"), ("06", r"Plegado empalme", "Plegado empalme cabezal"), ("06", r"Sim.*UPN empalme", "UPN empalme cabezal simétrica"), ("06", r"UPN empalme", "UPN empalme cabezal"), ("06", r"varilla alineacion", "Varilla de alineación"), ("06", r"Placa mov cajas", "Placa móvil de cajas"),
    ("07", r"Sim.*Soporte Pata", "Soporte de pata simétrico"), ("07", r"Soporte Pata", "Soporte de pata"), ("07", r"CT 6 - PATA 1", "Pata tramo 6 - 1"), ("07", r"CT 6 - PATA 2", "Pata tramo 6 - 2"), ("07", r"CT 7 - PATA 1", "Pata tramo 7 - 1"), ("07", r"CT 7 - PATA 4", "Pata tramo 7 - 4"), ("07", r"CT 7 - PATA 5", "Pata tramo 7 - 5"), ("07", r"CT 7 - Rienda 1", "Rienda 1"), ("07", r"CT 7 - Rienda 2", "Rienda 2"), ("07", r"Soporte rienda pata 8", "Soporte rienda pata 8"),
    ("C", r"6205", "SKF 6205 - CT"), ("C", r"SKF - 6000", "Rodamiento importado como 6000 (medida a confirmar)"), ("C", r"ball bearing", "Rodamiento sin medida (a confirmar)"), ("C", r"471 - 25 x 1", "Circlip DIN 471 25x1,2 - CT"), ("C", r"471 - 20 x 1", "Circlip importado como 20x1,2 (medida a confirmar)"), ("C", r"circlip", "Circlip sin medida (a confirmar)"),
    ("C", r"125 - A 10.5", "Arandela DIN 125 A10,5"), ("C", r"125 - A 6.4", "Arandela importada como A6,4 (medida a confirmar)"), ("C", r"plain washer", "Arandela sin medida (a confirmar)"), ("C", r"6905-5.5", "Arandela elástica importada como 5,5 (medida a confirmar)"), ("C", r"spring lock", "Arandela elástica sin medida (a confirmar)"), ("C", r"M12 x 80", "Bulón DIN EN 24018 M12x80"), ("C", r"hex screw", "Bulón sin medida (a confirmar)"), ("C", r"hex nut", "Tuerca sin medida (a confirmar)"), ("C", r"M20x100", "Bulón M20x100"),
    ("C", r"SNL 520-617.b", "SKF SNL 520-617 - b"), ("C", r"SNL 520-617.c", "SKF SNL 520-617 - c"), ("C", r"TEK 130", "TEK 130 95x135"), ("C", r"Acople BR", "Acople BR 110 20HP"), ("C", r"Sim.*WEG", "Motor WEG 20HP M1 simétrico"), ("C", r"WEG", "Motor WEG 20HP M1"), ("C", r"FAS NG", "FAS NG 7")]]
SUB = {"01": "Bastidores", "02": "Estación portante", "03": "Rodillo de retorno", "04": "Cabezal motriz", "05": "Cabezal tensor", "06": "Empalmes", "07": "Patas y riendas"}


def base(s: str) -> str:
    s, a = re.sub(r"-\d+$", "", s), None
    while a != s:
        a, s = s, re.sub(r"(\.STEP|\.STE|\.SLDPRT|_\d+|_Predeterminado(-\d+)?|_Como mecanizada_?(-\d+)?|_Default|_)$", "", s, flags=re.I)
    return re.sub(r"^FLB - ", "", s)


def main() -> None:
    filas = []
    for cinta, ruta in (("10.07 - CT Móvil", sys.argv[1]), ("10.08 - CT Colectora", sys.argv[2])):
        cant, arch, viejos = collections.Counter(), collections.defaultdict(set), collections.defaultdict(set)
        for n in json.load(open(ruta, encoding="utf-8"))["nodos"]:
            if not n["ruta"].lower().endswith("prt"):
                continue
            v = base(n["nombre"].split("/")[-1])
            r = next(((g, x) for g, p, x in REGLAS if p.search(v)), None)
            if r is None:
                sys.exit(f"Sin nombre nuevo: {v}")
            cant[r] += 1
            arch[r].add(n["ruta"].lower())
            viejos[r].add(v)
        orden = {(g, x): i for i, (g, _, x) in enumerate(REGLAS)}
        num = collections.Counter()
        for r in sorted(cant, key=orden.get):
            num[r[0]] += 1
            cod = cinta[:5]
            nuevo = f"Comerciales\\{r[1]}" if r[0] == "C" else f"{cod}.{r[0]} - {SUB[r[0]]}\\{cod}.{r[0]}.{num[r[0]]:02d} - {r[1]}"
            filas.append((cinta, " | ".join(sorted(viejos[r])), nuevo + ".SLDPRT", cant[r], len(arch[r])))
    with open(sys.argv[3], "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows([("cinta", "nombre de hoy", "nombre propuesto", "cantidad", "archivos de hoy"), *filas])
    for c in dict.fromkeys(f[0] for f in filas):
        v = [f for f in filas if f[0] == c]
        print(c, "| piezas", len(v), "| cantidad", sum(f[3] for f in v), "| archivos de hoy", sum(f[4] for f in v), "| medida a confirmar", sum(f[3] for f in v if "a confirmar" in f[2]))


if __name__ == "__main__":
    main()
