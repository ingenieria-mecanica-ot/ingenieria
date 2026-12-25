"""Propiedades de la sección de los rieles ASCE 50, 55 y 60 a partir de sus cotas (tablas y plano del plano del riel, Kimes Steel).
Perfil armado por franjas horizontales: pie con pendiente 13°, alma (se desprecia su curvatura R 12") y cabeza con costados verticales y pendiente
inferior 13°. Control: el área tiene que dar el peso de catálogo (7,85e-6 kg/mm3). mm."""
import math
T = math.tan(math.radians(13))
TAB = {'ASCE 50': dict(kgm=24.80, B=98.43, H=98.43, W=11.11, BT=17.46, F=52.40, HW=53.98),
       'ASCE 55': dict(kgm=27.28, B=103.19, H=103.19, W=11.91, BT=18.25, F=55.16, HW=57.15),
       'ASCE 60': dict(kgm=29.76, B=107.95, H=107.95, W=12.30, BT=19.44, F=57.55, HW=60.32)}
R1 = 4.76    # filetes 3/16" alma–pie y alma–cabeza
R_TOP = 7.94 # canto superior 5/16" (Harmer); 3,97 (5/32") en el plano recibido
def ancho(p, y):
    """Ancho del perfil a la altura y desde la base."""
    B, H, W, BT, F, HW = (p[k] for k in ('B', 'H', 'W', 'BT', 'F', 'HW'))
    # BT = altura del pie en la prolongación hasta el eje; el borde del pie mide BT − (B/2)·tan13°
    xf = (BT - y) / T; xh = (y - (BT + F)) / T   # medio ancho del pie (arriba de su canto) y de la cabeza (debajo de su canto)
    w = W / 2
    if y <= BT: w = max(w, min(B / 2, xf))
    if y >= BT + F - HW / 2 * 0: w = max(w, min(HW / 2, max(xh, 0)))
    if y > H - R_TOP: w = min(w, HW / 2 - R_TOP + math.sqrt(max(R_TOP**2 - (y - H + R_TOP)**2, 0)))
    return 2 * w
def prop(p, n=20000):
    h = p['H'] / n; ys = [(i + .5) * h for i in range(n)]; b = [ancho(p, y) for y in ys]
    A = sum(b) * h; yc = sum(x * y for x, y in zip(b, ys)) * h / A
    Ix = sum(x * (y - yc)**2 for x, y in zip(b, ys)) * h; Iy = sum(x**3 for x in b) * h / 12
    return dict(A=A, yc=yc, Ix=Ix, S_pie=Ix / yc, S_cab=Ix / (p['H'] - yc), Iy=Iy, Sy=Iy / (p['B'] / 2), kgm=A * 7.85e-3, borde=p['BT'] - p['B'] / 2 * T)
if __name__ == '__main__':
    for k, p in TAB.items():
        r = prop(p); print(k, {a: round(v, 1) for a, v in r.items()}, 'dif. peso %.1f %%' % (100 * (r['kgm'] / p['kgm'] - 1)))
