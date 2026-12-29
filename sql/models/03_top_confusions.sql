-- title: Fear is mistaken for sadness more than any other pair
-- chart: barh | confusion | mistaken_pct
-- Question: what are the most common mistakes of the best network?
SELECT
    actual || ' read as ' || predicted AS confusion,
    pct_of_actual AS mistaken_pct
FROM confusion_matrices
WHERE model = 'CNN 7'
  AND actual <> predicted
ORDER BY mistaken_pct DESC
LIMIT 8;
