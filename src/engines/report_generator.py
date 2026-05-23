"""Generate compliance reports in multiple formats."""

import json
from datetime import datetime
from typing import Optional


class ReportGenerator:
    """Generate structured compliance reports from analysis results."""

    def __init__(self, template_dir: str = None):
        self.template_dir = template_dir

    def generate_json(self, report: dict) -> str:
        """Generate JSON compliance report."""
        return json.dumps(report, indent=2, default=str)

    def generate_markdown(self, report: dict) -> str:
        """Generate Markdown compliance report."""
        md = f"""# Compliance Analysis Report
Generated: {report.get('timestamp', 'N/A')}
Duration: {report.get('duration_ms', 0)}ms
Document Size: {report.get('document_length', 0)} chars

## Overall Risk Score: {report.get('overall_risk_score', 0):.1%}

## Framework Results

| Framework | Risk Score | Violations | Tokens Used | Confidence |
|-----------|-----------|------------|-------------|------------|
"""
        for r in report.get("results", []):
            risk_emoji = "🔴" if r["risk_score"] > 0.7 else "🟡" if r["risk_score"] > 0.4 else "🟢"
            md += f"| {r['framework'].upper()} | {risk_emoji} {r['risk_score']:.1%} | {r['violations_count']} | {r['tokens_used']:,} | {r['confidence']:.0%} |\n"

        md += f"""
## Token Usage Summary
- **Total Tokens Used:** {report.get('total_tokens_used', 0):,}
- **Frameworks Analyzed:** {report.get('frameworks_analyzed', 0)}

## Critical Violations
"""
        for v in report.get("critical_violations", []):
            md += f"- ⚠️ {v[:200]}\n"

        if not report.get("critical_violations"):
            md += "✅ No critical violations found.\n"

        return md

    def generate_summary(self, engine_summary: dict) -> str:
        """Generate a summary dashboard of all analyses."""
        return f"""## 📊 Compliance Engine Summary

- **Total Analyses:** {engine_summary.get('total_analyses', 0)}
- **Total Tokens Consumed:** {engine_summary.get('total_tokens_used', 0):,}
- **Average Risk Score:** {engine_summary.get('average_risk_score', 0):.1%}
- **Critical Violations Found:** {engine_summary.get('total_critical_violations', 0)}
- **Alerts Triggered:** {engine_summary.get('alerts_triggered', 0)}
"""
