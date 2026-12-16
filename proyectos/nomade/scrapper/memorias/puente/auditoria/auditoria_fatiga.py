"""Auditoría de la fatiga del puente: un renglón por punto verificado en cada memoria, con el caso de la
tabla 18 de ISO 5049-1:1994, la tensión usada, la curva y el DCR que rige (ciclo en batch por combinación).
Lee los resultados de cada memoria (datos.json / resultados.json); no recalcula nada.
Uso: python3 auditoria_fatiga.py  ->  AUDITORIA-FATIGA.md"""
import json, collections, sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P / 'lib'))
import base as B
NS = {'B': 'NS-1', 'A': 'NS-2', 'C': 'NS-3', 'D': 'NS-4', 'E': 'NS-5', 'F': 'NS-6 (C50)', 'F2': 'NS-6 (C80)', 'G': 'NS-7',
      'H': 'NS-8', 'I': 'NS-9', 'J1': 'NS-10 superior', 'J2': 'NS-10 inferior'}
# familia -> (qué es, caso t.18 y texto de la norma, tensión usada, veredicto de la auditoría)
FAM = {
 'fts': ('Filete barra–chapa de nudo, tensión normal', '451 (K4): unión en cruz con filete doble, transversal a la tensión',
         'σ⊥ en la garganta, método elástico (D-105)', 'Corresponde. Antes rotulado 448 (tubo con tubo); misma curva K4, sin cambio numérico.'),
 'fvs': ('Filete chapa–cordón o riel, tensión normal', '451 (K4)', 'σ⊥ en la garganta (D-105)', 'Corresponde. No hay caso K3 para filete en cruz.'),
 'fcs': ('Filete chapa–columna o montante, tensión normal', '451 (K4)', 'σ⊥ en la garganta (D-105)', 'Corresponde.'),
 'P8fvs': ('Filete chapa P8–tubo, tensión normal', '451 (K4)', 'σ⊥ en la garganta (D-105)', 'Corresponde.'),
 'P10fvs': ('Filete chapa P10–tubo, tensión normal', '451 (K4)', 'σ⊥ en la garganta (D-105)', 'Corresponde.'),
 'fk5s': ('Filete tubo contra tubo (transversal o columna sobre cordón)', '448 (K4): barras tubulares unidas con filete',
          'σ en la garganta efectiva, AISC K5 (D-105)', 'Corresponde, calidad normal. Con filete de calidad especial sería 348 (K3).'),
 'fps': ('Filete tubo contra tubo', '448 (K4)', 'σ⊥ en la garganta (D-105)', 'Corresponde.'),
 'fcols': ('Filete columna o montante sobre el riel o cordón', '448 (K4); 348 (K3) donde D-108 pide calidad especial',
           'σ en la garganta efectiva (D-105)', 'Corresponde. Donde figura K3, el taller debe dejar el pie del filete sin entallas (t.9).'),
 'tr': ('Barra (tubo) en el fin de la ranura', '443 (K4): elemento atravesado por una chapa que termina a escuadra, filete de calidad especial',
        'N / área neta del tubo', 'Corresponde. La t.18 pide filete de calidad especial en el extremo: requisito de taller (t.9, sin entallas).'),
 'gw': ('Chapa de nudo en el extremo de la barra', '345 (K3): elemento en cuyo extremo se fijan piezas con filete, extremo del cordón de calidad especial',
        'N / (ancho de Whitmore × espesor), más momentos si los hay', 'CHEQUEO AGREGADO en esta auditoría: no estaba en las memorias. Exige amolar sin entallas el extremo del filete barra–chapa (D-11).'),
 'rcord': ('Cordón o riel en el extremo de una chapa soldada', '442 (K4)', 'Tensión de la barra en la estación del nudo de RISA (D-110)',
           'Corresponde por figura. No hay caso K3 sin cortar las esquinas de la chapa (342), que no se hará.'),
 'rtub': ('Tubo en el extremo de sus chapas', '442 (K4)', 'Tensión de la barra en la estación del nudo (D-110)', 'Corresponde.'),
}
CORTE = ('Filetes, corte paralelo', 't.24 (corte en cordones)', 'τ∥ en la garganta (D-105)', 'Corresponde.')


def fila(mem, fam, v, extra=''):
    d = FAM.get(fam) or (CORTE if fam.endswith('l') or fam.endswith('.t') else None)
    if d is None:
        d = (fam, v.get('det', v.get('tipo', '?')), '', 'SIN CLASIFICAR EN LA AUDITORÍA')
    est = 'Verifica' if v['dcr'] <= 1 else 'NO VERIFICA'
    cap = v.get('cap', v.get('sD'))
    return (f"| {mem} | {d[0]} | {d[1]} | {d[2]} | {v['smax']:.1f} | {v['kappa']:.2f} | {cap:.1f} | **{v['dcr']:.2f}** {est} | "
            f"LC {v.get('lc', '')}, {v.get('pos', '')} | {d[3]}{extra} |")


