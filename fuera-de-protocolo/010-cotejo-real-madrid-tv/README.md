# 010. Cotejo de las cifras de un vídeo de Real Madrid TV

## Pregunta

¿Cuadran con nuestros recuentos las cifras en bruto de amarillas y expulsiones del FC Barcelona y del Real Madrid que da un vídeo de Real Madrid TV? Y, de lo que da, ¿qué no podemos cotejar?

No pregunta si esas cifras son anómalas. Eso lo miden, para el Barcelona y en Liga, los contrastes prerregistrados, y ninguno rechaza (`RESULTADOS.md`). Del Real Madrid no hay contraste de las hipótesis A, B y C.

## Clasificación

Fuera de protocolo: `DESVIACIONES.md`, «Fuera de protocolo 2», 30 de diciembre de 2026. Las ventanas, los clubes y las medidas los fija un tercero. Son recuentos en bruto, sin modelo, sin comparables y sin valor p. No es un contraste y no puede dar un hallazgo.

Se decidió después de las tres ejecuciones únicas (contrastes, árbitros y barrido) y del cotejo de terceros del 007, y antes de calcular ninguna cifra de este cotejo. No tiene plan aparte: Luis eligió ese día un cotejo corto, con una sola ejecución y sin subir nada, y lo que un plan habría fijado está en la sección «Método» de este README, en un commit anterior a la ejecución.

## Datos

El vídeo dura algo más de dos minutos y enseña cinco gráficos. Sus 16 cifras están en `objetivos.csv`, una fila por cifra, con el título, el periodo y el ámbito tal como salen en pantalla y con lo que se hace con cada una.

| Gráfico | Qué da | Qué se hace |
|---|---|---|
| 1. Saldo de superioridad e inferioridad numérica, en minutos | Barcelona y Real Madrid, de 2001/02 a 2017/18 | No se coteja: nuestras tablas no llevan el minuto de cada expulsión |
| 2. Saldo de expulsiones en competiciones nacionales | Los dos clubes, de 1984/85 a 2000/01 y de 2001/02 a 2017/18 | Del segundo periodo, nuestro saldo de Liga de 2005/06 a 2017/18 al lado; el primero no se coteja |
| 3. Saldo de amarillas en Liga | Los dos clubes, de 2001/02 a 2017/18 | Nuestro saldo de Liga de 2005/06 a 2017/18 al lado: 13 de sus 17 temporadas |
| 4. Goles anulados en Liga | Los dos clubes y otros cuatro europeos, de 2001/02 a 2017/18 | No se coteja: no tenemos goles anulados |
| 5. Expulsiones en los Clásicos | Los dos clubes, «desde el año 2000» | Nuestras expulsiones en los Clásicos de Liga de 2005/06 a 2017/18 al lado |

Cuatro de los cinco gráficos llevan el rótulo de BeSoccer Pro; el de amarillas no lleva ninguno. El vídeo no dice cómo cuenta esa fuente.

El vídeo no está en el repositorio: Luis lo dejó en `files/`, que no se sube, el 30 de diciembre de 2026, y dijo ese día cuándo lo vio: primero dijo que después del 8 de diciembre, con el trabajo ya empezado, y, preguntado aparte ese mismo día, ya con este cotejo ejecutado, precisó que fue después del 18 de diciembre de 2026, con las tres ejecuciones únicas (contrastes, árbitros y barrido) ya hechas (sección 11 de `docs/hechos-verificados.md`). No constan su dirección ni su fecha de emisión; la copia lleva sobreimpresa la marca de una cuenta que lo difundió. Habla de los pagos como de algo conocido, así que es posterior a febrero de 2023, cuando se publicaron (n.º 1 de la sección 7 de `docs/hechos-verificados.md`).

`objetivos.csv` es la transcripción de los rótulos. Las cifras se leyeron de los fotogramas a resolución completa, se comprobaron con la locución, transcrita en local, y las leyó otra vez un lector aparte que no había visto la primera lectura: sus 16 cifras son las del fichero.

Nuestros recuentos salen de las tablas de los contrastes, las de `datos/ciego/`, con la fuente principal de cada medida. La ejecución exige antes que el código y esas tablas sean los de la etiqueta `metodo-v1.0`, salvo `PROTOCOLO.md` y `PROTOCOLO.sha256`, que desde la versión 1.7 difieren de ella. Al lado va el mismo recuento con cada fuente del esquema común, de `datos/intermedio/`. Ninguna de esas tablas está en git: las huellas de las que lee la ejecución quedan en `entradas.csv`.

## Método

Todo lo que sigue se fijó antes de leer ningún dato nuestro. Se usa la tabla pública de tasas (`analisis/003-tasas-base/tasas.csv`), que dice que La Liga tiene amarillas y expulsiones de todos sus partidos desde 2005/06 y ninguna de antes.

