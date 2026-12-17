# 009 · Barrido

Plan 6b (`docs/planes/plan-06b.md`). Todo lo que hay por encima de «Resultado» se escribe antes de ver ninguna celda, y es lo que lleva la etiqueta `metodo-barrido-v1.0`. Después solo se rellenan «Resultado», «Auditoría» y «Veredicto».

## Pregunta

La de la sección 8 del protocolo: en todo club de las cinco ligas, cada medida principal y secundaria y toda ventana de 1, 3 y 5 temporadas consecutivas, ¿se aparta el trato de lo esperable para un equipo de su nivel más de lo que produce el azar, una vez corregido por todas las celdas de la rejilla? Y, al lado, cuántas celdas superarían la corrección por azar, según la calibración con datos simulados sin ningún efecto.

## Clasificación

Exploratorio, por protocolo: la sección 8 dice que ningún hallazgo del barrido se presenta como confirmación. Cada salida lo dice: toda tabla lleva la columna `tipo` con el valor `exploratorio` y todo texto empieza por «Exploratorio.». La rejilla, el método, la corrección y la calibración son los de la sección 8: no es fuera de protocolo.

Se decide después de ver los contrastes A, B y C (`RESULTADOS.md`, 11 de diciembre de 2026), el control europeo, el cotejo de terceros (007) y el análisis de árbitros (008, `RESULTADOS-ARBITROS.md`), y antes de ver ninguna celda. «Ciego» quiere decir aquí fijado antes de ver ninguna celda (decisión D5): el método no es ciego a los nombres, porque la sal es pública desde el 11 de diciembre de 2026 y los resultados con nombre de las fases 4 y 5 ya se conocían. Todo el cálculo va con los códigos de la capa ciega y los nombres de los clubes solo se ponen al escribir.

El FC Barcelona entra en la rejilla como cualquier club, sin ranking ni sección propios (decisión D4). El resumen empieza por sus celdas, en los dos sentidos, y dice que usan los mismos partidos que los contrastes A y B y que no los sustituyen.

Las filas van en `RESULTADOS-BARRIDO.md`, en la raíz, que escribe entero el código de esta carpeta (decisión D2). `RESULTADOS.md` y `RESULTADOS-ARBITROS.md` no se tocan. Se publican todas las celdas, destacadas o no (decisión D3).

## Datos

Solo entradas ya congeladas en la fase 4; no se ajusta ningún modelo:

| Entrada | Qué es |
|---|---|
| `datos/modelo/saldos_liga_{medida}_{variante}.parquet` | La anomalía del saldo de cada equipo en cada partido, con lo que espera el modelo y su varianza (análisis 004) |
| `datos/modelo/dominio.parquet` | El dominio de cada club en cada temporada: su Elo medio menos el de su liga |
| `analisis/004-elo-y-modelo/modelo.csv` | Familia y dispersión de cada recuento, para simular |
| `analisis/003-tasas-base/tasas.csv` | Las ligas y temporadas que entran en cada medida |
| `datos/equivalencias/equipos.csv` | El nombre de cada club, que con la sal publicada se casa con su código al escribir |
| `barrido/009-barrido/ya_visto.csv` | Las celdas que tocan una cifra que el autor ya conocía (decisión D6) |
| `datos/barrido/decide.parquet` | Qué valor p decide en cada celda, calculado antes de la etiqueta y fuera de git (precisión 13) |
| `barrido/009-barrido/calibracion.csv` | La calibración con 1.000 conjuntos simulados sin efecto (precisión 12) |
| `barrido/009-barrido/nivel.csv` | Cuántas veces queda una celda por debajo de 0,05 sin ningún efecto (precisión 15) |
| `barrido/009-barrido/potencia.csv` | El efecto detectable por medida, ventana, liga y sentido (precisión 16) |

Ninguna de las tablas de `datos/` está en git. Antes de la etiqueta, `congelado_barrido.py anotar` escribe en `entradas.csv` las huellas de todo lo que lee la ejecución, y la ejecución se detiene si alguna cambia. `calibracion.csv`, `nivel.csv` y `potencia.csv` dicen con qué opciones se hicieron (`n`, `puesto_en_una`, `sin_icc_en_una`): la ejecución se detiene si no son las suyas o si la calibración no tiene en total las celdas con valor p.

## Método

Lo que el protocolo deja a quien construye. Luis lo aprobó con el plan el 16 de diciembre de 2026 y no se retoca después de la etiqueta. Son las precisiones del plan 6b.

