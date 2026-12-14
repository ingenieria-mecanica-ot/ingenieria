# Handoff — Contrapeso (HILOS.md §6) · arranque · 9 dic 2026

**Estado: EN PAUSA por pedido de Fede (9 dic).** Se trabaja un hilo a la vez; hoy la prioridad es la unión puente–cinta. No se calculó nada.

## Hecho
- git pull de main (39b06f5). Marcas: NORMAS-ING-2.0-REPO y NORMAS-ING-0.3.2-HOOK. ctx_doctor: todo PASS; aviso D1 (context-mode 2.2.0, hay 2.2.11).
- Registro leído: CLAUDE.md, ESTADO §9, DECISIONES, DESCARTES, supuestos, INDICE, datos-risa/V19/README.md, handoffs del 8 dic.
- Hallado: el STEP del 7 dic trae solo 10.03 (sin carro ni canasto). En RISA V19 el contrapeso es solo el caso básico 3 «Contrapeso» (DL); el canasto no está modelado. La memoria del contrapeso Rev. 0 y los planos CR-K-01/02 no están en el repo ni en el Drive por nombre.

## Respuestas de Fede (9 dic, 18:58)
1. No hay STEP de carro ni de canasto: el carro está en definición y diseño. Hay que cerrar todo lo posible para que Fede haga el CAD. La memoria Rev. 0 y los planos viejos probablemente se borraron por obsoletos.
2. Contrapeso: mínimo 35 kN (decisión de Fede); nunca llega a 40 kN.
3. Losas e insertos de izaje: a diseñar. Densidad del hormigón: 2500 kg/m³.
4. Posición de los marcos del carro (±640 / ±730): a definir, se adapta según necesidad.
5. Corrida del modelo redler + carro solo con el canasto modelado: más adelante.
6. Secciones (tubos 80×80 de 4,763 en RISA vs 6,35): se resuelven cuando se corra el carro con el canasto.
7. Secuencia de montaje: no definida.
8. Vuelco por etapa: el método que convenga.
9. Orejas de izaje (carro y losas), norma, factor dinámico y grillete: todo a definir.
10. Transporte: sin límite; lo que más convenga.
11. Entregables: tres memorias (canasto y unión al carro; orejas de izaje; montaje/desmontaje con vuelco por etapa) más el artefacto HOY / PROPUESTA. Cuando exista el STEP del carro se suma su verificación a estática y fatiga.
- Datos de otros hilos que sirven acá: redler 4500 kg; carro entre 700 y 1000 kg.

## Enfoque al retomar (indicación de Fede)
Carro, canasto, testera del carro y garras **no están diseñados**: solo el puente está en producción. No hacer preguntas definitorias: **proponer** opciones, calcular, mostrarlas en el artefacto (HOY / PROPUESTA, 3D) y cerrar cuando las mejores verifiquen. Rigen ISO 5049-1 + CIRSOC, clase de fatiga C, 5 años × 13 locaciones, factores a la vista con y sin ellos, una memoria por pieza.

## Próximo paso
1. Proponer losas (medidas, cantidad para 35 kN mínimo con 2500 kg/m³, insertos) y canasto soldado al carro, con alternativas.
2. Proponer orejas de izaje y secuencia de montaje/desmontaje con vuelco por etapa.
3. Artefacto 3D del carro con el canasto soldado (reemplaza el canasto colgado viejo).
4. Pedir a Fede la corrida del modelo redler + carro solo con el canasto, cuando esté el CAD.
