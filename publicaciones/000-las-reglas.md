# 000 · Las reglas

bloque: reglas
fuentes: PROTOCOLO.md, README.md, DESVIACIONES.md, publicaciones/fechas.csv
respaldo: 54e2542 (protocolo-v1.6, con el que se hicieron los contrastes); afd7120 (metodo-v1.0); 00e9e97 (protocolo-v1.7, vigente)
auditoria: analisis/006-contrastes/README.md, «Publicable con salvedades» (las salvedades de este hilo son las del anexo del plan 6, 000)
salvedades: 000-1, 000-2, 000-3, 000-4, 000-5
estado: aprobado
url:

---

1/ Voy a contar las reglas de mi trabajo sobre el arbitraje y el FC Barcelona, y lo digo sin rodeos: este hilo sale después de los resultados (ningún contraste rechaza, en el siguiente hilo) y no hubo anuncio previo. Que las reglas son anteriores lo prueban las horas de GitHub 🧵

---

2/ La pregunta: si hubo anomalías favorables al FC Barcelona entre 2001 y 2018, los años de los pagos, y si desde 2018 queda algún sesgo medible, concentrado o no en los árbitros que ya estaban en Primera. Es una pregunta que se contrasta, no un punto de partida.

---

3/ Tres hipótesis, todas en Liga:

A. Trato distinto del esperable para su nivel: expulsiones 2005/06–2017/18, penaltis 2006/07–2017/18.
B. Lo mismo después de los pagos: 2018/19–2025/26.
C. Desde 2018/19, ¿difiere entre los árbitros que ya estaban y los llegados después?

---

4/ Dos medidas, por partido: el saldo de penaltis (a favor menos en contra, se marquen o no) y el saldo de expulsiones (las del rival menos las propias).

Seis contrastes bilaterales, α = 0,05, corregidos con Holm entre los seis. Miden desviaciones en cualquier sentido.

---

5/ ¿Qué lo desmentiría? Quedó escrito antes:

1⃣ Rechazo a favor: trato más favorable que el esperable, sin indicar causa ni intención.
2⃣ Rechazo en contra: trato menos favorable.
3⃣ No se rechaza: compatible con un trato normal y con un efecto menor que el detectable.

---

6/ ¿Y la persistencia? También quedó fijado: un efecto en B compatible con cero y ninguna diferencia en C indicarían que no hay persistencia, dentro de lo que los datos permiten detectar.

---

7/ El método, en llano. Un modelo calcula lo esperable de cada partido con la liga y la temporada, quién juega en casa y el nivel de los dos equipos (un Elo hecho sólo con resultados). La anomalía es lo observado menos lo esperado.

---

8/ ¿Frente a quién? Frente a club-temporadas de otros clubes de las cinco grandes ligas con un dominio parecido en su liga. Se sacan 10.000 conjuntos de comparables y se mira cuántos dan algo tan extremo como el club. Se publica también su puesto entre clubes.

---

9/ Hay un control secundario: el trato al club en su liga frente al de las competiciones europeas, donde los árbitros no dependen del comité de su país. Y dos análisis exploratorios, los árbitros y un barrido de todos los clubes, que no confirman ni descartan nada.

---

10/ Las reglas de publicación, escritas antes: todo se publica, salga como salga; confirmatorio, secundario y exploratorio no se mezclan ni en la tabla ni en un hilo; cada cifra lleva su denominador, sus comparables y su probabilidad corregida, y cada hilo enlaza su commit.

---

11/ A ciegas: hasta congelar el método, los equipos y los árbitros llevaban un código sacado de su nombre y de una sal secreta. La huella de la sal se publicó con la versión 1.0; la sal, después de congelar el método. Las huellas, en el README 👇
https://github.com/luissancho/datos-arbitraje/blob/aee5ece/README.md

---

12/ Ahora el orden, con la hora que pone el servidor de GitHub (hora de Madrid):

👉 10 de diciembre, 19:16: el protocolo v1.6, con el que se hicieron los contrastes 👇
https://github.com/luissancho/datos-arbitraje/commit/aa47597

---

13/ 👉 11 de diciembre, 09:17: el método congelado con la etiqueta metodo-v1.0, que ya estaba subido a las 00:55 👇
https://github.com/luissancho/datos-arbitraje/commit/d11e3d3

👉 10:19 se sube la sal y a las 10:21 está en master 👇
https://github.com/luissancho/datos-arbitraje/commit/bf391a3

---

14/ 👉 10:51: los resultados de los contrastes en master 👇
https://github.com/luissancho/datos-arbitraje/commit/fe78a64

Cada hora es un «como tarde»: dice que a esa hora ya era público, no que no lo fuera antes. La tabla entera va en publicaciones/fechas.csv.

---

15/ ¿Prueba eso que nadie calculó con nombres antes? Pues no. Prueba que el método era público antes que la sal, pero yo tenía la sal en mi ordenador. Lo que puedo ofrecer es que todo está a la vista y cualquiera puede revisar el código de la etiqueta.

