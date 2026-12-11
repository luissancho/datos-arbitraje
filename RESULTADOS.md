# Tabla única de resultados

Aquí figura cada contraste, salga como salga. Los confirmatorios son los prerregistrados en `PROTOCOLO.md`; los exploratorios se marcan como tales y nunca se presentan como confirmación.

## Resumen

**Contrastes que no rechazan o que rechazan con efecto desfavorable**

- `A-penaltis-principal` (confirmatorio): no se rechaza
- `A-expulsiones-principal` (confirmatorio): no se rechaza
- `B-penaltis-principal` (confirmatorio): no se rechaza
- `B-expulsiones-principal` (confirmatorio): no se rechaza
- `C-penaltis-principal` (confirmatorio): no se rechaza
- `C-expulsiones-principal` (confirmatorio): no se rechaza
- `A-amarillas_por_falta-principal` (secundario): no se rechaza
- `A-faltas-principal` (secundario): no se rechaza
- `A-penaltis_por_tiro-principal` (secundario): no se rechaza
- `B-amarillas_por_falta-principal` (secundario): no se rechaza
- `B-faltas-principal` (secundario): no se rechaza
- `B-penaltis_por_tiro-principal` (secundario): no se rechaza
- `C-amarillas_por_falta-principal` (secundario): no se rechaza
- `C-faltas-principal` (secundario): no se rechaza
- `C-penaltis_por_tiro-principal` (secundario): no se rechaza
- `europa-A-penaltis-principal` (secundario, control europeo): no se rechaza
- `europa-A-expulsiones-principal` (secundario, control europeo): no se rechaza
- `europa-B-penaltis-principal` (secundario, control europeo): no se rechaza
- `europa-B-expulsiones-principal` (secundario, control europeo): no se rechaza
- `europa-B-amarillas_por_falta-principal` (secundario, control europeo): no se rechaza

**Contrastes que rechazan con efecto favorable**

Ninguno.

**Lo que no se puede concluir**

- `C-penaltis-principal` (confirmatorio): no se rechaza
- `C-expulsiones-principal` (confirmatorio): no se rechaza
- `C-amarillas_por_falta-principal` (secundario): no se rechaza
- `C-faltas-principal` (secundario): no se rechaza
- `C-penaltis_por_tiro-principal` (secundario): no se rechaza
- `europa-A-penaltis-principal` (secundario, control europeo): no se rechaza
- `europa-A-expulsiones-principal` (secundario, control europeo): no se rechaza
- `europa-A-amarillas_por_falta-principal` (secundario, control europeo): descriptivo
- `europa-B-penaltis-principal` (secundario, control europeo): no se rechaza
- `europa-B-expulsiones-principal` (secundario, control europeo): no se rechaza
- `europa-B-amarillas_por_falta-principal` (secundario, control europeo): no se rechaza

**Repeticiones de robustez cuya conclusión cambia (el veredicto o el signo del efecto)**

- `B-penaltis-sin_publico` (confirmatorio): no se rechaza
- `C-penaltis_por_tiro-sin_publico` (secundario): no se rechaza
- `C-penaltis_por_tiro-con_estadisticas` (secundario): no se rechaza
- `europa-B-penaltis-sin_elo` (secundario, control europeo): no se rechaza

## Confirmatorio

Los seis contrastes primarios del protocolo: penaltis y expulsiones en las hipótesis A, B y C. El valor p se corrige con Holm entre los seis.

El efecto se da por partido y su signo positivo es el favorable al club: en A y B, frente a lo esperable; en C, con árbitros veteranos frente a nuevos; en el control europeo, en la liga frente a Europa.

El puesto se cuenta desde el más favorable: el puesto 1 es el del estadístico más alto entre el club y sus comparables.

- Quedan sin analizar los primeros años de los pagos: ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis, con los fallados, antes de 2006/07.
- El efecto detectable se simuló solo a favor del club y en un solo recuento; en C, solo en los partidos con árbitro veterano, y en el control europeo, solo en los de liga.
- Los partidos del club entran en sus comparables por la fila del rival: el protocolo solo excluye sus club-temporadas.
- Nivel. Sin ningún efecto, los contrastes de penaltis y expulsiones de A y B rechazaron entre 0,0300 y 0,0720 de las veces en la simulación, según el club: el nivel del contraste de un club concreto puede no ser 0,05, y un valor p cercano a 0,05 se lee con ese margen.
- Hipótesis C. Solo detectaría que los penaltis a favor se multiplican por 2,50 o más y las expulsiones del rival por 2,80 o más. Un resultado nulo dice muy poco.
- Ni B ni C rechazan. Es lo que el protocolo fijó como indicio de que no hay persistencia, dentro de lo que los datos permiten detectar: en B pasaría inadvertido un efecto menor que el detectable, y C solo vería efectos mucho mayores.

