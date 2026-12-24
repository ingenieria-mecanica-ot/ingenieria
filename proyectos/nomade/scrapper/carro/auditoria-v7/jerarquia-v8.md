# Carro V8: jerarquía por componentes

Hecha el 23 dic 2026 a pedido de Fede. Es la estructura vigente; la anterior está en `arbol-v8.md`.

- **Rutas:** `V_Actual` del carro en Drive (`10.04-Carro Redler`), `C:\ingenieria\carro-v8` y `OneDrive\6_Laurus\SOLIDWORKS\carro-v8`.
- **Mapa de nombres anterior → nuevo:** `mapa-nombres-jerarquia.csv`. Los códigos grabados no cambian.
- **Respaldo de la `V_Actual` anterior:** `C:\ingenieria\carro-v8\_respaldos\V_Actual-de-G-20261223`, con su lista sha1.
- **Testera, configuración Motriz:** riel z = +750, con 2 motorreductores, 2 ejes y 2 soportes de motor (decisión D-TR60). **Configuración Libre:** riel z = −750, sin ninguno de los tres; lleva además las bases de brida BR1-UT3 del canasto.
- **Peso:** Pistones 9115,99 kg (antes 9155,62); Tensores 9211,45 kg (antes 9251,09). Son 39,63 kg menos en las dos, por las 12 piezas que salen de la testera Libre.
- **Peso de motores y ejes:** los archivos comprados del motorreductor y del eje no tienen material asignado y SolidWorks los cuenta con densidad de agua (0,77 y 0,68 kg cada uno). Su peso real no está en estos totales.

**Queda igual en la testera Libre, sin uso** (no se rediseña hasta definir las ruedas): los 2 agujeros Ø80 del eje en el alma TT14, el agujero Ø100 del eje en cada refuerzo TT9 y TT10, y la rueda motriz DRS 200 - A50 en lugar de la libre.

**Piezas compartidas:** el tope EN6 está en la carpeta del enganche inferior y lo usa también el superior. Las orejas EN1, EN9, EN10 y EN11 y los aros EN12 y EN13 están en `10.04.01.02 - Gussets`; los aros los usa también el enganche superior.

![Testeras](capturas-v8/testeras-motriz-y-libre.png)

![Carro por conjuntos](capturas-v8/carro-por-conjuntos.png)

Del redler solo se dibujan los soportes de rodamiento; en el modelo está completo.

Contado en el ensamble armado. Un número: igual en las dos versiones; dos números: Pistones / Tensores. Las cantidades de piezas son totales del carro.

