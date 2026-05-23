"""Anti-Money Laundering (AML) compliance analyzer."""

from src.analyzers.base import BaseAnalyzer


class AMLAnalyzer(BaseAnalyzer):
    """Detect AML red flags and compliance gaps using deep reasoning."""

    def __init__(self, mimo_client):
        super().__init__(mimo_client)
        self.max_reasoning_steps = 12

    def build_prompt(self, document: str, context: dict) -> str:
        return f"""You are an AML/KYC compliance expert with 15 years of experience.

Analyze this document for Anti-Money Laundering compliance:

DOCUMENT:
{document[:8000]}

REASONING CHAIN:
Step 1: Identify all entities, transactions, and relationships mentioned
Step 2: Map transaction flows and identify unusual patterns
Step 3: Check against FATF red flag indicators
Step 4: Screen for sanctions list matches (OFAC, EU, UN)
Step 5: Evaluate beneficial ownership transparency
Step 6: Assess transaction monitoring adequacy
Step 7: Check suspicious activity reporting (SAR) procedures
Step 8: Evaluate customer due diligence (CDD/EDD) gaps
Step 9: Identify layering, structuring, or smurfing indicators
Step 10: Cross-reference with typology databases
Step 11: Calculate composite risk score
Step 12: Generate actionable compliance report

Each step must include specific regulatory references (FATF Recommendations, EU AMLD, BSA).
Mark "complete": true when analysis is thorough."""

    def synthesize(self, framework, reasoning_steps: list):
        from src.agents.compliance_agent import ComplianceResult

        total_tokens = sum(s["tokens"] for s in reasoning_steps)
        violations = []
        recommendations = []

        for step in reasoning_steps:
            analysis = step["analysis"]
            if any(kw in str(analysis).lower() for kw in ["red flag", "suspicious", "violation", "risk"]):
                violations.append(str(analysis))
            if "recommend" in str(analysis).lower():
                recommendations.append(str(analysis))

        risk_score = self._extract_risk_score(str(reasoning_steps[-1]["analysis"]))

        return ComplianceResult(
            framework=framework,
            risk_score=risk_score,
            violations=violations[:10],
            recommendations=recommendations[:10],
            reasoning_chain=[s["analysis"] for s in reasoning_steps],
            tokens_used=total_tokens,
            confidence=0.89,
        )
