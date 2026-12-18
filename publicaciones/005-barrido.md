# 005 · Barrido

bloque: exploratorio
fuentes: RESULTADOS-BARRIDO.md, barrido/009-barrido/README.md
respaldo: a276a3f (ejecución única del 18 de diciembre de 2026, código de metodo-barrido-v1.0, ed74568)
auditoria: barrido/009-barrido/README.md, «Publicable con salvedades»
salvedades: 005-1, 005-2, 005-3, 005-4, 005-5, 005-6, 005-7
estado: borrador
url:

---

1/ Exploratorio. He mirado a todos los clubes de las cinco ligas, en cada medida y en ventanas de 1, 3 y 5 temporadas: 22.816 celdas. No se destaca ninguna, tampoco ninguna de las 279 del FC Barcelona. Pero con este método ninguna podía destacarse sola, y eso va lo primero 🧵

---

2/ Es exploratorio por protocolo: nada de aquí confirma ni descarta nada. Y no es ciego a los nombres: el método se fijó antes de ver ninguna celda, con su propia etiqueta, pero la sal y los contrastes A, B y C ya eran públicos.

---

3/ ¿Qué es una celda? Un club, una medida (penaltis, expulsiones, amarillas por falta, faltas y penaltis por tiro) y una ventana. Su saldo frente a lo esperable se compara con 100 club-temporadas o más de otros clubes de dominio parecido, con 10.000 conjuntos sacados de ellas.

---

4/ Una sola corrección para toda la rejilla, fijada antes: Benjamini-Hochberg sobre las 22.816 celdas.

Y aquí está el problema: con 10.000 conjuntos el valor p tiene un mínimo, y para que la corrección destacara alguna celda tenían que quedar 46 a la vez en ese mínimo.

---

5/ Por eso el nulo no dice que el trato sea normal en ninguna celda. En 1.000 conjuntos simulados sin ningún efecto no se destacó ninguna, y la potencia es nula: ni que los penaltis a favor se multiplicaran por 5 se vería.

---

6/ ¿Entonces para qué sirve? Para ver qué queda más cerca del umbral, que el texto fijado no dice y la auditoría sí.

La p corregida más baja de la rejilla es 0,0671 y la comparten 34 celdas, las que quedaron en ese mínimo. La siguiente es 0,1113.

---

7/ Esas 34 van en los dos sentidos: 24 a favor del club y 10 en contra, de 21 clubes de las cinco ligas. 21 son de una temporada, 5 de tres y 8 de cinco.

Con lo publicado no se sabe si 34 son más de las que daría el azar: saberlo pide un cálculo nuevo, con su plan.

---

8/ Tres son del FC Barcelona, a su favor, de una temporada de 38 partidos (saldo por partido):

👉 Penaltis, 2015/16: +0,366
👉 Penaltis por tiro, 2015/16: +0,316
👉 Expulsiones, 2016/17: +0,201

Primero en las tres, ante 111 club-temporadas de 17 clubes (101 de 16, expulsiones).

---

9/ ¿Quiere decir que hubo un trato favorable esas temporadas? No se puede decir. Con una temporada, cada conjunto es una sola club-temporada, así que basta con superar a todas las comparables para caer en el mínimo. Ese valor p es optimista, y se dejó así.

---

10/ Su valor p por clubes, que no tiene ese problema, es el mínimo que permiten 17 y 16 clubes comparables: 0,0556 y 0,0588. Ni sin corregir baja de 0,05.

---

11/ Además, el modelo ajusta por el Elo, no por cuánto juega un equipo cerca del área contraria ni por cuánto tiene el balón. El Barcelona de esas temporadas está entre las club-temporadas más dominantes: para reunir 100 comparables entraron otras menos dominantes que la suya.

---

12/ Y son la temporada más extrema de un periodo de doce o trece. Usan los mismos partidos que el contraste A, confirmatorio, que no rechaza ni en penaltis ni en expulsiones. No lo sustituyen.

---

13/ Las ventanas se solapan: una temporada extrema empuja a las que la contienen. Las nueve de tres temporadas que contienen esas temporadas también dejan primero al Barcelona, pero ninguna ventana suya de tres o cinco baja de una p corregida de 0,1573.

---

