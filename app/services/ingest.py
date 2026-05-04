import json
from database.connection import Database
from services.anomaly import detect_anomaly


async def ingest_cost(data):
    async with Database.pool.acquire() as conn:

        # Insert / Upsert
        await conn.execute("""
            INSERT INTO campaign_costs 
            (campaign_id, network, date, spend, impressions, clicks, conversions)
            VALUES ($1,$2,$3,$4,$5,$6,$7)
            ON CONFLICT (campaign_id, network, date)
            DO UPDATE SET
                spend = EXCLUDED.spend,
                impressions = EXCLUDED.impressions,
                clicks = EXCLUDED.clicks,
                conversions = EXCLUDED.conversions
        """,
            data.campaign_id,
            data.network,
            data.date,
            data.spend,
            data.impressions,
            data.clicks,
            data.conversions
        )

        # Fetch previous 7 records
        rows = await conn.fetch("""
            SELECT spend FROM campaign_costs
            WHERE campaign_id=$1 AND network=$2 AND date < $3
            ORDER BY date DESC
            LIMIT 7
        """, data.campaign_id, data.network, data.date)

        prev_spends = [r["spend"] for r in rows]

        anomaly = detect_anomaly(data.spend, prev_spends)

        if anomaly:
            anomaly_type, severity = anomaly

            await conn.execute("""
                INSERT INTO cost_anomalies
                (campaign_id, network, anomaly_type, severity, details)
                VALUES ($1,$2,$3,$4,$5)
            """,
                data.campaign_id,
                data.network,
                anomaly_type,
                severity,
                json.dumps({"current_spend": float(data.spend), "avg": float(sum(prev_spends)/len(prev_spends)) if prev_spends else 0})
            )

            return {
                "status": "success",
                "anomaly_detected": True,
                "anomaly_type": anomaly_type,
                "severity": severity
            }

        return {
            "status": "success",
            "anomaly_detected": False
        }