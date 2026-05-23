"""Smart contract risk analyzer for MiCA/DORA compliance."""

from src.analyzers.base import BaseAnalyzer


class ContractRiskAnalyzer(BaseAnalyzer):
    """Analyze smart contracts and DeFi protocols for regulatory compliance."""

    def __init__(self, mimo_client):
        super().__init__(mimo_client)
        self.max_reasoning_steps = 10

    def build_prompt(self, document: str, context: dict) -> str:
        chain = context.get("chain", "ethereum")
        return f"""You are a crypto-regulatory compliance expert specializing in MiCA and DORA.

Analyze this smart contract / DeFi protocol for regulatory compliance:

DOCUMENT/CONTRACT:
{document[:8000]}

CHAIN: {chain}
CONTEXT: {context}

ANALYSIS PIPELINE:
Step 1: Identify token type (utility, payment, asset-referenced, e-money)
Step 2: Assess MiCA classification and whitepaper requirements
Step 3: Evaluate reserve backing and redemption rights
Step 4: Check for market abuse provisions
Step 5: Analyze governance and operational resilience (DORA)
Step 6: Assess ICT risk management framework
Step 7: Review third-party provider dependencies
Step 8: Check incident reporting mechanisms
Step 9: Evaluate cross-border service provisions
Step 10: Calculate regulatory risk score and compliance gap analysis

Output JSON per step with: step, finding, regulation_ref, severity (low/medium/high/critical)
Mark "complete": true when all steps analyzed."""

    def synthesize(self, framework, reasoning_steps: list):
        from src.agents.compliance_agent import ComplianceResult

        total_tokens = sum(s["tokens"] for s in reasoning_steps)
        violations = []
        recommendations = []

        for step in reasoning_steps:
            analysis = str(step["analysis"])
            if any(kw in analysis.lower() for kw in ["critical", "high", "violation", "non-compliant"]):
                violations.append(analysis)
            if "recommend" in analysis.lower() or "should" in analysis.lower():
                recommendations.append(analysis)

        risk_score = self._extract_risk_score(str(reasoning_steps[-1]["analysis"]))

        return ComplianceResult(
            framework=framework,
            risk_score=risk_score,
            violations=violations[:10],
            recommendations=recommendations[:10],
            reasoning_chain=[s["analysis"] for s in reasoning_steps],
            tokens_used=total_tokens,
            confidence=0.87,
        )
