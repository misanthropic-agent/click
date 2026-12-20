TRUNCATE TABLE project.mart_campaigns;

INSERT INTO project.mart_campaigns
WITH base_metrics AS ( 
    SELECT 
        campaign_id,
        event_date,
        channel_id,
        countIf(event_type='impression') as impression,
        countIf(event_type='conversion') as conversion,
        countIf(event_type='click')      as click,
        sum(revenue) as revenue,
        sum(cost) as spend
        FROM project.events
    GROUP BY campaign_id, event_date, channel_id
)

SELECT 
    campaign_id,
    event_date,
    channel_id,
    impression,
    click,
    conversion,
    spend,
    revenue,
    if(impression > 0, (click / impression * 100), 0) as ctr,
    if(click      > 0, (conversion / click * 100), 0) as cvr,
    if(conversion > 0, (spend / conversion), 0) as cpa,
    if(spend      > 0, ((revenue - spend) / spend * 100), 0) as  roi
FROM (SELECT * FROM base_metrics)