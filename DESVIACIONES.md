# Registro de desviaciones

Todo cambio en `PROTOCOLO.md` posterior al sellado se anota aquí antes de aplicarse, con este formato:

```
## Desviación N — AAAA-MM-DD

- **Qué cambia:**
- **Por qué:**
- **Se decidió antes o después de ver resultados:**
- **Huella nueva del protocolo:**
```

Cada desviación añade una línea a `PROTOCOLO.sha256`. Una prueba automática comprueba que ambos ficheros cuadran.

Protocolo v1.0 sellado el 8 de diciembre de 2026.

## Desviación 1 — 2026-12-09

- **Qué cambia:** el protocolo pasa a la versión 1.1. El periodo A empieza en 2005/06 para el saldo de expulsiones y en 2006/07 para el de penaltis, en vez de en 2001/02. Se añade la sección 14, un control con las competiciones europeas, como contraste secundario. La sección 4 nombra las fuentes que la fase 2 dio por aptas y admite completar con un documento primario un partido que falte en la fuente principal, repitiendo sin él todo contraste que lo use. Caen el análisis de sensibilidad con 2000/01 y, mientras no haya fuente autorizada, la especificación con xG. Se actualizan las cifras de lo que puede detectarse.
- **Por qué:** la fase 2 mostró que ninguna fuente autorizada da las expulsiones de La Liga antes de 2005/06 ni los penaltis fallados antes de 2006/07, y que a una temporada de la Premier League le faltaban ocho partidos en la fuente principal. El control europeo se añade porque compara a cada club consigo mismo en una competición cuyos árbitros no dependen del comité de su país.
- **Se decidió antes o después de ver resultados:** antes. No se ha calculado ni mirado ningún resultado por equipo ni por árbitro: solo coberturas y recuentos por liga y temporada. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `0618d783a6e5f6fe54d0fb94c50abab4f671f6d20509e9dc6be8356e328518b0`

## Desviación 2 — 2026-12-09

- **Qué cambia:** el protocolo pasa a la versión 1.2. El control europeo de la sección 14 añade una tercera medida, las amarillas por falta cometida, con su periodo A recortado a 2013/14–2017/18 porque antes no hay faltas en las competiciones europeas. Sus contrastes pasan de cuatro a seis, corregidos entre sí. La sección 5 precisa cómo se modela esa medida, en la liga y en Europa. Se añade un criterio de verosimilitud para las faltas de una temporada y un análisis de robustez con la misma fuente en los dos lados.
- **Por qué:** al comprobar que la fuente europea trae las faltas por equipo y partido, el autor pidió usar en el control europeo la medida secundaria de tarjetas por falta que el protocolo ya tenía para la liga. La definición se precisa porque el estadístico resta dos anomalías y tienen que ser la misma cosa.
- **Se decidió antes o después de ver resultados:** antes. De las faltas y las tarjetas europeas solo se han mirado coberturas y totales por competición y temporada. No se ha calculado ni mirado ningún resultado por equipo ni por árbitro. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `5033e1be73a3b63a7ab2f2fa74186826f9f551ec6fee91b872205caedf920c6c`

## Desviación 3 — 2026-12-09

- **Qué cambia:** el protocolo pasa a la versión 1.3. En la Premier League, el análisis de árbitros de la sección 9 empieza en 2009/10 en lugar de en 2000/01.
- **Por qué:** antes de 2009/10 solo una fuente da el árbitro de la Premier League, y escribe a un mismo árbitro de varias formas. Los nombres de dos fuentes se casan por los partidos que dirigieron, nunca por su parecido, y para esos años no hay una segunda fuente con la que hacerlo. Sin eso, los partidos de un mismo árbitro quedarían repartidos entre varios.
- **Se decidió antes o después de ver resultados:** antes. Solo se ha contado cuántos nombres de árbitro casan entre fuentes, por liga. No se ha calculado ni mirado ninguna medida por árbitro ni por equipo. El trabajo no se había anunciado.
- **Huella nueva del protocolo:** `ecae48aa696f04825f4137110e3e9893ee57dd3e3c9a203312bd4126f564cdfd`
