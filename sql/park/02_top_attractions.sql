-- title: The most visited ride is only 22nd by rating
-- chart: barh | attraction | rides
-- Question: which rides attract most people, and are they the best rated?
SELECT
    attraction,
    COUNT(*) AS rides,
    ROUND(AVG(rating), 2) AS average_rating,
    RANK() OVER (ORDER BY AVG(rating) DESC) AS rating_position
FROM visits
WHERE attraction IS NOT NULL
GROUP BY attraction
ORDER BY rides DESC
LIMIT 10;
