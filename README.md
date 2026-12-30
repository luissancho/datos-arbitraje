# datos-arbitraje: anomalías estadísticas en el arbitraje de las cinco grandes ligas

> **Estado: los contrastes A, B y C se ejecutaron el 11 de diciembre de 2026 y ninguno rechaza.** Ninguno de los 6 contrastes confirmatorios rechaza su hipótesis nula, ni antes ni después de corregir por comparaciones múltiples. Tampoco rechaza, una vez corregido, ninguno de los 9 secundarios de liga ni de los 5 del control europeo que tienen valor p. Con estos datos y este método, la sospecha que motiva el trabajo no queda respaldada. No rechazar no es descartar: pasaría inadvertido un efecto menor que el que el método puede detectar, y los primeros años de los pagos no se han podido analizar. La tabla entera está en [`RESULTADOS.md`](RESULTADOS.md); la auditoría, con sus salvedades, en [`analisis/006-contrastes/README.md`](analisis/006-contrastes/README.md).
>
> El protocolo es la versión 1.7, sellada el 13 de diciembre de 2026 (la 1.0 es del día 8; lo que cambió entre una y otra está en [`DESVIACIONES.md`](DESVIACIONES.md)). Los contrastes A, B y C se hicieron con la versión 1.6, del 10 de diciembre; la 1.7 solo cambia el análisis de árbitros. El método se congeló con la etiqueta `metodo-v1.0` el 11 de diciembre, antes de publicar la sal y de calcular nada con nombre.
>
> **Árbitros, exploratorio: ejecutado el 15 de diciembre de 2026.** En La Liga, el test colectivo no se rechaza en ninguna de las tres medidas, y ninguna de las 69 parejas de árbitro y FC Barcelona se destaca; en las cinco ligas no se destaca ninguna de las 7.607 parejas. De los 15 tests colectivos, uno por liga y medida, solo se rechaza el de las amarillas por falta de la Bundesliga: no dice qué árbitros ni qué equipos, ni indica causa ni intención, y puede deberse a cómo se asignan los árbitros a los partidos o a lo que el modelo no recoge. Es exploratorio por protocolo y la potencia es baja: no rechazar no es descartar. Tres frases del texto se corrigieron después de ver el resultado, sin cambiar ninguna cifra ni ningún veredicto (Corrección 1 (árbitros), en [`DESVIACIONES.md`](DESVIACIONES.md)). La tabla está en [`RESULTADOS-ARBITROS.md`](RESULTADOS-ARBITROS.md); la auditoría, con sus salvedades, en [`exploratorio/008-arbitros/README.md`](exploratorio/008-arbitros/README.md).
>
> **Barrido, exploratorio: ejecutado el 18 de diciembre de 2026.** Mira todo club de las cinco ligas, cada medida y toda ventana de 1, 3 y 5 temporadas. De las 22.816 celdas no se destaca ninguna, tampoco ninguna de las 279 del FC Barcelona. Eso no indica que el trato sea normal: con el protocolo ninguna celda podía destacarse sola, porque para que la corrección por comparaciones múltiples destacara alguna tenían que quedar a la vez 46 celdas en el valor p mínimo que permiten sus 10.000 conjuntos de comparables, y la potencia es nula. Lo más cerca del umbral son las 34 celdas que quedaron en ese mínimo, con una probabilidad corregida de 0,0671: 24 a favor del club y 10 en contra, de 21 clubes. Tres son del FC Barcelona, a su favor y de una sola temporada: penaltis y penaltis por tiro en 2015/16 y expulsiones en 2016/17. Ninguna es un hallazgo. Tienen explicaciones inocentes que no se pueden descartar, entre ellas que en las ventanas de una temporada el valor p es optimista; con las salidas no se sabe si 34 son más de las que da el azar; y las del FC Barcelona usan los mismos partidos que el contraste A, que no rechaza. El método se fijó antes de ver ninguna celda, con la etiqueta `metodo-barrido-v1.0`, pero no es ciego a los nombres: la sal y los contrastes A, B y C ya eran públicos. La tabla está en [`RESULTADOS-BARRIDO.md`](RESULTADOS-BARRIDO.md); la auditoría, con sus salvedades, en [`barrido/009-barrido/README.md`](barrido/009-barrido/README.md).
>
> Fuera de protocolo, el 11 de diciembre de 2026 se cotejaron con nuestros recuentos las cifras en bruto de penaltis y expulsiones que publican un hilo de Maketo Lari y dos vídeos de Mister Chip, que el autor conocía antes de empezar. No es un contraste y no cambia ninguno. Casi todas coinciden con nuestros recuentos: eso dice que contamos los mismos hechos, no que sean muchos o pocos para un equipo de ese nivel. El resultado y su auditoría, con sus salvedades, están en [`fuera-de-protocolo/007-cotejo-de-terceros/README.md`](fuera-de-protocolo/007-cotejo-de-terceros/README.md).
>
> Fuera de protocolo también, el 30 de diciembre de 2026 se pusieron nuestros recuentos de amarillas y expulsiones del FC Barcelona y del Real Madrid al lado de las cifras en bruto de un vídeo de Real Madrid TV, que el autor dice haber visto después de las tres ejecuciones. No es un contraste y no cambia ninguno. Ninguna cifra del vídeo se puede reproducir tal cual: cuenta desde 2001/02, y en los Clásicos desde 2000, y nuestros datos de La Liga empiezan en 2005/06; en dos de sus gráficos cuenta, o puede contar, copas que no tenemos; y 10 de sus 16 cifras no se cotejan. De las otras 6: en amarillas, para llegar a la cifra del vídeo las cuatro temporadas que nos faltan tendrían que dar, en el Real Madrid, un saldo por temporada dentro de lo que va de nuestra temporada más baja a la más alta y, en el Barcelona, uno más bajo que el de cualquiera de las nuestras; en expulsiones no se puede decir si cuadra; y nuestras expulsiones en los Clásicos de Liga caben en las del vídeo, si su recuento llega al menos hasta 2017/18. Eso no dice si son muchas o pocas para un equipo de ese nivel, y en amarillas la cifra depende de la fuente con que se cuente. El resultado y su auditoría, con sus salvedades, están en [`fuera-de-protocolo/010-cotejo-real-madrid-tv/README.md`](fuera-de-protocolo/010-cotejo-real-madrid-tv/README.md).
>
> Fuera de protocolo y exploratorio, el 30 de diciembre de 2026 se siguieron siete de esas cifras en bruto del FC Barcelona en Liga por los pasos del método: lo que hubo, lo que habría tenido un equipo medio, lo que espera el modelo para un equipo de su fuerza, su puesto entre los comparables y la corrección por todo lo que se miró. No es un contraste y no cambia ninguno, y no puede confirmar nada ni dar un hallazgo: se diseñó con todos los resultados a la vista y las cifras las eligieron terceros después de mirar. En las siete el saldo en bruto es positivo, y en las siete el modelo espera también un saldo positivo para un equipo de esa fuerza: dos quedan por debajo de lo que espera y cinco por encima. La más extrema, los penaltis de 2015/16 a 2017/18 (33 a favor y 3 en contra en 114 partidos), es la primera entre sus comparables (1 de 18, con 17 clubes), pero su ventana se eligió después de mirar: entre las 22.816 celdas del barrido su p corregida es 0,3476 y no se destaca, y el contraste prerregistrado de su periodo deja al club en el puesto 6 de 18. El resultado y su auditoría, con sus salvedades, están en [`fuera-de-protocolo/011-de-la-cifra-al-contraste/README.md`](fuera-de-protocolo/011-de-la-cifra-al-contraste/README.md).

