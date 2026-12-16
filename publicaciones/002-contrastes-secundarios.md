# 002 · Contrastes secundarios y control europeo

bloque: secundario
fuentes: RESULTADOS.md, analisis/006-contrastes/README.md, docs/hechos-verificados.md
respaldo: 4a0f7ec (ejecución única del 11 de diciembre de 2026, con el código de metodo-v1.0, afd7120)
auditoria: analisis/006-contrastes/README.md, «Publicable con salvedades»
salvedades: 002-1, 002-2, 002-3, 002-4, 002-5, 002-6, 002-7
estado: aprobado
url:

---

1/ Secundario. Ninguna secundaria rechaza una vez corregida: ni las 9 de liga ni las 5 europeas con valor p. Sin corregir, dos tienen el valor p que decide por debajo de 0,05, una en cada sentido: 0,0278 a favor del club (corregida 0,1389) y 0,0455 en contra (corregida 0,1667) 🧵

---

2/ Es secundario: nada de este hilo confirma ni descarta nada. Primera parte, las secundarias de liga: el FC Barcelona frente a club-temporadas de dominio parecido, con Benjamini-Hochberg entre las 9. A es 2005/06–2017/18 y B, 2018/19–2025/26.

---

3/ Amarillas por falta (del rival frente a propias):

👉 A: 494 partidos y 106 club-temporadas de 17 clubes. -0,0899, p por clubes 0,6667, corregida 0,7500. Puesto 13 de 18.
👉 B: 304 partidos, 110 de 17 clubes. -0,4599, p por clubes 0,0556, corregida 0,1667. Puesto 18 de 18.

---

4/ Faltas, a favor menos en contra:

👉 A: 494 partidos y 106 club-temporadas de 17 clubes. Efecto +2,6885, p por clubes 0,0556, corregida 0,1667. Puesto 1 de 18.
👉 B: 304 partidos, 110 de 17 clubes. Efecto +1,4180, p por clubes 0,2222, corregida 0,3333. Puesto 2 de 18.

---

5/ Penaltis a favor por tiro propio (A, desde 2006/07):

👉 A: 456 partidos y 109 club-temporadas de 17 clubes. Efecto +0,0272, p 0,1223, corregida 0,2751. Puesto 2 de 18.
👉 B: 304 partidos, 104 de 18 clubes. Efecto -0,0491, p 0,0455, corregida 0,1667. Puesto 19 de 19.

---

6/ C, árbitros veteranos frente a nuevos (205 y 99 partidos; permutaciones dentro de cada temporada), con la p corregida:

👉 Amarillas por falta: -0,3624, p 0,2763.
👉 Faltas: -0,3172, p 0,7500.
👉 Penaltis por tiro: -0,0005, p 0,9911.

Un resultado nulo en C dice muy poco.

---

7/ El efecto con su intervalo, las nueve juntas y con la línea del cero 👇

[Imagen: 002-efecto]

---

8/ Ojo con amarillas por falta y faltas, en A y B. Ahí decide el valor p por clubes, y con 17 clubes comparables el más extremo se queda en 0,0556, así que no podían rechazar en ningún sentido. Se leen por el puesto. El optimista, por club-temporadas, va en la tabla.

---

9/ En faltas, sin ningún efecto, la simulación rechazó 0,0007 de las veces en A y 0,0005 en B: la varianza de sus anomalías es 3,495 veces la que espera el modelo. El valor p sale de los comparables reales y no depende de eso; la cifra de efecto detectable sí, y es optimista.

---

10/ Los puestos extremos van en los dos sentidos y ninguno es un hallazgo (el de Europa, más abajo):

👉 Favorable: el primero de 18 en faltas de A.
👉 Desfavorables: el último de 18 en amarillas por falta de B y el último de 19 en penaltis por tiro de B.

---

11/ ¿Por qué el primero en faltas de A? Una explicación inocente posible: quien tiene el balón casi todo el partido y juega en campo contrario recibe más faltas, y el modelo mide el nivel con el Elo, no la posesión. Al revés, quien tira de lejos tiene menos penaltis por tiro.

---

12/ Segunda parte, el control europeo: el trato al club en su liga frente al de Europa, donde los árbitros no dependen del comité de su país. El efecto es liga menos Europa por partido, positivo si la liga es más favorable. Benjamini-Hochberg entre sus 5 con valor p.

---

13/ Con 33 a 35 clubes comparables, el valor p no baja de 0,0278, y con la corrección sólo se rechaza alguno si el club es el más extremo de todos en 3 o más. Dice muy poco: sólo vería que el recuento a favor se multiplicara por 1,75 o más, y en algún club ni con 3.

---

14/ A, los años de los pagos:

👉 Penaltis: 456 de liga y 135 europeos, 35 clubes. -0,0115, p 0,7222, corregida 0,7647. Puesto 24 de 36.
👉 Expulsiones: 494 y 138, 35 clubes. -0,0431, p 0,2500, corregida 0,4167. Puesto 32 de 36.
👉 Amarillas por falta: descriptivo, con 8 clubes.

---

15/ B, después:

👉 Penaltis: 304 y 71, 33 clubes. +0,0161, p 0,7647, corregida 0,7647. Puesto 11 de 34.
👉 Expulsiones: 304 y 85, 35 clubes. +0,1264, p 0,0278, corregida 0,1389. Puesto 1 de 36.
👉 Amarillas por falta: 304 y 85, 35 clubes. -0,3865, corregida 0,4167. 32 de 36.

