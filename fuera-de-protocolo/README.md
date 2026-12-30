# Fuera de protocolo

Aquí va lo que Luis pide y no está en `PROTOCOLO.md`. Cada petición se anota antes en `DESVIACIONES.md`, como «Fuera de protocolo N», y tiene su plan.

Está fuera de `analisis/` porque el método de los contrastes quedó congelado con la etiqueta `metodo-v1.0` y esa carpeta no admite ficheros nuevos: lo comprueba `python -m arbitraje.congelado comprobar`.

Nada de lo que hay aquí es un contraste ni cambia `RESULTADOS.md`.

| Carpeta | Qué es |
|---|---|
| `007-cotejo-de-terceros/` | Cotejo de las cifras en bruto de un hilo de Maketo Lari y de dos vídeos de Mister Chip con nuestros recuentos |
| `010-cotejo-real-madrid-tv/` | Nuestros recuentos de amarillas y expulsiones al lado de las cifras en bruto de un vídeo de Real Madrid TV |
| `011-de-la-cifra-al-contraste/` | Qué le pasa, paso a paso, a siete cifras en bruto del FC Barcelona cuando pasan por el método: lo que espera el modelo, los comparables, el contraste de su periodo y la corrección. Exploratorio |

El 010 no tiene plan aparte: Luis eligió un cotejo corto y lo que un plan habría fijado está en su README.

El 011 se diseñó con todos los resultados ya publicados: no es ciego a nada y no puede confirmar nada. Su plan es `docs/planes/plan-06c.md`.

Las pruebas de esta carpeta se ejecutan con `pytest fuera-de-protocolo`.
