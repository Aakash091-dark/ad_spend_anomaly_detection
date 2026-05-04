from database.utils import table_exists

CREATE_TABLE_QUERY = """
CREATE TABLE cost_anomalies (
    id SERIAL PRIMARY KEY,
    campaign_id VARCHAR(64) NOT NULL,
    network VARCHAR(32) NOT NULL,
    anomaly_type VARCHAR(32) NOT NULL,
    severity VARCHAR(16) NOT NULL,
    details JSONB,
    detected_at TIMESTAMPTZ DEFAULT NOW(),
    acknowledged BOOLEAN DEFAULT FALSE
);
"""

INDEX_QUERY = """
CREATE INDEX idx_anomaly_filters 
ON cost_anomalies (severity, acknowledged);
"""

async def create_cost_anomalies_table(conn):
    exists = await table_exists(conn, "cost_anomalies")

    if exists:
        print("⚠️ cost_anomalies already exists")
        return "already_exists"

    await conn.execute(CREATE_TABLE_QUERY)
    await conn.execute(INDEX_QUERY)

    print("✅ cost_anomalies created")
    return "created"