1. **Clubes.** Todo club con al menos una temporada que entre en la medida en alguna de las cinco ligas, según las tablas de saldos congeladas del 004.
2. **Medidas.** Las cinco de la sección 5: saldo de penaltis y saldo de expulsiones (principales); amarillas por falta, faltas y penaltis por tiro (secundarias). Con la anomalía y la varianza esperada del 004, variante principal. El signo positivo es el favorable al club.
3. **Temporadas.** Las que entran en la medida para su liga según `tasas.csv`. No se parte en los periodos A y B.
4. **Ventana.** 1, 3 o 5 temporadas consecutivas del calendario, todas del club en esa liga y todas dentro de la medida. Un descenso o una temporada que no entra en la medida cortan la ventana: no se salta. Se toman todas, deslizando de una en una, así que se solapan.
5. **Celda.** Un club, una medida y una ventana. Es la unidad de la rejilla y de la corrección.
6. **Método de cada celda.** El de la sección 7, con las funciones congeladas de `arbitraje.placebos`, sin cambiarlas: el estadístico tipificado; las club-temporadas comparables de los demás clubes, de cualquier temporada, en la banda de dominio en torno al dominio medio del club en la ventana, ensanchada hasta 100; 10.000 conjuntos de tantas club-temporadas como tenga la ventana, sin reemplazo y con la semilla 2026; el valor p bilateral; el puesto y el valor p entre clubes comparables; y la correlación intraclase. Decide el valor p de los conjuntos o, si la correlación supera 0,2 o no está definida, el de clubes. Los partidos del club entran en sus comparables por la fila del rival: el protocolo solo excluye sus club-temporadas, todas. Por eso, antes de la etiqueta, la correlación intraclase de `decide.parquet` (precisión 13) y el umbral de la potencia (precisión 16) también leen esos partidos, por la fila del rival; nunca la fila del club.
7. **Efecto.** La anomalía media del saldo por partido, con su intervalo de confianza del 95 % por remuestreo de las temporadas del club, 10.000 veces. Con una temporada no hay intervalo; con tres, es tosco.
8. **Sin contraste.** Una celda con menos comparables que temporadas lleva «sin contraste», con su motivo, y no entra en la corrección. Cualquier otro error detiene la ejecución sin escribir nada.
9. **Corrección.** Una sola familia de Benjamini-Hochberg, q = 0,05, con todas las celdas con valor p de las cinco medidas, las tres ventanas y las cinco ligas. Se destaca una celda si su p corregida es menor que 0,05. El sentido es el signo del efecto.
10. **Suelo.** Cada celda lleva su valor p mínimo posible (1/10.001 con los conjuntos, o 1/(clubes comparables + 1) si decide el de clubes) y si una celda aislada podría destacarse con él: `podia_destacar`, sí si el mínimo es menor que 0,05/m, con m las celdas con valor p.
11. **Calibración.** Se simulan 1.000 conjuntos de datos con el modelo congelado y sin ningún efecto: cada partido una vez, con lo que espera el modelo y la familia y la dispersión de `modelo.csv`; en las medidas con saldo, el rival lleva el signo contrario. El Elo, el dominio y los comparables de cada celda quedan fijos. Cada conjunto pasa por la rejilla entera y por su corrección, con el mismo valor p que decide en cada celda. Se publica, por medida y ventana y en total, la media de celdas que superan la corrección, los percentiles 5 y 95 y la proporción de conjuntos en que se destaca alguna. La simulación usa la semilla 2026 en una corriente distinta de la de los conjuntos.
12. **Antes de la etiqueta.** La calibración solo usa datos simulados y se hace antes de la etiqueta; `calibracion.csv` es una entrada de la ejecución. Qué valor p decide en cada celda se calcula también antes, con la correlación intraclase de sus comparables, sin el club; se guarda como sí o no, fuera de git, y en git solo van recuentos (`decide.csv`).
13. **Nivel.** Por medida y ventana, la proporción de celdas sin efecto con un valor p sin corregir menor que 0,05, contada donde deciden los conjuntos (margen de 0,02 a 0,10), y la proporción de conjuntos simulados en que se destaca alguna celda (no más de 0,07).
14. **Potencia.** Hasta 20 celdas por medida, ventana y liga, elegidas por su código con la semilla 2026. Se multiplica por una razón, de 1,25 a 5 en pasos de 0,25 y con 200 simulaciones por punto, el recuento que favorece al club y, aparte, el que lo perjudica. Se destaca si su valor p queda por debajo de 0,05/m, como si fuera la única celda. Se publica el rango de la menor razón que llega a 8 de cada 10 veces entre tres celdas o más.
15. **Repeticiones** (decisión D7). Las variantes de la sección 4 (`sin_publico`, `sin_recambio`, `sin_completadas` y `con_estadisticas`) en toda celda cuya ventana tenga una temporada afectada; la especificación con los tiros (`con_tiros`), en penaltis y expulsiones, solo en las celdas destacadas. Cada repetición rehace la familia con ella en lugar de la principal y nunca la sustituye.
16. **Lo ya visto** (decisión D6). Una celda toca una cifra de las secciones 7, 8 o 10 de `docs/hechos-verificados.md` si coinciden el club, la clase de recuento y exactamente las temporadas. Va en `ya_visto.csv`, con la clave del club, y se presenta como comprobación de datos ya publicados.
17. **Nombres.** Con nombre salen solo `RESULTADOS-BARRIDO.md`, `celdas.csv` y `robustez.csv`, y ninguna lleva un código de la capa ciega. Las dos tablas llevan la columna `publicado`, en «no».
18. **Una sola ejecución,** todo o nada, precedida de un ensayo mudo con un conjunto simulado de la calibración en lugar de las anomalías reales, que solo escribe recuentos.

## Lectura fijada

El texto de `RESULTADOS-BARRIDO.md` lo escribe el código (`lectura.py`) con las frases del anexo del plan 6b, fijadas antes de ver ninguna celda. Empieza por «Exploratorio.», sigue con los hallazgos y la calibración, juntos, y después el resumen en este orden: lo que no respalda la sospecha que motiva el trabajo; lo que la respaldaría; lo demás, en cualquier sentido y con cualquier club; lo que no se puede concluir. Una lista vacía dice «Ninguna.». Las celdas van en el orden de la rejilla (liga, club, medida, ventana), nunca por resultado. Una desviación desfavorable se publica igual que una favorable, y la de un club cualquiera igual que la del FC Barcelona.

## Resultado

Todavía no hay resultado: la ejecución única no se ha hecho.