**Clubes.** FC Barcelona (`ES-barcelona`) y Real Madrid (`ES-real-madrid`), los dos del vídeo.

**Partidos.** Los de La Liga que la fuente da por jugados. Fuera las copas y las competiciones europeas, que las tablas de los contrastes no llevan.

**Ventana.** Una sola, de 2005/06 a 2017/18, para las tres medidas; no se prueba con ninguna otra. Son las 13 temporadas del periodo del vídeo (17, de 2001/02 a 2017/18) de las que hay dato. El gráfico de los Clásicos cuenta «desde el año 2000» y no dice hasta cuándo: se usa la misma ventana, que acaba donde acaban los otros cuatro gráficos.

**Magnitudes.**

- Saldo de amarillas: amarillas de los rivales menos amarillas propias, sumadas en todos los partidos del club en la ventana. Es el sentido del vídeo, que llama saldo positivo al que favorece al club.
- Saldo de expulsiones: expulsiones de los rivales menos expulsiones propias, igual. La expulsión es la del protocolo: roja directa o doble amarilla.
- Expulsiones en los Clásicos: expulsiones de cada club en los partidos de Liga entre los dos.

Un partido tiene dato si lo traen sus dos equipos. Si a algún partido de una celda le falta, la celda queda sin cifra: no se rellena con ceros.

**Lectura.** No hay veredicto de coincidencia, porque ninguna cifra se cuenta sobre los mismos partidos que la del vídeo. Lo que se dice de cada una está fijado:

- Saldo de amarillas. Se da nuestro saldo, con sus partidos, y su media por temporada, al lado de la cifra del vídeo y de la suya. El resto es la cifra del vídeo menos la nuestra: lo que tendrían que sumar las cuatro temporadas que no tenemos. Se divide entre cuatro y se dice si queda dentro o fuera de lo que va de nuestra temporada más baja a la más alta (`dentro_del_rango` o `fuera_del_rango`). Dentro quiere decir que las dos cifras son compatibles, no que sean la misma.
- Saldo de expulsiones. Se da nuestro saldo de Liga al lado de la cifra del vídeo y el resto, que tendría que salir de cuatro temporadas de Liga y de diecisiete de copas: `sin_lectura`.
- Expulsiones en los Clásicos. Si el recuento del vídeo llega al menos hasta 2017/18, cosa que no dice, nuestros partidos son parte de los suyos y nuestra cifra no puede ser mayor que la suya: `cabe` si no lo es y `no_cabe` si lo es. La lectura vale lo que valga esa suposición, y el texto la dice.

Ninguna cifra lleva probabilidad. Su denominador son los partidos.

**Con cada fuente.** El mismo recuento se repite con cada fuente del esquema común (`por_fuente.csv`). Una fuente solo da cifra si trae, con dato, todos los partidos de la celda; una con filas repetidas queda sin cifra y sin partidos. Una de ellas es la misma de la que sale nuestra cifra, y el texto dice cuál: que coincida con ella no es una segunda comprobación.

**Texto.** El texto de «Resultado» lo escribe el código, con frases fijadas en `rmtv.py`. Empieza por decir que no es un contraste y por las filas de los dos contrastes que miden estas medidas en estos años, copiadas de `analisis/006-contrastes/resultados.csv` y comprobadas contra `RESULTADOS.md`: el confirmatorio de expulsiones (`A-expulsiones-principal`) y el secundario de amarillas por falta (`A-amarillas_por_falta-principal`). De este dice lo que ya dice el README del 006: que no podía rechazar en ningún sentido, porque en él decide el valor p por clubes, y que se lee por el puesto. El código comprueba que eso sigue siendo cierto con la tabla delante. Acaba por lo que no se ha cotejado.

**Guardias.** La ejecución se detiene, sin escribir nada, si el código o las entradas de los contrastes no son los de la etiqueta; si hay cambios sin commit en `fuera-de-protocolo/`, en `DESVIACIONES.md` o en `docs/hechos-verificados.md` que no sean sus tres tablas de salida; si alguna temporada de la ventana no entra en su medida; si un club no juega todas las temporadas de la ventana; si las tablas de los contrastes traen un recuento o un partido repetido, o un valor que no es un número; si la tabla de resultados trae algún veredicto que rechace, le falta un contraste citado o la nota del secundario no sería cierta; si una fila citada no dice lo que dice `RESULTADOS.md`; si una salida lleva códigos de la capa ciega; o si el texto lleva vocabulario vetado. Calcula todo en memoria y escribe al final, todo o nada.

**Una ejecución.** Se ejecuta una vez. Lo que salga se dice entero.

## Límites

