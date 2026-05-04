async def table_exists(conn, table_name: str) -> bool:
    query = """
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_name = $1
        );
    """
    return await conn.fetchval(query, table_name)