| Ensamble | Veces en el carro | Configuraciones | Piezas que lleva directamente |
|---|---|---|---|
| 10.04 - Carro Redler | ×1 | Pistones, Tensores | 70008-Camisa-c 2/0, 70008-Vastago-b 2/0, G6313-1x6-A 0/2, G6313-1x12-A 0/2, G6313-1x6-B 0/2, G6313-1x12-B 0/2 |
| 10.04.01 - Estructura | ×1 | Pistones, Tensores | T50-02 1, T80-07 1 |
| 10.04.01.03.01 - Brida BR1 con nervios | ×6 | Default | BR1-G 6, N5 12, N6 12 |
| 10.04.01.03.02 - Brida BR1 pie de diagonal | ×4 | Default | BR1-G 4, G16 4, N7 8 |
| 10.04.01.04.01 - Portico | ×2 | Atrás, Adelante | G6 4, N2 8, T80-01 2, T80-05 4, T80-09 2 |
| 10.04.01.04.02 - Cara Frontal Torre | ×1 | Default | G3 4, T50-02 1, T50-14 1, T50-23 2 |
| 10.04.01.04.03 - Canasto | ×1 | Default | G2 4, G3 4, G4 4, G7 4, G17 4, T50-02 3, T50-08 2, T50-09 2, T50-14 1, T50-16 4, T50-17 4, T50-18 4, T50-23 2, T50-31 1, T50-32 2, T80-03 2, T80-04 2, T80-06 2, T80-07 1, T80-08 2 |
| 10.04.01.04.04 - Lateral | ×2 | Pistones, Tensores | EN1 2, G1 8, G8 2/8, G9 4, G10 2/0, G11 2, G14 2, G15 2/0, N1 4/0, N3 2/0, N4 2/0, T50-03 0/2, T50-04 0/2, T50-07 2, T50-10 2, T50-11 0/2, T50-12 2, T50-15 2, T50-19 2, T50-20 0/2, T50-21 4, T50-24 2/0, T50-25 0/2, T50-26 2/0, T50-28 2/4, T50-29 2/0, T50-30 2, T80-02 2 |
| 10.04.01.04.05 - Piso Torre | ×1 / ×2 | Pistones, Tensores bajo, Tensores alto | EN9 0/2, EN10 0/2, EN11 2/0, EN12 0/4, EN13 2/0, G5 4/8, T50-01 1/3, T50-05 1, T50-13 1/2, T50-22 2/4 |
| 10.04.01.04.06 - Cara Alta Torre | ×0 / ×2 | Default | G3 0/8, T50-14 0/2, T50-23 0/4 |
| 10.04.02 - Testera | ×2 | Motriz, Libre | solo subensambles |
| 10.04.02.01 - Cajón | ×2 | Motriz, Libre | BR1-UT1 4, BR1-UT2 4, BR1-UT3 2, TE1 16, TT1 2, TT2 4, TT3 10, TT4 4, TT9 4, TT10 4, TT11 2, TT13 2, TT14 2 |
| 10.04.02.02 - Antivuelco | ×4 | Default | TT5 4, TT6 4, TT7 4 |
| 10.04.02.03 - Soporte Motor | ×2 | Default | TT8 2, TT12 2, TT15 4 |
| 10.04.02.04 - Rueda y Accionamiento | ×4 | Motriz, Libre | DRS 200 - A50 - A - 65 - B - H - X - A40 4, DRS 200 - Eje motriz D50 2, LENTAX F2T3 90 PH HB3 2, TE2 8 |
| 10.04.03 - Contrapeso | ×1 | Default | CP1 7, CP2 1 |
| 10.04.04 - Tolva Descarga | ×1 | Default | TV1 2, TV2 1, TV3 1, TV4 4, TV5 4 |
| 10.04.05 - Enganches Redler | ×1 | Pistones, Tensores | solo subensambles |
| 10.04.05.01 - Enganche inferior | ×2 | Derecho, Izquierdo | EN2 2, EN3 2, EN4 2, EN5 2, EN6 2, EN14 4, EP1 2 |
| 10.04.05.02 - Enganche superior | ×2 | Derecho cilindro, Izquierdo cilindro, Derecho tensores, Izquierdo tensores | EN6 4, EN7 2/0, EN8 0/2, EN12 0/4, EN13 2/0 |
| 10.06 - Redler | ×1 | Default | de terceros, sin cambios |

## Carpetas y archivos