---

16/ El club entre todos sus comparables, por la diferencia tipificada, que es la que da el puesto 👇

[Imagen: 002-europa]

---

17/ ¿Y las expulsiones de B, el primero de 36? Es el más extremo en el sentido favorable, también en sus 4 repeticiones, y su valor p es el mínimo que admite el contraste. No rechaza: con la corrección tendría que ser el más extremo en 3 o más de los 5.

---

18/ Una explicación inocente posible: son 85 partidos europeos y las expulsiones son sucesos raros, así que pocas tarjetas mueven la tasa. El intervalo, de +0,0261 a +0,2224, es ancho y no contiene el cero, pero decide el puesto frente a 35 clubes, y con la corrección no basta.

---

19/ Además, el marcador no está en el modelo, los dos lados salen de fuentes distintas y en A el signo es el contrario. Y lo de España frente a Europa ya circulaba: es la afirmación 15 de mi lista de «Lo ya visto» y la 17, que añadí después. Es comprobación, no hallazgo.

---

20/ Y me toca reconocer que esa lista estaba incompleta: conocía antes cuatro fuentes más, entre ellas la de la 17, y las añadí tras el desvelado. No cambian ningún contraste.

Repeticiones: ninguna cambia un veredicto; tres cambian el signo del efecto, todo en la tabla.

---

21/ Una anomalía estadística no prueba intención ni delito. La causa judicial sigue abierta y rige la presunción de inocencia.

La ejecución, la tabla y la auditoría, con sus salvedades 👇
https://github.com/luissancho/datos-arbitraje/commit/4a0f7ec
https://github.com/luissancho/datos-arbitraje/tree/aee5ece/analisis/006-contrastes

## Comprobaciones

- Tuit 1: README del 006, «Resultado» («Tampoco rechaza, una vez corregido, ninguno de los 9 secundarios de liga ni de los 5 del control europeo que tienen valor p; sin corregir, dos de ellos tienen el valor p que decide por debajo de 0,05, uno en cada sentido»); las cifras son `europa-B-expulsiones-principal` (0,0278 y 0,1389) y `B-penaltis_por_tiro-principal` (0,0455 y 0,1667) de `RESULTADOS.md`. Sus partidos y comparables van en los tuits 5 y 15.
- Tuit 2: `RESULTADOS.md`, «Secundario»; salvedad 002-1.
- Tuits 3 a 6: las nueve filas de secundarias de liga de `RESULTADOS.md`. En C, el tuit da solo la p corregida (0,2763, 0,7500 y 0,9911); la sin corregir está en la tabla. «Un resultado nulo en C dice muy poco»: lecturas de las tres secundarias de C. En las cuatro marcadas como optimistas se da el valor p por clubes, que es el que decide (columna «p»: «optimista; decide el de clubes»). Tuit 3, la medida: `PROTOCOLO.md`, sección 5.
- Tuit 7: la imagen es `publicaciones/graficos/002-efecto` (efecto e intervalo de las nueve, de `RESULTADOS.md` y `resultados.csv`).
- Tuit 8: salvedad 002-4; README del 006, «Límites que se ven con el resultado delante».
- Tuit 9: nota de faltas de `RESULTADOS.md` (también «el valor p sale de los comparables reales y no depende de esa varianza»); salvedad 002-5.
- Tuit 10: salvedad 002-3, sin los dos del control europeo, que van en los tuits 15 y 17.
- Tuit 11: README del 006, «Auditoría», punto 5.
- Tuits 12 y 13: `PROTOCOLO.md`, sección 14; nota «Control europeo» de `RESULTADOS.md`; lecturas de cada contraste europeo («desde 1,75 […] y en algún club ni multiplicándose por 3»); salvedad 002-2.
- Tuits 14 y 15: las seis filas del control europeo de `RESULTADOS.md`. En `europa-B-amarillas_por_falta-principal` el tuit no da el valor p sin corregir (0,1667) por largo; está en la tabla.
- Tuit 16: la imagen es `publicaciones/graficos/002-europa`, con `tipificada` de `analisis/006-contrastes/descriptivo_europa.csv` (adenda del plan 6, decisión 2).
- Tuit 17: README del 006, «Resultado» (`europa-B-expulsiones-principal`).
- Tuit 18: README del 006, «Auditoría», punto 5 y fe de erratas 4 («sucesos raros», sin contar las expulsiones); el intervalo y los 35 clubes, fila `europa-B-expulsiones-principal` de `RESULTADOS.md`; «con la corrección no basta», README del 006, «Resultado».
- Tuit 19: README del 006, «Auditoría», punto 5 (marcador, fuentes, signo de A), y «Lo ya visto»; `docs/hechos-verificados.md`, secciones 7 (n.º 15) y 8 (n.º 17, «anotado después del desvelado»); salvedad 002-6.
- Tuit 20: salvedad 002-7; `docs/hechos-verificados.md`, sección 8. Las tres repeticiones que cambian el signo y son de este bloque: `C-penaltis_por_tiro-sin_publico`, `C-penaltis_por_tiro-con_estadisticas` y `europa-B-penaltis-sin_elo` (README del 006, «Resultado»).
- Tuit 21: `README.md`, regla 5.
