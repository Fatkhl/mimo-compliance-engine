"""KYC (Know Your Customer) compliance analyzer."""

from src.analyzers.base import BaseAnalyzer


class KYCAnalyzer(BaseAnalyzer):
    """Analyze KYC procedures and customer due diligence compliance."""

    def __init__(self, mimo_client):
        super().__init__(mimo_client)
        self.max_reasoning_steps = 8

    def build_prompt(self, document: str, context: dict) -> str:
        return f"""You are a KYC compliance specialist with expertise in global identity verification standards.

Analyze the following KYC documentation/procedures:

DOCUMENT:
{document[:8000]}

ANALYSIS STEPS:
Step 1: Evaluate identity verification methods (CIP - Customer Identification Program)
Step 2: Assess customer due diligence (CDD) procedures
Step 3: Check enhanced due diligence (EDD) triggers for high-risk customers
Step 4: Review ongoing monitoring and periodic review processes
Step 5: Evaluate PEP (Politically Exposed Persons) screening
Step 6: Check beneficial ownership identification (25% threshold)
Step 7: Assess record-keeping and data retention compliance
Step 8: Calculate overall KYC maturity score

Each step should reference specific regulations (FinCEN, FCA, MAS, etc.)
Mark "complete": true when all steps are thoroughly analyzed."""

    def synthesize(self, framework, reasoning_steps: list):
        from src.agents.compliance_agent import ComplianceResult

        total_tokens = sum(s["tokens"] for s in reasoning_steps)
        violations = []
        recommendations = []

        for step in reasoning_steps:
            analysis = str(step["analysis"])
            if any(kw in analysis.lower() for kw in ["gap", "deficiency", "missing", "inadequate"]):
                violations.append(analysis)
            if "recommend" in analysis.lower() or "improve" in analysis.lower():
                recommendations.append(analysis)

        risk_score = self._extract_risk_score(str(reasoning_steps[-1]["analysis"]))

        return ComplianceResult(
            framework=framework,
            risk_score=risk_score,
            violations=violations[:10],
            recommendations=recommendations[:10],
            reasoning_chain=[s["analysis"] for s in reasoning_steps],
            tokens_used=total_tokens,
            confidence=0.91,
        )