Investigación abierta sobre si el arbitraje en España durante el siglo XXI muestra anomalías estadísticas, con el caso Negreira como motivo, y cómo se comparan con las de la Premier League, la Bundesliga, la Serie A y la Ligue 1.

## Las reglas, antes de empezar

1. **El método se publica antes que los datos.** Hipótesis, medidas, modelo y umbrales quedan fijados en [`PROTOCOLO.md`](PROTOCOLO.md) y sellados con una etiqueta de git antes de calcular nada.
2. **Se publica todo.** Cada contraste prerregistrado aparece en [`RESULTADOS.md`](RESULTADOS.md), salga a favor, en contra o nulo.
3. **Los cambios dejan rastro.** Cualquier modificación del protocolo tras el sellado se anota en [`DESVIACIONES.md`](DESVIACIONES.md).
4. **Análisis a ciegas.** Equipos y árbitros se tratan con códigos anónimos hasta que el método está congelado.
5. **Una anomalía no es una prueba.** Un resultado estadístico indica un trato distinto del esperable. No demuestra intención, causa ni delito. La causa judicial sigue abierta y rige la presunción de inocencia.

## Sello del protocolo y desvelado

| | |
|---|---|
| Versión del protocolo | 1.7 |
| Etiqueta de git | `protocolo-v1.7` (las versiones anteriores llevan de `protocolo-v1.0` a `protocolo-v1.6`) |
| Huella SHA-256 de `PROTOCOLO.md` | `0970ec5f049d624928827b60a382b587f8e5b3ebb5d35ce101c397687c7c4f27` |
| Huella SHA-256 de la sal del análisis a ciegas | `d756c6a3f5bd5c7bfb8a17f5d2013196c9c32fbaef03acec112073caa29b3f3a` |
| Método congelado | etiqueta `metodo-v1.0`, del 11 de diciembre de 2026 |
| Método de árbitros congelado | etiqueta `metodo-arbitros-v1.0`, del 15 de diciembre de 2026; `metodo-arbitros-v1.0.1` tras la Corrección 1 (árbitros), con la que se repitió la ejecución |
| Método del barrido congelado | etiqueta `metodo-barrido-v1.0`, del 18 de diciembre de 2026 |
| Sal | [`datos/sal.txt`](datos/sal.txt), publicada el 11 de diciembre de 2026, después de la etiqueta |

