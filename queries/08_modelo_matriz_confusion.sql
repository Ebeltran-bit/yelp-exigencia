-- 08. Subpregunta 5 (I): matriz de confusión estrellas reales x estrellas predichas por el modelo
-- nlptown/bert-base-multilingual-uncased-sentiment sobre la muestra de 07 (n = 2.000).
-- Lee results/model_predictions.csv, generado por scripts/classify_sample.py.
SELECT stars AS estrellas_reales,
       count(*) AS n,
       count(*) FILTER (WHERE pred_stars = 1) AS pred_1,
       count(*) FILTER (WHERE pred_stars = 2) AS pred_2,
       count(*) FILTER (WHERE pred_stars = 3) AS pred_3,
       count(*) FILTER (WHERE pred_stars = 4) AS pred_4,
       count(*) FILTER (WHERE pred_stars = 5) AS pred_5
FROM read_csv('results/model_predictions.csv')
GROUP BY stars
ORDER BY stars;
