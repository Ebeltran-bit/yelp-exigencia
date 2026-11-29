-- 04. Control de la subpregunta 2: las reseñas de 1 estrella son más largas y por eso mencionan
-- más de todo. Se repite el % por tramos fijos de longitud: solo se compara dentro del mismo tramo.
SELECT CASE WHEN n_words <= 50 THEN '1) 1-50'
            WHEN n_words <= 100 THEN '2) 51-100'
            WHEN n_words <= 200 THEN '3) 101-200'
            ELSE '4) 201+' END AS tramo_palabras,
       stars,
       count(*) AS n,
       round(100 * avg(tema_personal), 1)  AS pct_personal,
       round(100 * avg(tema_espera), 1)    AS pct_espera,
       round(100 * avg(tema_precio), 1)    AS pct_precio,
       round(100 * avg(tema_limpieza), 1)  AS pct_limpieza,
       round(100 * avg(tema_comida), 1)    AS pct_comida,
       round(100 * avg(tema_gerencia), 1)  AS pct_gerencia
FROM review_features
GROUP BY ALL
ORDER BY tramo_palabras, stars;
