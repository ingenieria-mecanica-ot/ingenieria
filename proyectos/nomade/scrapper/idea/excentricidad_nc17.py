"""NC-17 con momentos: lleva la fuerza del pistón a 8.5 mm del plano de la placa (CAD, D-CR21) en lugar de los 38 mm de la barra de RISA.
Reemplaza solo el momento del tramo «Redler»: M = r x F, con r del nudo de RISA al eje del pasador. Los momentos de las otras barras quedan como en RISA, así que el nudo
no cierra en momentos y la barra apoyada toma la diferencia. Uso: python excentricidad_nc17.py <cargas NC-17.json de entrada> <salida>"""
import json, sys

R = (.095, .0085, .040)          # m: pasador (-255, 3740) menos nudo N5 (-350, 3700), y excentricidad fuera del plano de D-CR21


def cruz(r, F): return [round(r[1] * F[2] - r[2] * F[1], 2), round(r[2] * F[0] - r[0] * F[2], 2), round(r[0] * F[1] - r[1] * F[0], 2)]


if __name__ == '__main__':
    assert cruz((1, 0, 0), (0, 1, 0)) == [0, 0, 1]
    c = json.load(open(sys.argv[1], encoding='utf-8'))
    for x in c:
        for b in x['barras']:
            if b['barra'] == 'Redler': b['M'] = cruz(R, b['F'])
    json.dump(c, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
