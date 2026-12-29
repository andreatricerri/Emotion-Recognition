-- title: Networks lead, but one of them learned nothing
-- chart: barh | model | test_accuracy_pct
-- Question: how does each model compare with always answering "happy"?
WITH baseline AS (
    -- 1,774 of the 7,178 test photos are happy
    SELECT 100.0 * 1774 / 7178 AS accuracy_pct
)
SELECT
    RANK() OVER (ORDER BY m.test_accuracy_pct DESC) AS position,
    m.model,
    m.family,
    m.test_accuracy_pct,
    ROUND(m.test_accuracy_pct - b.accuracy_pct, 1) + 0 AS points_over_baseline
FROM model_results AS m
CROSS JOIN baseline AS b
ORDER BY position;