- Ninguna cifra del vídeo se reproduce: faltan las temporadas de 2001/02 a 2004/05 y las copas. Lo que aquí cuadre o no cuadre lo hace con esa salvedad.
- No sabemos cómo cuenta la fuente del vídeo: si la primera amarilla de un expulsado por doble amarilla cuenta como amarilla, si cuenta las tarjetas del banquillo, qué llama competición nacional ni hasta cuándo llega «desde el año 2000». Si ese recuento acabara antes de 2017/18, la lectura de los Clásicos no valdría.
- Nuestras amarillas y expulsiones de La Liga son las de football-data.co.uk (`consolidar.ELECCION`). Sus notas dicen que, fuera de Inglaterra y Escocia, la primera amarilla de un expulsado por doble amarilla cuenta como amarilla (`analisis/002-cotejo-fuentes/README.md`).
- Un saldo en bruto no descuenta el nivel ni el estilo del equipo, que es lo que hace el modelo de los contrastes. Por eso no dice si es mucho o poco.
- El autor dice que vio el vídeo después del 18 de diciembre de 2026, con las tres ejecuciones únicas ya hechas; lo precisó el 30 de diciembre, después de ejecutar este cotejo, y lo que consta es su palabra. Este cotejo se hizo sabiendo ya que ningún contraste rechaza.
- No ha habido ensayo mudo: las amarillas y las temporadas anteriores a 2013/14 pasan por este código por primera vez en la ejecución.
- No es un contraste, no se ha auditado y no se publica: son commits locales.

## Resultado

<!-- cotejo:inicio -->
Esto no es un contraste. Un recuento en bruto no dice si es mucho o poco para un equipo de ese nivel y estilo: eso lo miden, para el Barcelona y en Liga, los contrastes prerregistrados, y ninguno rechaza (`RESULTADOS.md`). El confirmatorio que mide expulsiones en estos años y el secundario que mide amarillas por falta:

| Contraste | Tipo | Periodo | Efecto, por partido | Partidos | Comparables | Puesto | p corregida | Veredicto |
|---|---|---|---|---|---|---|---|---|
| A-expulsiones-principal | confirmatorio | 2005/06–2017/18 | +0,0427 | 494 | 110 club-temporadas de 18 clubes | 2 de 19 | 0,3492 | no se rechaza |
| A-amarillas_por_falta-principal | secundario | 2005/06–2017/18 | -0,0899 | 494 | 106 club-temporadas de 17 clubes | 13 de 18 | 0,7500 | no se rechaza |

El efecto es por partido y su signo positivo es el favorable al club; el puesto se cuenta desde el más favorable. El de amarillas por falta es secundario y no podía rechazar en ningún sentido: en él decide el valor p por clubes, que con 17 comparables no baja de 0,0556. Se lee por el puesto.

Lo que sigue pone nuestros recuentos al lado de las cifras del vídeo. Ninguna se puede reproducir tal cual: el vídeo cuenta desde 2001/02, y en los Clásicos desde 2000, y nuestros datos de La Liga empiezan en 2005/06; y en dos de sus gráficos cuenta, o puede contar, copas que no tenemos. Que las cifras cuadren no las convierte en hallazgo y que no cuadren no corrige nuestros datos. Ninguna lleva probabilidad: su denominador son los partidos.

**Saldo de amarillas en Liga (gráfico 3 del vídeo).**

- FC Barcelona: amarillas de sus rivales, 1391; propias, 909; en 494 partidos de Liga, de 2005/06 a 2017/18. Saldo: +482 en 13 temporadas, +37,08 por temporada (la más baja, +19; la más alta, +63). El vídeo da +551 en 17 temporadas, +32,41 por temporada. Para llegar a la cifra del vídeo, las 4 temporadas que no tenemos tendrían que sumar +69, +17,25 por temporada: fuera de lo que va de nuestra temporada más baja a la más alta. Nuestra cifra sale de football_data. Con cada fuente que trae todos esos partidos: football_data, +482; sportmonks, +525.
- Real Madrid: amarillas de sus rivales, 1402; propias, 1141; en 494 partidos de Liga, de 2005/06 a 2017/18. Saldo: +261 en 13 temporadas, +20,08 por temporada (la más baja, -10; la más alta, +47). El vídeo da +278 en 17 temporadas, +16,35 por temporada. Para llegar a la cifra del vídeo, las 4 temporadas que no tenemos tendrían que sumar +17, +4,25 por temporada: dentro de lo que va de nuestra temporada más baja a la más alta. Nuestra cifra sale de football_data. Con cada fuente que trae todos esos partidos: football_data, +261; sportmonks, +288.

**Saldo de expulsiones (gráfico 2 del vídeo).**

