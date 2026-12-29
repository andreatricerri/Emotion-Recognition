-- title: Tickets recorded by type
-- chart: barh | ticket_type | tickets
-- Question: which tickets sell most, and at what price?
SELECT
    ticket_type,
    COUNT(*) AS tickets,
    ROUND(AVG(ticket_price), 2) AS average_price,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM visits
GROUP BY ticket_type
ORDER BY tickets DESC;
