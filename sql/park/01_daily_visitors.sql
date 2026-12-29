-- title: Visitors stay between 698 and 762 on every full day
-- chart: line | day | visitors
-- Question: when is the park busiest?
-- 1 September and 1 October are partial days: the data starts and ends at 7:00.
SELECT
    CAST(photo_time AS DATE) AS day,
    COUNT(DISTINCT visitor_id) AS visitors
FROM visits
GROUP BY day
ORDER BY day;
