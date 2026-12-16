# Publicaciones

Los hilos para X de lo que ya está auditado, cada uno con el commit que lo respalda (sección 11 del protocolo; plan 6, `docs/planes/plan-06.md`). Los publica Luis; aquí está el texto, sus comprobaciones y el registro de lo que ha salido.

## Hilos

| Fichero | Bloque | Estado | URL |
|---|---|---|---|
| `000-las-reglas.md` | Reglas | Por escribir | |
| `001-contrastes-confirmatorios.md` | Confirmatorio | Por escribir | |
| `002-contrastes-secundarios.md` | Secundario | Por escribir | |
| `003-cotejo-de-terceros.md` | Fuera de protocolo | Por escribir | |
| `004-arbitros.md` | Exploratorio | Por escribir | |

El `005` queda para el hilo del barrido (plan 6b). El 001 y el 002 salen el mismo día, uno detrás de otro.

## Reglas de esta carpeta

- **Un hilo, un bloque.** Confirmatorio, secundario, fuera de protocolo y exploratorio no se mezclan: un hilo puede remitir al veredicto de otro, con su enlace, pero no cita sus cifras.
- **Ninguna cifra se calcula aquí.** Toda cifra de un hilo está ya en una tabla publicada, y `comprobar.py` exige que esté en los ficheros que el hilo nombra en su cabecera. Si no está, se corrige el texto, nunca la tabla.
- **Las salvedades de la auditoría van dentro del hilo,** todas y nunca más suaves.
- **Claude no publica.** El texto lo copia y lo publica Luis. Un hilo pasa a «publicado» solo cuando Luis dice que ha salido y da su URL.
- **«Publicado» se anota en `publicados.csv`** (hilo, fecha, URL y filas que publica), y `marcar.py` lo lleva a la columna `publicado` de las tablas. El código congelado escribe siempre «no»: por eso, después de reproducir una ejecución, se vuelve a aplicar la marca con `marcar.py --aplicar`.
- **Un error en un hilo ya publicado** se anota en una «Fe de erratas» de su fichero, con su comprobación. Luis decide si lo corrige en X.
