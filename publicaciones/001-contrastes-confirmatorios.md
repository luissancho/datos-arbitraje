# 001 · Contrastes confirmatorios

bloque: confirmatorio
fuentes: RESULTADOS.md, analisis/006-contrastes/README.md, docs/hechos-verificados.md
respaldo: 4a0f7ec (ejecución única del 11 de diciembre de 2026, con el código de metodo-v1.0, afd7120)
auditoria: analisis/006-contrastes/README.md, «Publicable con salvedades»
salvedades: 001-1, 001-2, 001-3, 001-4, 001-5, 001-6, 001-7, 001-8, 001-9
estado: aprobado
url:

---

1/ Ninguno de los seis contrastes confirmatorios rechaza, ni antes ni después de corregir. Penaltis y expulsiones del FC Barcelona en Liga: 456 y 494 partidos de los años de los pagos con dato, 304 después. La sospecha que motiva el trabajo no queda respaldada con estos datos 🧵

---

2/ Cómo leer cada contraste. El efecto es la anomalía del saldo por partido: lo observado menos lo esperable para un equipo de su nivel. Positivo es favorable al club. La p corregida es con Holm entre los seis. Aquí van las seis filas completas 👇

[Imagen: 001-filas]

---

3/ A, penaltis, 2006/07–2017/18: 456 partidos en 12 temporadas, frente a 109 club-temporadas de 17 clubes (banda 0,7).

Efecto +0,0201 (IC 95 % de -0,0490 a +0,1021). p 0,4440, corregida 1,0000. Puesto 6 de 18; p por clubes 0,4444.

No se rechaza.

---

4/ A, expulsiones, 2005/06–2017/18: 494 partidos en 13 temporadas, frente a 110 club-temporadas de 18 clubes (banda 0,6).

Efecto +0,0427 (de +0,0010 a +0,0867). p 0,0698, corregida 0,3492. Puesto 2 de 19; p por clubes 0,1053.

No se rechaza.

---

5/ B, penaltis, 2018/19–2025/26: 304 partidos en 8 temporadas, frente a 104 club-temporadas de 18 clubes (banda 0,5).

Efecto -0,0219 (de -0,0784 a +0,0261), el signo desfavorable. p 0,5324, corregida 1,0000. Puesto 15 de 19; p por clubes 0,5263.

No se rechaza.

---

6/ B, expulsiones, 2018/19–2025/26: 304 partidos en 8 temporadas, frente a 112 club-temporadas de 18 clubes (banda 0,5).

Efecto +0,0239 (de -0,0295 a +0,0781). p 0,3940, corregida 1,0000. Puesto 3 de 19; p por clubes 0,3158.

No se rechaza.

---

7/ C, penaltis, 2018/19–2025/26: 205 partidos con árbitros veteranos y 99 con nuevos. Comparables: permutaciones dentro de cada temporada.

Efecto +0,0519 (de -0,0572 a +0,1485). p 0,4094, corregida 1,0000.

No se rechaza.

---

8/ C, expulsiones: los mismos 205 y 99 partidos.

Efecto -0,1083 (de -0,2362 a -0,0003), el signo contrario al del mecanismo: el saldo es menos favorable al club con veteranos que con nuevos. p 0,0582, corregida 0,3492. Es el valor p más bajo de los seis.

No se rechaza.

---

9/ Los seis efectos con su intervalo y la línea del cero 👇

[Imagen: 001-efecto]

Ni B ni C rechazan: es el indicio fijado de que no hay persistencia, dentro de lo que se puede detectar. En B se escaparía un efecto menor que el detectable, y C sólo vería efectos mucho mayores.

---

10/ ¿Quiere decir esto que no hubo nada? No, eso no lo puede decir. No rechazar no es descartar: pasaría inadvertido un efecto menor que el detectable 8 de cada 10 veces, que en A y B va de multiplicar por 1,40 a multiplicar por 1,75 el recuento que favorece al club.

---

11/ En C es peor: sólo detectaría que los penaltis a favor se multiplicaran por 2,50 o más y las expulsiones del rival por 2,80 o más. Un resultado nulo en C dice muy poco.

---

12/ ¿Y las expulsiones de A, p 0,0698? Cerca de 0,05, sin cruzarlo. Su intervalo no contiene el cero (el de C tampoco, en el otro sentido), pero decide el valor p frente a los comparables. Sin efecto, en la simulación rechazaron entre 0,0300 y 0,0720 de las veces, según el club.

---