14/ Algo que tienes que saber: yo conocía antes de empezar cifras de penaltis y expulsiones del Barcelona de esas temporadas, y están anotadas en el repositorio. Ninguna de esas celdas se destaca: la p corregida más baja es 0,3476.

---

15/ Límites:

👉 La calibración simula cada medida por separado y con el modelo, que no recoge el estilo de juego.
👉 En 3.023 celdas decide el valor p por clubes: tampoco podían destacarse solas.
👉 De 6.168 repeticiones de robustez, ninguna cambia nada (1.308, sin contraste).

---

16/ Una anomalía estadística no prueba intención, causa ni delito. Rige la presunción de inocencia.

Las 22.816 celdas, de todos los clubes y en los dos sentidos, y la auditoría con sus salvedades 👇
https://github.com/luissancho/datos-arbitraje/commit/a276a3f
https://github.com/luissancho/datos-arbitraje/tree/4efa07f/barrido/009-barrido

## Comprobaciones

Las salvedades 005-1 a 005-7 son las siete del «Veredicto» del README del 009, en su orden.

- Tuit 1: README del 009, «Resultado» (22.816 celdas, ninguna destacada, 279 del FC Barcelona, «con el protocolo ninguna celda podía destacarse sola»); `RESULTADOS-BARRIDO.md`, cabecera (ventanas de 1, 3 y 5 temporadas).
- Tuit 2: salvedad 005-1; `RESULTADOS-BARRIDO.md`, cabecera («no es ciego a los nombres: la sal es pública desde el 11 de diciembre de 2026, y los contrastes A, B y C y el análisis de árbitros ya se conocían»). La etiqueta no va escrita: el tuit 16 enlaza la carpeta.
- Tuit 3: README del 009, «Método», punto 6 (comparables en la banda de dominio, ensanchada hasta 100; 10.000 conjuntos); las cinco medidas, de `RESULTADOS-BARRIDO.md`, resumen.
- Tuit 4: README del 009, «Auditoría», punto 3 (una sola corrección de Benjamini-Hochberg, m = 22.816, fijada antes de la etiqueta); `RESULTADOS-BARRIDO.md`, nota «Suelo» (46 a la vez en el mínimo). El valor del mínimo no va escrito: `comprobar.py` no lee «1/10.001» como cifra.
- Tuit 5: salvedad 005-2; README del 009, «Resultado» (1.000 conjuntos simulados, potencia nula, «Este nulo no dice que el trato sea normal en ninguna celda»); `RESULTADOS-BARRIDO.md`, «Lo que no se puede concluir» (penaltis a favor por 5).
- Tuits 6 y 7: salvedad 005-3; README del 009, «Resultado» («Lo más cerca del umbral, que el texto fijado no dice»: 0,0671, 34, 0,1113, 24 y 10, 21 clubes, 21, 5 y 8) y «Auditoría», punto 3 (la calibración no guarda cuántas caen en el mínimo).
- Tuit 8: README del 009, «Resultado» y la tabla de las 34 celdas (filas del FC Barcelona).
- Tuit 9: salvedad 005-4; README del 009, «Auditoría», punto 5, «El valor p de una temporada es optimista».
- Tuit 10: README del 009, «Resultado» (0,0556 y 0,0588) y «Auditoría», punto 5 («ese mínimo no baja de 0,05 ni sin corregir»).
- Tuit 11: README del 009, «Auditoría», punto 5, «Juego y dominio».
- Tuit 12: salvedad 005-5; README del 009, «Auditoría», punto 5, «Elegir la mejor temporada».
- Tuit 13: README del 009, «Auditoría», punto 5, «Una temporada empuja las ventanas que la contienen», y «Resultado» (las nueve ventanas de tres temporadas, en la misma medida; 0,1573).
- Tuit 14: salvedad 005-6; README del 009, «Lo ya visto» (5 celdas del FC Barcelona de lo ya visto, ninguna destacada, p corregida más baja 0,3476; secciones 7 y 8 de `docs/hechos-verificados.md`).
- Tuit 15: salvedad 005-7; `RESULTADOS-BARRIDO.md`, notas «Por clubes» (3.023, «esas celdas no podían destacarse solas») y «Calibración», y «Robustez» (6.168 y 1.308).
- Tuit 16: `README.md`, regla 5; `RESULTADOS-BARRIDO.md`, «Celdas destacadas» (todas en `celdas.csv`); README del 009, «Simetría».
