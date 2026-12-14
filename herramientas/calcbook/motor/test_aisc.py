"""Pruebas del motor. Correr: python3 -m pytest herramientas/calcbook/motor  (o python3 test_aisc.py)."""
import math
import aisc as mt


def cerca(a, b, tol):
    assert abs(a - b) <= tol, (a, b)


def test_ufm_cb01():
    # Reporte CalcBook CB-01 (datos por defecto, 13 dic 2026): eb 178, ec 175,5, θ 55°, β̄ 217,5, ᾱ 305, P 70 kN.
    # Ahí CalcBook es correcto: α 389,33; r 689,53; Vc 22,08; Hc 17,82.
    f = mt.ufm(70, 55, 178, 175.5, 217.5, 305)
    cerca(f["alpha"], 389.33, 0.01); cerca(f["r"], 689.53, 0.01)
    cerca(f["Vc"], 22.08, 0.01); cerca(f["Hc"], 17.82, 0.01)


def test_formato_c_g8():
    # Valores de la memoria formato C de G8 (nudo A), aprobada el 14 dic 2026 (D-89).
    tP = mt.espesor_diseno(6.35)
    Ag = mt.area_tubo_cuadrado(80, tP, 12.7)
    cerca(Ag, 1652, 1)
    u = mt.U_tubo_ranurado(80, tP, 6.35, 79.7)
    cerca(u["xb"], 25.84, 0.01); cerca(u["U"], 0.676, 0.001)
    cerca(mt.traccion_rotura_ranurado(370, Ag, tP, 8.35, u["U"])["phiRn"], 291.2, 0.1)  # Fu de la versión aprobada (antes de D-94)
    cerca(mt.traccion_fluencia(235, Ag)["phiRn"], 349.3, 0.1)
    f = mt.ufm(91.15115132021097, 90 - 43.6, 60, 25, 10 + 134.47 / 2, 10 + 176.33 / 2)
    cerca(f["alpha"], 119.11, 0.01); cerca(f["r"], 199.00, 0.01); cerca(f["Mb"], 0.576, 0.001)


def test_whitmore_sin_recorte_y_recortado():
    w = mt.whitmore(100, 50)
    cerca(w["b"], 100 + 2 * 50 * math.tan(math.radians(30)), 1e-9)
    w = mt.whitmore(100, 50, (-40, 70))
    cerca(w["b"], 40 + 70, 1e-9)


def test_dg29_sin_momento_es_resultante_por_1_25():
    # Sin momento fpeak = favg: rige 1,25·fpeak (factor de ductilidad de DG 29).
    d = mt.filete_dg29(10, 10, 0, 100, 480, 4.242)
    cerca(d["f"], 1.25 * d["fpk"], 1e-9)


def test_bloque_corte_toma_el_menor():
    b = mt.bloque_corte(235, 370, 1000, 800, 300)
    assert b["Rn"] == min(b["rotura"], b["fluencia"])


def test_pandeo_corto_y_esbelto():
    assert mt.pandeo_chapa(200000, 235, 10, 0.5, 50, 1000)["ec"] == "J4-6"
    assert mt.pandeo_chapa(200000, 235, 6.35, 1.2, 77.4, 1000)["ec"] == "E3-2"
    assert mt.pandeo_chapa(200000, 235, 3, 2.0, 400, 1000)["ec"] == "E3-3"


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v(); print("ok", k)
