---
name: simulacion-fea-cfd
description: Armar, correr, controlar o revisar una simulación por elementos finitos (FEA, Code_Aster, CalculiX, SALOME_MECA) o de fluidos (CFD, OpenFOAM, Code_Saturne, SALOME_CFD). Usar SIEMPRE antes de mallar, escribir un .comm, un caso de OpenFOAM o un setup.xml, instalar o verificar el entorno de simulación, leer resultados de una corrida o proponer una simulación.
---

# Simulación FEA y CFD

Fuente: repo `ingenieria`, `herramientas/simulacion/PROCEDIMIENTO.md`. **Leerlo entero antes de empezar**; acá va solo el orden. Si el repo no está cargado, avisar y no simular.

1. **¿Corresponde simular?** Tiene que existir la verificación por norma y el acuerdo del responsable (normas §6.3 y §6.8). Si no, parar.
2. **Ficha.** Copiar `herramientas/simulacion/plantilla-caso/` a `<subproyecto>/simulaciones/<caso>/` y completar `CASO.md`. Preguntar todo lo que falta junto. Esperar la aprobación.
3. **Entorno.** `entorno/verificar.sh` con 0 fallas.
4. **Control del método** con respuesta conocida, usando lo mismo que el caso real.
5. **Malla, corrida, controles, informe**, con la puerta de cada paso.

## Reglas para la IA
- Escribir los scripts en archivos `.sh` y correrlos con `wsl -d Ubuntu-24.04 -- bash <archivo>`. No pasar comandos largos entre comillas desde PowerShell.
- Correr en `~/sim/corridas` (función `new_run`). Las corridas de más de dos minutos, en segundo plano.
- Leer `.mess` y logs con Context Mode: al chat llega solo el diagnóstico.
- Antes de usar un comando de Code_Aster o una opción de OpenFOAM o Code_Saturne, leer su documentación de la versión fijada.
- No aflojar tolerancias, no agregar vínculos ni uniones para que el modelo corra, no leer picos en singularidades.
- Nombres en inglés, comentarios en español, comandos de Code_Aster en francés.
- Informar cada control con su número. Lo que no se controló queda abierto.

## Guías según el caso
`guias/code-aster.md` (errores vistos, memoria, glosario) · `guias/uniones.md` (soldaduras y bulones) · `guias/cfd.md` (OpenFOAM y Code_Saturne).
