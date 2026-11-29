-- 11. Precisión de los léxicos según la revisión manual de queries/10 (10 fragmentos por caso).
-- Veredictos escritos a mano en results/revision_manual_veredictos.csv (1 = el indicador acierta).
-- n_en_muestra_actual comprueba que los veredictos corresponden a la muestra vigente:
-- si cambias un léxico en features.sql, cambia la muestra y hay que volver a revisar.
WITH v AS (SELECT caso, row_id, correcto FROM read_csv('results/revision_manual_veredictos.csv')),
     m AS (SELECT caso, row_id FROM read_csv('results/10_revision_manual.csv'))
SELECT v.caso,
       count(*) AS n_revisadas,
       CAST(sum(v.correcto) AS BIGINT) AS n_correctas,
       round(100 * avg(v.correcto), 0) AS pct_correctas,
       count(m.row_id) AS n_en_muestra_actual
FROM v LEFT JOIN m ON v.caso = m.caso AND v.row_id = m.row_id
GROUP BY v.caso
ORDER BY v.caso;
