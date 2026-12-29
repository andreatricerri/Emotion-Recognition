-- title: The emotion in the photo does not explain the rating
-- chart: grouped | emotion | rated_0_pct, rated_10_pct
-- Question: do happy visitors give better scores?
SELECT
    emotion,
    records_clean AS photos,
    ROUND(100.0 * rating_0 / records_clean, 1) AS rated_0_pct,
    ROUND(100.0 * rating_10 / records_clean, 1) AS rated_10_pct
FROM emotions_eda
ORDER BY photos DESC;