- FC Barcelona: expulsiones de sus rivales, 90; propias, 46; en 494 partidos de Liga, de 2005/06 a 2017/18. Saldo: +44. El vídeo da +73 en «competiciones nacionales» de 2001/02 a 2017/18, que por su rótulo es más que la Liga. La diferencia, +29, tendría que salir de las 4 temporadas de Liga que no tenemos y de las copas de las 17: no se puede decir si cuadra. Nuestra cifra sale de football_data. Con cada fuente que trae todos esos partidos: football_data, +44; sportmonks, +43.
- Real Madrid: expulsiones de sus rivales, 79; propias, 76; en 494 partidos de Liga, de 2005/06 a 2017/18. Saldo: +3. El vídeo da -15 en «competiciones nacionales» de 2001/02 a 2017/18, que por su rótulo es más que la Liga. La diferencia, -18, tendría que salir de las 4 temporadas de Liga que no tenemos y de las copas de las 17: no se puede decir si cuadra. Nuestra cifra sale de football_data. Con cada fuente que trae todos esos partidos: football_data, +3; sportmonks, +3.

**Expulsiones en los Clásicos (gráfico 5 del vídeo).**

- FC Barcelona: expulsiones propias, 5, en los 26 Clásicos de Liga de 2005/06 a 2017/18. El vídeo da 12 «desde el año 2000», sin decir hasta cuándo ni en qué competiciones. Si su recuento llega al menos hasta 2017/18, esos partidos son parte de los suyos y nuestra cifra no puede ser mayor: cabe; la diferencia, 7, sería de los Clásicos que no tenemos. Nuestra cifra sale de football_data. Con cada fuente que trae todos esos partidos: football_data, 5; sportmonks, 5.
- Real Madrid: expulsiones propias, 9, en los 26 Clásicos de Liga de 2005/06 a 2017/18. El vídeo da 23 «desde el año 2000», sin decir hasta cuándo ni en qué competiciones. Si su recuento llega al menos hasta 2017/18, esos partidos son parte de los suyos y nuestra cifra no puede ser mayor: cabe; la diferencia, 14, sería de los Clásicos que no tenemos. Nuestra cifra sale de football_data. Con cada fuente que trae todos esos partidos: football_data, 9; sportmonks, 8.

Lo que no se ha cotejado: los minutos en superioridad numérica, porque nuestras tablas no llevan el minuto de cada expulsión; los goles anulados, que no tenemos; el saldo de expulsiones de 1984/85 a 2000/01, años de los que no tenemos expulsiones; de los saldos, las temporadas de 2001/02 a 2004/05 y las copas; y, de los Clásicos, los anteriores a 2005/06, los posteriores a 2017/18 y los de copas y competiciones europeas.
<!-- cotejo:fin -->

## Ejecución

Una sola, el 30 de diciembre de 2026, de 02:07:10 a 02:07:11, con el código del commit `0ea9bd6` y sin errores. Se reproduce byte a byte con `--fecha 2026-12-30 --commit 0ea9bd6`: comprobado ese día, con las salidas ya en un commit, sin que cambie ningún fichero. Las tablas de `datos/` que lee, y que también leyó el cotejo del 007, tienen la misma huella que entonces (`entradas.csv` de las dos carpetas).

Antes de ejecutar, y sin leer ningún dato, un revisor aparte repasó el código y el texto fijado. No encontró ningún fallo de cálculo y sí tres cosas del texto, que se arreglaron antes de la ejecución: la ventana de los Clásicos, que llegaba a 2021/22 y daba por hecho hasta cuándo cuenta el vídeo; la tabla de la entrada, que citaba el contraste secundario de amarillas por falta sin decir que no podía rechazar; y lo que consta de cuándo vio el autor el vídeo.

El texto de «Resultado» es todo lo que este cotejo dice. No se ha auditado.

## Cómo se reproduce

```bash
pytest fuera-de-protocolo
python fuera-de-protocolo/010-cotejo-real-madrid-tv/cotejo_rmtv.py --fecha AAAA-MM-DD --commit XXXXXXX
```

Con la fecha y el commit de la ejecución, que están en `celdas.csv`, no debe cambiar ningún fichero. Se reproduce con las salidas ya en un commit: con un cambio sin commit en el README, que lleva lo fijado, no se ejecuta. Hacen falta `datos/ciego/` y `datos/intermedio/`, que no están en git.

Una vez publicado algún hilo, el orden importa, como en el 007: este cotejo guarda entre sus entradas la huella de `analisis/006-contrastes/resultados.csv` tal como la escribió su ejecución, así que se reproduce después del 006 y antes de `python publicaciones/marcar.py --aplicar`. No necesita el protocolo de la versión 1.6: admite que `PROTOCOLO.md` y `PROTOCOLO.sha256` difieran de la etiqueta.
