# Definición de las skills de FEA de uniones y de IDEA StatiCa

Estado: en revisión del responsable. Cuando cierre las reglas, cada definición pasa a ser una skill del repo.

| Tema | Fuente única | Artefacto |
|---|---|---|
| FEA de uniones (Code_Aster) | `fea/reglas.json` | https://claude.ai/artifact/HtMZyuSaZoqCp7yRw4zEfw |
| IDEA StatiCa | `idea/reglas.json` | https://claude.ai/artifact/XJTZNzVucqWGMFTthXGAzS |

Para actualizar: editar `reglas.json`, correr `python3 construir.py` (genera `index.html` y `reglas.md`, también en los plugins) y volver a subir los archivos de la carpeta al mismo link.
`modelos.py` rehace los visores 3D y `figuras.py` las imágenes.

Revisión independiente del 25 dic 2026: 25 observaciones, aplicadas. Sin segunda pasada.

- `cierre.py` + `cierre.html`: arma `cierre/index.html`, la página donde el responsable responde los puntos sin cerrar: https://claude.ai/artifact/XhBZvE65ByujFaMVqfCjvB. Las respuestas quedan en la colección `respuestas` de la base del artefacto, una por punto.