```
10.04 - Carro Redler.SLDASM
10.04.01\
    10.04.01 - Estructura.SLDASM
    10.04.01.01 - Perfiles\
        10.04.01.01 - 50x50x3.2.SLDPRT
        10.04.01.01 - 80x80x6.35.SLDPRT
    10.04.01.02 - Gussets\
        10.04.01.02 - EN1.SLDPRT
        10.04.01.02 - EN10.SLDPRT
        10.04.01.02 - EN11.SLDPRT
        10.04.01.02 - EN12.SLDPRT
        10.04.01.02 - EN13.SLDPRT
        10.04.01.02 - EN9.SLDPRT
        10.04.01.02 - G1.SLDPRT
        10.04.01.02 - G10.SLDPRT
        10.04.01.02 - G11.SLDPRT
        10.04.01.02 - G14.SLDPRT
        10.04.01.02 - G15.SLDPRT
        10.04.01.02 - G16.SLDPRT
        10.04.01.02 - G17.SLDPRT
        10.04.01.02 - G2.SLDPRT
        10.04.01.02 - G3.SLDPRT
        10.04.01.02 - G4.SLDPRT
        10.04.01.02 - G5.SLDPRT
        10.04.01.02 - G6.SLDPRT
        10.04.01.02 - G7.SLDPRT
        10.04.01.02 - G8.SLDPRT
        10.04.01.02 - G9.SLDPRT
        10.04.01.02 - N1.SLDPRT
        10.04.01.02 - N2.SLDPRT
        10.04.01.02 - N3.SLDPRT
        10.04.01.02 - N4.SLDPRT
        10.04.01.02 - N5.SLDPRT
        10.04.01.02 - N6.SLDPRT
        10.04.01.02 - N7.SLDPRT
    10.04.01.03 - Bridas\
        10.04.01.03 - BR1-G.SLDPRT
        10.04.01.03.01 - Brida BR1 con nervios.SLDASM
        10.04.01.03.02 - Brida BR1 pie de diagonal.SLDASM
    10.04.01.04 - Módulos\
        10.04.01.04.01 - Portico.SLDASM
        10.04.01.04.02 - Cara Frontal Torre.SLDASM
        10.04.01.04.03 - Canasto.SLDASM
        10.04.01.04.04 - Lateral.SLDASM
        10.04.01.04.05 - Piso Torre.SLDASM
        10.04.01.04.06 - Cara Alta Torre.SLDASM
    10.04.01.05 - Tapas\
        10.04.01.05 - TA1.SLDPRT
        10.04.01.05 - TA2.SLDPRT
        10.04.01.05 - TA3.SLDPRT
        10.04.01.05 - TA4.SLDPRT
        10.04.01.05 - TA5.SLDPRT
        10.04.01.05 - TA6.SLDPRT
        10.04.01.05 - TA7.SLDPRT
10.04.02\
    10.04.02 - Testera.SLDASM
    10.04.02.01 - Cajón\
        10.04.02.01 - BR1-UT1.SLDPRT
        10.04.02.01 - BR1-UT2.SLDPRT
        10.04.02.01 - BR1-UT3.SLDPRT
        10.04.02.01 - Cajón.SLDASM
        10.04.02.01 - TE1.SLDPRT
        10.04.02.01 - TT1.SLDPRT
        10.04.02.01 - TT10.SLDPRT
        10.04.02.01 - TT11.SLDPRT
        10.04.02.01 - TT13.SLDPRT
        10.04.02.01 - TT14.SLDPRT
        10.04.02.01 - TT2.SLDPRT
        10.04.02.01 - TT3.SLDPRT
        10.04.02.01 - TT4.SLDPRT
        10.04.02.01 - TT9.SLDPRT
    10.04.02.02 - Antivuelco\
        10.04.02.02 - Antivuelco.SLDASM
        10.04.02.02 - TT5.SLDPRT
        10.04.02.02 - TT6.SLDPRT
        10.04.02.02 - TT7.SLDPRT
    10.04.02.03 - Soporte Motor\
        10.04.02.03 - Soporte Motor.SLDASM
        10.04.02.03 - TT12.SLDPRT
        10.04.02.03 - TT15.SLDPRT
        10.04.02.03 - TT8.SLDPRT
    10.04.02.04 - Rueda y Accionamiento\
        10.04.02.04 - Rueda y Accionamiento.SLDASM
        10.04.02.04 - TE2.SLDPRT
10.04.03\
    10.04.03 - Contrapeso.SLDASM
    10.04.03.01 - Losas\
        10.04.03.01 - CP1.SLDPRT
    10.04.03.02 - Chapas\
        10.04.03.02 - CP2.SLDPRT
10.04.04\
    10.04.04 - Tolva Descarga.SLDASM
    10.04.04.01 - Chapas\
        10.04.04.01 - TV1.SLDPRT
        10.04.04.01 - TV2.SLDPRT
        10.04.04.01 - TV3.SLDPRT
        10.04.04.01 - TV4.SLDPRT
        10.04.04.01 - TV5.SLDPRT
10.04.05\
    10.04.05 - Enganches Redler.SLDASM
    10.04.05.01 - Enganche inferior\
        10.04.05.01 - EN14.SLDPRT
        10.04.05.01 - EN2.SLDPRT
        10.04.05.01 - EN3.SLDPRT
        10.04.05.01 - EN4.SLDPRT
        10.04.05.01 - EN5.SLDPRT
        10.04.05.01 - EN6.SLDPRT
        10.04.05.01 - EP1.SLDPRT
        10.04.05.01 - Enganche inferior.SLDASM
    10.04.05.02 - Enganche superior\
        10.04.05.02 - EN7.SLDPRT
        10.04.05.02 - EN8.SLDPRT
        10.04.05.02 - Enganche superior.SLDASM
```
