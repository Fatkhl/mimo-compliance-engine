"""MiMo Compliance Agent — Orchestrates multi-framework compliance analysis."""

import asyncio
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ComplianceFramework(Enum):
    GDPR = "gdpr"
    SOX = "sox"
    KYC_AML = "kyc_aml"
    PCI_DSS = "pci_dss"
    ISO_27001 = "iso_27001"
    HIPAA = "hipaa"
    MiCA = "mica"
    DORA = "dora"


@dataclass
class ComplianceResult:
    framework: ComplianceFramework
    risk_score: float
    violations: list
    recommendations: list
    reasoning_chain: list
    tokens_used: int
    confidence: float


class ComplianceAgent:
    """Multi-framework compliance agent powered by MiMo deep reasoning."""

    def __init__(self, mimo_client, frameworks: list[ComplianceFramework] = None):
        self.mimo = mimo_client
        self.frameworks = frameworks or list(ComplianceFramework)
        self.analyzers = {}
        self._load_analyzers()

    def _load_analyzers(self):
        """Initialize framework-specific analyzers."""
        from src.analyzers.gdpr import GDPRAnalyzer
        from src.analyzers.aml import AMLAnalyzer
        from src.analyzers.contract_risk import ContractRiskAnalyzer
        from src.analyzers.kyc import KYCAnalyzer

        self.analyzers = {
            ComplianceFramework.GDPR: GDPRAnalyzer(self.mimo),
            ComplianceFramework.KYC_AML: AMLAnalyzer(self.mimo),
            ComplianceFramework.MiCA: ContractRiskAnalyzer(self.mimo),
            ComplianceFramework.DORA: KYCAnalyzer(self.mimo),
        }

    async def analyze(self, document: str, context: dict = None) -> list[ComplianceResult]:
        """Run full compliance analysis across all frameworks."""
        tasks = []
        for framework in self.frameworks:
            analyzer = self.analyzers.get(framework)
            if analyzer:
                tasks.append(self._analyze_framework(analyzer, document, framework, context))

        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [r for r in results if isinstance(r, ComplianceResult)]

    async def _analyze_framework(self, analyzer, document, framework, context):
        """Analyze document against a single framework with long-chain reasoning."""
        prompt = analyzer.build_prompt(document, context or {})
        
        reasoning_steps = []
        for step in range(analyzer.max_reasoning_steps):
            response = await self.mimo.reason(
                prompt=prompt if step == 0 else reasoning_steps[-1]["next_prompt"],
                chain_of_thought=True,
                max_tokens=8192,
                temperature=0.1,
            )
            reasoning_steps.append({
                "step": step + 1,
                "analysis": response.content,
                "tokens": response.usage.total_tokens,
            })
            if response.content.get("complete"):
                break

        return analyzer.synthesize(framework, reasoning_steps)
