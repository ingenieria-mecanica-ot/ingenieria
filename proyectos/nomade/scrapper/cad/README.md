# CAD del Scrapper en el repo

| Archivo | Exportado | Recibido | Origen |
|---|---|---|---|
| `10.03 - Scrapper.STEP.xz` | 7 dic 2026, 17:37 (encabezado del STEP; SolidWorks 2025, AP214) | 9 dic 2026 | Responsable; Drive `10-Frac-sand Silo › 10.03-Scrapper` |

- Comprimido con `xz` (19,8 MB → 2,6 MB). SHA-256 del `.STEP` sin comprimir: `185f7c64d11bf364031155ad1ea8c7236c5afafe4bd869a34eaaf4d661fbccbc`.
- Es la geometría de referencia para medir (normas §4.5). Excepción a normas §14.1, igual que los datos de RISA (D-31).
- El 9 dic el responsable mandó dos veces el archivo: los dos son idénticos (mismo SHA-256) y los dos están exportados el 7 dic. Si exporta uno más nuevo, se reemplaza y se anota la fecha acá.

```python
import lzma, shutil
with lzma.open("10.03 - Scrapper.STEP.xz") as a, open("scrapper.step", "wb") as b:
    shutil.copyfileobj(a, b)
```

## Testera Puente + Via + Durmiente.STEP.xz
Subido por Fede al hilo Traslación el 15 dic 2026. Testera TS80 del puente (cajón cerrado 312 × 430 × 3032, chapas de 15,9), riel A75 de 12 m y durmientes de 260 × 220 × 1000 cada 400 mm. Sin grampas del riel. El eje del riel queda a 131 mm de la cara exterior de un alma y a 181 mm de la otra (S-053).