Para comprobarlo: `shasum -a 256 PROTOCOLO.md` debe dar la primera huella y `shasum -a 256 datos/sal.txt`, la segunda. La huella de la sal está publicada desde el sello de la versión 1.0, el 8 de diciembre de 2026; la sal, desde el desvelado. Los códigos de equipo y de árbitro salen del nombre y de la sal (`arbitraje.ciego.codigo`), así que con ella cualquiera puede comprobar que no cambiaron. Las tablas cegadas no están en el repositorio; sus huellas, en [`datos/ciego/HUELLAS.csv`](datos/ciego/HUELLAS.csv).

## Qué se contrasta

| | Hipótesis nula | Periodo |
|---|---|---|
| **A. Época** | El FC Barcelona no recibió en Liga un trato arbitral distinto del esperable para un equipo de su nivel y estilo | Expulsiones: 2005/06–2017/18. Penaltis: 2006/07–2017/18 |
| **B. Persistencia** | Lo mismo, después de los pagos | 2018/19–2025/26 |
| **C. Mecanismo** | Tras 2018, el trato no difiere entre partidos con árbitros en activo antes de 2018 y partidos con árbitros llegados después | 2018/19–2025/26 |

Los pagos empezaron en 2001, pero ninguna fuente autorizada da esos datos de La Liga antes de 2005/06, así que los primeros años quedan sin analizar.

Además, un control secundario que compara el trato a cada club en su liga y en las competiciones europeas, un barrido de todos los equipos de las cinco ligas y un análisis de árbitros, estos dos exploratorios. El detalle está en [`PROTOCOLO.md`](PROTOCOLO.md); el diseño original, en [`docs/diseno.md`](docs/diseno.md).

## Estructura

```
PROTOCOLO.md      prerregistro
DESVIACIONES.md   cambios posteriores al sellado
RESULTADOS.md     tabla única de resultados confirmatorios
RESULTADOS-ARBITROS.md   resultados exploratorios: árbitros
RESULTADOS-BARRIDO.md    resultados exploratorios: barrido
datos/            manifiesto de descargas y tablas agregadas
src/arbitraje/    código
analisis/         una carpeta por análisis
publicaciones/    cada hilo, con el commit que lo respalda
docs/             diseño y planes
tests/            pruebas automáticas
fuera-de-protocolo/   lo que se pide fuera del protocolo; no son contrastes
exploratorio/   análisis exploratorios del protocolo; método congelado con etiqueta propia
barrido/        el barrido de la sección 8, exploratorio; método congelado con etiqueta propia
```

## Ejecutar las pruebas

```bash
pip install -e ".[dev]"
pytest -v
```

## Licencias

Código bajo [MIT](LICENSE). Textos, tablas y gráficos bajo [CC BY 4.0](LICENSE-textos). Los datos de terceros conservan las condiciones de su fuente.
