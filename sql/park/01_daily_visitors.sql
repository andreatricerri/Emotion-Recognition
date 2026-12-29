-- title: Unique visitors per day, September 2022
-- chart: line | day | visitors
-- Question: when is the park busiest?
SELECT
    CAST(photo_time AS DATE) AS day,
    COUNT(DISTINCT visitor_id) AS visitors
FROM visits
GROUP BY day
ORDER BY day;
