# Resultados exploratorios: árbitros

Exploratorio. El análisis de árbitros es exploratorio por protocolo (sección 9): ningún resultado de esta tabla se presenta como confirmación. Los contrastes confirmatorios están en `RESULTADOS.md`. Los árbitros van con seudónimo, y el seudónimo no impide identificarlos: este texto está escrito como si llevara su nombre. La fórmula es «desviación estadística en los partidos que dirigió» y no indica causa ni intención.

Escrito por `exploratorio/008-arbitros/ejecucion.py` el 2026-12-15, con el commit 5f1aee0. Las tablas completas están en `exploratorio/008-arbitros/`.

## Resumen

### Lo que no respalda la sospecha que motiva el trabajo

- Test colectivo de La Liga, penaltis: no se rechaza (p corregida 0,9964).
- Test colectivo de La Liga, expulsiones: no se rechaza (p corregida 0,9964).
- Test colectivo de La Liga, amarillas por falta: no se rechaza (p corregida 0,4385).
- Parejas, penaltis: 23 parejas del FC Barcelona, 23 sin destacar.
- Parejas, expulsiones: 23 parejas del FC Barcelona, 23 sin destacar.
- Parejas, amarillas por falta: 23 parejas del FC Barcelona, 23 sin destacar.

### Lo que la respaldaría

Ninguna.

### Lo demás, en cualquier sentido y con cualquier club

- Test colectivo de Bundesliga, amarillas por falta: se rechaza (p corregida 0,0030).
- Test colectivo de Premier League, penaltis: no se rechaza (p corregida 0,9964).
- Test colectivo de Premier League, expulsiones: no se rechaza (p corregida 0,9964).
- Test colectivo de Premier League, amarillas por falta: no se rechaza (p corregida 0,9964).
- Test colectivo de Bundesliga, penaltis: no se rechaza (p corregida 0,9964).
- Test colectivo de Bundesliga, expulsiones: no se rechaza (p corregida 0,7682).
- Test colectivo de Serie A, penaltis: no se rechaza (p corregida 0,9964).
- Test colectivo de Serie A, expulsiones: no se rechaza (p corregida 0,7682).
- Test colectivo de Serie A, amarillas por falta: no se rechaza (p corregida 0,9964).
- Test colectivo de Ligue 1, penaltis: no se rechaza (p corregida 0,7682).
- Test colectivo de Ligue 1, expulsiones: no se rechaza (p corregida 0,9964).
- Test colectivo de Ligue 1, amarillas por falta: no se rechaza (p corregida 0,3787).

### Lo que no se puede concluir

- Que un test colectivo no se rechace o que una pareja no se destaque no indica que el trato sea normal: el efecto detectable de cada uno va en su lectura.

## Test colectivo

- **Cobertura.** Entran 33.993 partidos con árbitro de las cinco ligas; 3.730 quedan fuera por no tenerlo. En la Premier League, desde 2009/10. Es el árbitro de campo: no hay fuente del árbitro de VAR. Falta el árbitro en más del 2 % de los partidos de estas temporadas, que entran solo con los que lo tienen: La Liga, 2005/06, 2006/07, 2007/08, 2009/10 y 2011/12; Bundesliga, 2000/01, 2001/02, 2003/04 y 2004/05; Serie A, 2009/10; Ligue 1, 2005/06, 2006/07, 2007/08 y 2008/09.
- **Asignación de los árbitros.** Con lo que el modelo espera de cada partido, que no depende del árbitro, el test colectivo da 0,0001 como valor p más bajo entre ligas y medidas: a unos árbitros les tocan con un mismo equipo partidos de otra clase que a otros, y un colectivo que rechace puede deberse a eso.
- **Nivel.** Sin ningún efecto, el test colectivo rechazó entre 0,0350 y 0,0850 de las veces en la simulación, según la liga y la medida, y una pareja sin efecto quedó por debajo de 0,05 sin corregir entre 0,0467 y 0,0537 de las veces.

