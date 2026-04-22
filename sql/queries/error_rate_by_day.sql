SELECT
    DATE(event_time) AS event_date,
    COUNT(*) AS total_events,
    SUM(CASE WHEN event_type = 'error' THEN 1 ELSE 0 END) AS error_events,
    ROUND(
        SUM(CASE WHEN event_type = 'error' THEN 1 ELSE 0 END)::NUMERIC
        / NULLIF(COUNT(*), 0),
        4
    ) AS error_rate
FROM events
GROUP BY DATE(event_time)
ORDER BY event_date ASC;