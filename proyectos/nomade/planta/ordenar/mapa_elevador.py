"""Elevador a cangilones de Sur Técnica, STEP del 21 oct 2026. Numeración de Fede del 30 dic 2026."""
COD, NOMBRE = "10.08", "Elevador a Cangilones"
STEP = r"C:\ingenieria\planta-20261230\step\Elevador - Ensamble - 3ero.STEP"
SAL = r"C:\ingenieria\planta-20261230\salida\10.08 - Elevador a Cangilones"
SUB = {"01": "Estructura", "02": "Cabezal motriz", "03": "Cabezal tensor", "04": "Banda y cangilones"}
# patrón de la CT Colectora de Sur Técnica por tipo de pieza: PROVISORIO, el STEP del elevador no trae material
A, CH, EJE = "AISI 1020", "AISI 1010 Steel, hot rolled bar", "AISI 1045 Steel, cold drawn"
B = "Plain Carbon Steel"        # comprados de acero
# (grupo, nombre en el STEP, nombre nuevo, material); vacío = no se sabe y hay que preguntarlo
REGLAS = [
    ("01", r"^Base", "Base", A), ("01", r"^Capota mandio", "Capota cabezal motriz", CH), ("01", r"^Chute EG a CT", "Descarga a la cinta", CH),
    ("02", r"^Modulo mando - Estructura", "Estructura cabezal motriz", A), ("02", r"^EL - Tambor de mando - Ca", "Tambor motriz - Caño", A), ("02", r"^EL - Tambor mando - Eje", "Tambor motriz - Eje", EJE), ("02", r"^Maza Tambor.*Mando", "Tambor motriz - Maza", A),
    ("03", r"^Modulo tensor - Estructura", "Estructura cabezal tensor", A), ("03", r"^EL - Tambor tensor - Ca.o centrador", "Tambor tensor - Caño centrador", A), ("03", r"^EL - Tambor tensor - Planchuela", "Tambor tensor - Planchuela", A), ("03", r"^EL - Tambor tensor - Platina central", "Tambor tensor - Platina central", A),
    ("03", r"^EL - Tambor tensor - Platina extremo", "Tambor tensor - Platina extrema", A), ("03", r"^EL - Tambor Tensor - Cono", "Tambor tensor - Cono", A), ("03", r"^EL - Tambor Tensor - Eje", "Tambor tensor - Eje", EJE), ("03", r"^Maza Tambor", "Tambor tensor - Maza", A),
    ("03", r"^Tolva de carga", "Tolva de carga", CH), ("03", r"^Placa tensor", "Placa tensora", A), ("03", r"^Basrra tensora", "Barra tensora", A), ("03", r"^Planchueka eporietre", "Planchuela porta-espárrago tensor", A), ("03", r"^Tapa corredera", "Tapa corredera plegada", CH), ("03", r"^Tapa inspeccion", "Tapa de inspección", CH), ("03", r"^Tapa cangilon", "Tapa de cangilones", CH),
    ("04", r"^CANGILON", "Cangilón metálico", CH), ("04", r"^esquema tambores y banda", "Banda (esquema)", "Rubber"),
    ("C", r"^SNL 524-620_b", "SKF SNL 524 - base", "Gray Cast Iron"), ("C", r"^SNL 524-620_c", "SKF SNL 524 - tapa", "Gray Cast Iron"), ("C", r"^M10_eyebolt", "SKF SNL 524 - cáncamo M10", B), ("C", r"^M20x110", "SKF SNL 524 - bulón M20x110", B), ("C", r"^unidades_conica", "Fijación cónica TLK 130 110x155", B),
    ("C", r"^Acople BR 110", "Acople BR 110", ""), ("C", r"^WEG 30HP", "Motorreductor WEG 30 HP M1", ""), ("C", r"^hex nut", "ISO 4034 - M24", B), ("C", r"^plain washer", "DIN 125 - A 25", B)]
CONJ = [(r"SKF_SNL", "C", "SKF SNL 524"), (r"^banda y cangilon", "04", "Banda y cangilones"), (r"^EL - Tambor Mando - CTO Rolo", "02", "Tambor motriz - Rolo"), (r"^EL - Tambor Mando - CTO$", "02", "Tambor motriz"), (r"^Modulo Mando Conjunto", "02", "Cabezal motriz"),
        (r"^EL - Tambor tensor - CTO Rolo", "03", "Tambor tensor - Rolo"), (r"^EL - Tambor tensor - CTO$", "03", "Tambor tensor"), (r"^Modulo tensor Conjunto", "03", "Cabezal tensor"), (r"^Elevador - Ensamble", "", "Elevador a Cangilones")]
# lo que la configuración «Light Weight» suprime
LIGERA = r"ISO 4034|DIN 125|SNL 524 - (cáncamo|bulón)|Fijación cónica|Cangilón"
SUFIJO = " - Elevador"
REPETIDOS = r"^(Fijación cónica TLK 130 110x155|SKF SNL 524.*)$"