| Liga | Medida | Periodo | Partidos | Parejas | Árbitros | Efecto | p | p corregida | Veredicto |
|---|---|---|---|---|---|---|---|---|---|
| La Liga | penaltis | 2006/07–2025/26 | 6.604 | 932 | 68 | 0,936 | 0,8884 | 0,9964 | no se rechaza |
| La Liga | expulsiones | 2005/06–2025/26 | 6.654 | 933 | 68 | 1,002 | 0,4776 | 0,9964 | no se rechaza |
| La Liga | amarillas por falta | 2005/06–2025/26 | 6.652 | 933 | 68 | 1,068 | 0,0877 | 0,4385 | no se rechaza |
| Premier League | penaltis | 2009/10–2025/26 | 6.460 | 827 | 51 | 0,970 | 0,6902 | 0,9964 | no se rechaza |
| Premier League | expulsiones | 2009/10–2025/26 | 6.460 | 827 | 51 | 0,868 | 0,9893 | 0,9964 | no se rechaza |
| Premier League | amarillas por falta | 2009/10–2025/26 | 6.458 | 827 | 51 | 0,900 | 0,9707 | 0,9964 | no se rechaza |
| Bundesliga | penaltis | 2005/06–2025/26 | 6.422 | 802 | 54 | 0,951 | 0,7877 | 0,9964 | no se rechaza |
| Bundesliga | expulsiones | 2005/06–2025/26 | 6.422 | 802 | 54 | 1,031 | 0,3037 | 0,7682 | no se rechaza |
| Bundesliga | amarillas por falta | 2005/06–2025/26 | 6.422 | 802 | 54 | 1,203 | 0,0002 | 0,0030 | se rechaza |
| Serie A | penaltis | 2006/07–2025/26 | 7.581 | 1.033 | 134 | 0,934 | 0,9122 | 0,9964 | no se rechaza |
| Serie A | expulsiones | 2005/06–2025/26 | 7.961 | 1.086 | 143 | 1,040 | 0,2129 | 0,7682 | no se rechaza |
| Serie A | amarillas por falta | 2006/07–2025/26 | 7.580 | 1.033 | 134 | 0,991 | 0,5641 | 0,9964 | no se rechaza |
| Ligue 1 | penaltis | 2009/10–2025/26 | 6.134 | 932 | 71 | 1,025 | 0,3073 | 0,7682 | no se rechaza |
| Ligue 1 | expulsiones | 2007/08–2025/26 | 6.496 | 981 | 76 | 0,867 | 0,9964 | 0,9964 | no se rechaza |
| Ligue 1 | amarillas por falta | 2007/08–2025/26 | 6.492 | 981 | 76 | 1,082 | 0,0505 | 0,3787 | no se rechaza |

- La Liga, penaltis: No se rechaza: los datos de La Liga son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 3,25 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- La Liga, expulsiones: No se rechaza: los datos de La Liga son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 3,25 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- La Liga, amarillas por falta: No se rechaza: los datos de La Liga son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las amarillas por falta del rival se multipliquen por 4,75 o más en una sola pareja, o por 1,5 o más en el 10 % de las parejas.
- Premier League, penaltis: No se rechaza: los datos de Premier League son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 3,25 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Premier League, expulsiones: No se rechaza: los datos de Premier League son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 4,25 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Premier League, amarillas por falta: No se rechaza: los datos de Premier League son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las amarillas por falta del rival se multipliquen por 5 o más en una sola pareja, o por 1,75 o más en el 10 % de las parejas.
- Bundesliga, penaltis: No se rechaza: los datos de Bundesliga son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 3,5 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Bundesliga, expulsiones: No se rechaza: los datos de Bundesliga son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 4,5 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Bundesliga, amarillas por falta: Se rechaza: en Bundesliga, el trato a un mismo equipo varía entre árbitros más de lo que produce el azar. No dice qué árbitros ni qué equipos, ni indica causa ni intención: puede deberse también a cómo se asignan los árbitros a los partidos o a lo que el modelo no recoge.
- Serie A, penaltis: No se rechaza: los datos de Serie A son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 3 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Serie A, expulsiones: No se rechaza: los datos de Serie A son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 3,25 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Serie A, amarillas por falta: No se rechaza: los datos de Serie A son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las amarillas por falta del rival se multipliquen por 1,5 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Ligue 1, penaltis: No se rechaza: los datos de Ligue 1 son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que los penaltis a favor se multipliquen por 3,25 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Ligue 1, expulsiones: No se rechaza: los datos de Ligue 1 son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las expulsiones del rival se multipliquen por 3,5 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.
- Ligue 1, amarillas por falta: No se rechaza: los datos de Ligue 1 son compatibles con que el trato a un mismo equipo no varíe entre árbitros más de lo que produce el azar, y también con una variación menor que la detectable. Efecto detectable 8 de cada 10 veces: que las amarillas por falta del rival se multipliquen por 1,75 o más en el 10 % de las parejas, y con una sola pareja, ni multiplicándose por 5.