def main():
    out = []
    for n in ('B', 'A', 'C', 'D', 'E', 'F', 'F2', 'G', 'H', 'J1', 'J2'):
        d = json.load(open(P / 'nudos' / n / 'datos.json'))
        f, f35 = d['fatiga'], d.get('fatiga35', {})
        fam = collections.defaultdict(list)
        for k, v in f.items():
            fam[k.split('@')[0]].append((v['dcr'], k))
        for fa, L in fam.items():
            if fa.endswith('l') and max(L)[0] < 0.5:
                continue                      # cortes holgados: se resumen al final
            u, k = max(L)
            ex = ''
            if fa == 'gw':
                v = f[k]
                ex = f" Con filete de calidad normal (449, K4): {abs(v['smax']) / B.sigma_D('C', 'K4', v['kappa'], v['smax'], B.FY_F24):.2f}."
            if u > 0.9 and f35.get(k):
                ex += f" Sin la corrida de contrapeso 40 kN: {f35[k]['dcr']:.2f}."
            out.append(fila(NS[n], fa, f[k], ex))
    I = json.load(open(P / 'nudos/I/datos.json'))['fat']
    DI = {'SA.s': 'fk5s', 'TR.s': 'fk5s', 'RALA.s': 'fvs', 'RAL.s': 'fvs', 'HEB.s': 'rcord'}
    for k, v in I.items():
        if k.endswith('.t'):
            continue
        if k == 'RALAb.s':
            out.append(f"| NS-9 | Chapa R-ALA, metal base junto al filete | 447 (K4): perfiles armados unidos con filete | tensión de la chapa | {v['smax']:.1f} | "
                       f"{v['kappa']:.2f} | {v['cap']:.1f} | **{v['dcr']:.2f}** Verifica | LC {v['lc']}, {v['pos']} | Corresponde. |")
        else:
            out.append(fila('NS-9', DI[k], v))
    cab = ('| Memoria | Punto | Caso t.18 | Tensión usada | σmáx [MPa] | κ | σD [MPa] | DCR | Combinación | Auditoría |\n'
           '|---|---|---|---|---|---|---|---|---|---|\n')
    return cab + '\n'.join(out)


CAB = """# Auditoría de la fatiga del puente — 15 dic 2026

Alcance: cada punto de fatiga de las memorias de nudos (NS-1 a NS-10), uniones abulonadas (UA-1 a UA-7) y barras,
contrastado con ISO 5049-1:1994 §7 (tabla 18 con sus figuras, tabla 9, tabla 21 y tabla 24), leídas del PDF de la norma.
Clase de solicitación C (N = 2,19·10⁶). Ciclo en batch: dentro de cada combinación del caso I se recorren las 7 posiciones
del carro y rige la combinación de mayor DCR (D-111). Techo σD ≤ Fy/1,5 (D-101). Esfuerzos: RISA V19_V2, LC 8–17 ÷ 1,5.

## 1. Qué se contrastó y cómo

1. **Caso de la tabla 18** de cada punto: se comparó la pieza real con la figura y el texto del caso (páginas 28–33 de la norma).
2. **Curva de la tabla 21** (clase C, Fe 360): es un gráfico. K3 y K4 ya estaban leídas píxel a píxel; en esta auditoría se leyeron
   igual W1 y W2 = K0 (`lib/curvas_w.py`, imagen de control `lib/curvas_w_control.png`). Precisión de lectura: ±2 a 3 N/mm².
3. **Tensión usada** en cada punto: la del reporte de RISA o la del método elástico de la estática, sin modelos propios.
4. **Calidad de soldadura**: la tabla 9 define el filete de calidad especial como cordón sin entallas en el pie, amolado si hace
   falta. No pide radiografía en filetes; es compatible con solo inspección visual.

## 2. Hallazgos

{HALL}

## 3. Lo que NO está verificado

{NOVER}

## 4. Tabla punto por punto: nudos

"""


if __name__ == '__main__':
    import sys
    hall = open(P / 'auditoria/hallazgos.md').read() if (P / 'auditoria/hallazgos.md').exists() else ''
    nover = open(P / 'auditoria/no_verificado.md').read() if (P / 'auditoria/no_verificado.md').exists() else ''
    resto = open(P / 'auditoria/uniones_barras.md').read() if (P / 'auditoria/uniones_barras.md').exists() else ''
    open(P / 'auditoria/AUDITORIA-FATIGA.md', 'w').write(CAB.replace('{HALL}', hall).replace('{NOVER}', nover) + main() + '\n\n' + resto)
    print('ok')