13/ Las repeticiones de las expulsiones de A van en los dos sentidos: con los tiros, +0,0196 (p 0,4395); con el modelo ajustado sin el club, +0,0446 (p 0,0568). Ninguna sustituye a la principal. Una explicación inocente posible: quien domina provoca más segundas amarillas.

---

14/ Ninguna repetición de robustez cambia un veredicto: sin las temporadas con fuente de recambio, sin las temporadas sin público, con los tiros, con el modelo ajustado sin los partidos del club, etc. Una cambia el signo del efecto: B penaltis sin público, +0,0014.

---

15/ Lo que esto no cubre:

👉 Los primeros años de los pagos: ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07.
👉 Sólo penaltis y expulsiones, en liga: es una parte del arbitraje, no todo.

---

16/ 👉 El Elo sale de los resultados: si el trato arbitral hubiera movido resultados, parte de ese efecto estaría ya dentro de lo que el modelo espera.
👉 Quien lea el repositorio no puede repetir los contrastes: las tablas cegadas no están en git, están sus huellas.

---

17/ Y una que me toca a mí: la lista de cifras que yo conocía antes de empezar, «Lo ya visto», estaba incompleta. Conocía cuatro fuentes más, que añadí después del desvelado. No cambian ningún contraste, pero lo tienes que saber.

---

18/ Una anomalía estadística no prueba intención ni delito, y aquí ningún contraste rechaza. La causa judicial sigue abierta y rige la presunción de inocencia.

La ejecución, la tabla y la auditoría, con sus salvedades 👇
https://github.com/luissancho/datos-arbitraje/commit/4a0f7ec
https://github.com/luissancho/datos-arbitraje/tree/aee5ece/analisis/006-contrastes

---

19/ En definitiva, el resultado no respalda la sospecha, y se publica con el mismo cuidado que si la respaldara. En el siguiente hilo, los contrastes secundarios y el control europeo, cada uno en su sitio 👇

## Comprobaciones

- Tuit 1: `RESULTADOS.md`, resumen («Contrastes que rechazan con efecto favorable: Ninguno») y filas confirmatorias (456, 494 y 304 partidos); README del 006, «Resultado» («Ninguno de los 6 confirmatorios rechaza su hipótesis nula, ni antes ni después de corregir» y «la sospecha que motiva el trabajo no queda respaldada»).
- Tuit 2: `RESULTADOS.md`, sección «Confirmatorio» (signo, Holm entre los seis). La imagen es `publicaciones/graficos/001-filas` (las seis filas completas de `RESULTADOS.md`, sin la columna `publicado`), hecha con `graficos.py --png`; la línea «[Imagen: …]» no es texto del tuit.
- Tuits 3 a 8: las seis filas de `RESULTADOS.md`, columna a columna. Tuit 8, el signo: README del 006, «Resultado», y la fe de erratas 2 (el saldo, no uno de los dos recuentos); «el valor p más bajo de los seis»: fe de erratas 1.
- Tuit 9: la imagen es `publicaciones/graficos/001-efecto`; «Ni B ni C rechazan» y lo que sigue: nota «Ni B ni C rechazan» de `RESULTADOS.md`.
- Tuit 10: salvedad 001-1 (README del 006, «Veredicto», 1).
- Tuit 11: nota «Hipótesis C» de `RESULTADOS.md`; salvedad 001-3.
- Tuit 12: salvedades 001-9 y 001-5; README del 006, «Límites que se ven con el resultado delante», y nota «Nivel» de `RESULTADOS.md` (el nivel de un club concreto puede no ser 0,05). El intervalo de `C-expulsiones-principal` va de -0,2362 a -0,0003.
- Tuit 13: sección «Robustez» de `RESULTADOS.md`, filas `A-expulsiones-con_tiros` (+0,0196, p 0,4395) y `A-expulsiones-sin_club` (+0,0446, p 0,0568); «nunca como sustituto», `PROTOCOLO.md`, sección 6; la explicación, README del 006, «Auditoría», punto 5.
- Tuit 14: README del 006, «Auditoría», punto 4, y «Resultado» (repeticiones; `B-penaltis-sin_publico`, +0,0014, la única del bloque confirmatorio que cambia el signo). Las repeticiones de los seis están en la sección «Robustez» de `RESULTADOS.md`.
- Tuits 15 y 16: salvedades 001-2, 001-4, 001-8 y 001-7.
- Tuit 17: salvedad 001-6; `docs/hechos-verificados.md`, sección 8.
- Tuit 18: README del 006, «Auditoría», punto 6; `README.md`, regla 5. 
- Tuit 19: regla 7 de `CLAUDE.md`; el 002 es otro bloque y aquí no se cita ninguna de sus cifras.
