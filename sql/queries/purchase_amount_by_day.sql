SELECT
    DATE(event_time) AS event_date,
    COALESCE(SUM(amount), 0) AS total_purchase_amount
FROM events
WHERE event_type = 'purchase'
GROUP BY DATE(event_time)
ORDER BY event_date ASC;