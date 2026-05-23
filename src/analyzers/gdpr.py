"""GDPR compliance analyzer with deep reasoning chain."""

from src.analyzers.base import BaseAnalyzer


class GDPRAnalyzer(BaseAnalyzer):
    """Analyze documents for GDPR compliance violations."""

    MAX_REASONING_STEPS = 10

    def __init__(self, mimo_client):
        super().__init__(mimo_client)
        self.max_reasoning_steps = self.MAX_REASONING_STEPS

    def build_prompt(self, document: str, context: dict) -> str:
        return f"""You are a GDPR compliance expert. Analyze the following document for GDPR violations.

DOCUMENT:
{document[:8000]}

ANALYSIS STEPS:
1. Identify all personal data processing activities
2. Check lawful basis for each processing activity (Art. 6)
3. Evaluate data subject rights provisions (Art. 15-22)
4. Assess data transfer mechanisms (Chapter V)
5. Review data protection impact assessment needs (Art. 35)
6. Check breach notification procedures (Art. 33-34)
7. Evaluate data retention policies
8. Identify cross-border transfer risks
9. Calculate overall risk score (0-100)
10. Provide specific remediation steps

For each step, provide detailed analysis with specific GDPR article references.
Output format: JSON with keys: step, analysis, articles_referenced, risk_flag
Mark "complete": true when all steps are done."""

    def synthesize(self, framework, reasoning_steps: list):
        from src.agents.compliance_agent import ComplianceResult

        total_tokens = sum(s["tokens"] for s in reasoning_steps)
        violations = []
        recommendations = []
        
        for step in reasoning_steps:
            analysis = step["analysis"]
            if "violation" in analysis.lower():
                violations.append(analysis)
            if "recommend" in analysis.lower() or "remediat" in analysis.lower():
                recommendations.append(analysis)

        risk_score = self._extract_risk_score(str(reasoning_steps[-1]["analysis"]))

        return ComplianceResult(
            framework=framework,
            risk_score=risk_score,
            violations=violations,
            recommendations=recommendations,
            reasoning_chain=[s["analysis"] for s in reasoning_steps],
            tokens_used=total_tokens,
            confidence=0.92,
        )
