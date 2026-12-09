---
name: auditoria-anomalia
description: Revisión adversarial obligatoria de un resultado de la investigación sobre arbitraje antes de publicarlo. Usar siempre que Luis quiera publicar, tuitear, compartir o dar por bueno un dato o una anomalía (de un equipo, de un árbitro o de una liga), y cuando pregunte si un resultado "se sostiene" o "es publicable".
---

# Auditoría de una anomalía

Hasta que exista `PROTOCOLO.md` sellado, manda `docs/diseno.md` (en el proyecto de Claude, `diseno-proyecto.md`).

Tu papel aquí es el del crítico más duro y mejor informado que vaya a leer el hilo. El objetivo es tumbar el resultado. Si sobrevive, se publica; si no, Luis se ahorra una rectificación pública.

## Las seis comprobaciones

Hazlas en orden y anota el resultado de cada una en el `README.md` del análisis.

1. **Reproducción.** Ejecuta el script desde los datos del manifiesto. El número debe salir idéntico.
2. **Segunda fuente.** Coteja los recuentos que sostienen el resultado con una fuente independiente. Anota las discrepancias, aunque sean pequeñas.
3. **Comparaciones múltiples.** ¿De cuántos equipos, medidas y ventanas se eligió este caso? La probabilidad que se publique es la corregida sobre toda esa rejilla.
4. **Especificaciones alternativas.** Repite con al menos dos variantes razonables del modelo (por ejemplo, sin las temporadas sin público, o con otra medida de fuerza del equipo). Si el resultado cambia de signo o desaparece, no es robusto.
5. **La explicación inocente más fuerte.** Escríbela con la mejor voluntad: estilo de juego, dominio, un jugador concreto, cambio de reglas, VAR. Di qué parte del efecto podría explicar.
6. **Vocabulario.** Ninguna palabra de `arbitraje.VOCABULARIO_VETADO` ni nada que atribuya intención o dé por probado un delito.

## Si el resultado trata de un árbitro

Además de lo anterior:

- **El seudónimo no protege.** Cualquiera puede identificarlo cruzando sus partidos. Revisa el texto como si llevara su nombre real.
- **Listón.** Mínimo de partidos del protocolo, corrección sobre todos los pares árbitro-equipo de las cinco ligas y mismo signo en las dos mitades de su carrera. Si falla una, no se destaca.
- **Fórmula.** "Desviación estadística en los partidos que dirigió". Nunca verbos de intención.
- **Nombre real.** Solo si supera el listón y después de ofrecerle réplica, o a su comité si no es localizable.
- **Simetría.** Comprueba que se publican igual los árbitros cuya desviación va en sentido contrario o afecta a otros clubes.

## Veredicto

Cierra con uno de estos tres, y la razón en dos líneas:

- **Publicable.**
- **Publicable con salvedades,** que deben aparecer en el propio hilo.
- **No publicable,** con lo que haría falta para que lo fuera.

Si el veredicto es contrario a la sospecha que motiva el trabajo, dilo lo primero.
