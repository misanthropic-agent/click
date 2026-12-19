SELECT 
    event_date,
    sum(spend) as spend,
    sum(revenue) as revenue
FROM project.mart_campaigns
WHERE campaign_id = 67
GROUP BY event_date
ORDER BY event_date;
