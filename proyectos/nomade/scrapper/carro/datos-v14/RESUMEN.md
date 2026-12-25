# RISA V14 del carro — resultados (20 dic 2026)

Fuente: Drive `10.04-Carro Redler\RISA\Redler_V14 - Tensores.txt` (20 dic 09:46 ART, 9,6 MB, plantilla VerifUniones local). Copia: `Redler_V14_Tensores.txt.gz`. Lector: `v10.leer('T14')`.

| Control | Resultado | Combinación |
|---|---|---|
| Code check máximo | 0,869: viga transversal 80×80×6,35 (M16; M14 0,846) | III-5a |
| Tensores 3/4″ (D16,6) | 0,72 (M104/M105) | III-5a |
| Diagonales 50×50×3,2 | 0,62 (M129) | III-5a |
| Testera (160×160×4,8 en el modelo) | 0,225 | II-2b |
| Cajón de la testera (chapas, `testera_flexion_final.py T14`) | σ 35 MPa, uso 0,15 | II-1a1 |
| Rueda z = −750 que despega | N74 −2,04 kN; N2 −1,61 kN (×ν, la toma la garra) | VU-III5a |
| Reacción vertical máxima por rueda | 68,3 kN (N73) | I-1e |
| Reacción horizontal máxima (x) | 14,1 kN (N73) | III-4b |

Igual que V12 salvo la rueda que despega (V12: 3,8 kN). Las vigas 80×80 siguen pidiendo las cartelas PL 8 (P2 de la revisión del CAD).

## Pistón (`Redler_V14 - Piston.txt`, 8,6 MB, copia `Redler_V14_Piston.txt.gz`, lector `v10.leer('P14')`)

| Control | Resultado | Combinación |
|---|---|---|
| Code check máximo | 0,652: diagonales 50×50×3,2 (M207/M223) | III-5a |
| Viga transversal 80×80 | 0,576 (M16) | III-5a |
| Cilindros D38,1 (M131/M132) | 0,262; tiran 21,8 kN por cilindro en MONT-2 (sin ν), 28,1 kN en S1, 58,6 kN ×ν en III-5a (la toma la traba) | — |
| Cajón de la testera (`testera_flexion_final.py P14`) | σ 35 MPa, uso 0,15 | II-1a1 |
| Rueda z = −750 que despega | N74 −2,42 kN; N2 −1,98 kN (×ν, la toma la garra) | VU-III5a |
| Reacción vertical máxima por rueda | 68,3 kN (N73) | I-1e |

Signo RISA: esfuerzo axial negativo = tracción. Presión en el anular del Moro 70008 (Ø63,5/38,1, 2027 mm²): MONT-2 108 bar, S1 139 bar, III-5a ×ν 289 bar (en servicio la toma la traba, D-CR1).
