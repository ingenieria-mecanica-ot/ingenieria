"""Motor de eje macizo directo a la rueda y comparación de agarres del reductor. Estática simple con los números de numeros.py. Sin nu salvo aclaración."""
from math import pi
import numeros as n
PN, TP = n.PN, n.T_PAT                               # kN y kN·mm (rueda patinando)
RAD, G4 = 15.8, 38.0                                 # Lentax 622 pág. 16, radial a 30 rpm: F2T y F4T, kN
print(f'rueda sobre el eje del reductor: {PN:.1f} kN; F2T {PN/RAD:.2f}, F4T {PN/G4:.2f} veces el admisible')
# el reductor como segundo apoyo: rodamiento propio interior (z 671), rueda (750), centro de la punta maciza (a partir de la pared exterior)
Z_P = 832.6 + 30 + 50                                # pared, tapa y media punta de 100
R2 = max((abs(f['N']) * (750 - 671) + f['H'] * n.D / 2) / f['nu'] for f in n.C12) / (Z_P - 671); print(f'reductor como segundo apoyo: {R2:.1f} kN contra {RAD} ({R2/RAD:.2f})')
# rígido con dos rodamientos propios: viga continua, rigidez lateral del eje entre el rodamiento exterior y el reductor (empotrado en la caja)
I = pi * 65**4 / 64; a = Z_P - 832.2
for a_ in (a, 150.): k = 3 * 200. * I / a_**2 / (a_ + n.L); print(f'rígido, a {a_:.0f} mm: {k:.1f} kN/mm; 0,1 mm = {k*.1:.1f} kN; 0,5 mm = {k*.5:.1f} kN')
print(f'agarres, fuerza por punto con la rueda patinando: brazo superior {TP/278:.2f} kN (y la misma sobre el eje); '
      f'pie inferior, 4 roscas a ±80: {TP/160/2:.2f} kN por bulón; patas laterales a ±135: {TP/270/2:.2f}; brida, 4 bujes a 150: {TP/600:.2f}')