| id | fecha | tipo | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p | p corregida | puesto entre placebos | detectable al 80 % | veredicto | commit | publicado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-penaltis-principal | 2026-12-11 | confirmatorio | A | penaltis | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,7 | +0,0201 | de -0,0490 a +0,1021 | 0,4440 | 1,0000 | 6 de 18; p por clubes 0,4444 | de 1,40 a 1,55 | no se rechaza | afd7120 | no |
| A-expulsiones-principal | 2026-12-11 | confirmatorio | A | expulsiones | 2005/06–2017/18 | 494 partidos en 13 temporadas | 110 club-temporadas de 18 clubes; banda 0,6 | +0,0427 | de +0,0010 a +0,0867 | 0,0698 | 0,3492 | 2 de 19; p por clubes 0,1053 | de 1,40 a 1,50 | no se rechaza | afd7120 | no |
| B-penaltis-principal | 2026-12-11 | confirmatorio | B | penaltis | 2018/19–2025/26 | 304 partidos en 8 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | -0,0219 | de -0,0784 a +0,0261 | 0,5324 | 1,0000 | 15 de 19; p por clubes 0,5263 | de 1,45 a 1,65 | no se rechaza | afd7120 | no |
| B-expulsiones-principal | 2026-12-11 | confirmatorio | B | expulsiones | 2018/19–2025/26 | 304 partidos en 8 temporadas | 112 club-temporadas de 18 clubes; banda 0,5 | +0,0239 | de -0,0295 a +0,0781 | 0,3940 | 1,0000 | 3 de 19; p por clubes 0,3158 | de 1,65 a 1,75 | no se rechaza | afd7120 | no |
| C-penaltis-principal | 2026-12-11 | confirmatorio | C | penaltis | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0519 | de -0,0572 a +0,1485 | 0,4094 | 1,0000 | — | de 2,05 a 2,50 | no se rechaza | afd7120 | no |
| C-expulsiones-principal | 2026-12-11 | confirmatorio | C | expulsiones | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,1083 | de -0,2362 a -0,0003 | 0,0582 | 0,3492 | — | de 2,60 a 2,80 | no se rechaza | afd7120 | no |

Lectura de cada contraste:

- `A-penaltis-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 1,55 o más.
- `A-expulsiones-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 1,50 o más.
- `B-penaltis-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 1,65 o más.
- `B-expulsiones-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 1,75 o más.
- `C-penaltis-principal`: No se rechaza: los datos son compatibles con que no haya diferencia y también con una menor que la detectable. Un resultado nulo en C dice muy poco. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 2,50 o más.
- `C-expulsiones-principal`: No se rechaza: los datos son compatibles con que no haya diferencia y también con una menor que la detectable. Un resultado nulo en C dice muy poco. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 2,80 o más.

## Secundario

Las secundarias de liga se corrigen entre sí con Benjamini-Hochberg; el control europeo, aparte, con Benjamini-Hochberg entre sus contrastes con valor p. Nada de este bloque es confirmatorio.

### Secundarias de liga

- Faltas. Sin ningún efecto, su contraste rechazó 0,0007 de las veces en A y 0,0005 en B en la simulación, muy por debajo de 0,05: la varianza de sus anomalías de temporada es 3,495 veces la que espera el modelo. El valor p sale de los comparables reales y no depende de esa varianza; lo que queda sin valor es la cifra de efecto detectable, que es optimista. Un resultado nulo en faltas no se lee con ella.

| id | fecha | tipo | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p | p corregida | puesto entre placebos | detectable al 80 % | veredicto | commit | publicado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-amarillas_por_falta-principal | 2026-12-11 | secundario | A | amarillas por falta | 2005/06–2017/18 | 494 partidos en 13 temporadas | 106 club-temporadas de 17 clubes; banda 0,6 | -0,0899 | de -0,2220 a +0,0344 | 0,4240 (optimista; decide el de clubes) | 0,7500 | 13 de 18; p por clubes 0,6667 | de 1,15 a 1,15 | no se rechaza | afd7120 | no |
| A-faltas-principal | 2026-12-11 | secundario | A | faltas | 2005/06–2017/18 | 494 partidos en 13 temporadas | 106 club-temporadas de 17 clubes; banda 0,6 | +2,6885 | de +2,1435 a +3,1995 | 0,0001 (optimista; decide el de clubes) | 0,1667 | 1 de 18; p por clubes 0,0556 | de 1,10 a 1,10 | no se rechaza | afd7120 | no |
| A-penaltis_por_tiro-principal | 2026-12-11 | secundario | A | penaltis por tiro | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,7 | +0,0272 | de -0,0229 a +0,0924 | 0,1223 | 0,2751 | 2 de 18; p por clubes 0,1667 | de 1,30 a 1,45 | no se rechaza | afd7120 | no |
| B-amarillas_por_falta-principal | 2026-12-11 | secundario | B | amarillas por falta | 2018/19–2025/26 | 304 partidos en 8 temporadas | 110 club-temporadas de 17 clubes; banda 0,5 | -0,4599 | de -0,7517 a -0,1955 | 0,0015 (optimista; decide el de clubes) | 0,1667 | 18 de 18; p por clubes 0,0556 | de 1,15 a 1,20 | no se rechaza | afd7120 | no |
| B-faltas-principal | 2026-12-11 | secundario | B | faltas | 2018/19–2025/26 | 304 partidos en 8 temporadas | 110 club-temporadas de 17 clubes; banda 0,5 | +1,4180 | de +0,3785 a +2,4169 | 0,0162 (optimista; decide el de clubes) | 0,3333 | 2 de 18; p por clubes 0,2222 | de 1,15 a 1,15 | no se rechaza | afd7120 | no |
| B-penaltis_por_tiro-principal | 2026-12-11 | secundario | B | penaltis por tiro | 2018/19–2025/26 | 304 partidos en 8 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | -0,0491 | de -0,0844 a -0,0171 | 0,0455 | 0,1667 | 19 de 19; p por clubes 0,0526 | de 1,35 a 1,45 | no se rechaza | afd7120 | no |
| C-amarillas_por_falta-principal | 2026-12-11 | secundario | C | amarillas por falta | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,3624 | de -0,5622 a +0,0051 | 0,1535 | 0,2763 | — | de 1,30 a 1,40 | no se rechaza | afd7120 | no |
| C-faltas-principal | 2026-12-11 | secundario | C | faltas | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,3172 | de -1,5806 a +1,0820 | 0,5895 | 0,7500 | — | de 1,15 a 1,20 | no se rechaza | afd7120 | no |
| C-penaltis_por_tiro-principal | 2026-12-11 | secundario | C | penaltis por tiro | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,0005 | de -0,1118 a +0,1125 | 0,9911 | 0,9911 | — | de 1,90 a 2,10 | no se rechaza | afd7120 | no |

