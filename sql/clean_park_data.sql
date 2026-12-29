-- Build one clean table, one row per photo, from the six raw tables.
-- Rules come from the client brief and match notebooks/01_eda.ipynb.
CREATE OR REPLACE TABLE visits AS
WITH visitor_origin AS (
    -- A visitor appears with several origins: keep the most frequent one,
    -- and the first alphabetically when there is a tie.
    SELECT visitor_id, origin
    FROM raw_origin
    WHERE origin IS NOT NULL
    GROUP BY visitor_id, origin
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY visitor_id ORDER BY COUNT(*) DESC, origin
    ) = 1
),
repeated_photos AS (
    SELECT photo_id
    FROM raw_rides
    GROUP BY photo_id
    HAVING COUNT(*) > 1
)
SELECT
    r.photo_id,
    r.visitor_id,
    r.attraction,
    r.wait_minutes,
    s.stay_minutes,
    o.origin,
    t.ticket_type,
    t.ticket_price,
    t.days_in_advance,
    v.rating,
    e.emotion,
    TIMESTAMP '2022-09-01 07:00:00' + e.photo_hour * INTERVAL 1 HOUR AS photo_time
FROM raw_rides AS r
JOIN raw_stays AS s USING (photo_id, visitor_id)
JOIN raw_tickets AS t USING (photo_id, visitor_id)
JOIN raw_ratings AS v USING (photo_id)
JOIN raw_emotions AS e USING (photo_id)
LEFT JOIN visitor_origin AS o USING (visitor_id)
WHERE r.photo_id NOT IN (SELECT photo_id FROM repeated_photos)
  AND (r.ride_hour IS NULL OR r.ride_hour >= 0)
  AND r.wait_minutes >= 0
  AND s.stay_minutes BETWEEN 0 AND 540          -- the park opens nine hours a day
  AND t.ticket_price >= 0
  AND NOT (t.ticket_type = 'Pase Rápido' AND t.days_in_advance > 3);  -- sold up to 3 days ahead
