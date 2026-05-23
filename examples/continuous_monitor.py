"""Example: Run continuous compliance monitoring."""

import asyncio
from src.engines.compliance_engine import ComplianceEngine
from src.utils.mimo_client import MiMoClient


async def main():
    client = MiMoClient(api_key="your-mimo-api-key")
    engine = ComplianceEngine(mimo_client=client)

    print("Starting continuous compliance monitoring...")
    print("Press Ctrl+C to stop.")

    async for report in engine.continuous_monitor(
        document_source=None,  # Replace with your document source
        interval_seconds=300,
    ):
        print(f"[{report['timestamp']}] Risk: {report['overall_risk_score']:.1%} | "
              f"Tokens: {report['total_tokens_used']:,} | "
              f"Critical: {len(report['critical_violations'])}")


if __name__ == "__main__":
    asyncio.run(main())
