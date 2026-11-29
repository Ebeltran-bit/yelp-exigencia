-- 06. Subpregunta 4: ¿las reseñas de 3 estrellas se parecen más a las exigentes (1-2) o a las generosas (4-5)?
-- posicion = (tres - exigentes) / (generosas - exigentes): 0 = como las exigentes, 1 = como las generosas.
-- Si la diferencia entre exigentes y generosas es menor de 2 puntos, la posición no es interpretable.
WITH grupos AS (
    SELECT CASE WHEN stars <= 2 THEN 'exigentes' WHEN stars = 3 THEN 'tres' ELSE 'generosas' END AS grupo,
           count(*) AS n,
           100 * avg(tema_personal) AS personal, 100 * avg(tema_espera) AS espera,
           100 * avg(tema_precio) AS precio, 100 * avg(tema_limpieza) AS limpieza,
           100 * avg(tema_comida) AS comida, 100 * avg(tema_gerencia) AS gerencia,
           100 * avg(tiene_exclamacion) AS exclamacion, 100 * avg(tiene_mayusculas) AS mayusculas,
           100 * avg(no_volvera) AS no_volvera, 100 * avg(volvera) AS volvera,
           CAST(median(n_words) AS DOUBLE) AS mediana_palabras
    FROM review_features
    GROUP BY grupo
),
largo AS (
    UNPIVOT grupos ON personal, espera, precio, limpieza, comida, gerencia, exclamacion,
                      mayusculas, no_volvera, volvera, mediana_palabras
    INTO NAME indicador VALUE valor
),
ancho AS (
    SELECT indicador,
           max(valor) FILTER (WHERE grupo = 'exigentes') AS exigentes,
           max(valor) FILTER (WHERE grupo = 'tres') AS tres,
           max(valor) FILTER (WHERE grupo = 'generosas') AS generosas,
           max(n) FILTER (WHERE grupo = 'exigentes') AS n_exigentes,
           max(n) FILTER (WHERE grupo = 'tres') AS n_tres,
           max(n) FILTER (WHERE grupo = 'generosas') AS n_generosas
    FROM largo GROUP BY indicador
)
SELECT indicador, n_exigentes, n_tres, n_generosas,
       round(exigentes, 1) AS exigentes, round(tres, 1) AS tres, round(generosas, 1) AS generosas,
       CASE WHEN abs(generosas - exigentes) < 2 THEN NULL
            ELSE round((tres - exigentes) / (generosas - exigentes), 2) END AS posicion,
       CASE WHEN abs(generosas - exigentes) < 2 THEN 'no interpretable (diferencia < 2)'
            WHEN (tres - exigentes) / (generosas - exigentes) < 0 THEN 'fuera del rango: más allá de las exigentes'
            WHEN (tres - exigentes) / (generosas - exigentes) > 1 THEN 'fuera del rango: más allá de las generosas'
            WHEN (tres - exigentes) / (generosas - exigentes) < 0.4 THEN 'como las exigentes'
            WHEN (tres - exigentes) / (generosas - exigentes) > 0.6 THEN 'como las generosas'
            ELSE 'a medio camino' END AS lectura
FROM ancho
ORDER BY indicador;