---

16/ ¿Y los cambios de última hora? Las seis primeras desviaciones, entre ellas los dos cambios de estadístico, se decidieron antes de ver ningún resultado por equipo. La versión 1.7 se selló después de A, B y C y sólo toca los árbitros 👇
https://github.com/luissancho/datos-arbitraje/blob/00e9e97/DESVIACIONES.md

---

17/ Queda pendiente el barrido de todos los clubes de las cinco ligas. Es exploratorio, se congelará con su propia etiqueta antes de ver ninguna celda y se publicará salga como salga. Ojo: no será ciego a los nombres, porque la sal ya es pública.

---

18/ Límites que valen para todo:

👉 Los primeros años de los pagos no se pueden analizar: ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07.
👉 No hay fuente autorizada del árbitro de VAR ni del xG.

---

19/ 👉 Quien lea el repositorio no puede repetir los contrastes: las tablas cegadas no están en git, porque salen de fuentes que no se pueden redistribuir. Están sus huellas y el origen de cada dato.

---

20/ Y lo más importante: una anomalía estadística no prueba intención ni delito. La causa judicial sigue abierta y rige la presunción de inocencia.

En definitiva, las reglas se fijaron primero y los resultados llegaron después. Los tienes en el siguiente hilo 👇

## Comprobaciones

- Tuit 1, «no hubo anuncio previo»: precisión 12 del plan 6 y salvedad 000-1. «Ningún contraste rechaza»: remite al veredicto del 001 sin citar sus cifras (precisión 8).
- Tuit 2: la pregunta es la de `PROTOCOLO.md`, sección 1, y la frase final la de «Pregunta que motiva el trabajo» de `CLAUDE.md`.
- Tuits 3 a 6: `PROTOCOLO.md`, sección 3 (hipótesis, periodos, contrastes primarios, «Cómo se leerá cada resultado» y «Qué indicaría que no hay persistencia»); las medidas, sección 5.
- Tuit 7: `PROTOCOLO.md`, sección 6 (variables del modelo, Elo solo con resultados, anomalía).
- Tuit 8: `PROTOCOLO.md`, sección 7 (comparables por dominio, 10.000 conjuntos, puesto entre clubes).
- Tuit 9: `PROTOCOLO.md`, secciones 8, 9 y 14.
- Tuit 10: `PROTOCOLO.md`, sección 11.
- Tuit 11: `PROTOCOLO.md`, sección 10; `README.md`, «Sello del protocolo y desvelado» (la huella de la sal está publicada desde el sello de la versión 1.0). `datos/sal.sha256` en el commit `c15c30e` (`protocolo-v1.0`) da la misma huella que hoy.
- Tuits 12 a 14: `publicaciones/fechas.csv`. Las dos columnas son horas del servidor de GitHub: `en_master` es la hora de la fusión que firma GitHub, y `primera_subida`, la hora en que GitHub creó la primera ejecución de las pruebas de ese commit (`gh run list --commit`), que arranca al subirlo. Protocolo v1.6: fusión #5, `en_master_madrid` 2026-12-10 19:16. `metodo-v1.0`: fusión #6, 2026-12-11 09:17; `primera_subida_madrid` 2026-12-11 00:55. La sal: `primera_subida_madrid` 10:19, fusión #7 a las 10:21. El 006: fusión #8, 10:51. Los cuatro commits enlazados son los de fusión, hechos por GitHub, y la fecha que muestra GitHub en cada uno es la del servidor (`git log --format='%cn %cI'` da «GitHub» y esas horas). Las horas son cotas superiores (adenda del plan 6, decisión 7).
- Tuit 14: `publicaciones/fechas.csv` no lleva enlace porque todavía no está en `master`; cuando lo esté, antes de publicar, se puede enlazar por commit.
- Tuit 15: precisión 12 y salvedad 000-1.
- Tuit 16: `DESVIACIONES.md`, desviaciones 1 a 6 («Se decidió antes o después de ver resultados: antes. […] No se ha calculado ni mirado ningún resultado por equipo ni por árbitro»; la 5 y la 6 son los dos cambios de estadístico) y la 7 («después de los contrastes A, B y C»); `PROTOCOLO.md`, cabecera («sellada con la etiqueta `protocolo-v1.7` después de esos contrastes […] Solo cambia el análisis individual de la sección 9»).
- Tuit 17: `PROTOCOLO.md`, sección 8, y la decisión D6 del plan 6; «no será ciego a los nombres», decisión de Luis antes de los planes de la fase 6 (`CLAUDE.md`, estado).
- Tuits 18 y 19: salvedades 000-2, 000-3 y 000-4; `PROTOCOLO.md`, secciones 1 y 3; `README.md`, «Sello del protocolo y desvelado».
- Tuit 20: salvedad 000-5; `README.md`, regla 5.
