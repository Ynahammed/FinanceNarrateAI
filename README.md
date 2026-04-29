# FinanceNarrate AI — Executive Financial Intelligence Engine

## Live Demo

https://financenarrateai-4.onrender.com

FinanceNarrate AI is a production-deployed AI-powered financial analytics platform that transforms raw CSV/Excel financial datasets into boardroom-ready strategic intelligence.

The platform combines:

* Advanced financial KPI analysis
* Revenue and expense trend visualization
* Statistical anomaly detection
* Executive-grade AI narrative generation using Groq LLM
* Interactive premium dashboard
* Cloud deployment via Render

---

## Core Features

### Financial Data Processing

* Upload CSV / Excel files
* Automatic detection of:

  * Revenue
  * Expenses
  * Profit
  * Period columns
* Data cleaning and schema validation

### KPI Intelligence

* Total Revenue
* Total Expenses
* Net Profit
* Profit Margin
* Revenue Growth
* Expense Growth
* Volatility Metrics

### Advanced Analytics

* Trend analysis
* Expense spike detection
* Z-score anomaly detection
* Period-over-period financial breakdown
* Strategic business insights

### Generative AI Layer

Powered by:

* Groq API
* Llama 3.1 LLM

Generates:

* Executive Summary
* Revenue Insights
* Expense Analysis
* Risk Flags
* Strategic Recommendations

---

## Tech Stack

### Frontend

* HTML5
* CSS3
* Vanilla JavaScript
* Canvas-based trend visualizations

### Backend

* FastAPI
* Python
* Pandas
* NumPy
* HTTPX
* Python-Dotenv
* Groq API

### Deployment

* Render Cloud Hosting
* GitHub Version Control

---

## Project Architecture

```txt id="7ze2d9"
User Uploads Financial Data
          ↓
Frontend Dashboard Interface
          ↓
FastAPI Backend
          ↓
Financial Analyzer Engine
          ↓
Groq LLM Narrative Engine
          ↓
Executive Boardroom Output
```

---

## Installation Guide

### Clone Repository

```bash id="k7qptk"
git clone https://github.com/yourusername/financenarrate-ai.git
cd financenarrate-ai
```

---

### Install Dependencies

```bash id="g3dsp7"
cd backend
pip install -r requirements.txt
```

---

### Configure Environment

Create `.env` inside backend folder:

```env id="py5yi2"
GROQ_API_KEY=your_groq_api_key_here
```

---

### Run Locally

```bash id="76o5op"
cd backend
python -m uvicorn main:app --reload --port 8000
```

---

### Open Local App

```txt id="y99xy2"
http://127.0.0.1:8000
```

---

## Deployment

Live production deployment:

```txt id="u4m8vx"
https://financenarrateai-4.onrender.com
```

---

## Example Use Cases

* CFO board reporting
* Startup financial intelligence
* Investor reporting
* Expense anomaly detection
* Department profitability analysis
* Strategic planning
* SaaS financial reporting platforms

---

## Competitive Advantages

* Real-time AI-powered financial intelligence
* Automated board-level strategic narratives
* Premium executive dashboard design
* Cloud deployment ready
* Enterprise-scale extensibility

---

## Future Enhancements

* PDF board report export
* Forecasting engine
* Multi-company benchmarking
* Department segmentation
* Voice executive summaries
* Authentication
* Real-time ERP integrations
* SaaS monetization

---

## Security Note

Ensure:

* `.env` is included in `.gitignore`
* API keys remain private
* Sensitive financial uploads are securely handled

---

## License

MIT License

---

## Project Positioning

FinanceNarrate AI is positioned as a next-generation GenAI financial intelligence platform that bridges financial analytics, anomaly detection, and strategic executive automation for modern enterprises.

