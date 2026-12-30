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

El vídeo no está en el repositorio: Luis lo dejó en `files/`, que no se sube, el 30 de diciembre de 2026, y dijo ese día que lo vio después del 8 de diciembre, con el trabajo ya empezado; no ha dicho qué día (sección 11 de `docs/hechos-verificados.md`). No constan su dirección ni su fecha de emisión; la copia lleva sobreimpresa la marca de una cuenta que lo difundió. Habla de los pagos como de algo conocido, así que es posterior a febrero de 2023, cuando se publicaron (n.º 1 de la sección 7 de `docs/hechos-verificados.md`).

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
- El autor vio el vídeo después del 8 de diciembre de 2026, con el trabajo ya empezado, y no consta qué día: no se sabe si fue antes o después de cada una de las tres ejecuciones. Este cotejo se hace, en todo caso, sabiendo ya que ningún contraste rechaza.
- No ha habido ensayo mudo: las amarillas y las temporadas anteriores a 2013/14 pasan por este código por primera vez en la ejecución.
- No es un contraste, no se ha auditado y no se publica: son commits locales.

## Resultado

<!-- cotejo:inicio -->
Sin ejecutar.
<!-- cotejo:fin -->

## Cómo se reproduce

```bash
pytest fuera-de-protocolo
python fuera-de-protocolo/010-cotejo-real-madrid-tv/cotejo_rmtv.py --fecha AAAA-MM-DD --commit XXXXXXX
```

Con la fecha y el commit de la ejecución, que están en `celdas.csv`, no debe cambiar ningún fichero. Se reproduce con las salidas ya en un commit: con un cambio sin commit en el README, que lleva lo fijado, no se ejecuta. Hacen falta `datos/ciego/` y `datos/intermedio/`, que no están en git.

Una vez publicado algún hilo, el orden importa, como en el 007: este cotejo guarda entre sus entradas la huella de `analisis/006-contrastes/resultados.csv` tal como la escribió su ejecución, así que se reproduce después del 006 y antes de `python publicaciones/marcar.py --aplicar`. No necesita el protocolo de la versión 1.6: admite que `PROTOCOLO.md` y `PROTOCOLO.sha256` difieran de la etiqueta.
