from database.utils import table_exists

CREATE_TABLE_QUERY = """
CREATE TABLE campaign_costs (
    id SERIAL PRIMARY KEY,
    campaign_id VARCHAR(64) NOT NULL,
    network VARCHAR(32) NOT NULL,
    date DATE NOT NULL,
    spend NUMERIC(12,4) NOT NULL,
    impressions INTEGER DEFAULT 0,
    clicks INTEGER DEFAULT 0,
    conversions INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (campaign_id, network, date)
);
"""

INDEX_QUERY = """
CREATE INDEX idx_campaign_lookup 
ON campaign_costs (campaign_id, network, date DESC);
"""

async def create_campaign_costs_table(conn):
    exists = await table_exists(conn, "campaign_costs")

    if exists:
        print("⚠️ campaign_costs already exists")
        return "already_exists"

    await conn.execute(CREATE_TABLE_QUERY)
    await conn.execute(INDEX_QUERY)

    print("✅ campaign_costs created")
    return "created"