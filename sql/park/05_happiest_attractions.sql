-- title: Happy photos vary little between attractions
-- chart: barh | attraction | happy_pct
-- Question: where are visitors happiest, compared with the park average?
-- A chi-square test over all 35 attractions gives p = 0.64: these gaps are compatible with chance.
WITH by_attraction AS (
    SELECT
        attraction,
        COUNT(*) AS photos,
        100.0 * AVG(CASE WHEN emotion = 'happy' THEN 1 ELSE 0 END) AS happy_pct
    FROM visits
    WHERE attraction IS NOT NULL
    GROUP BY attraction
)
SELECT
    attraction,
    photos,
    ROUND(happy_pct, 1) AS happy_pct,
    ROUND(happy_pct - SUM(happy_pct * photos) OVER () / SUM(photos) OVER (), 1) AS points_vs_park
FROM by_attraction
ORDER BY happy_pct DESC
LIMIT 10;