## Parejas

- **Contracción.** El efecto de cada pareja se acerca a cero tanto más cuanto menos partidos tiene. El valor p y la réplica se calculan sin contraer. En La Liga (penaltis), La Liga (amarillas por falta), Premier League (penaltis), Premier League (expulsiones), Premier League (amarillas por falta), Bundesliga (penaltis), Bundesliga (expulsiones), Bundesliga (amarillas por falta), Serie A (penaltis), Serie A (expulsiones), Serie A (amarillas por falta), Ligue 1 (penaltis), Ligue 1 (expulsiones) y Ligue 1 (amarillas por falta), la variación entre parejas no supera la del azar y todos los efectos contraídos son cero.
- **Lo ya visto.** El autor no conocía ninguna cifra sobre árbitros concretos antes de ver este resultado (sección 9 de `docs/hechos-verificados.md`). La hipótesis C y `RESULTADOS.md` ya estaban vistos.

- Penaltis: Ninguna pareja supera la corrección y la réplica. No indica que el trato de cada pareja sea normal: con 10 a 14 partidos solo se vería que los penaltis a favor se multiplican por 8,75 a 9,5, según la liga, y en alguna liga ni eso o más, y que bajen no se vería. En contra del equipo, solo se vería que los penaltis en contra se multiplican por 8,5 a 9,75, según la liga o más.
- Expulsiones: Ninguna pareja supera la corrección y la réplica. No indica que el trato de cada pareja sea normal: con 10 a 14 partidos solo se vería que las expulsiones del rival se multiplican por 9,5 a 10, según la liga, y en alguna liga ni eso o más, y que bajen no se vería. En contra del equipo, solo se vería que las expulsiones propias se multiplican por 9,25 a 10, según la liga, y en alguna liga ni eso o más.
- Amarillas por falta: Ninguna pareja supera la corrección y la réplica. No indica que el trato de cada pareja sea normal: con 10 a 14 partidos solo se vería que las amarillas por falta del rival se multiplican por 2,75 a 3,5, según la liga o más, y que bajen no se vería. En contra del equipo, solo se vería que las amarillas por falta propias se multiplican por 2,75 a 3,25, según la liga o más.

Las demás parejas, destacadas o no, están en `parejas.csv`. Que una pareja no se destaque no indica que su trato sea normal.

## Robustez

