-- Топ-5 кампаний по ROI за последние 7 дней данных
SELECT 
    campaign_id,
    sum(revenue) as revenue,
    sum(spend) as spend,
    if(spend > 0, ((revenue - spend) / spend * 100), 0) as roi
FROM project.mart_campaigns
WHERE event_date >= (
    SELECT max(event_date)
        FROM project.mart_campaigns
    ) - INTERVAL 7 DAY

GROUP BY campaign_id
ORDER BY roi DESC
LIMIT 5;
