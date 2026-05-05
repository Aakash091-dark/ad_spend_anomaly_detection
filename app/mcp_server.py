from mcp.server.fastmcp import FastMCP
from database.connection import Database
from dotenv import load_dotenv
from typing import Optional
from datetime import date
import json
import sys

if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

load_dotenv()

mcp = FastMCP("AdSpendAnomalyDetection")

async def ensure_db():
    if Database.pool is None:
        await Database.connect()

@mcp.resource("costs://{campaign_id}")
async def get_cost_history(campaign_id: str):
    """Historical campaign spend data"""
    await ensure_db()

    query = """
        SELECT * FROM campaign_costs
        WHERE campaign_id = $1
        ORDER BY date DESC
    """

    async with Database.pool.acquire() as conn:
        rows = await conn.fetch(query, campaign_id)

        result = []
        for row in rows:
            row_dict = dict(row)

            # Convert date
            if isinstance(row_dict.get("date"), date):
                row_dict["date"] = row_dict["date"].isoformat()

            # Convert spend
            if "spend" in row_dict:
                row_dict["spend"] = float(row_dict["spend"])

            result.append(row_dict)

        return {"data": result}

@mcp.resource("anomalies://report")
async def get_anomaly_report():
    """Full anomaly report"""
    await ensure_db()

    query = """
        SELECT * FROM cost_anomalies
        ORDER BY detected_at DESC
    """

    async with Database.pool.acquire() as conn:
        rows = await conn.fetch(query)

        result = []
        for row in rows:
            row_dict = dict(row)

            if row_dict.get("detected_at"):
                row_dict["detected_at"] = row_dict["detected_at"].isoformat()

            # details already JSONB → keep as dict
            result.append(row_dict)

        return {"data": result}

@mcp.tool()
async def fetch_daily_costs(
    campaign_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Fetch daily costs for a campaign"""
    await ensure_db()

    query = "SELECT * FROM campaign_costs WHERE campaign_id = $1"
    params = [campaign_id]

    if start_date:
        params.append(date.fromisoformat(start_date))
        query += f" AND date >= ${len(params)}"

    if end_date:
        params.append(date.fromisoformat(end_date))
        query += f" AND date <= ${len(params)}"

    query += " ORDER BY date DESC"

    async with Database.pool.acquire() as conn:
        rows = await conn.fetch(query, *params)

        result = []
        for row in rows:
            row_dict = dict(row)

            if isinstance(row_dict.get("date"), date):
                row_dict["date"] = row_dict["date"].isoformat()

            if "spend" in row_dict:
                row_dict["spend"] = float(row_dict["spend"])

            result.append(row_dict)

        return {"data": result}

@mcp.tool()
async def list_active_anomalies(limit: int = 10):
    """List unacknowledged anomalies"""
    await ensure_db()

    query = """
        SELECT * FROM cost_anomalies
        WHERE acknowledged = FALSE
        ORDER BY detected_at DESC
        LIMIT $1
    """

    async with Database.pool.acquire() as conn:
        rows = await conn.fetch(query, limit)

        result = []
        for row in rows:
            row_dict = dict(row)

            if row_dict.get("detected_at"):
                row_dict["detected_at"] = row_dict["detected_at"].isoformat()

            result.append(row_dict)

        return {"data": result}

@mcp.tool()
async def acknowledge_anomaly(anomaly_id: int):
    """Acknowledge an anomaly"""
    await ensure_db()

    async with Database.pool.acquire() as conn:
        result = await conn.execute(
            """
            UPDATE cost_anomalies
            SET acknowledged = TRUE
            WHERE id = $1
            """,
            anomaly_id
        )

        if result == "UPDATE 0":
            from mcp.shared.exceptions import McpError
            from mcp.types import ErrorData
            raise McpError(ErrorData(code=404, message=f"Anomaly {anomaly_id} not found"))

    if getattr(Database, "redis_client", None):
        keys = await Database.redis_client.keys("anomalies:*")
        if keys:
            await Database.redis_client.delete(*keys)

    return {"status": "acknowledged", "id": anomaly_id}

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="MCP Server for Ad Spend Anomaly Detection")
    parser.add_argument("--transport", default="stdio", choices=["stdio", "sse"], help="Transport to use (stdio or sse)")
    parser.add_argument("--port", type=int, default=8000, help="Port to use for SSE transport")
    args = parser.parse_args()

    if args.transport == "stdio":
        if sys.stdin.isatty():
            print("Error: Cannot start MCP server in stdio mode from an interactive terminal.", file=sys.stderr)
            print("This server expects JSON-RPC messages via stdin, which is typically provided by an MCP client.", file=sys.stderr)
            print("To run for interactive testing or development, please use the MCP CLI or SSE transport:", file=sys.stderr)
            print("  python mcp_server.py --transport sse", file=sys.stderr)
            sys.exit(1)
        mcp.run(transport="stdio")
    else:
        # SSE transport
        print("Starting MCP server in SSE mode.", file=sys.stderr)
        mcp.run(transport="sse")
