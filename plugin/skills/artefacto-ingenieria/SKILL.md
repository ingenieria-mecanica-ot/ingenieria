---
name: artefacto-ingenieria
description: Crear o actualizar un artefacto (página HTML publicada) de un proyecto de ingeniería con la plantilla de estilo única de la oficina, incluidos esquemas 3D interactivos y comparaciones HOY / PROPUESTA. Usar para cuadernos de diseño, comparación de opciones, visores 3D de uniones o cualquier entregable visual que el responsable vaya a volver a abrir o compartir.
---

# Artefacto de ingeniería

Fuente: `.claude/rules/normas-de-trabajo.md` §8 y §9; estilo en `plantillas/plantilla-estilo-artefactos.md` (base: artefacto "Unión central del puente").

## 1. ¿Nuevo o existente?
Leer `proyectos/<proyecto>/artefactos/INDICE.md`. Si ya hay un artefacto para lo mismo, **se actualiza en el mismo link** (no se crea otro). Su fuente está en `proyectos/<proyecto>/artefactos/<nombre>/index.html`.

**Actualizar** es reemplazar en su mismo lugar lo que quedó viejo, nunca agregar al final (normas §9.6). Leer primero el artefacto entero. Cada tema aparece una sola vez, sin remisiones ni visores repetidos. Probar cada visor y cada simulación antes de publicar.

## 2. Estilo (no se cambia salvo pedido explícito)
Leer `plantilla-estilo-artefactos.md` antes de escribir. Ficha técnica de taller, neutros acero, IBM Plex, acento verde de marca #0a6836 (logo y paleta en `plantillas/marca/`), piezas nuevas #d85a30. Limpio y legible, sin páginas "manchadas". Toda matemática en LaTeX renderizado (MathJax), nunca en texto plano.

## 3. Contenido
- Recomendaciones y cambios de diseño: **esquemas 3D interactivos (rotables)**, no esquemas en líneas.
- Cambios geométricos: **HOY al lado de PROPUESTA**, marcando la pieza o el borde. Cotas desde bordes de chapa o caras vecinas, nunca en coordenadas globales.
- Geometría del STEP real; si no hay STEP, se declara esquemática.
- Si hay supuestos abiertos: leyenda "CONTIENE SUPUESTOS A VERIFICAR" arriba, con la lista.
- Conclusión o recomendación primero; bloques cortos.

## 4. Publicar y registrar
1. Guardar la fuente en `proyectos/<proyecto>/artefactos/<nombre>/index.html`.
2. Publicar (o republicar en el mismo slug) y moverlo a la carpeta del proyecto en la página Artifacts ("Laurus (invernadero)", "Nómade (arena)", "Arien (silos)", "Común").
3. Actualizar `artefactos/INDICE.md`: link, versión publicada y commit.
4. Si el hilo no puede publicar, entregar el HTML autocontenido y dejarlo anotado en el handoff.
