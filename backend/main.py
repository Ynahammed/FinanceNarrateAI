from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
import pandas as pd
import io
from pathlib import Path

from analyzer import FinancialAnalyzer
from narrator import FinanceNarrator

# ============================================================
# BASE DIRECTORIES
# ============================================================
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"
SAMPLE_DIR = BASE_DIR / "sample_data"

STATIC_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# FASTAPI INIT
# ============================================================
app = FastAPI(
    title="FinanceNarrate AI",
    version="2.0.0"
)

# ============================================================
# CORS
# ============================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# STATIC FILES
# ============================================================
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

# ============================================================
# CORE ENGINES
# ============================================================
analyzer = FinancialAnalyzer()
narrator = FinanceNarrator()

print("======================================")
print("MAIN.PY USING UPDATED NARRATOR")
print("======================================")


# ============================================================
# ROOT
# ============================================================
@app.get("/")
async def root():
    return FileResponse(
        str(FRONTEND_DIR / "index.html")
    )


# ============================================================
# FILE ANALYSIS
# ============================================================
@app.post("/api/analyze")
async def analyze_financial_data(
    file: UploadFile = File(...)
):
    try:
        print("======================================")
        print("FILE ANALYSIS STARTED")
        print("FILENAME:", file.filename)
        print("======================================")

        content = await file.read()

        # --------------------------------------------------------
        # FILE PARSING
        # --------------------------------------------------------
        if file.filename.endswith(".csv"):
            df = pd.read_csv(
                io.BytesIO(content)
            )

        elif file.filename.endswith(
            (".xlsx", ".xls")
        ):
            df = pd.read_excel(
                io.BytesIO(content)
            )

        else:
            raise HTTPException(
                status_code=400,
                detail="Only CSV or Excel files supported."
            )

        # --------------------------------------------------------
        # ANALYSIS
        # --------------------------------------------------------
        analysis = analyzer.analyze(df)

        print("ANALYSIS COMPLETE")

        # --------------------------------------------------------
        # NARRATIVE
        # --------------------------------------------------------
        print("CALLING NARRATOR...")
        narrative = await narrator.generate_narrative(
            analysis
        )

        print("NARRATIVE COMPLETE")
        print("NARRATIVE SOURCE:", narrative.get("source"))
        print("FALLBACK:", narrative.get("fallback"))

        return JSONResponse(
            content={
                "success": True,
                "filename": file.filename,
                "rows": len(df),
                "columns": list(df.columns),
                "analysis": analysis,
                "narrative": narrative,
            }
        )

    except Exception as e:
        print("API ANALYZE ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ============================================================
# JSON ANALYSIS
# ============================================================
@app.post("/api/analyze-json")
async def analyze_json_data(payload: dict):
    try:
        print("======================================")
        print("JSON ANALYSIS STARTED")
        print("======================================")

        df = pd.DataFrame(
            payload.get("data", [])
        )

        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="No data provided."
            )

        analysis = analyzer.analyze(df)

        print("ANALYSIS COMPLETE")

        print("CALLING NARRATOR...")
        narrative = await narrator.generate_narrative(
            analysis
        )

        print("NARRATIVE COMPLETE")
        print("NARRATIVE SOURCE:", narrative.get("source"))
        print("FALLBACK:", narrative.get("fallback"))

        return JSONResponse(
            content={
                "success": True,
                "rows": len(df),
                "columns": list(df.columns),
                "analysis": analysis,
                "narrative": narrative,
            }
        )

    except Exception as e:
        print("API JSON ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ============================================================
# SAMPLE DEMO
# ============================================================
@app.get("/api/sample")
async def get_sample_analysis():
    try:
        print("======================================")
        print("SAMPLE DEMO STARTED")
        print("======================================")

        df = pd.read_csv(
            str(SAMPLE_DIR / "sample_financials.csv")
        )

        analysis = analyzer.analyze(df)

        print("ANALYSIS COMPLETE")

        print("CALLING NARRATOR...")
        narrative = await narrator.generate_narrative(
            analysis
        )

        print("NARRATIVE COMPLETE")
        print("NARRATIVE SOURCE:", narrative.get("source"))
        print("FALLBACK:", narrative.get("fallback"))

        return JSONResponse(
            content={
                "success": True,
                "filename": "sample_financials.csv",
                "rows": len(df),
                "columns": list(df.columns),
                "analysis": analysis,
                "narrative": narrative,
            }
        )

    except Exception as e:
        print("API SAMPLE ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ============================================================
# HEALTH
# ============================================================
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "FinanceNarrate AI"
    }