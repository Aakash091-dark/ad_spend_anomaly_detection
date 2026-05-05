# 🚀 Ad Spend Anomaly Detection API

A high-performance asynchronous backend system to ingest advertising campaign data, detect anomalies in spend patterns, and provide real-time alerting with caching and AI (MCP) integration.

---

## 📌 Overview

This project ingests daily campaign data from platforms like Meta, Google, and TikTok, analyzes historical trends, and detects anomalies such as:

- 📈 Sudden spikes in spend
- 📉 Unexpected drops
- ⚪ Zero spend after active days

It exposes both **REST APIs** and **MCP tools** for AI-driven interaction.

---

## 🧠 Key Features

- ⚡ Asynchronous FastAPI backend
- 📊 Real-time anomaly detection
- 🗄️ PostgreSQL (Neon) for storage
- ⚡ Redis caching (performance optimization)
- 🔐 API key-based security
- 🤖 MCP server for LLM integration
- 🐳 Docker support
- 🧪 Fully testable via curl / Postman / MCP Inspector

---

## 🏗️ Architecture

```id=
Client → FastAPI API → Services → PostgreSQL
                         ↓
                      Redis Cache
                         ↓
                  MCP Server (LLM Tools)
```

---

## 🛠️ Tech Stack

| Component | Technology        | Reason                         |
| --------- | ----------------- | ------------------------------ |
| Backend   | FastAPI           | Fast, async APIs               |
| Database  | PostgreSQL (Neon) | Scalable cloud DB              |
| DB Driver | asyncpg           | High-performance async queries |
| Cache     | Redis             | Reduce DB load                 |
| AI Layer  | MCP               | LLM integration                |
| Container | Docker            | Easy deployment                |

---

## 📂 Project Structure

```id=
ad_spend_anomaly_detection/
│
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── costs.py
│   │   │   ├── anomalies.py
│   │   │   └── health.py
│   │   └── deps.py
│   │
│   ├── services/
│   │   ├── ingest.py
│   │   └── anomaly.py
│   │
│   └── schemas/
│       └── cost.py
│
├── database/
│   ├── connection.py
│   ├── setup.py
│   ├── utils.py
│   ├── campaign_costs.py
│   └── cost_anomalies.py
│
├── mcp_server.py
├── main.py
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env
└── README.md
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone Repository

```bash
git clone <your-repo-url>
cd ad_spend_anomaly_detection
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv myvenv
myvenv\Scripts\activate
```

---

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Configure Environment

Create `.env` file:

```id=
DATABASE_URL=postgresql://user:password@host/dbname?sslmode=require
REDIS_URL=redis://localhost:6379
API_KEY={secure_api}
```

---

### 5️⃣ Run Redis (Docker)

```bash
docker run -d -p 6379:6379 redis
```

---

### 6️⃣ Start Server

```bash
python main.py
```

Open:
👉 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🧪 API Testing (CURL)

### 🔹 Health Check

```bash
curl -X GET "http://127.0.0.1:8000/api/v1/health" \
-H "x-api-key: {secure_api}"
```

---

### 🔹 Ingest Data

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/costs/ingest" \
-H "Content-Type: application/json" \
-H "x-api-key: {secure_api}" \
-d '{"campaign_id":"camp_live","network":"meta","date":"2026-05-01","spend":100}'
```

---

### 🔹 Trigger Spike

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/costs/ingest" \
-H "Content-Type: application/json" \
-H "x-api-key: {secure_api}" \
-d '{"campaign_id":"camp_live","network":"meta","date":"2026-05-08","spend":500}'
```

---

### 🔹 Get Campaign Data

```bash
curl -X GET "http://127.0.0.1:8000/api/v1/costs/camp_live" \
-H "x-api-key: {secure_api}"
```

---

### 🔹 Get Anomalies

```bash
curl -X GET "http://127.0.0.1:8000/api/v1/anomalies" \
-H "x-api-key: {secure_api}"
```

---

### 🔹 Acknowledge Anomaly

```bash
curl -X PATCH "http://127.0.0.1:8000/api/v1/anomalies/1/acknowledge" \
-H "x-api-key: {secure_api}"
```

---

## 🧠 Anomaly Detection Logic

| Type       | Condition               |
| ---------- | ----------------------- |
| Spike      | > 200% of 7-day average |
| Drop       | < 30% of 7-day average  |
| Zero Spend | 0 after 3 active days   |

---

## ⚡ Redis Caching

- `/anomalies` endpoint cached for 60 seconds
- Cache invalidated on acknowledgment

---

## 🤖 MCP Server (AI Integration)

### Run MCP Server

```bash
mcp dev app/mcp_server.py
```

---

### Available Tools

| Tool                  | Description         |
| --------------------- | ------------------- |
| fetch_daily_costs     | Fetch campaign data |
| list_active_anomalies | Get alerts          |
| acknowledge_anomaly   | Resolve alerts      |

---

### Example Input (MCP Inspector)

```json
{
  "campaign_id": "camp_live"
}
```

---

## 🔐 Security

All endpoints require:

```id=
x-api-key: {secure_api}
```

---

## 🚀 Deployment

- Docker-ready
- Works with Neon PostgreSQL
- Redis container supported

---

---

## ✅ Project Status

- ✔ API complete
- ✔ Anomaly detection working
- ✔ Redis caching implemented
- ✔ MCP integration done
- ✔ Fully testable

---

## 👨‍💻 Author

Aakash Sehrawat
