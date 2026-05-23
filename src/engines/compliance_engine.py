"""Compliance Engine — Main orchestrator for continuous compliance monitoring."""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.agents.compliance_agent import ComplianceAgent, ComplianceFramework


logger = logging.getLogger(__name__)


class ComplianceEngine:
    """
    Continuous compliance monitoring engine.
    
    Orchestrates document ingestion, multi-framework analysis,
    report generation, and alert management.
    """

    def __init__(self, mimo_client, config: dict = None):
        self.mimo = mimo_client
        self.config = config or {}
        self.agent = ComplianceAgent(
            mimo_client,
            frameworks=self.config.get("frameworks", list(ComplianceFramework)),
        )
        self.results_history = []
        self.alerts = []
        self.running = False

    async def analyze_document(self, document: str, context: dict = None) -> dict:
        """Analyze a single document across all compliance frameworks."""
        start_time = datetime.now()
        logger.info(f"Starting compliance analysis — document length: {len(document)} chars")

        results = await self.agent.analyze(document, context)

        report = {
            "timestamp": start_time.isoformat(),
            "duration_ms": int((datetime.now() - start_time).total_seconds() * 1000),
            "document_length": len(document),
            "frameworks_analyzed": len(results),
            "total_tokens_used": sum(r.tokens_used for r in results),
            "overall_risk_score": sum(r.risk_score for r in results) / max(len(results), 1),
            "results": [
                {
                    "framework": r.framework.value,
                    "risk_score": round(r.risk_score, 3),
                    "violations_count": len(r.violations),
                    "recommendations_count": len(r.recommendations),
                    "tokens_used": r.tokens_used,
                    "confidence": r.confidence,
                }
                for r in results
            ],
            "critical_violations": [
                v for r in results for v in r.violations if "critical" in str(v).lower()
            ],
        }

        self.results_history.append(report)
        if report["overall_risk_score"] > 0.7:
            self.alerts.append({
                "timestamp": start_time.isoformat(),
                "risk_score": report["overall_risk_score"],
                "critical_count": len(report["critical_violations"]),
            })

        return report

    async def continuous_monitor(self, document_source, interval_seconds: int = 300):
        """Run continuous compliance monitoring on a document source."""
        self.running = True
        logger.info(f"Starting continuous monitoring — interval: {interval_seconds}s")

        while self.running:
            try:
                documents = await document_source.get_new_documents()
                for doc in documents:
                    report = await self.analyze_document(doc["content"], doc.get("context"))
                    yield report
            except Exception as e:
                logger.error(f"Monitoring error: {e}")

            await asyncio.sleep(interval_seconds)

    def stop(self):
        """Stop continuous monitoring."""
        self.running = False

    def get_summary(self) -> dict:
        """Get summary of all compliance analyses performed."""
        if not self.results_history:
            return {"status": "no_data"}

        return {
            "total_analyses": len(self.results_history),
            "total_tokens_used": sum(r["total_tokens_used"] for r in self.results_history),
            "average_risk_score": sum(r["overall_risk_score"] for r in self.results_history) / len(self.results_history),
            "total_critical_violations": sum(len(r["critical_violations"]) for r in self.results_history),
            "alerts_triggered": len(self.alerts),
        }
