-- 02. Subpregunta 1: ¿cambia la longitud de la reseña con las estrellas?
-- Mediana y cuartiles de palabras (text_clean). Media solo como referencia: la distribución es asimétrica.
SELECT stars,
       count(*) AS n,
       quantile_cont(n_words, 0.25) AS p25_palabras,
       median(n_words) AS mediana_palabras,
       quantile_cont(n_words, 0.75) AS p75_palabras,
       round(avg(n_words), 1) AS media_palabras
FROM reviews
GROUP BY stars
ORDER BY stars;
