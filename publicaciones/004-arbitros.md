# 004 · Árbitros

bloque: exploratorio
fuentes: RESULTADOS-ARBITROS.md, exploratorio/008-arbitros/README.md, DESVIACIONES.md
respaldo: 1d3fef9 (ejecución del 15 de diciembre de 2026 con la Corrección 1, código de metodo-arbitros-v1.0.1, 809e6e3)
auditoria: exploratorio/008-arbitros/README.md, «Publicable con salvedades»
salvedades: 004-1, 004-2, 004-3, 004-4, 004-5, 004-6, 004-7
estado: borrador
url:

---

1/ Exploratorio. En La Liga ningún test colectivo de árbitros se rechaza, ni en penaltis, ni en expulsiones, ni en amarillas por falta, y ninguna de las 69 parejas de árbitro y FC Barcelona se destaca. En las cinco ligas no se destaca ninguna de las 7.607 parejas 🧵

---

2/ Es exploratorio por protocolo: nada de aquí confirma ni descarta nada. Los árbitros van con seudónimo y, cuando se habla de uno, la fórmula es «desviación estadística en los partidos que dirigió», que no indica causa ni intención.

---

3/ ¿Qué se mira? Primero, un test colectivo por liga y medida: ¿varía el trato a un mismo equipo entre árbitros más de lo que produce el azar? Los comparables son 10.000 permutaciones de los árbitros entre los partidos de cada equipo y temporada.

---

4/ Después, las parejas de árbitro y equipo con 10 partidos o más, con 1.000.000 de permutaciones, una sola corrección para todas y réplica en las dos mitades de sus partidos.

Las dos correcciones son de Benjamini-Hochberg: entre las 15 ligas y medidas y entre las 7.607 parejas.

---

5/ La Liga, el test colectivo:

👉 Penaltis: 6.604 partidos, 932 parejas y 68 árbitros. p corregida 0,9964.
👉 Expulsiones: 6.654 partidos, 933 parejas y 68 árbitros. p corregida 0,9964.
👉 Amarillas por falta: 6.652, 933 y 68. p corregida 0,4385.

No se rechaza en ninguna.

---

6/ Los 15 test colectivos, uno por liga y medida. El efecto es la dispersión entre parejas: 1 es la del azar 👇

[Imagen: 004-colectivo]

---

7/ Sólo se rechaza uno: las amarillas por falta de la Bundesliga. 6.422 partidos, 802 parejas y 54 árbitros; la dispersión es 1,203 veces la del azar, p 0,0002, corregida 0,0030. Se mantiene sin público.

No dice qué árbitros ni qué equipos, ni indica causa ni intención.

---

8/ La explicación inocente, que no se puede descartar: a unos árbitros les tocan con un mismo equipo partidos de otra clase que a otros. Aplicado a lo que espera el modelo, que no depende del árbitro, el mismo test da p 0,0351 en esa liga y medida.

---

9/ Y el modelo de tarjetas no acierta en los partidos muy desiguales. Además, un árbitro que saca más tarjetas por falta a los dos equipos mueve el saldo de un equipo que comete más faltas que sus rivales, sin tratar distinto a nadie.

---

10/ Las parejas: la p corregida más baja de las 7.607 es 0,4640. Las más extremas van en los dos sentidos y ninguna es un hallazgo. Sin ningún efecto, una pareja quedó por debajo de 0,05 sin corregir entre 0,0467 y 0,0537 de las veces: con tantas pruebas, es lo esperable.

---

11/ Las del FC Barcelona, en los dos sentidos:

👉 La más extrema a favor del equipo, en penaltis: 12 partidos, p 0,0031, corregida 0,8484.
👉 La más extrema en contra, en expulsiones: 12 partidos, p 0,0334, corregida 0,8975.

Ninguna se destaca.

---

12/ ¿Quiere decir que los árbitros trataron igual al Barcelona? No puede decirlo. La potencia es baja: con 10 a 14 partidos, una pareja sólo se destacaría si sus penaltis a favor se multiplicaran por 8,75 a 9,5 o más, según la liga. El nulo de las parejas dice muy poco.

---

13/ Y el colectivo de La Liga sólo descarta efectos grandes o repartidos entre muchas parejas: en penaltis, que se multiplicaran por 3,25 o más en el 10 % de las parejas.

---

14/ Límites:

👉 Es el árbitro de campo: no hay fuente del árbitro de VAR.
👉 La Premier League entra desde 2009/10.
👉 Entran 33.993 partidos con árbitro y 3.730 quedan fuera por no tenerlo.

---

15/ Una corrección que tienes que conocer: tres frases del texto salían mal compuestas y se corrigieron después de ver el resultado (Corrección 1, árbitros). No cambió ninguna cifra ni ningún veredicto, y la versión original sigue en el repositorio.

---

16/ Y el seudónimo no protege a nadie: con los datos públicos se puede averiguar quién es cada árbitro. Pasar a nombres reales y ofrecer réplica a los árbitros son decisiones mías y quedan fuera de este hilo.

---

17/ Una desviación estadística no prueba intención ni delito. Rige la presunción de inocencia.

La ejecución, la tabla y la auditoría, con sus salvedades 👇
https://github.com/luissancho/datos-arbitraje/commit/1d3fef9
https://github.com/luissancho/datos-arbitraje/tree/aee5ece/exploratorio/008-arbitros

## Comprobaciones

- Tuit 1: `RESULTADOS-ARBITROS.md`, resumen («Lo que no respalda la sospecha»); README del 008, «Resultado» (69 parejas, 23 por medida; 7.607 parejas).
- Tuit 2: README del 008, «Veredicto» (salvedad 004-1); `RESULTADOS-ARBITROS.md`, cabecera (la fórmula).
- Tuits 3 y 4: README del 008, «Resultado» y «Auditoría», punto 3.
- Tuit 5: tabla del test colectivo de `RESULTADOS-ARBITROS.md`, filas de La Liga.
- Tuit 6: la imagen es `publicaciones/graficos/004-colectivo` (las 15 filas principales de `colectivo.csv`, eje desde 0 y referencia en 1); README del 008, «Resultado» («la dispersión entre parejas es 1,203 veces la del azar»).
- Tuit 7: fila de la Bundesliga de `RESULTADOS-ARBITROS.md`; «se mantiene sin público»: README del 008, «Auditoría», punto 4. Salvedad 004-3.
- Tuits 8 y 9: README del 008, «Auditoría», punto 5; salvedad 004-3.
- Tuit 10: README del 008, «Resultado» (0,4640) y «Auditoría», punto 5; salvedad 004-4.
- Tuit 11: README del 008, «Auditoría», punto 5 (las dos parejas del FC Barcelona). El seudónimo no va en el tuit: comprobar.py no lo lee como cifra, y el hilo no lo necesita.
- Tuits 12 y 13: README del 008, «Resultado» («Lo que no se puede concluir»), y lecturas de La Liga de `RESULTADOS-ARBITROS.md`; salvedad 004-2.
- Tuit 14: `RESULTADOS-ARBITROS.md`, «Cobertura»; salvedad 004-5.
- Tuit 15: README del 008, «Resultado»; `DESVIACIONES.md`, «Corrección 1 (árbitros)»; salvedad 004-6.
- Tuit 16: salvedad 004-7; `RESULTADOS-ARBITROS.md`, cabecera («el seudónimo no impide identificarlos»).
- Tuit 17: `README.md`, regla 5, con «desviación» en vez de «anomalía», que es la fórmula de los árbitros.
