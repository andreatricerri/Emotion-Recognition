-- title: Longer queues do not lower the rating
-- chart: bar | wait_band | average_rating
-- Question: do long queues lower the score?
SELECT
    CASE
        WHEN wait_minutes < 8 THEN '0-7 min'
        WHEN wait_minutes < 12 THEN '8-11 min'
        WHEN wait_minutes < 16 THEN '12-15 min'
        ELSE '16+ min'
    END AS wait_band,
    COUNT(*) AS rides,
    ROUND(AVG(rating), 2) AS average_rating,
    ROUND(100.0 * AVG(CASE WHEN emotion = 'happy' THEN 1 ELSE 0 END), 1) AS happy_pct
FROM visits
GROUP BY wait_band
ORDER BY MIN(wait_minutes);
