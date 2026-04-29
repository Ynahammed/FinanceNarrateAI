# FinanceNarrate AI — Executive Financial Intelligence Engine

FinanceNarrate AI is an AI-powered financial analytics platform that transforms raw CSV/Excel financial datasets into boardroom-ready strategic intelligence.

The system combines:

* Advanced financial KPI analysis
* Revenue and expense trend visualization
* Statistical anomaly detection
* Executive-grade AI narrative generation using Groq LLM
* Interactive premium frontend dashboard

---

## Core Features

### Financial Data Processing

* Upload CSV / Excel files
* Automatic detection of:

  * Revenue
  * Expenses
  * Profit
  * Period columns
* Data cleaning and schema analysis

### KPI Intelligence

* Total Revenue
* Expense Ratio
* Net Profit
* Profit Margin
* Revenue Growth
* Volatility Metrics

### Advanced Analytics

* Trend analysis
* Expense spike detection
* Z-score anomaly detection
* Period-over-period breakdown
* Strategic business insights

### Generative AI Layer

Powered by:

* Groq API
* Llama 3.1 model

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
* Canvas visualizations

### Backend

* FastAPI
* Python
* Pandas
* NumPy
* Groq API
* HTTPX

---

## Project Architecture

```txt id="7ze2d9"
Frontend Dashboard
       ↓
FastAPI Backend
       ↓
Financial Analyzer Engine
       ↓
Groq LLM Narrative Engine
       ↓
Board-Ready Strategic Output
```

---

## Installation Guide

### Clone repository

```bash id="k7qptk"
git clone https://github.com/yourusername/financenarrate-ai.git
cd financenarrate-ai
```

---

### Install dependencies

```bash id="g3dsp7"
pip install -r requirements.txt
```

---

### Configure environment

Create `.env` inside backend folder:

```env id="py5yi2"
GROQ_API_KEY=your_groq_api_key_here
```

---

### Run backend

```bash id="76o5op"
cd backend
python -m uvicorn main:app --reload --port 8000
```

---

### Open app

```txt id="y99xy2"
http://127.0.0.1:8000
```

---

## Example Use Cases

* CFO board reporting
* Startup financial analysis
* Investor reporting
* Expense anomaly detection
* Department profitability analysis
* Strategic planning

---

## Future Enhancements

* PDF board report export
* Multi-company benchmarking
* Forecasting engine
* Voice executive summaries
* SaaS deployment
* Authentication dashboard
* Real-time API integrations

---

## Competitive Advantages

* Real-time financial intelligence
* LLM-powered narrative generation
* Premium investor-grade reporting
* Interactive analytics dashboard
* Enterprise-ready scalability

---

## Demo Highlights

* Upload financial spreadsheets
* AI-generated executive analysis
* Trend charts
* Expense anomaly flags
* Boardroom-ready insights

---

## Security Note

Ensure:

* `.env` is added to `.gitignore`
* API keys are never committed publicly

---

## License

MIT License

---

## Project Positioning

FinanceNarrate AI is positioned as a next-generation GenAI financial intelligence platform bridging traditional financial analytics with executive strategic automation.
