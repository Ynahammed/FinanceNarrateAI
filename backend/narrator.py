print("UPDATED NARRATOR FILE LOADED")

from dotenv import load_dotenv
load_dotenv(dotenv_path=".env")

import os
import httpx

print("ENV GROQ KEY RAW:", os.getenv("GROQ_API_KEY"))

# ============================================================
# VALID GROQ CONFIG
# ============================================================
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.1-8b-instant"
# ============================================================
# SYSTEM PROMPT
# ============================================================
SYSTEM_PROMPT = """
You are an elite financial strategist and executive board advisor.

Generate:
- Executive Summary
- Revenue Insights
- Expense Analysis
- Risk Flags
- Strategic Recommendations

Use:
- Professional boardroom tone
- Strategic financial language
- Clear business recommendations
- Investor-grade narrative
"""


class FinanceNarrator:
    def __init__(self):
        self.groq_api_key = os.getenv(
            "GROQ_API_KEY",
            ""
        )

        print("======================================")
        print("FinanceNarrate AI Initialized")
        print(
            "GROQ KEY DETECTED:",
            bool(self.groq_api_key)
        )
        print(
            "GROQ MODEL:",
            GROQ_MODEL
        )
        print("======================================")

    # ============================================================
    # MAIN GENERATOR
    # ============================================================
    async def generate_narrative(
        self,
        analysis: dict
    ) -> dict:

        if self.groq_api_key:
            try:
                result = await self._generate_groq_narrative(
                    analysis
                )

                result["full_text"] = (
                    "[GROQ ACTIVE]\n\n"
                    + result["full_text"]
                )

                return result

            except Exception as e:
                print(
                    "GROQ FAILED:",
                    str(e)
                )

                return {
                    "full_text": (
                        f"GROQ ERROR: {str(e)}"
                    ),
                    "fallback": True,
                    "source": "Groq Failure Debug"
                }

        return {
            "full_text": (
                "NO GROQ API KEY DETECTED"
            ),
            "fallback": True,
            "source": "No API Key"
        }

    # ============================================================
    # GROQ GENERATOR
    # ============================================================
    async def _generate_groq_narrative(
        self,
        analysis: dict
    ) -> dict:

        prompt = self._build_prompt(
            analysis
        )

        headers = {
            "Authorization": (
                f"Bearer {self.groq_api_key}"
            ),
            "Content-Type": (
                "application/json"
            )
        }

        # ========================================================
        # SHORT SAFE PROMPT
        # ========================================================
        full_prompt = f"""
{SYSTEM_PROMPT}

Financial Dataset:
{prompt}
"""

        # ========================================================
        # SIMPLIFIED PAYLOAD
        # ========================================================
        payload = {
            "model": GROQ_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
            "temperature": 0.3
        }

        async with httpx.AsyncClient(
            timeout=60.0
        ) as client:

            response = await client.post(
                GROQ_API_URL,
                headers=headers,
                json=payload
            )

            print(
                "GROQ STATUS CODE:",
                response.status_code
            )

            print(
                "GROQ RESPONSE BODY:",
                response.text
            )

            response.raise_for_status()

            data = response.json()

            if (
                "choices" not in data
                or not data["choices"]
            ):
                raise ValueError(
                    f"Unexpected GROQ response: {data}"
                )

            narrative_text = (
                data["choices"][0]
                ["message"]
                ["content"]
            )

            print(
                "RAW GROQ OUTPUT:"
            )

            print(
                narrative_text[:1000]
            )

            return {
                "full_text": narrative_text,
                "fallback": False,
                "source": "Groq Llama3"
            }

    # ============================================================
    # PROMPT BUILDER
    # ============================================================
    def _build_prompt(
        self,
        analysis: dict
    ) -> str:

        kpis = analysis.get(
            "kpis",
            {}
        )

        revenue = analysis.get(
            "revenue",
            {}
        )

        expenses = analysis.get(
            "expenses",
            {}
        )

        anomalies = analysis.get(
            "anomalies",
            []
        )

        lines = []

        # --------------------------------------------------------
        # KPI SUMMARY
        # --------------------------------------------------------
        if kpis:
            lines.append(
                "KEY METRICS:"
            )

            for key, value in kpis.items():
                if value is None:
                    continue

                label = (
                    key.replace(
                        "_",
                        " "
                    ).title()
                )

                try:
                    if (
                        "margin" in key
                        or "growth" in key
                        or "ratio" in key
                    ):
                        lines.append(
                            f"{label}: {value:.2f}%"
                        )
                    else:
                        lines.append(
                            f"{label}: ${value:,.2f}"
                        )

                except Exception:
                    lines.append(
                        f"{label}: {value}"
                    )

        # --------------------------------------------------------
        # REVENUE
        # --------------------------------------------------------
        if revenue.get("available"):
            lines.extend([
                "",
                "REVENUE:",
                f"Total Revenue: ${revenue['total']:,.0f}",
                f"Revenue Growth: {revenue.get('overall_growth', 'N/A')}%",
                f"Peak Period: {revenue.get('max_period')}",
                f"Weakest Period: {revenue.get('min_period')}",
            ])

        # --------------------------------------------------------
        # EXPENSES
        # --------------------------------------------------------
        if expenses.get("available"):
            lines.extend([
                "",
                "EXPENSES:",
                f"Total Expenses: ${expenses['total']:,.0f}",
                f"Expense Growth: {expenses.get('overall_growth', 'N/A')}%",
            ])

        # --------------------------------------------------------
        # ANOMALIES
        # --------------------------------------------------------
        lines.extend([
            "",
            f"Anomalies Detected: {len(anomalies)}"
        ])

        return "\n".join(lines)