from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import uvicorn
from database.connection import Database
from database.setup import setup_database
from api.routes import costs, anomalies, health
from api.deps import verify_api_key

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 🔌 Startup
    await Database.connect()

    async with Database.pool.acquire() as conn:
        await setup_database(conn)

    print("🚀 Application started successfully")

    yield  

    await Database.disconnect()
    print("❌ Application shutdown complete")


app = FastAPI(
    title="Ad Spend Anomaly Detection API",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(costs.router, prefix="/api/v1", tags=["Costs"])
app.include_router(anomalies.router, prefix="/api/v1", tags=["Anomalies"])
app.include_router(health.router, prefix="/api/v1", tags=["Health"])

@app.get("/", dependencies=[Depends(verify_api_key)])
async def root():
    return {"message": "Ad Spend Anomaly Detection API is running 🚀"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_excludes=["myvenv/*"] 
    )