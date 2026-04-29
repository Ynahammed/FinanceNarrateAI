
import os
import httpx

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = """You are FinanceNarrate AI — a world-class financial analyst and executive communications expert.
Your role is to transform structured financial data analysis into crisp, authoritative, board-ready narratives.

Guidelines:
- Write in executive prose: confident, precise, action-oriented
- Lead with the most critical insight
- Use specific numbers (with $ and % signs)
- Highlight both risks and opportunities
- Structure clearly:
  Executive Summary → Revenue Insights → Expense Analysis → Risk Flags → Strategic Recommendations
- End with actionable recommendations
- Maintain boardroom-level professionalism

Tone: Professional CFO presenting to executive leadership.
"""


class FinanceNarrator:
    def __init__(self):
        # Optional Anthropic key
        self.api_key = os.getenv("ANTHROPIC_API_KEY", "")

    # ============================================================
    # MAIN GENERATOR
    # ============================================================
    async def generate_narrative(self, analysis: dict) -> dict:
        """
        FREE-FIRST MODE:
        - No API key → analytical fallback
        - Invalid API key → fallback
        - Valid API key → premium Claude
        """

        # --------------------------------------------------------
        # FREE MODE
        # --------------------------------------------------------
        if not self.api_key:
            return self._fallback_narrative(analysis)

        prompt = self._build_prompt(analysis)

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
        }

        payload = {
            "model": MODEL,
            "max_tokens": 1500,
            "system": SYSTEM_PROMPT,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        }

        try:
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.post(
                    ANTHROPIC_API_URL,
                    headers=headers,
                    json=payload
                )

                response.raise_for_status()

                data = response.json()
                narrative_text = data["content"][0]["text"]

                return self._parse_narrative(narrative_text)

        except Exception:
            return self._fallback_narrative(analysis)

    # ============================================================
    # BUILD PROMPT
    # ============================================================
    def _build_prompt(self, analysis: dict) -> str:
        kpis = analysis.get("kpis", {})
        revenue = analysis.get("revenue", {})
        expenses = analysis.get("expenses", {})
        trends = analysis.get("trends", {})
        anomalies = analysis.get("anomalies", [])

        lines = [
            "Analyze this financial dataset and generate an executive board report:\n"
        ]

        # KPIs
        if kpis:
            lines.append("KEY PERFORMANCE INDICATORS:")
            for key, value in kpis.items():
                if value is None:
                    continue

                label = key.replace("_", " ").title()

                if "margin" in key or "growth" in key or "ratio" in key:
                    lines.append(f"- {label}: {value:.2f}%")
                else:
                    lines.append(f"- {label}: ${value:,.2f}")

        # Revenue
        if revenue.get("available"):
            lines.extend([
                "\nREVENUE:",
                f"- Total Revenue: ${revenue['total']:,.2f}",
                f"- Average Revenue: ${revenue['mean']:,.2f}",
                f"- Growth: {revenue.get('overall_growth', 'N/A')}%",
                f"- Best Period: {revenue.get('max_period')}",
                f"- Worst Period: {revenue.get('min_period')}",
            ])

        # Expenses
        if expenses.get("available"):
            lines.extend([
                "\nEXPENSES:",
                f"- Total Expenses: ${expenses['total']:,.2f}",
                f"- Average Expenses: ${expenses['mean']:,.2f}",
                f"- Expense Growth: {expenses.get('overall_growth', 'N/A')}%",
            ])

            if expenses.get("spikes"):
                lines.append(
                    f"- Expense Spikes Detected: {len(expenses['spikes'])}"
                )

        # Trends
        if trends:
            lines.append("\nTRENDS:")
            for metric, trend in trends.items():
                lines.append(
                    f"- {metric.title()}: {trend['strength']} {trend['direction']} trend"
                )

        # Anomalies
        if anomalies:
            lines.append(f"\nANOMALIES DETECTED: {len(anomalies)}")

        lines.append(
            "\nGenerate a polished strategic financial narrative."
        )

        return "\n".join(lines)

    # ============================================================
    # PARSE PREMIUM AI RESPONSE
    # ============================================================
    def _parse_narrative(self, text: str) -> dict:
        sections = {}
        current_section = "overview"
        buffer = []

        for line in text.split("\n"):
            stripped = line.strip()

            if not stripped:
                continue

            if (
                stripped.startswith("##")
                or stripped.endswith(":")
                or stripped.startswith("**")
            ):
                if buffer:
                    sections[current_section] = " ".join(buffer).strip()

                current_section = (
                    stripped.strip("#*: ")
                    .lower()
                    .replace(" ", "_")
                )

                buffer = []

            else:
                buffer.append(stripped)

        if buffer:
            sections[current_section] = " ".join(buffer).strip()

        return {
            "full_text": text,
            "sections": sections,
            "fallback": False,
        }

    # ============================================================
    # FALLBACK ENGINE
    # ============================================================
    def _fallback_narrative(self, analysis: dict) -> dict:
        kpis = analysis.get("kpis", {})
        revenue = analysis.get("revenue", {})
        expenses = analysis.get("expenses", {})
        anomalies = analysis.get("anomalies", [])
        trends = analysis.get("trends", {})

        parts = []

        # --------------------------------------------------------
        # EXECUTIVE SUMMARY
        # --------------------------------------------------------
        parts.append("## Executive Summary")

        if kpis.get("total_revenue") and kpis.get("total_expenses"):
            total_revenue = kpis["total_revenue"]
            total_expenses = kpis["total_expenses"]
            margin = kpis.get("profit_margin", 0) or 0

            if margin > 20:
                health = "strong"
            elif margin > 10:
                health = "moderate"
            else:
                health = "under pressure"

            parts.append(
                f"The business generated ${total_revenue:,.0f} in total revenue "
                f"against ${total_expenses:,.0f} in expenses, resulting in a "
                f"{margin:.1f}% profit margin. Overall financial performance "
                f"is considered {health}, with "
                f"{'sustainable profitability trends' if margin > 15 else 'material operational challenges requiring intervention'}."
            )

        else:
            parts.append(
                "Financial data completeness is limited, but sufficient indicators "
                "support meaningful trend analysis."
            )

        # --------------------------------------------------------
        # REVENUE INSIGHTS
        # --------------------------------------------------------
        if revenue.get("available"):
            parts.append("\n## Revenue Insights")

            growth = revenue.get("overall_growth")

            if growth is None:
                growth_text = "remained relatively stable"
            elif growth > 0:
                growth_text = f"grew by {growth:.1f}%"
            else:
                growth_text = f"declined by {abs(growth):.1f}%"

            parts.append(
                f"Revenue {growth_text} during the reporting horizon, averaging "
                f"${revenue['mean']:,.0f} per period. Peak performance occurred "
                f"in {revenue.get('max_period')}, while the weakest results were "
                f"recorded in {revenue.get('min_period')}."
            )

        # --------------------------------------------------------
        # EXPENSE ANALYSIS
        # --------------------------------------------------------
        if expenses.get("available"):
            parts.append("\n## Expense Analysis")

            if expenses.get("spikes"):
                parts.append(
                    f"Expense volatility remains elevated, with "
                    f"{len(expenses['spikes'])} significant anomaly period(s) detected. "
                    f"Cost discipline and forensic variance analysis are recommended."
                )
            else:
                parts.append(
                    "Expense structures remained relatively controlled with "
                    "manageable operational variance."
                )

        # --------------------------------------------------------
        # RISK FLAGS
        # --------------------------------------------------------
        parts.append("\n## Risk Flags")

        if anomalies:
            high = [a for a in anomalies if a["severity"] == "high"]

            parts.append(
                f"{len(anomalies)} anomalies were identified, including "
                f"{len(high)} high-severity events. These deviations may indicate "
                f"market instability, operational inefficiency, or reporting inconsistency."
            )
        else:
            parts.append(
                "No critical anomalies were identified beyond standard financial thresholds."
            )

        # --------------------------------------------------------
        # STRATEGIC RECOMMENDATIONS
        # --------------------------------------------------------
        parts.append("\n## Strategic Recommendations")

        recommendations = []

        # Low profit margin
        if kpis.get("profit_margin", 100) < 15:
            recommendations.append(
                "1. Launch a cost-optimization initiative targeting the highest-variance expense categories."
            )

        # Revenue decline
        if trends.get("revenue", {}).get("direction") == "downward":
            recommendations.append(
                f"{len(recommendations)+1}. Convene a revenue recovery task force; current trajectory requires intervention."
            )

        # Expense spikes
        if expenses.get("spikes"):
            recommendations.append(
                f"{len(recommendations)+1}. Conduct forensic audits on anomaly-heavy reporting periods."
            )

        # Governance
        recommendations.append(
            f"{len(recommendations)+1}. Implement monthly variance reporting to strengthen forecasting and governance."
        )

        parts.extend(recommendations)

        # --------------------------------------------------------
        # PROFESSIONAL FOOTER
        # --------------------------------------------------------
        parts.append(
            "\nPrepared using FinanceNarrate AI analytical engine."
        )

        full_text = "\n".join(parts)

        return {
            "full_text": full_text,
            "sections": {
                "summary": full_text
            },
            "fallback": True,
        }
