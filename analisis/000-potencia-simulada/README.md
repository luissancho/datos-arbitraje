# 000 · Potencia con datos simulados

## Pregunta

Con los partidos disponibles, ¿qué tamaño de efecto podría detectar el contraste? Se responde antes de mirar ningún dato, para saber de antemano qué significa un resultado nulo.

## Clasificación

Trabajo preparatorio del protocolo. No es un contraste confirmatorio ni exploratorio: no usa ningún dato de partidos, equipos ni árbitros.

## Datos

Ninguno del proyecto. Solo las tasas por partido ya publicadas que recoge `docs/hechos-verificados.md`, sección 6, escritas a mano en `tabla.py`.

## Método

- Para un equipo, la tasa esperada por partido es la mitad de la tasa publicada por partido.
- El recuento total en N partidos se trata como una Poisson de media conocida.
- Contraste bilateral exacto, α = 0,05, con colas iguales.
- Cada celda da el aumento mínimo sobre lo esperado que se detectaría 8 de cada 10 veces (potencia del 80 %), y entre paréntesis el número de sucesos esperados sin efecto.
- El cálculo está en `src/arbitraje/potencia.py` y se comprueba contra una simulación en `tests/test_potencia.py`.

## Resultado

| Escenario | Partidos | Expulsiones, liga con menos (0,13) | Penaltis, liga con menos (0,23) | Penaltis, La Liga (0,30) | Penaltis, liga con más (0,45) | Expulsiones, máximo citado (0,49) |
|---|---|---|---|---|---|---|
| Hipótesis A, 17 temporadas | 646 | +48 % (42 esperados) | +36 % (74 esperados) | +31 % (97 esperados) | +24 % (145 esperados) | +23 % (158 esperados) |
| Hipótesis A recortada, 13 temporadas (expulsiones) | 494 | +57 % (32 esperados) | +41 % (57 esperados) | +35 % (74 esperados) | +28 % (111 esperados) | +27 % (121 esperados) |
| Hipótesis A recortada, 12 temporadas (penaltis) | 456 | +60 % (30 esperados) | +43 % (52 esperados) | +37 % (68 esperados) | +30 % (103 esperados) | +29 % (112 esperados) |
| Hipótesis B, 8 temporadas | 304 | +75 % (20 esperados) | +54 % (35 esperados) | +46 % (46 esperados) | +37 % (68 esperados) | +36 % (74 esperados) |
| Control europeo, 150 partidos | 150 | +109 % (10 esperados) | +81 % (17 esperados) | +68 % (22 esperados) | +56 % (34 esperados) | +52 % (37 esperados) |
| Control europeo, 100 partidos | 100 | +145 % (6 esperados) | +106 % (12 esperados) | +87 % (15 esperados) | +68 % (22 esperados) | +67 % (24 esperados) |
| Un árbitro con un equipo, 40 partidos | 40 | +249 % (3 esperados) | +172 % (5 esperados) | +146 % (6 esperados) | +114 % (9 esperados) | +108 % (10 esperados) |
| Un árbitro con un equipo, 20 partidos | 20 | +417 % (1 esperados) | +295 % (2 esperados) | +241 % (3 esperados) | +178 % (4 esperados) | +179 % (5 esperados) |
| Un árbitro con un equipo, 15 partidos | 15 | +466 % (1 esperados) | +358 % (2 esperados) | +303 % (2 esperados) | +203 % (3 esperados) | +210 % (4 esperados) |
| Un árbitro con un equipo, 10 partidos (mínimo del protocolo) | 10 | +748 % (1 esperados) | +484 % (1 esperados) | +348 % (2 esperados) | +303 % (2 esperados) | +270 % (2 esperados) |

Para reproducirla: `python analisis/000-potencia-simulada/tabla.py`. Una prueba automática comprueba que esta tabla es exactamente la que genera el script.

## Lectura

- **Hipótesis A.** Con 17 temporadas se detectan aumentos de entre una cuarta parte y la mitad sobre lo esperado, según la medida. Un efecto menor que ese pasaría inadvertido.
- **Hipótesis A recortada.** Filas añadidas el 9 de diciembre de 2026, cuando la fase 2 mostró que en La Liga no hay expulsiones antes de 2005/06 ni penaltis con los fallados antes de 2006/07. Con 13 y 12 temporadas hace falta un efecto algo mayor que con 17.
- **Control europeo.** Filas añadidas el mismo día. Un club juega en Europa entre 6 y 13 partidos por temporada; con 100 o 150 partidos solo se detectarían aumentos muy grandes. Las tasas son las de liga, a falta de las europeas.
- **Hipótesis B.** Con 8 temporadas hace falta un efecto bastante mayor. Un sesgo pequeño tras 2018 queda con toda probabilidad por debajo de lo detectable. Si B sale nula, no se podrá distinguir entre "no hay sesgo" y "hay un sesgo pequeño".
- **Hipótesis C.** Reparte los partidos de B en dos grupos, así que su potencia es menor todavía que la de B.
- **Árbitros individuales.** Con 40 partidos de un árbitro con un mismo equipo solo se detectaría que los sucesos se duplican o más. Con 20, que casi se triplican o más. Con 10, que es el mínimo del protocolo, solo aumentos de entre +270 % y +748 % según la medida, y en ningún caso un defecto. A dos partidos por temporada, casi ningún árbitro llega a 40. El análisis individual solo puede señalar casos extremos; la potencia está en el test colectivo.

## Limitaciones

Es una cota optimista:

- Supone conocida la tasa esperada. El modelo real la estima, y eso añade incertidumbre.
- Supone recuentos de Poisson, sin sobredispersión.
- Mide un recuento (por ejemplo, penaltis a favor), no un saldo. Un saldo combina dos recuentos y su potencia depende de ambos.
- Un equipo dominante tiene una tasa esperada de penaltis a favor mayor que la media de su liga, lo que mejora algo la potencia en esa medida y la empeora en penaltis en contra.
- Usa rangos publicados, no tasas por liga y temporada.

La tabla se rehará con las tasas reales en la fase 3, a ciegas y antes del desvelado.

## Veredicto

Suficiente para redactar el protocolo. Consecuencias que el protocolo debe recoger:

1. Declarar, por hipótesis, el efecto mínimo detectable, y que un resultado nulo por debajo de él no demuestra ausencia de efecto.
2. Tratar un sesgo pequeño en B como probablemente no contrastable con estos datos, salvo que el efecto sea grande.
3. Presentar el análisis de árbitros individuales como búsqueda de casos extremos, no como medida fina.
