-- Кампании с CTR ниже 1%
SELECT 
    campaign_id,
    sum(impressions) as impressions,
    sum(clicks) as clicks,
    if(impressions > 0, (clicks / impressions * 100), 0) as ctr
FROM project.mart_campaigns
GROUP BY campaign_id
HAVING ctr < 1
ORDER BY ctr ASC;