Lectura de cada contraste:

- `A-amarillas_por_falta-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que las amarillas por falta del rival se multipliquen por 1,15 o más.
- `A-faltas-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que las faltas del rival se multipliquen por 1,10 o más. Esa cifra es optimista: véase la nota de faltas.
- `A-penaltis_por_tiro-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor por tiro se multipliquen por 1,45 o más.
- `B-amarillas_por_falta-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que las amarillas por falta del rival se multipliquen por 1,20 o más.
- `B-faltas-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que las faltas del rival se multipliquen por 1,15 o más. Esa cifra es optimista: véase la nota de faltas.
- `B-penaltis_por_tiro-principal`: No se rechaza: los datos son compatibles con un trato normal y también con un efecto menor que el detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor por tiro se multipliquen por 1,45 o más.
- `C-amarillas_por_falta-principal`: No se rechaza: los datos son compatibles con que no haya diferencia y también con una menor que la detectable. Un resultado nulo en C dice muy poco. Efecto detectable 8 de cada 10 veces: que las amarillas por falta del rival se multipliquen por 1,40 o más.
- `C-faltas-principal`: No se rechaza: los datos son compatibles con que no haya diferencia y también con una menor que la detectable. Un resultado nulo en C dice muy poco. Efecto detectable 8 de cada 10 veces: que las faltas del rival se multipliquen por 1,20 o más.
- `C-penaltis_por_tiro-principal`: No se rechaza: los datos son compatibles con que no haya diferencia y también con una menor que la detectable. Un resultado nulo en C dice muy poco. Efecto detectable 8 de cada 10 veces: que los penaltis a favor por tiro se multipliquen por 2,10 o más.

### Control europeo

- Control europeo. Con entre 33 y 35 clubes comparables, el valor p no baja de 0,0278; con la corrección entre los 5 contrastes que tienen valor p, solo se rechaza alguno si el club es el más extremo de todos en 3 o más. La tasa de rechazos simulada sin efecto, de 0,0063 a 0,0721, no mide el nivel del contraste, porque el umbral sale de esos pocos clubes. Se lee por el puesto y por el efecto. Van además el valor p sin tipificar y la dispersión de los comparables.

| id | fecha | tipo | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p | p corregida | puesto entre placebos | detectable al 80 % | veredicto | commit | publicado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| europa-A-penaltis-principal | 2026-12-11 | secundario | A (control europeo) | penaltis | 2006/07–2017/18 | 456 de liga en 12 temporadas y 135 europeos | 35 clubes | -0,0115 | de -0,1098 a +0,0920 | 0,7222 | 0,7647 | 24 de 36 | desde 1,75; algún club, ni con 3 | no se rechaza | afd7120 | no |
| europa-A-expulsiones-principal | 2026-12-11 | secundario | A (control europeo) | expulsiones | 2005/06–2017/18 | 494 de liga en 13 temporadas y 138 europeos | 35 clubes | -0,0431 | de -0,1234 a +0,0328 | 0,2500 | 0,4167 | 32 de 36 | desde 1,80; algún club, ni con 3 | no se rechaza | afd7120 | no |
| europa-A-amarillas_por_falta-principal | 2026-12-11 | secundario | A (control europeo) | amarillas por falta | 2013/14–2017/18 | 190 de liga en 5 temporadas y 43 europeos | 8 clubes | -0,0830 | de -0,4963 a +0,5146 | — | — | 4 de 9 | — | descriptivo | afd7120 | no |
| europa-B-penaltis-principal | 2026-12-11 | secundario | B (control europeo) | penaltis | 2018/19–2025/26 | 304 de liga en 8 temporadas y 71 europeos | 33 clubes | +0,0161 | de -0,1124 a +0,1364 | 0,7647 | 0,7647 | 11 de 34 | desde 1,90; algún club, ni con 3 | no se rechaza | afd7120 | no |
| europa-B-expulsiones-principal | 2026-12-11 | secundario | B (control europeo) | expulsiones | 2018/19–2025/26 | 304 de liga en 8 temporadas y 85 europeos | 35 clubes | +0,1264 | de +0,0261 a +0,2224 | 0,0278 | 0,1389 | 1 de 36 | desde 2,20; algún club, ni con 3 | no se rechaza | afd7120 | no |
| europa-B-amarillas_por_falta-principal | 2026-12-11 | secundario | B (control europeo) | amarillas por falta | 2018/19–2025/26 | 304 de liga en 8 temporadas y 85 europeos | 35 clubes | -0,3865 | de -0,9623 a +0,2236 | 0,1667 | 0,4167 | 32 de 36 | de 1,35 a 1,80 | no se rechaza | afd7120 | no |

Lectura de cada contraste:

- `europa-A-penaltis-principal`: No se rechaza. Un resultado nulo no indica que no haya diferencia. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 1,75 o más, y en algún club ni multiplicándose por 3.
- `europa-A-expulsiones-principal`: No se rechaza. Un resultado nulo no indica que no haya diferencia. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 1,80 o más, y en algún club ni multiplicándose por 3.
- `europa-A-amarillas_por_falta-principal`: Dato descriptivo, sin valor p: no hay comparables suficientes o el club no tiene partidos europeos suficientes.
- `europa-B-penaltis-principal`: No se rechaza. Un resultado nulo no indica que no haya diferencia. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 1,90 o más, y en algún club ni multiplicándose por 3.
- `europa-B-expulsiones-principal`: No se rechaza. Un resultado nulo no indica que no haya diferencia. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 2,20 o más, y en algún club ni multiplicándose por 3.
- `europa-B-amarillas_por_falta-principal`: No se rechaza. Un resultado nulo no indica que no haya diferencia. Efecto detectable 8 de cada 10 veces: que las amarillas por falta del rival se multipliquen por 1,80 o más.

Valor p sin tipificar y dispersión de los comparables:

- `europa-A-penaltis-principal`: valor p sin tipificar 0,7778; dispersión de los comparables 0,877
- `europa-A-expulsiones-principal`: valor p sin tipificar 0,3889; dispersión de los comparables 0,948
- `europa-B-penaltis-principal`: valor p sin tipificar 0,7941; dispersión de los comparables 0,650
- `europa-B-expulsiones-principal`: valor p sin tipificar 0,1111; dispersión de los comparables 0,875
- `europa-B-amarillas_por_falta-principal`: valor p sin tipificar 0,1389; dispersión de los comparables 1,030

## Robustez

Cada repetición es su contraste con otra variante de los datos u otra especificación del modelo. Su valor p corregido sale de rehacer la familia con ella en el lugar de su principal. La columna de robustez dice si el veredicto y el signo del efecto del principal se mantienen.

| id | repetición | bloque | fecha | hipótesis | medida | periodo | n | comparables | efecto | IC 95 % | p | p corregida | puesto entre placebos | veredicto | robustez | commit | publicado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A-penaltis-sin_recambio | sin_recambio | confirmatorio | 2026-12-11 | A | penaltis | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,8 | +0,0218 | de -0,0472 a +0,1039 | 0,3810 | 1,0000 | 5 de 18; p por clubes 0,4444 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis-sin_publico | sin_publico | confirmatorio | 2026-12-11 | A | penaltis | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 18 clubes; banda 0,8 | +0,0173 | de -0,0517 a +0,0992 | 0,4688 | 1,0000 | 6 de 19; p por clubes 0,5789 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis-sin_completadas | sin_completadas | confirmatorio | 2026-12-11 | A | penaltis | 2006/07–2017/18 | 456 partidos en 12 temporadas | 107 club-temporadas de 17 clubes; banda 0,7 | +0,0195 | de -0,0495 a +0,1015 | 0,4658 | 1,0000 | 6 de 18; p por clubes 0,4444 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis-con_estadisticas | con_estadisticas | confirmatorio | 2026-12-11 | A | penaltis | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,7 | +0,0200 | de -0,0491 a +0,1020 | 0,4434 | 1,0000 | 6 de 18; p por clubes 0,4444 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis-con_tiros | con_tiros | confirmatorio | 2026-12-11 | A | penaltis | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,7 | +0,0228 | de -0,0440 a +0,1039 | 0,3617 | 1,0000 | 4 de 18; p por clubes 0,3333 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis-sin_club | sin_club | confirmatorio | 2026-12-11 | A | penaltis | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,7 | +0,0211 | de -0,0493 a +0,1050 | 0,4192 | 1,0000 | 5 de 18; p por clubes 0,3333 | no se rechaza | se mantiene | afd7120 | no |
| A-expulsiones-sin_recambio | sin_recambio | confirmatorio | 2026-12-11 | A | expulsiones | 2005/06–2017/18 | 494 partidos en 13 temporadas | 109 club-temporadas de 18 clubes; banda 0,6 | +0,0434 | de +0,0016 a +0,0873 | 0,0700 | 0,3500 | 2 de 19; p por clubes 0,1053 | no se rechaza | se mantiene | afd7120 | no |
| A-expulsiones-sin_publico | sin_publico | confirmatorio | 2026-12-11 | A | expulsiones | 2005/06–2017/18 | 494 partidos en 13 temporadas | 110 club-temporadas de 18 clubes; banda 0,7 | +0,0403 | de -0,0017 a +0,0842 | 0,0984 | 0,4920 | 2 de 19; p por clubes 0,1053 | no se rechaza | se mantiene | afd7120 | no |
| A-expulsiones-con_tiros | con_tiros | confirmatorio | 2026-12-11 | A | expulsiones | 2005/06–2017/18 | 494 partidos en 13 temporadas | 110 club-temporadas de 18 clubes; banda 0,6 | +0,0196 | de -0,0371 a +0,0761 | 0,4395 | 1,0000 | 3 de 19; p por clubes 0,4737 | no se rechaza | se mantiene | afd7120 | no |
| A-expulsiones-sin_club | sin_club | confirmatorio | 2026-12-11 | A | expulsiones | 2005/06–2017/18 | 494 partidos en 13 temporadas | 110 club-temporadas de 18 clubes; banda 0,6 | +0,0446 | de +0,0022 a +0,0890 | 0,0568 | 0,3408 | 2 de 19; p por clubes 0,1053 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis-sin_recambio | sin_recambio | confirmatorio | 2026-12-11 | B | penaltis | 2018/19–2025/26 | 266 partidos en 7 temporadas | 112 club-temporadas de 18 clubes; banda 0,6 | -0,0268 | de -0,0883 a +0,0281 | 0,5076 | 1,0000 | 15 de 19; p por clubes 0,5789 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis-sin_publico | sin_publico | confirmatorio | 2026-12-11 | B | penaltis | 2018/19–2025/26 | 228 partidos en 6 temporadas | 113 club-temporadas de 19 clubes; banda 0,6 | +0,0014 | de -0,0501 a +0,0365 | 0,9758 | 1,0000 | 11 de 20; p por clubes 1,0000 | no se rechaza | cambia | afd7120 | no |
| B-penaltis-sin_completadas | sin_completadas | confirmatorio | 2026-12-11 | B | penaltis | 2018/19–2025/26 | 304 partidos en 8 temporadas | 101 club-temporadas de 18 clubes; banda 0,5 | -0,0226 | de -0,0790 a +0,0255 | 0,5362 | 1,0000 | 15 de 19; p por clubes 0,5263 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis-con_estadisticas | con_estadisticas | confirmatorio | 2026-12-11 | B | penaltis | 2018/19–2025/26 | 304 partidos en 8 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | -0,0235 | de -0,0792 a +0,0239 | 0,5074 | 1,0000 | 15 de 19; p por clubes 0,5263 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis-con_tiros | con_tiros | confirmatorio | 2026-12-11 | B | penaltis | 2018/19–2025/26 | 304 partidos en 8 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | -0,0232 | de -0,0747 a +0,0235 | 0,4940 | 1,0000 | 16 de 19; p por clubes 0,4737 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis-sin_club | sin_club | confirmatorio | 2026-12-11 | B | penaltis | 2018/19–2025/26 | 304 partidos en 8 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | -0,0237 | de -0,0805 a +0,0247 | 0,5028 | 1,0000 | 15 de 19; p por clubes 0,5263 | no se rechaza | se mantiene | afd7120 | no |
| B-expulsiones-sin_recambio | sin_recambio | confirmatorio | 2026-12-11 | B | expulsiones | 2018/19–2025/26 | 304 partidos en 8 temporadas | 110 club-temporadas de 18 clubes; banda 0,5 | +0,0244 | de -0,0291 a +0,0786 | 0,3754 | 1,0000 | 3 de 19; p por clubes 0,3158 | no se rechaza | se mantiene | afd7120 | no |
| B-expulsiones-sin_publico | sin_publico | confirmatorio | 2026-12-11 | B | expulsiones | 2018/19–2025/26 | 228 partidos en 6 temporadas | 109 club-temporadas de 19 clubes; banda 0,5 | +0,0312 | de -0,0269 a +0,0917 | 0,3646 | 1,0000 | 3 de 20; p por clubes 0,3500 | no se rechaza | se mantiene | afd7120 | no |
| B-expulsiones-con_tiros | con_tiros | confirmatorio | 2026-12-11 | B | expulsiones | 2018/19–2025/26 | 304 partidos en 8 temporadas | 112 club-temporadas de 18 clubes; banda 0,5 | +0,0182 | de -0,0377 a +0,0734 | 0,5184 | 1,0000 | 3 de 19; p por clubes 0,4211 | no se rechaza | se mantiene | afd7120 | no |
| B-expulsiones-sin_club | sin_club | confirmatorio | 2026-12-11 | B | expulsiones | 2018/19–2025/26 | 304 partidos en 8 temporadas | 112 club-temporadas de 18 clubes; banda 0,5 | +0,0258 | de -0,0279 a +0,0799 | 0,3456 | 1,0000 | 3 de 19; p por clubes 0,3158 | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis-sin_recambio | sin_recambio | confirmatorio | 2026-12-11 | C | penaltis | 2018/19–2025/26 | 187 con veteranos, 79 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0197 | de -0,0840 a +0,1211 | 0,7718 | 1,0000 | — | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis-sin_publico | sin_publico | confirmatorio | 2026-12-11 | C | penaltis | 2018/19–2025/26 | 148 con veteranos, 80 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0557 | de -0,0906 a +0,1849 | 0,4183 | 1,0000 | — | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis-sin_completadas | sin_completadas | confirmatorio | 2026-12-11 | C | penaltis | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0520 | de -0,0570 a +0,1485 | 0,4080 | 1,0000 | — | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis-con_estadisticas | con_estadisticas | confirmatorio | 2026-12-11 | C | penaltis | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0540 | de -0,0524 a +0,1489 | 0,3936 | 1,0000 | — | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis-con_tiros | con_tiros | confirmatorio | 2026-12-11 | C | penaltis | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0668 | de -0,0498 a +0,1678 | 0,2739 | 1,0000 | — | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis-sin_club | sin_club | confirmatorio | 2026-12-11 | C | penaltis | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0515 | de -0,0577 a +0,1481 | 0,4139 | 1,0000 | — | no se rechaza | se mantiene | afd7120 | no |
| C-expulsiones-sin_recambio | sin_recambio | confirmatorio | 2026-12-11 | C | expulsiones | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,1084 | de -0,2363 a -0,0004 | 0,0581 | 0,3486 | — | no se rechaza | se mantiene | afd7120 | no |
| C-expulsiones-sin_publico | sin_publico | confirmatorio | 2026-12-11 | C | expulsiones | 2018/19–2025/26 | 148 con veteranos, 80 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,1101 | de -0,2730 a +0,0119 | 0,0790 | 0,4740 | — | no se rechaza | se mantiene | afd7120 | no |
| C-expulsiones-con_tiros | con_tiros | confirmatorio | 2026-12-11 | C | expulsiones | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,0740 | de -0,2030 a +0,0342 | 0,1391 | 0,8345 | — | no se rechaza | se mantiene | afd7120 | no |
| C-expulsiones-sin_club | sin_club | confirmatorio | 2026-12-11 | C | expulsiones | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,1087 | de -0,2367 a -0,0006 | 0,0569 | 0,3408 | — | no se rechaza | se mantiene | afd7120 | no |
| A-amarillas_por_falta-sin_publico | sin_publico | secundario | 2026-12-11 | A | amarillas por falta | 2005/06–2017/18 | 494 partidos en 13 temporadas | 107 club-temporadas de 17 clubes; banda 0,7 | -0,0944 | de -0,2265 a +0,0303 | 0,3987 (optimista; decide el de clubes) | 0,7222 | 12 de 18; p por clubes 0,7222 | no se rechaza | se mantiene | afd7120 | no |
| A-faltas-sin_publico | sin_publico | secundario | 2026-12-11 | A | faltas | 2005/06–2017/18 | 494 partidos en 13 temporadas | 107 club-temporadas de 17 clubes; banda 0,7 | +2,5673 | de +2,0244 a +3,0754 | 0,0001 (optimista; decide el de clubes) | 0,3786 | 1 de 18; p por clubes 0,0556 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis_por_tiro-sin_recambio | sin_recambio | secundario | 2026-12-11 | A | penaltis por tiro | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,8 | +0,0275 | de -0,0227 a +0,0927 | 0,1202 | 0,2704 | 2 de 18; p por clubes 0,1667 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis_por_tiro-sin_publico | sin_publico | secundario | 2026-12-11 | A | penaltis por tiro | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 18 clubes; banda 0,8 | +0,0267 | de -0,0234 a +0,0920 | 0,1339 | 0,3786 | 2 de 19; p por clubes 0,2632 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis_por_tiro-sin_completadas | sin_completadas | secundario | 2026-12-11 | A | penaltis por tiro | 2006/07–2017/18 | 456 partidos en 12 temporadas | 107 club-temporadas de 17 clubes; banda 0,7 | +0,0273 | de -0,0228 a +0,0926 | 0,1244 | 0,2763 | 2 de 18; p por clubes 0,1667 | no se rechaza | se mantiene | afd7120 | no |
| A-penaltis_por_tiro-con_estadisticas | con_estadisticas | secundario | 2026-12-11 | A | penaltis por tiro | 2006/07–2017/18 | 456 partidos en 12 temporadas | 109 club-temporadas de 17 clubes; banda 0,7 | +0,0271 | de -0,0230 a +0,0924 | 0,1232 | 0,2763 | 2 de 18; p por clubes 0,1667 | no se rechaza | se mantiene | afd7120 | no |
| B-amarillas_por_falta-sin_publico | sin_publico | secundario | 2026-12-11 | B | amarillas por falta | 2018/19–2025/26 | 228 partidos en 6 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | -0,2578 | de -0,4272 a -0,0731 | 0,0871 (optimista; decide el de clubes) | 0,4205 | 17 de 19; p por clubes 0,2632 | no se rechaza | se mantiene | afd7120 | no |
| B-faltas-sin_publico | sin_publico | secundario | 2026-12-11 | B | faltas | 2018/19–2025/26 | 228 partidos en 6 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | +0,7742 | de -0,1735 a +1,6986 | 0,2685 (optimista; decide el de clubes) | 0,4205 | 2 de 19; p por clubes 0,3684 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis_por_tiro-sin_recambio | sin_recambio | secundario | 2026-12-11 | B | penaltis por tiro | 2018/19–2025/26 | 266 partidos en 7 temporadas | 112 club-temporadas de 18 clubes; banda 0,6 | -0,0470 | de -0,0869 a -0,0113 | 0,0781 | 0,2343 | 19 de 19; p por clubes 0,0526 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis_por_tiro-sin_publico | sin_publico | secundario | 2026-12-11 | B | penaltis por tiro | 2018/19–2025/26 | 228 partidos en 6 temporadas | 113 club-temporadas de 19 clubes; banda 0,6 | -0,0404 | de -0,0868 a -0,0048 | 0,1683 | 0,3786 | 17 de 20; p por clubes 0,2500 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis_por_tiro-sin_completadas | sin_completadas | secundario | 2026-12-11 | B | penaltis por tiro | 2018/19–2025/26 | 304 partidos en 8 temporadas | 101 club-temporadas de 18 clubes; banda 0,5 | -0,0490 | de -0,0843 a -0,0170 | 0,0496 | 0,1667 | 19 de 19; p por clubes 0,0526 | no se rechaza | se mantiene | afd7120 | no |
| B-penaltis_por_tiro-con_estadisticas | con_estadisticas | secundario | 2026-12-11 | B | penaltis por tiro | 2018/19–2025/26 | 304 partidos en 8 temporadas | 104 club-temporadas de 18 clubes; banda 0,5 | -0,0494 | de -0,0845 a -0,0177 | 0,0454 | 0,1667 | 19 de 19; p por clubes 0,0526 | no se rechaza | se mantiene | afd7120 | no |
| C-amarillas_por_falta-sin_publico | sin_publico | secundario | 2026-12-11 | C | amarillas por falta | 2018/19–2025/26 | 148 con veteranos, 80 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,4214 | de -0,5961 a -0,1877 | 0,0848 | 0,3786 | — | no se rechaza | se mantiene | afd7120 | no |
| C-faltas-sin_publico | sin_publico | secundario | 2026-12-11 | C | faltas | 2018/19–2025/26 | 148 con veteranos, 80 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,6446 | de -1,4442 a +0,3092 | 0,3323 | 0,4205 | — | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis_por_tiro-sin_recambio | sin_recambio | secundario | 2026-12-11 | C | penaltis por tiro | 2018/19–2025/26 | 187 con veteranos, 79 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,0508 | de -0,1316 a +0,0340 | 0,3461 | 0,4449 | — | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis_por_tiro-sin_publico | sin_publico | secundario | 2026-12-11 | C | penaltis por tiro | 2018/19–2025/26 | 148 con veteranos, 80 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0484 | de -0,0694 a +0,1655 | 0,3738 | 0,4205 | — | no se rechaza | cambia | afd7120 | no |
| C-penaltis_por_tiro-sin_completadas | sin_completadas | secundario | 2026-12-11 | C | penaltis por tiro | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | -0,0003 | de -0,1114 a +0,1127 | 0,9947 | 0,9947 | — | no se rechaza | se mantiene | afd7120 | no |
| C-penaltis_por_tiro-con_estadisticas | con_estadisticas | secundario | 2026-12-11 | C | penaltis por tiro | 2018/19–2025/26 | 205 con veteranos, 99 con nuevos, 0 sin árbitro | permutaciones dentro de cada temporada | +0,0082 | de -0,0969 a +0,1146 | 0,8691 | 0,8691 | — | no se rechaza | cambia | afd7120 | no |
| europa-A-penaltis-sin_recambio | sin_recambio | secundario, control europeo | 2026-12-11 | A (control europeo) | penaltis | 2006/07–2017/18 | 456 de liga en 12 temporadas y 135 europeos | 35 clubes | -0,0098 | de -0,1080 a +0,0936 | 0,7500 | 0,7647 | 24 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-penaltis-sin_publico | sin_publico | secundario, control europeo | 2026-12-11 | A (control europeo) | penaltis | 2006/07–2017/18 | 456 de liga en 12 temporadas y 135 europeos | 35 clubes | -0,0120 | de -0,1103 a +0,0916 | 0,6944 | 0,6944 | 24 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-penaltis-sin_completadas | sin_completadas | secundario, control europeo | 2026-12-11 | A (control europeo) | penaltis | 2006/07–2017/18 | 456 de liga en 12 temporadas y 135 europeos | 35 clubes | -0,0121 | de -0,1104 a +0,0915 | 0,7222 | 0,7353 | 24 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-penaltis-con_estadisticas | con_estadisticas | secundario, control europeo | 2026-12-11 | A (control europeo) | penaltis | 2006/07–2017/18 | 456 de liga en 12 temporadas y 135 europeos | 35 clubes | -0,0116 | de -0,1099 a +0,0919 | 0,7222 | 0,7647 | 24 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-penaltis-sin_elo | sin_elo | secundario, control europeo | 2026-12-11 | A (control europeo) | penaltis | 2006/07–2017/18 | 456 de liga en 12 temporadas y 135 europeos | 35 clubes | -0,0836 | de -0,1836 a +0,0151 | 0,1389 | 0,2315 | 33 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-penaltis-solo_grupos | solo_grupos | secundario, control europeo | 2026-12-11 | A (control europeo) | penaltis | 2006/07–2017/18 | 456 de liga en 12 temporadas y 72 europeos | 35 clubes | -0,0073 | de -0,1072 a +0,0939 | 0,9167 | 0,9167 | 19 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-expulsiones-sin_recambio | sin_recambio | secundario, control europeo | 2026-12-11 | A (control europeo) | expulsiones | 2005/06–2017/18 | 494 de liga en 13 temporadas y 138 europeos | 35 clubes | -0,0424 | de -0,1227 a +0,0334 | 0,2500 | 0,4167 | 32 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-expulsiones-sin_publico | sin_publico | secundario, control europeo | 2026-12-11 | A (control europeo) | expulsiones | 2005/06–2017/18 | 494 de liga en 13 temporadas y 138 europeos | 35 clubes | -0,0432 | de -0,1237 a +0,0327 | 0,2500 | 0,4286 | 32 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-expulsiones-sin_elo | sin_elo | secundario, control europeo | 2026-12-11 | A (control europeo) | expulsiones | 2005/06–2017/18 | 494 de liga en 13 temporadas y 138 europeos | 35 clubes | -0,0659 | de -0,1464 a +0,0092 | 0,2222 | 0,2778 | 32 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-expulsiones-solo_grupos | solo_grupos | secundario, control europeo | 2026-12-11 | A (control europeo) | expulsiones | 2005/06–2017/18 | 494 de liga en 13 temporadas y 72 europeos | 35 clubes | -0,0227 | de -0,1165 a +0,0688 | 0,6944 | 0,8681 | 26 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-A-amarillas_por_falta-sin_publico | sin_publico | secundario, control europeo | 2026-12-11 | A (control europeo) | amarillas por falta | 2013/14–2017/18 | 190 de liga en 5 temporadas y 43 europeos | 8 clubes | -0,0799 | de -0,4904 a +0,5116 | — | — | 4 de 9 | descriptivo | se mantiene | afd7120 | no |
| europa-A-amarillas_por_falta-sin_elo | sin_elo | secundario, control europeo | 2026-12-11 | A (control europeo) | amarillas por falta | 2013/14–2017/18 | 190 de liga en 5 temporadas y 43 europeos | 8 clubes | -0,3416 | de -0,7440 a +0,2436 | — | — | 5 de 9 | descriptivo | se mantiene | afd7120 | no |
| europa-A-amarillas_por_falta-solo_grupos | solo_grupos | secundario, control europeo | 2026-12-11 | A (control europeo) | amarillas por falta | 2013/14–2017/18 | 190 de liga en 5 temporadas y 24 europeos | 8 clubes | -0,1731 | de -0,7230 a +0,4687 | — | — | 4 de 9 | descriptivo | se mantiene | afd7120 | no |
| europa-A-amarillas_por_falta-misma_fuente | misma_fuente | secundario, control europeo | 2026-12-11 | A (control europeo) | amarillas por falta | 2013/14–2017/18 | 114 de liga en 3 temporadas y 33 europeos | 5 clubes | -0,1295 | de -0,5547 a +0,5891 | — | — | 4 de 6 | descriptivo | se mantiene | afd7120 | no |
| europa-B-penaltis-sin_recambio | sin_recambio | secundario, control europeo | 2026-12-11 | B (control europeo) | penaltis | 2018/19–2025/26 | 266 de liga en 7 temporadas y 71 europeos | 33 clubes | +0,0112 | de -0,1165 a +0,1298 | 0,7647 | 0,7647 | 11 de 34 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-penaltis-sin_publico | sin_publico | secundario, control europeo | 2026-12-11 | B (control europeo) | penaltis | 2018/19–2025/26 | 228 de liga en 6 temporadas y 54 europeos | 31 clubes | +0,0472 | de -0,0845 a +0,1736 | 0,6875 | 0,6944 | 11 de 32 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-penaltis-sin_completadas | sin_completadas | secundario, control europeo | 2026-12-11 | B (control europeo) | penaltis | 2018/19–2025/26 | 304 de liga en 8 temporadas y 71 europeos | 33 clubes | +0,0155 | de -0,1131 a +0,1358 | 0,7353 | 0,7353 | 11 de 34 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-penaltis-con_estadisticas | con_estadisticas | secundario, control europeo | 2026-12-11 | B (control europeo) | penaltis | 2018/19–2025/26 | 304 de liga en 8 temporadas y 71 europeos | 33 clubes | +0,0146 | de -0,1125 a +0,1327 | 0,7647 | 0,7647 | 11 de 34 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-penaltis-sin_elo | sin_elo | secundario, control europeo | 2026-12-11 | B (control europeo) | penaltis | 2018/19–2025/26 | 304 de liga en 8 temporadas y 71 europeos | 33 clubes | -0,0783 | de -0,2121 a +0,0459 | 0,3529 | 0,3529 | 24 de 34 | no se rechaza | cambia | afd7120 | no |
| europa-B-penaltis-solo_grupos | solo_grupos | secundario, control europeo | 2026-12-11 | B (control europeo) | penaltis | 2018/19–2025/26 | 304 de liga en 8 temporadas y 44 europeos | 33 clubes | +0,0940 | de -0,0100 a +0,1936 | 0,2353 | 0,3922 | 1 de 34 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-expulsiones-sin_recambio | sin_recambio | secundario, control europeo | 2026-12-11 | B (control europeo) | expulsiones | 2018/19–2025/26 | 304 de liga en 8 temporadas y 85 europeos | 35 clubes | +0,1268 | de +0,0265 a +0,2229 | 0,0278 | 0,1389 | 1 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-expulsiones-sin_publico | sin_publico | secundario, control europeo | 2026-12-11 | B (control europeo) | expulsiones | 2018/19–2025/26 | 228 de liga en 6 temporadas y 68 europeos | 34 clubes | +0,1399 | de +0,0189 a +0,2567 | 0,0286 | 0,1429 | 1 de 35 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-expulsiones-sin_elo | sin_elo | secundario, control europeo | 2026-12-11 | B (control europeo) | expulsiones | 2018/19–2025/26 | 304 de liga en 8 temporadas y 85 europeos | 35 clubes | +0,1063 | de +0,0035 a +0,2034 | 0,0833 | 0,2083 | 1 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-expulsiones-solo_grupos | solo_grupos | secundario, control europeo | 2026-12-11 | B (control europeo) | expulsiones | 2018/19–2025/26 | 304 de liga en 8 temporadas y 52 europeos | 35 clubes | +0,1159 | de +0,0439 a +0,1921 | 0,1111 | 0,2778 | 1 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-amarillas_por_falta-sin_publico | sin_publico | secundario, control europeo | 2026-12-11 | B (control europeo) | amarillas por falta | 2018/19–2025/26 | 228 de liga en 6 temporadas y 68 europeos | 34 clubes | -0,2589 | de -0,9085 a +0,4593 | 0,2571 | 0,4286 | 30 de 35 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-amarillas_por_falta-sin_elo | sin_elo | secundario, control europeo | 2026-12-11 | B (control europeo) | amarillas por falta | 2018/19–2025/26 | 304 de liga en 8 temporadas y 85 europeos | 35 clubes | -0,6035 | de -1,1665 a +0,0047 | 0,0833 | 0,2083 | 35 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-amarillas_por_falta-solo_grupos | solo_grupos | secundario, control europeo | 2026-12-11 | B (control europeo) | amarillas por falta | 2018/19–2025/26 | 304 de liga en 8 temporadas y 52 europeos | 35 clubes | -0,5782 | de -1,1996 a +0,0897 | 0,1111 | 0,2778 | 34 de 36 | no se rechaza | se mantiene | afd7120 | no |
| europa-B-amarillas_por_falta-misma_fuente | misma_fuente | secundario, control europeo | 2026-12-11 | B (control europeo) | amarillas por falta | 2018/19–2025/26 | 304 de liga en 8 temporadas y 85 europeos | 35 clubes | -0,3609 | de -0,9523 a +0,2527 | 0,1667 | 0,4167 | 32 de 36 | no se rechaza | se mantiene | afd7120 | no |
