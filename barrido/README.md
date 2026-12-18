# Barrido

Aquí va el barrido de la sección 8 del protocolo: todo club de las cinco ligas, cada medida y toda ventana de 1, 3 y 5 temporadas. Es exploratorio por protocolo. Usa las medidas, el modelo y las tablas de la fase 4; no ajusta ningún modelo nuevo.

Está fuera de `exploratorio/` porque esa carpeta quedó congelada entera con la etiqueta `metodo-arbitros-v1.0.1`: `exploratorio/008-arbitros/congelado_arbitros.py comprobar` vigila toda la carpeta, también los ficheros que no estaban en la etiqueta, y una carpeta nueva dentro haría fallar esa comprobación y la reproducción del 008 (plan 6b, decisión D1). Por la misma razón está fuera de `analisis/`, `src/` y `tests/`, que congeló `metodo-v1.0`.

El método del barrido se congela con su propia etiqueta, `metodo-barrido-v1.0`, que se pone antes de ver ninguna celda. Nada de lo que hay aquí es confirmatorio ni cambia `RESULTADOS.md` ni `RESULTADOS-ARBITROS.md`.

| Carpeta | Qué es | Plan | Etiqueta |
|---|---|---|---|
| `009-barrido/` | Barrido: clubes, medidas y ventanas de 1, 3 y 5 temporadas (protocolo, sección 8) | `docs/planes/plan-06b.md` | `metodo-barrido-v1.0` |

Las pruebas de esta carpeta se ejecutan con `pytest barrido`.
