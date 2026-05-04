from database.schema.campaign_costs import create_campaign_costs_table
from database.schema.cost_anomalies import create_cost_anomalies_table


async def setup_database(conn):
    print("\n🚀 Setting up database...\n")

    await create_campaign_costs_table(conn)
    await create_cost_anomalies_table(conn)

    print("\n✅ Database ready\n")