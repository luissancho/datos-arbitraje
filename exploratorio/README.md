# Exploratorio

Aquí van los análisis que el protocolo declara exploratorios y que se hacen después de que el método de los contrastes quedara congelado. Usan las medidas, el modelo y las tablas del protocolo; no ajustan ningún modelo nuevo.

Está fuera de `analisis/` porque esa carpeta, `src/` y `tests/` quedaron congelados con la etiqueta `metodo-v1.0` y no admiten ficheros nuevos: lo comprueba `python -m arbitraje.congelado comprobar`, y la ejecución de los contrastes tiene que seguir reproduciéndose byte a byte. Cada análisis de esta carpeta congela su propio método con una etiqueta propia, que se pone antes de ver ningún resultado.

Nada de lo que hay aquí es confirmatorio ni cambia `RESULTADOS.md`.

| Carpeta | Qué es | Plan | Etiqueta |
|---|---|---|---|
| `008-arbitros/` | Árbitros: test colectivo y parejas de árbitro y equipo, con seudónimo (protocolo, sección 9) | `docs/planes/plan-05.md` | `metodo-arbitros-v1.0` |

Las pruebas de esta carpeta se ejecutan con `pytest exploratorio`.
