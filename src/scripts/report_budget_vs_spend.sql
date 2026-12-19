-- Фактические затраты vs дневной бюджет
SELECT 
    m.campaign_id,
    m.event_date,
    sum(m.spend) as spend,
    any(c.daily_budget) as daily_budget,
    spend - daily_budget as over_budget
FROM project.mart_campaigns as m
JOIN project.campaigns as c ON c.campaign_id = m.campaign_id
GROUP BY m.campaign_id, m.event_date
ORDER BY m.campaign_id, m.event_date;
