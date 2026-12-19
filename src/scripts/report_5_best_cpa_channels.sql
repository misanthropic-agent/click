-- Топ-5 каналов по CPA
SELECT 
    channel_id,
    sum(spend) as spend,
    sum(conversions) as conversions,
    if(conversions > 0, (spend / conversions), 0) as cpa
FROM project.mart_campaigns
GROUP BY channel_id
ORDER BY cpa ASC
LIMIT 5;
