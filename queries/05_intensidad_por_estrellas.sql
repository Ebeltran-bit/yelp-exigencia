-- 05. Subpregunta 3: ¿qué marcas de intensidad e intención de volver acompañan a cada nivel?
SELECT stars,
       count(*) AS n,
       round(100 * avg(tiene_exclamacion), 1) AS pct_con_exclamacion,
       round(100 * sum(n_exclamaciones) / sum(n_words), 2) AS exclamaciones_por_100_palabras,
       round(100 * avg(tiene_mayusculas), 1) AS pct_con_palabra_mayusculas,
       CAST(sum(no_volvera) AS BIGINT) AS n_no_volvera,
       round(100 * avg(no_volvera), 2) AS pct_no_volvera,
       CAST(sum(volvera) AS BIGINT) AS n_volvera,
       round(100 * avg(volvera), 2) AS pct_volvera
FROM review_features
GROUP BY stars
ORDER BY stars;
