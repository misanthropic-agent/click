

TRUNCATE TABLE project.mart_campaigns;
TRUNCATE TABLE project.events;
TRUNCATE TABLE project.channels;
TRUNCATE TABLE project.campaigns;

-- SQLBook: Code
INSERT INTO project.channels (channel_id, channel_name, channel_type)
SELECT * FROM file(
    'src/data/channels.csv',
    'CSVWithNames',
    'channel_id UInt16, channel_name String, channel_type String'
);

INSERT INTO project.campaigns (campaign_id, campaign_name, channel_id, start_date, end_date, daily_budget, target_audience)
SELECT * FROM file(
    'src/data/campaigns.csv',
    'CSVWithNames',
    'campaign_id UInt16, campaign_name String, channel_id UInt16, start_date Date, end_date Date, daily_budget Decimal(16,2), target_audience String'
);

INSERT INTO project.events (event_id, event_date, campaign_id, channel_id, event_type, cost, revenue, device, country)
SELECT * FROM file(
    'src/data/events.csv',
    'CSVWithNames',
    'event_id UInt32, event_date Date, campaign_id UInt16, channel_id UInt16, event_type LowCardinality(String), cost Decimal(16,2), revenue Decimal(16,2), device LowCardinality(String), country LowCardinality(String)'
);
