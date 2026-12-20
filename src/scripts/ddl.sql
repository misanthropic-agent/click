-- SQLBook: Code
CREATE DATABASE IF NOT EXISTS project;

CREATE TABLE IF NOT EXISTS project.campaigns (
    campaign_id     UInt16,
    campaign_name   String,
    channel_id      UInt16,
    start_date      Date,
    end_date        Date,
    daily_budget    Decimal(16,2),
    target_audience String 
) 
    ENGINE = MergeTree()
    ORDER BY (campaign_id);

CREATE TABLE IF NOT EXISTS project.channels (
    channel_id UInt16,
    channel_name String,
    channel_type String
)   
ENGINE = MergeTree()
ORDER BY (channel_id);

CREATE TABLE IF NOT EXISTS project.events (

    event_id     UInt32,
    event_date   Date,
    campaign_id  UInt16,
    channel_id   UInt16,
    event_type   LowCardinality(String),
    cost         DECIMAL(16,2),
    revenue      DECIMAL(16,2),
    device       LowCardinality(String),
    country      LowCardinality(String)

)
ENGINE = MergeTree()
ORDER BY (campaign_id, channel_id, event_id)
PARTITION BY toYYYYMM(event_date)
TTL event_date + INTERVAL 3 YEAR;

CREATE TABLE IF NOT EXISTS project.mart_campaigns (

    campaign_id UInt16,
    event_date  Date,
    channel_id  UInt16,
    impressions UInt32,
    clicks      UInt32,
    conversions UInt32,
    spend       DECIMAL(16,2),
    revenue     DECIMAL(16,2),
    ctr         Float32,
    cvr         Float32,
    cpa         Decimal(16, 2),
    roi         Float32
)
ENGINE = ReplacingMergeTree()
ORDER BY (campaign_id, channel_id, event_date)
PARTITION BY toYYYYMM(event_date);