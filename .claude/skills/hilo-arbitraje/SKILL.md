---
name: hilo-arbitraje
description: Convertir un resultado ya auditado de la investigación sobre arbitraje en un hilo o tuit para X. Usar siempre que Luis pida el hilo, el tuit, el post o el gráfico de un dato arbitral, del protocolo o de "las reglas" del proyecto Fútbol Datos.
---

# Hilo de un resultado arbitral

Hasta que exista `PROTOCOLO.md` sellado, manda `docs/diseno.md` (en el proyecto de Claude, `diseno-proyecto.md`).

Un hilo de este proyecto se juzga por si un lector hostil puede comprobarlo, no por su alcance. Cada elemento obligatorio de abajo responde a una objeción que alguien hará en las respuestas.

## Antes de escribir

- El resultado tiene veredicto de `auditoria-anomalia`. Si no lo tiene, pásalo primero.
- Si el veredicto es "publicable con salvedades", las salvedades van en el hilo, no en una nota al final.
- Para la voz, usa la skill de estilo de Luis (`estilo-luis-sancho`) si está disponible.

## Lo que todo hilo lleva

1. **El dato con su denominador.** "X penaltis en N partidos", no "X penaltis".
2. **Los comparables.** Frente a quién y por qué esos: "de N club-temporadas de dominio parecido, ocupa el puesto X".
3. **La probabilidad corregida,** dicha en llano: cuántas veces produciría el azar algo así entre todos los casos mirados.
4. **Lo que el dato no demuestra.** Una frase, sin esconderla: no prueba intención, causa ni delito.
5. **El enlace** al commit y a la carpeta del análisis.
6. **Si es confirmatorio,** la fila completa de `RESULTADOS.md`, también cuando el resultado es nulo. Si es exploratorio, la palabra "exploratorio" en el primer tuit.

## Cómo se cuenta

- El primer tuit dice el hallazgo, no lo anuncia.
- Un gráfico por idea. El eje empieza en cero cuando se comparan cantidades. El caso destacado se ve junto a todos los comparables, no solo.
- Los resultados nulos o contrarios a la sospecha que motiva el trabajo se cuentan con el mismo cuidado y la misma extensión.
- Árbitros: seudónimo y la fórmula "desviación estadística en los partidos que dirigió".

## Lo que no puede aparecer

- Palabras de `arbitraje.VOCABULARIO_VETADO`.
- Adjetivos sobre personas o clubes.
- Cifras que no salgan del repositorio.
- Menciones a árbitros, jugadores o directivos para provocar respuesta.

## Al terminar

Guarda el texto en `publicaciones/NNN-titulo.md` con el commit que lo respalda. Luis lo publica; después se anota la URL en ese mismo fichero.
