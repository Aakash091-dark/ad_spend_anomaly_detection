# database/seed_data.py

import asyncio
from datetime import date, timedelta
from database.connection import Database
from dotenv import load_dotenv

load_dotenv()


async def seed_campaign_data():
    await Database.connect()

    async with Database.pool.acquire() as conn:
        print("🌱 Seeding demo data...\n")

        campaign_id = "camp_123"
        network = "meta"

        today = date.today()

        # --- Last 7 days normal spend ---
        base_spend = [100, 110, 95, 105, 120, 100, 115]

        for i, spend in enumerate(base_spend):
            d = today - timedelta(days=7 - i)

            await conn.execute("""
                INSERT INTO campaign_costs (campaign_id, network, date, spend)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (campaign_id, network, date)
                DO UPDATE SET spend = EXCLUDED.spend
            """, campaign_id, network, d, spend)

        print("✅ Inserted 7 days normal data")

        # --- Spike (today high spend) ---
        spike_date = today
        spike_spend = 300  # > 200% of avg (~105)

        await conn.execute("""
            INSERT INTO campaign_costs (campaign_id, network, date, spend)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (campaign_id, network, date)
            DO UPDATE SET spend = EXCLUDED.spend
        """, campaign_id, network, spike_date, spike_spend)

        print("🚀 Inserted spike data")

        # --- Another campaign (drop scenario) ---
        campaign_id_2 = "camp_456"

        base_spend_2 = [200, 210, 190, 220, 205, 195, 210]

        for i, spend in enumerate(base_spend_2):
            d = today - timedelta(days=7 - i)

            await conn.execute("""
                INSERT INTO campaign_costs (campaign_id, network, date, spend)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (campaign_id, network, date)
                DO UPDATE SET spend = EXCLUDED.spend
            """, campaign_id_2, network, d, spend)

        drop_spend = 40  # < 30% of avg (~200)

        await conn.execute("""
            INSERT INTO campaign_costs (campaign_id, network, date, spend)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (campaign_id, network, date)
            DO UPDATE SET spend = EXCLUDED.spend
        """, campaign_id_2, network, today, drop_spend)

        print("📉 Inserted drop data")

        # --- Zero spend scenario ---
        campaign_id_3 = "camp_789"

        active_days = [150, 160, 155]

        for i, spend in enumerate(active_days):
            d = today - timedelta(days=3 - i)

            await conn.execute("""
                INSERT INTO campaign_costs (campaign_id, network, date, spend)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (campaign_id, network, date)
                DO UPDATE SET spend = EXCLUDED.spend
            """, campaign_id_3, network, d, spend)

        # Today zero
        await conn.execute("""
            INSERT INTO campaign_costs (campaign_id, network, date, spend)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (campaign_id, network, date)
            DO UPDATE SET spend = EXCLUDED.spend
        """, campaign_id_3, network, today, 0)

        print("⚪ Inserted zero spend data")

        print("\n🎯 Demo data ready!")

    await Database.disconnect()


if __name__ == "__main__":
    asyncio.run(seed_campaign_data())