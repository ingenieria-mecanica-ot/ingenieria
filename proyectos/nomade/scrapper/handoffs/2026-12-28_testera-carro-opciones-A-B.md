# Handoff — Testera del carro del redler: opciones A y B del motorreductor (28 dic 2026)

**Estado:** no apto para fabricar. Las dos opciones están calculadas, modeladas y con planos de pieza en el artefacto (versión 1798487052-c5d2). Falta que Fede elija (D-CR26).

- **A (recomendada):** Lentax F2T3 de eje hueco; mástil y brazo en C soldados a la tapa superior; dos tacos Ø73 × 25 en la oreja. Uso más alto: rodamiento 0,89.
- **B:** F2T3 de eje macizo; soporte abulonado con 4 M16 a la pared exterior; acople ROTEX 75 T-PUR 98 Shore A con cubos de 42CrMo4+QT. Uso más alto: acople 0,93. Sobresale 241 mm más.

## Archivos
`memorias/testera-carro/rev-0/numeros.py` (`OPC=A` o `OPC=B`), `cabezal_3d.py` (piezas `A·` y `B·`, interferencias por opción), `vistas.py`, `lamina.py`; `artefactos/testera-carro/`. STEP de cada opción: `/mnt/project-files/scrapper/carro/testera-nueva/opciones-A-B/`.

## Segunda revisión independiente: hallazgos corregidos
Separador de A contra el escalón del eje; bulones de la brida de B pasantes desde adentro (los roscados no se podían poner); puerta de 19,05 con Fy 225 (D-94); base del soporte con Fy 235; largo útil de la chaveta del reductor macizo 70; acople del talle 65 al 75 con cubo de acero bonificado; par del motor sumado al cajón (0,52 a 0,58); mástil corrido para que entre el cordón exterior. Estas correcciones no tuvieron otra revisión.

## Falta
1. Elección de Fede entre A y B.
2. `calc.py` y el PDF de `rev-0/` son anteriores a las revisiones: **tienen errores, no usar**. Se rehacen con la opción elegida.
3. Fatiga de cordones y chapas; memoria de la brida de la diagonal con base de 28,6; par de apriete y traba de los bulones; chapa de protección del acople (B).
4. Lentax: montaje con brazo por escrito y arandela de la punta (A); material de la chaveta y lugar para las tuercas detrás de la brida, 21 mm medidos en la malla del modelo sin brida (B).
5. No considerado: reacción por desalineación del acople sobre el eje (B), peso del cubo (0,11 kN).
