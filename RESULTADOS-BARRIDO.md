# Resultados exploratorios: barrido

Exploratorio. El barrido es exploratorio por protocolo (sección 8): mira, en todo club de las cinco ligas, cada medida y toda ventana de 1, 3 y 5 temporadas, si el trato se aparta de lo esperable para un equipo de su nivel. Ningún hallazgo se presenta como confirmación: es una hipótesis que habría que confirmar con partidos que no se hayan usado para encontrarla. El método se fijó antes de ver ninguna celda, pero no es ciego a los nombres: la sal es pública desde el 11 de diciembre de 2026, y los contrastes A, B y C y el análisis de árbitros ya se conocían. Los contrastes confirmatorios están en `RESULTADOS.md`.

Escrito por `barrido/009-barrido/ejecucion.py` el 2026-12-18, con el commit ed74568. Las tablas completas están en `barrido/009-barrido/`.

De 22.816 celdas con valor p, superan la corrección 0, de 0 parejas distintas de club y medida. Sin ningún efecto, en 1.000 conjuntos simulados superaron la corrección 0 celdas de media (entre 0 y 0 en el 90 % central), y en el 0 % de los conjuntos se destacó alguna.

## Resumen

### Lo que no respalda la sospecha que motiva el trabajo

- FC Barcelona, penaltis: 54 celdas con valor p, 54 sin destacar.
- FC Barcelona, expulsiones: 57 celdas con valor p, 57 sin destacar.
- FC Barcelona, amarillas por falta: 57 celdas con valor p, 57 sin destacar.
- FC Barcelona, faltas: 57 celdas con valor p, 57 sin destacar.
- FC Barcelona, penaltis por tiro: 54 celdas con valor p, 54 sin destacar.

Las celdas del FC Barcelona usan los mismos partidos que los contrastes A y B de `RESULTADOS.md`: no son una comprobación independiente y no los sustituyen.

### Lo que la respaldaría

Ninguna.

### Lo demás, en cualquier sentido y con cualquier club

Ninguna.

### Lo que no se puede concluir

- 22.816 celdas con valor p no podían destacarse solas, por su suelo: véanse las notas del suelo y del valor p por clubes.
- Penaltis. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 1 temporada no se vería ni que los penaltis a favor se multiplicaran por 5, y en contra, ni que los penaltis en contra se multiplicaran por 5.
- Penaltis. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 3 temporadas no se vería ni que los penaltis a favor se multiplicaran por 5, y en contra, ni que los penaltis en contra se multiplicaran por 5.
- Penaltis. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 5 temporadas no se vería ni que los penaltis a favor se multiplicaran por 5, y en contra, ni que los penaltis en contra se multiplicaran por 5.
- Expulsiones. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 1 temporada no se vería ni que las expulsiones del rival se multiplicaran por 5, y en contra, ni que las expulsiones propias se multiplicaran por 5.
- Expulsiones. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 3 temporadas no se vería ni que las expulsiones del rival se multiplicaran por 5, y en contra, ni que las expulsiones propias se multiplicaran por 5.
- Expulsiones. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 5 temporadas no se vería ni que las expulsiones del rival se multiplicaran por 5, y en contra, ni que las expulsiones propias se multiplicaran por 5.
- Amarillas por falta. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 1 temporada no se vería ni que las amarillas por falta del rival se multiplicaran por 5, y en contra, ni que las amarillas por falta propias se multiplicaran por 5.
- Amarillas por falta. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 3 temporadas no se vería ni que las amarillas por falta del rival se multiplicaran por 5, y en contra, ni que las amarillas por falta propias se multiplicaran por 5.
- Amarillas por falta. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 5 temporadas no se vería ni que las amarillas por falta del rival se multiplicaran por 5, y en contra, ni que las amarillas por falta propias se multiplicaran por 5.
- Faltas. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 1 temporada no se vería ni que las faltas del rival se multiplicaran por 5, y en contra, ni que las faltas propias se multiplicaran por 5.
- Faltas. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 3 temporadas no se vería ni que las faltas del rival se multiplicaran por 5, y en contra, ni que las faltas propias se multiplicaran por 5.
- Faltas. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 5 temporadas no se vería ni que las faltas del rival se multiplicaran por 5, y en contra, ni que las faltas propias se multiplicaran por 5.
- Penaltis por tiro. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 1 temporada no se vería ni que los penaltis a favor por tiro se multiplicaran por 5.
- Penaltis por tiro. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 3 temporadas no se vería ni que los penaltis a favor por tiro se multiplicaran por 5.
- Penaltis por tiro. Ninguna celda supera la corrección. No indica que el trato sea normal en cada una: con 5 temporadas no se vería ni que los penaltis a favor por tiro se multiplicaran por 5.

## Notas

- **Suelo.** Con 10.000 conjuntos el valor p de una celda no baja de 1/10.001, y con 22.816 celdas una sola se destaca si al menos 46 quedan a la vez en ese valor: una celda aislada no podía destacarse.
- **Por clubes.** En 3.023 celdas decide el valor p por clubes, porque las temporadas de un mismo club se parecen entre sí; con entre 14 y 179 clubes comparables no baja de 0,0056: esas celdas no podían destacarse solas.
- **Calibración.** La calibración simula con el modelo, que por construcción acierta: no recoge lo que el modelo no capta, como el estilo de juego, ni que las temporadas de un mismo club se parezcan entre sí. Donde se parecen poco, con la correlación entre 0 y 0,2, el valor p de los conjuntos sigue siendo algo optimista.
- **Solape.** Las ventanas se solapan: una sola temporada extrema puede hacer destacar una celda de una temporada, varias de tres y varias de cinco del mismo club y medida. Por eso se dan también las parejas distintas de club y medida.
- **Una temporada y por clubes.** En 1.394 celdas de una temporada decide el valor p por clubes, que compara esa temporada con el total de varias temporadas de cada club comparable: es una comparación conservadora.
- **Comparables.** Los partidos del club entran en sus comparables por la fila del rival: el protocolo solo excluye sus club-temporadas.
- **Intervalo.** Con una temporada no hay intervalo; con tres, sale de solo tres temporadas.
- **Puesto.** El puesto se cuenta desde el más favorable: el puesto 1 es el del estadístico más alto entre el club y sus comparables.
- **Lo ya visto.** De las cifras de clubes que el autor conocía (secciones 7, 8 y 10 de `docs/hechos-verificados.md`), 0 coinciden con una celda destacada y 100 con una que no lo está: se presentan como comprobación de datos ya publicados, no como hallazgo. Los contrastes A, B y C y el análisis de árbitros ya estaban vistos.
- **Nivel.** Sin ningún efecto, una celda quedó por debajo de 0,05 sin corregir entre 0,0506 y 0,0514 de las veces, según la medida y la ventana.

## Celdas destacadas

Ninguna.

Las demás celdas, destacadas o no, están en `celdas.csv`. Que una celda no se destaque no indica que el trato sea normal.

## Robustez

De 6.168 repeticiones de robustez, 0 cambian entre destacarse y no destacarse, 0 cambian el signo del efecto de una celda destacada y 1.308 quedan sin contraste, con su motivo en `robustez.csv`. Cada repetición rehace la corrección con ella en el lugar de la principal y no la sustituye; todas están en `robustez.csv`. Las que tocan una celda destacada, antes o después:

Ninguna.
