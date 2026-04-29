import pandas as pd
import numpy as np
from typing import Any
import warnings

warnings.filterwarnings("ignore")


class FinancialAnalyzer:
    """
    Enterprise-grade financial analytics engine.

    Features:
    - Flexible schema detection
    - Wide-format dataset normalization
    - Revenue / expense / profit KPI analysis
    - Trend analysis
    - Anomaly detection
    - Period aggregation
    - Multi-company support
    """

    # ============================================================
    # COLUMN ALIASES
    # ============================================================

    REVENUE_ALIASES = [
        "revenue", "sales", "income", "gross_revenue",
        "total_revenue", "net_revenue", "turnover",
        "business_income", "topline"
    ]

    EXPENSE_ALIASES = [
        "expense", "expenses", "cost", "costs",
        "opex", "cogs", "total_expenses",
        "operating_cost", "operating_expense",
        "expenditure"
    ]

    PROFIT_ALIASES = [
        "profit", "net_profit", "net_income",
        "gross_profit", "operating_income",
        "earnings", "bottomline", "ebitda"
    ]

    PERIOD_ALIASES = [
        "date", "month", "quarter", "period",
        "year", "fiscal_year", "time"
    ]

    COMPANY_ALIASES = [
        "company", "business", "entity",
        "organization", "corp", "name"
    ]

    # ============================================================
    # WIDE FORMAT NORMALIZATION
    # ============================================================

    def _normalize_wide_format(self, df: pd.DataFrame) -> pd.DataFrame:
        year_cols = []

        for col in df.columns:
            c = str(col).strip()

            if c.isdigit():
                year = int(c)

                if 1900 <= year <= 2100:
                    year_cols.append(col)

        if not year_cols:
            return df

        id_cols = [c for c in df.columns if c not in year_cols]

        melted = df.melt(
            id_vars=id_cols,
            value_vars=year_cols,
            var_name="period",
            value_name="value"
        )

        company_col = None
        for c in id_cols:
            if any(alias in str(c).lower() for alias in self.COMPANY_ALIASES):
                company_col = c
                break

        metric_col = None
        for c in id_cols:
            lower = str(c).lower()

            if (
                "metric" in lower
                or "category" in lower
                or "financial" in lower
                or "type" in lower
                or "account" in lower
            ):
                metric_col = c
                break

        if metric_col is None and len(id_cols) > 1:
            metric_col = id_cols[1]

        if metric_col:
            pivot_index = ["period"]

            if company_col:
                pivot_index.insert(0, company_col)

            normalized = (
                melted.pivot_table(
                    index=pivot_index,
                    columns=metric_col,
                    values="value",
                    aggfunc="sum"
                )
                .reset_index()
            )

            normalized.columns.name = None
            normalized.columns = [str(c).strip() for c in normalized.columns]

            return normalized

        return melted

    # ============================================================
    # HELPERS
    # ============================================================

    def _find_col(self, df: pd.DataFrame, aliases: list[str]) -> str | None:
        lower = {str(c).lower().strip(): c for c in df.columns}

        for alias in aliases:
            if alias in lower:
                return lower[alias]

        for lower_col, original_col in lower.items():
            for alias in aliases:
                if alias in lower_col or lower_col in alias:
                    return original_col

        return None

    def _auto_detect_numeric_cols(self, df):
        numeric_cols = df.select_dtypes(include="number").columns.tolist()

        rev_col = numeric_cols[0] if len(numeric_cols) > 0 else None
        exp_col = numeric_cols[1] if len(numeric_cols) > 1 else None
        prof_col = numeric_cols[2] if len(numeric_cols) > 2 else None

        return rev_col, exp_col, prof_col

    def _safe_pct(self, new: float, old: float):
        if old == 0 or pd.isna(old) or pd.isna(new):
            return None
        return round(((new - old) / abs(old)) * 100, 2)

    def _to_native(self, obj: Any):
        if isinstance(obj, dict):
            return {k: self._to_native(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self._to_native(v) for v in obj]
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return None if np.isnan(obj) else float(obj)
        if isinstance(obj, np.ndarray):
            return self._to_native(obj.tolist())
        if isinstance(obj, float) and np.isnan(obj):
            return None
        return obj

    # ============================================================
    # MAIN ANALYSIS
    # ============================================================

    def analyze(self, df: pd.DataFrame) -> dict:
        df = self._normalize_wide_format(df)

        df = df.copy()
        df.columns = [str(c).strip() for c in df.columns]

        rev_col = self._find_col(df, self.REVENUE_ALIASES)
        exp_col = self._find_col(df, self.EXPENSE_ALIASES)
        prof_col = self._find_col(df, self.PROFIT_ALIASES)
        per_col = self._find_col(df, self.PERIOD_ALIASES)

        if rev_col is None:
            auto_rev, auto_exp, auto_prof = self._auto_detect_numeric_cols(df)
            rev_col = rev_col or auto_rev
            exp_col = exp_col or auto_exp
            prof_col = prof_col or auto_prof

        results = {
            "schema": self._schema(df),
            "detected_columns": {
                "revenue": rev_col,
                "expenses": exp_col,
                "profit": prof_col,
                "period": per_col,
            },
            "revenue": self._revenue_analysis(df, rev_col, per_col),
            "expenses": self._expense_analysis(df, exp_col, per_col),
            "profitability": self._profitability(df, rev_col, exp_col, prof_col),
            "anomalies": self._detect_anomalies(df, rev_col, exp_col),
            "trends": self._trend_summary(df, rev_col, exp_col),
            "kpis": self._kpis(df, rev_col, exp_col, prof_col),
            "period_breakdown": self._period_breakdown(
                df,
                rev_col,
                exp_col,
                prof_col,
                per_col
            ),
        }

        return self._to_native(results)

    # ============================================================
    # SCHEMA
    # ============================================================

    def _schema(self, df):
        return {
            "rows": len(df),
            "columns": list(df.columns),
            "numeric_columns": df.select_dtypes(include="number").columns.tolist(),
            "missing_values": int(df.isna().sum().sum()),
        }

    # ============================================================
    # REVENUE ANALYSIS
    # ============================================================

    def _revenue_analysis(self, df, col, per_col):
        if not col:
            return {"available": False}

        temp = df.copy()
        temp[col] = pd.to_numeric(temp[col], errors="coerce")

        if per_col and per_col in temp.columns:
            grouped = (
                temp.groupby(per_col, as_index=False)[col]
                .sum()
                .sort_values(by=per_col)
            )

            s = grouped[col].dropna()
            periods = grouped[per_col].astype(str).tolist()

        else:
            s = temp[col].dropna()
            periods = [str(i) for i in range(len(s))]

        if s.empty:
            return {"available": False}

        growth = self._safe_pct(s.iloc[-1], s.iloc[0]) if len(s) > 1 else None

        return {
            "available": True,
            "column": col,
            "total": round(float(s.sum()), 2),
            "mean": round(float(s.mean()), 2),
            "median": round(float(s.median()), 2),
            "max": round(float(s.max()), 2),
            "min": round(float(s.min()), 2),
            "overall_growth": growth,
            "volatility": round(float(s.std()), 2),
            "values": [round(float(v), 2) for v in s.tolist()],
            "periods": periods,
            "max_period": periods[s.idxmax()] if len(periods) > 0 else None,
            "min_period": periods[s.idxmin()] if len(periods) > 0 else None,
        }

    # ============================================================
    # EXPENSE ANALYSIS
    # ============================================================

    def _expense_analysis(self, df, col, per_col):
        if not col:
            return {"available": False}

        temp = df.copy()
        temp[col] = pd.to_numeric(temp[col], errors="coerce")

        if per_col and per_col in temp.columns:
            grouped = (
                temp.groupby(per_col, as_index=False)[col]
                .sum()
                .sort_values(by=per_col)
            )

            s = grouped[col].dropna()
            periods = grouped[per_col].astype(str).tolist()

        else:
            s = temp[col].dropna()
            periods = [str(i) for i in range(len(s))]

        if s.empty:
            return {"available": False}

        spikes = []

        if s.std() > 0:
            z_scores = (s - s.mean()) / s.std()

            for i, z in enumerate(z_scores):
                if abs(z) > 2:
                    spikes.append({
                        "period": periods[i],
                        "value": round(float(s.iloc[i]), 2),
                        "z_score": round(float(z), 2),
                        "severity": "high" if abs(z) > 3 else "medium",
                    })

        return {
            "available": True,
            "column": col,
            "total": round(float(s.sum()), 2),
            "mean": round(float(s.mean()), 2),
            "max": round(float(s.max()), 2),
            "min": round(float(s.min()), 2),
            "overall_growth": self._safe_pct(s.iloc[-1], s.iloc[0]) if len(s) > 1 else None,
            "volatility": round(float(s.std()), 2),
            "values": [round(float(v), 2) for v in s.tolist()],
            "periods": periods,
            "spikes": spikes,
        }

    # ============================================================
    # PROFITABILITY
    # ============================================================

    def _profitability(self, df, rev_col, exp_col, prof_col):
        rev = pd.to_numeric(df[rev_col], errors="coerce") if rev_col else None
        exp = pd.to_numeric(df[exp_col], errors="coerce") if exp_col else None
        prof = pd.to_numeric(df[prof_col], errors="coerce") if prof_col else None

        if prof is None and rev is not None and exp is not None:
            prof = rev - exp

        if prof is None:
            return {"available": False}

        margin = (prof / rev * 100) if rev is not None else None

        return {
            "available": True,
            "total_profit": round(float(prof.sum()), 2),
            "mean_profit": round(float(prof.mean()), 2),
            "best_profit": round(float(prof.max()), 2),
            "worst_profit": round(float(prof.min()), 2),
            "avg_margin_pct": round(float(margin.mean()), 2) if margin is not None else None,
        }

    # ============================================================
    # ANOMALIES
    # ============================================================

    def _detect_anomalies(self, df, rev_col, exp_col):
        anomalies = []

        for col in [rev_col, exp_col]:
            if not col:
                continue

            s = pd.to_numeric(df[col], errors="coerce").dropna()

            if len(s) < 3 or s.std() == 0:
                continue

            mean = s.mean()
            std = s.std()

            for i, val in enumerate(s):
                z = (val - mean) / std

                if abs(z) > 2.5:
                    anomalies.append({
                        "column": col,
                        "index": i,
                        "value": round(float(val), 2),
                        "z_score": round(float(z), 2),
                        "severity": "high" if abs(z) > 3 else "medium",
                    })

        return anomalies

    # ============================================================
    # TRENDS
    # ============================================================

    def _trend_summary(self, df, rev_col, exp_col):
        trends = {}

        for label, col in [("revenue", rev_col), ("expenses", exp_col)]:
            if not col:
                continue

            s = pd.to_numeric(df[col], errors="coerce").dropna()

            if len(s) < 2:
                continue

            x = np.arange(len(s))
            slope, _ = np.polyfit(x, s.values, 1)

            trends[label] = {
                "direction": "downward" if slope < 0 else "upward",
                "strength": "strong" if abs(slope / s.mean()) > 0.05 else "moderate",
                "slope": round(float(slope), 2),
            }

        return trends

    # ============================================================
    # KPIs
    # ============================================================

    def _kpis(self, df, rev_col, exp_col, prof_col):
        kpis = {}

        rev = pd.to_numeric(df[rev_col], errors="coerce").dropna() if rev_col else None
        exp = pd.to_numeric(df[exp_col], errors="coerce").dropna() if exp_col else None

        if rev is not None:
            kpis["total_revenue"] = round(float(rev.sum()), 2)
            kpis["avg_revenue"] = round(float(rev.mean()), 2)
            kpis["revenue_growth"] = self._safe_pct(rev.iloc[-1], rev.iloc[0])

        if exp is not None:
            kpis["total_expenses"] = round(float(exp.sum()), 2)
            kpis["avg_expenses"] = round(float(exp.mean()), 2)

        if rev is not None and exp is not None:
            net_profit = rev.sum() - exp.sum()

            kpis["net_profit"] = round(float(net_profit), 2)
            kpis["profit_margin"] = (
                round(float((net_profit / rev.sum()) * 100), 2)
                if rev.sum() != 0 else None
            )

        return kpis

    # ============================================================
    # PERIOD BREAKDOWN
    # ============================================================

    def _period_breakdown(self, df, rev_col, exp_col, prof_col, per_col):
        if per_col is None:
            return []

        temp = df.copy()

        for col in [rev_col, exp_col, prof_col]:
            if col and col in temp.columns:
                temp[col] = pd.to_numeric(temp[col], errors="coerce")

        company_col = self._find_col(temp, self.COMPANY_ALIASES)

        rows = []

        if company_col:
            grouped = (
                temp.groupby([company_col, per_col], as_index=False)
                .sum(numeric_only=True)
            )
        else:
            grouped = (
                temp.groupby(per_col, as_index=False)
                .sum(numeric_only=True)
            )

        for _, row in grouped.iterrows():
            revenue = row[rev_col] if rev_col else None
            expenses = row[exp_col] if exp_col else None

            if prof_col and prof_col in grouped.columns:
                profit = row[prof_col]
            elif revenue is not None and expenses is not None:
                profit = revenue - expenses
            else:
                profit = None

            entry = {
                "period": str(row[per_col]),
                "revenue": round(float(revenue), 2) if pd.notna(revenue) else None,
                "expenses": round(float(expenses), 2) if pd.notna(expenses) else None,
                "profit": round(float(profit), 2) if pd.notna(profit) else None,
            }

            if company_col:
                entry["company"] = str(row[company_col])

            rows.append(entry)

        return rows