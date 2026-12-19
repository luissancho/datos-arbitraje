# 005 · Barrido

bloque: exploratorio
fuentes: RESULTADOS-BARRIDO.md, barrido/009-barrido/README.md
respaldo: a276a3f (ejecución única del 18 de diciembre de 2026, código de metodo-barrido-v1.0, ed74568)
auditoria: barrido/009-barrido/README.md, «Publicable con salvedades»
salvedades: 005-1, 005-2, 005-3, 005-4, 005-5, 005-6, 005-7
estado: aprobado
url:

---

1/ Exploratorio. He mirado a todos los clubes de las cinco ligas, por medida y en ventanas de 1, 3 y 5 temporadas: 22.816 celdas. No se destaca ninguna, tampoco de las 279 del FC Barcelona: nada respalda un trato favorable. Ni lo descarta: ninguna podía destacarse sola 🧵

---

2/ Es exploratorio por protocolo: nada de aquí confirma ni descarta nada. Y no es ciego a los nombres: el método se fijó antes de ver ninguna celda, con su propia etiqueta, pero la sal, los contrastes A, B y C y el análisis de árbitros ya eran públicos.

---

3/ ¿Qué es una celda? Un club, una medida (penaltis, expulsiones, amarillas por falta, faltas y penaltis por tiro) y una ventana. Su saldo frente a lo esperable se compara con 100 club-temporadas o más de otros clubes de dominio parecido, con 10.000 conjuntos sacados de ellas.

---

4/ Una sola corrección para toda la rejilla, fijada antes: Benjamini-Hochberg sobre las 22.816 celdas.

Y aquí está el problema: con 10.000 conjuntos el valor p tiene un mínimo, y para que la corrección destacara alguna celda tenían que quedar 46 a la vez en ese mínimo.

---

5/ Por eso el nulo no dice que el trato sea normal en ninguna celda. Como era de esperar, en 1.000 conjuntos simulados sin ningún efecto no se destacó ninguna, y la potencia es nula: ni que los penaltis a favor se multiplicaran por 5 se vería.

---

6/ ¿Entonces para qué sirve? Para ver qué queda más cerca del umbral, que el texto fijado no dice y la auditoría sí.

La p corregida más baja de la rejilla es 0,0671 y la comparten 34 celdas, las que quedaron en ese mínimo. La siguiente es 0,1113.

---

7/ Esas 34 van en los dos sentidos: 24 a favor del club y 10 en contra, de 21 clubes de las cinco ligas; 21 son de una temporada, 5 de tres y 8 de cinco. Ninguna es un hallazgo.

Con lo publicado no se sabe si 34 son más de las que daría el azar: saberlo pide otro plan.

---

8/ Tres son del FC Barcelona, a su favor, en una temporada de 38 partidos. Anomalía del saldo por partido:

👉 Penaltis 2015/16: +0,366
👉 Penaltis por tiro 2015/16: +0,316
👉 Expulsiones 2016/17: +0,201

El primero ante 111 club-temporadas de 17 clubes (101 de 16, expulsiones).

---

9/ ¿Hubo un trato favorable esas temporadas? No se puede decir. Con una temporada, cada conjunto es una sola club-temporada, así que basta con superar a todas las comparables para caer en el mínimo. Ese valor p es optimista; se sabía antes de ver ninguna celda y se dejó así.

---

10/ Su valor p por clubes, que no tiene ese problema, es el mínimo que permiten 17 y 16 clubes comparables: 0,0556 y 0,0588. Es lo más bajo que podía salir, y ni sin corregir baja de 0,05.

---

11/ El modelo ajusta por el Elo, no por cuánto juega un equipo cerca del área rival, que da más penaltis a favor y menos en contra. Ese Barcelona está entre las club-temporadas más dominantes; entre sus comparables las hay menos dominantes. Cuánto pesa no se ha medido.

---

12/ Y son la temporada más extrema de un periodo de doce o trece. Como todas las del Barcelona, usan los partidos de los contrastes A y B, confirmatorios: no son una comprobación independiente ni los sustituyen. El A no rechaza ni en penaltis ni en expulsiones.

---

13/ Las ventanas se solapan: una temporada extrema empuja a las que la contienen. Las nueve de tres temporadas que contienen esas temporadas también dejan primero al Barcelona, pero ninguna ventana suya de tres o cinco baja de una p corregida de 0,1573.

---

14/ Algo que tienes que saber: antes de empezar yo conocía cifras de penaltis y expulsiones del Barcelona de esas temporadas (están en el repositorio). En las 5 celdas que las contienen es el primero de sus comparables y ninguna se destaca: la p corregida más baja es 0,3476.

---

15/ Límites:

👉 La calibración simula cada medida por separado y con el modelo, que no recoge el estilo de juego.
👉 En 3.023 celdas decide el valor p por clubes: tampoco podían destacarse solas.

---

16/ De 6.168 repeticiones de robustez, ninguna cambia el veredicto y 1.308 quedan sin contraste. 858 cambian el signo del efecto, todas en celdas que no se destacan y ninguna de las 34 del mínimo; 9 son del Barcelona, al quitar las temporadas sin público.

