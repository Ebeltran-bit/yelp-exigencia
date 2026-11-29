-- 09. Subpregunta 5 (II): ¿coincide lo que dice el texto (según el modelo) con las estrellas?
-- Acierto exacto, acierto a ±1 estrella y error medio con signo (pred - real) por estrella real.
SELECT CAST(stars AS VARCHAR) AS estrellas_reales,
       count(*) AS n,
       round(100 * avg((pred_stars = stars)::INT), 1) AS pct_exacto,
       round(100 * avg((abs(pred_stars - stars) <= 1)::INT), 1) AS pct_a_1_estrella,
       round(avg(pred_stars - stars), 2) AS sesgo_medio
FROM read_csv('results/model_predictions.csv')
GROUP BY stars
UNION ALL
SELECT 'TOTAL', count(*),
       round(100 * avg((pred_stars = stars)::INT), 1),
       round(100 * avg((abs(pred_stars - stars) <= 1)::INT), 1),
       round(avg(pred_stars - stars), 2)
FROM read_csv('results/model_predictions.csv')
ORDER BY estrellas_reales;
