-- 03. Subpregunta 2: ¿qué temas se mencionan más en las reseñas exigentes y en las generosas?
-- % de RESEÑAS que mencionan cada tema (no menciones). Léxicos en scripts/features.sql.
SELECT stars,
       count(*) AS n,
       round(100 * avg(tema_personal), 1)  AS pct_personal,
       round(100 * avg(tema_espera), 1)    AS pct_espera,
       round(100 * avg(tema_precio), 1)    AS pct_precio,
       round(100 * avg(tema_limpieza), 1)  AS pct_limpieza,
       round(100 * avg(tema_comida), 1)    AS pct_comida,
       round(100 * avg(tema_gerencia), 1)  AS pct_gerencia
FROM review_features
GROUP BY stars
ORDER BY stars;
