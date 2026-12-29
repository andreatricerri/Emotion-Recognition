-- title: The best network beats Random Forest on every emotion except fear
-- chart: grouped | emotion | random_forest_pct, best_cnn_pct
-- Question: which emotions does each approach recognise?
SELECT
    actual AS emotion,
    MAX(pct_of_actual) FILTER (WHERE model = 'Random Forest') AS random_forest_pct,
    MAX(pct_of_actual) FILTER (WHERE model = 'CNN 7') AS best_cnn_pct
FROM confusion_matrices
WHERE actual = predicted
GROUP BY actual
ORDER BY best_cnn_pct DESC;