| Liga | Medida | Repetición | Efecto | p | p corregida | Veredicto | Robustez |
|---|---|---|---|---|---|---|---|
| La Liga | penaltis | con_estadisticas | 0,930 | 0,9103 | 0,9964 | no se rechaza | se mantiene |
| La Liga | penaltis | con_tiros | 0,944 | 0,8543 | 0,9886 | no se rechaza | se mantiene |
| La Liga | penaltis | sin_completadas | 0,936 | 0,8877 | 0,9964 | no se rechaza | se mantiene |
| La Liga | penaltis | sin_publico | 0,958 | 0,7860 | 0,9955 | no se rechaza | se mantiene |
| La Liga | penaltis | sin_recambio | 0,958 | 0,7781 | 0,9964 | no se rechaza | se mantiene |
| La Liga | expulsiones | con_tiros | 0,988 | 0,5723 | 0,9886 | no se rechaza | se mantiene |
| La Liga | expulsiones | sin_publico | 0,994 | 0,5330 | 0,9955 | no se rechaza | se mantiene |
| La Liga | expulsiones | sin_recambio | 1,002 | 0,4781 | 0,9402 | no se rechaza | se mantiene |
| La Liga | amarillas por falta | sin_publico | 1,056 | 0,1282 | 0,6409 | no se rechaza | se mantiene |
| Premier League | penaltis | con_estadisticas | 0,970 | 0,6901 | 0,9964 | no se rechaza | se mantiene |
| Premier League | penaltis | con_tiros | 0,975 | 0,6598 | 0,9886 | no se rechaza | se mantiene |
| Premier League | penaltis | sin_completadas | 0,977 | 0,6463 | 0,9964 | no se rechaza | se mantiene |
| Premier League | penaltis | sin_publico | 0,972 | 0,6678 | 0,9955 | no se rechaza | se mantiene |
| Premier League | penaltis | sin_recambio | 0,990 | 0,5581 | 0,9402 | no se rechaza | se mantiene |
| Premier League | expulsiones | con_tiros | 0,883 | 0,9788 | 0,9886 | no se rechaza | se mantiene |
| Premier League | expulsiones | sin_publico | 0,839 | 0,9982 | 0,9982 | no se rechaza | se mantiene |
| Premier League | expulsiones | sin_recambio | 0,875 | 0,9805 | 0,9964 | no se rechaza | se mantiene |
| Premier League | amarillas por falta | sin_publico | 0,928 | 0,9123 | 0,9982 | no se rechaza | se mantiene |
| Bundesliga | penaltis | con_estadisticas | 0,951 | 0,7875 | 0,9964 | no se rechaza | se mantiene |
| Bundesliga | penaltis | con_tiros | 0,951 | 0,7877 | 0,9886 | no se rechaza | se mantiene |
| Bundesliga | penaltis | sin_completadas | 0,951 | 0,7872 | 0,9964 | no se rechaza | se mantiene |
| Bundesliga | penaltis | sin_publico | 0,982 | 0,6160 | 0,9955 | no se rechaza | se mantiene |
| Bundesliga | penaltis | sin_recambio | 0,965 | 0,7158 | 0,9964 | no se rechaza | se mantiene |
| Bundesliga | expulsiones | con_tiros | 1,018 | 0,3786 | 0,9464 | no se rechaza | se mantiene |
| Bundesliga | expulsiones | sin_publico | 0,999 | 0,4916 | 0,9955 | no se rechaza | se mantiene |
| Bundesliga | expulsiones | sin_recambio | 1,031 | 0,3037 | 0,9110 | no se rechaza | se mantiene |
| Bundesliga | amarillas por falta | sin_publico | 1,257 | 0,0001 | 0,0015 | se rechaza | se mantiene |
| Serie A | penaltis | con_estadisticas | 0,934 | 0,9122 | 0,9964 | no se rechaza | se mantiene |
| Serie A | penaltis | con_tiros | 0,934 | 0,9131 | 0,9886 | no se rechaza | se mantiene |
| Serie A | penaltis | sin_completadas | 0,934 | 0,9125 | 0,9964 | no se rechaza | se mantiene |
| Serie A | penaltis | sin_publico | 0,956 | 0,7964 | 0,9955 | no se rechaza | se mantiene |
| Serie A | penaltis | sin_recambio | 0,913 | 0,9590 | 0,9964 | no se rechaza | se mantiene |
| Serie A | expulsiones | con_tiros | 1,036 | 0,2323 | 0,8369 | no se rechaza | se mantiene |
| Serie A | expulsiones | sin_publico | 1,013 | 0,3933 | 0,9955 | no se rechaza | se mantiene |
| Serie A | expulsiones | sin_recambio | 1,041 | 0,2126 | 0,7972 | no se rechaza | se mantiene |
| Serie A | amarillas por falta | sin_publico | 1,024 | 0,3040 | 0,9955 | no se rechaza | se mantiene |
| Ligue 1 | penaltis | con_estadisticas | 1,025 | 0,3074 | 0,7684 | no se rechaza | se mantiene |
| Ligue 1 | penaltis | con_tiros | 1,030 | 0,2790 | 0,8369 | no se rechaza | se mantiene |
| Ligue 1 | penaltis | sin_completadas | 1,025 | 0,3076 | 0,7689 | no se rechaza | se mantiene |
| Ligue 1 | penaltis | sin_publico | 1,005 | 0,4509 | 0,9955 | no se rechaza | se mantiene |
| Ligue 1 | penaltis | sin_recambio | 1,007 | 0,4378 | 0,9402 | no se rechaza | se mantiene |
| Ligue 1 | expulsiones | con_tiros | 0,887 | 0,9886 | 0,9886 | no se rechaza | se mantiene |
| Ligue 1 | expulsiones | sin_publico | 0,875 | 0,9927 | 0,9982 | no se rechaza | se mantiene |
| Ligue 1 | expulsiones | sin_recambio | 0,867 | 0,9964 | 0,9964 | no se rechaza | se mantiene |
| Ligue 1 | amarillas por falta | sin_publico | 1,108 | 0,0160 | 0,1200 | no se rechaza | se mantiene |

No hay parejas destacadas que repetir.
