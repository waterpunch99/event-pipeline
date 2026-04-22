SELECT
    DATE(event_time) AS event_date,
    SUM(CASE WHEN event_type = 'page_view' THEN 1 ELSE 0 END) AS page_view_count,
    SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END) AS purchase_count,
    ROUND(
        SUM(CASE WHEN event_type = 'purchase' THEN 1 ELSE 0 END)::NUMERIC
        / NULLIF(SUM(CASE WHEN event_type = 'page_view' THEN 1 ELSE 0 END), 0),
        4
    ) AS purchase_per_page_view_ratio
FROM events
GROUP BY DATE(event_time)
ORDER BY event_date ASC;