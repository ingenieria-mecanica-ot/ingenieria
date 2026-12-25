# <Caso>: <qué se simula>

| | |
|---|---|
| Proyecto / subproyecto | |
| Responsable | |
| Estado | borrador / ficha aprobada (fecha) / corrido / revisado / cerrado (fecha) |
| Tipo y programa | FEA Code_Aster / CFD OpenFOAM / otro |

**CONTIENE SUPUESTOS A VERIFICAR:** <lista de ID de `supuestos.csv`, o borrar la línea>

## 1. Ficha (se aprueba antes de correr)
- **Pregunta que contesta:**
- **Verificación por norma previa:** <memoria y resultado>
- **Por qué hace falta simular:**
- **Geometría:** <archivo CAD o STEP, fecha> · simplificaciones:
- **Materiales:** <valor, norma o certificado>
- **Cargas:** <valor, origen: reporte del modelo estructural o norma>
- **Vínculos o condiciones de borde:** <cuál y por qué representa la realidad>
- **Modelo:** <elemento, contacto, ley del material / turbulencia, tratamiento de pared, régimen>
- **Qué se lee y dónde:**

| Control | Límite, fijado antes de correr |
|---|---|
| Caso conocido (cuál) | |
| Equilibrio o conservación de masa | |
| Independencia de malla (entre las dos más finas) | |
| Contra la cuenta analítica | |

## 2. Resultado
| Malla | Elementos o celdas | Magnitud leída | Cambio |
|---|---|---|---|
| gruesa | | | — |
| media | | | |
| fina | | | |

- **Respuesta a la pregunta:**
- **Controles:** <OK o FALLA de cada uno, con el número>
- **Alarmas del programa y explicación:**
- **Lo que este modelo no dice:**

## 3. Trazabilidad
Versiones · commit · carpeta de la corrida · tiempo de armado y de corrida · memoria usada · revisor y fecha