---

17/ Una anomalía estadística no prueba intención, causa ni delito. Rige la presunción de inocencia.

Las 22.816 celdas, de todos los clubes y en los dos sentidos, las 34 del mínimo y la auditoría con sus salvedades 👇
https://github.com/luissancho/datos-arbitraje/commit/a276a3f
https://github.com/luissancho/datos-arbitraje/tree/6a893fb/barrido/009-barrido

## Comprobaciones

Las salvedades 005-1 a 005-7 son las siete del «Veredicto» del README del 009, en su orden.

- Tuit 1: README del 009, «Resultado» (22.816 celdas, ninguna destacada, 279 del FC Barcelona, «nada respalda la sospecha que motiva el trabajo, y nada la descarta», «con el protocolo ninguna celda podía destacarse sola»); `RESULTADOS-BARRIDO.md`, cabecera (ventanas de 1, 3 y 5 temporadas).
- Tuit 2: salvedad 005-1; `RESULTADOS-BARRIDO.md`, cabecera («no es ciego a los nombres: la sal es pública desde el 11 de diciembre de 2026, y los contrastes A, B y C y el análisis de árbitros ya se conocían»). La etiqueta no va escrita: el tuit 16 enlaza la carpeta.
- Tuit 3: README del 009, «Método», punto 6 (comparables en la banda de dominio, ensanchada hasta 100; 10.000 conjuntos); las cinco medidas, de `RESULTADOS-BARRIDO.md`, resumen.
- Tuit 4: README del 009, «Auditoría», punto 3 (una sola corrección de Benjamini-Hochberg, m = 22.816, fijada antes de la etiqueta); `RESULTADOS-BARRIDO.md`, nota «Suelo» (46 a la vez en el mínimo). El valor del mínimo no va escrito: `comprobar.py` no lee «1/10.001» como cifra.
- Tuit 5: salvedad 005-2; README del 009, «Resultado» (1.000 conjuntos simulados, potencia nula, «Este nulo no dice que el trato sea normal en ninguna celda»); `RESULTADOS-BARRIDO.md`, «Lo que no se puede concluir» (penaltis a favor por 5).
- Tuits 6 y 7: salvedad 005-3 («ninguna como hallazgo», en el tuit 7); README del 009, «Resultado» («Lo más cerca del umbral, que el texto fijado no dice»: 0,0671, 34, 0,1113, 24 y 10, 21 clubes, 21, 5 y 8) y «Auditoría», punto 3 (la calibración no guarda cuántas caen en el mínimo).
- Tuit 8: README del 009, «Resultado» y la tabla de las 34 celdas (filas del FC Barcelona; «efecto: anomalía media del saldo por partido»).
- Tuit 9: salvedad 005-4 («se dejó así por no proponer la Desviación 8», decidido en la puerta 2, antes de la ejecución); README del 009, «Auditoría», punto 5, «El valor p de una temporada es optimista».
- Tuit 10: README del 009, «Resultado» (0,0556 y 0,0588) y «Auditoría», punto 5 («ese mínimo no baja de 0,05 ni sin corregir»).
- Tuit 11: README del 009, «Auditoría», punto 5, «Juego y dominio» («Qué parte del efecto explica esto no se ha medido»).
- Tuit 12: salvedad 005-5; `RESULTADOS-BARRIDO.md`, resumen («usan los mismos partidos que los contrastes A y B de `RESULTADOS.md`: no son una comprobación independiente y no los sustituyen»); README del 009, «Auditoría», punto 5, «Elegir la mejor temporada».
- Tuit 13: README del 009, «Auditoría», punto 5, «Una temporada empuja las ventanas que la contienen», y «Resultado» (las nueve ventanas de tres temporadas, en la misma medida; 0,1573).
- Tuit 14: salvedad 005-6; README del 009, «Lo ya visto» (5 celdas del FC Barcelona de lo ya visto, «En todas es el primero de sus comparables», ninguna destacada, p corregida más baja 0,3476; secciones 7 y 8 de `docs/hechos-verificados.md`).
- Tuit 15: salvedad 005-7; `RESULTADOS-BARRIDO.md`, notas «Por clubes» (3.023, «esas celdas no podían destacarse solas») y «Calibración», y «Robustez» (6.168 y 1.308).
- Tuit 16: README del 009, «Auditoría», punto 4 (6.168, 1.308; 858 cambian el signo del efecto de una celda que no se destaca, ninguna de las 34 del mínimo; 9 del FC Barcelona, al quitar las temporadas sin público) y «Fe de erratas»; `RESULTADOS-BARRIDO.md`, «Robustez» (0 cambian entre destacarse y no destacarse).
- Tuit 17: `README.md`, regla 5; `RESULTADOS-BARRIDO.md`, «Celdas destacadas» (todas en `celdas.csv`); README del 009, tabla de las 34 celdas del mínimo y «Simetría».
