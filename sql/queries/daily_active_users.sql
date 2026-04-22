SELECT
    DATE(event_time) AS event_date,
    COUNT(DISTINCT user_id) AS daily_active_users
FROM events
GROUP BY DATE(event_time)
ORDER BY event_date ASC;