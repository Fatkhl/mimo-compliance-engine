"""Base analyzer class for compliance frameworks."""

from abc import ABC, abstractmethod


class BaseAnalyzer(ABC):
    """Base class for all compliance framework analyzers."""

    def __init__(self, mimo_client):
        self.mimo = mimo_client
        self.max_reasoning_steps = 12

    @abstractmethod
    def build_prompt(self, document: str, context: dict) -> str:
        """Build the initial reasoning prompt for this framework."""
        pass

    @abstractmethod
    def synthesize(self, framework, reasoning_steps: list):
        """Synthesize final compliance result from reasoning chain."""
        pass

    def _extract_risk_score(self, analysis: str) -> float:
        """Extract numerical risk score from MiMo analysis."""
        import re
        match = re.search(r"risk[_\s]?score[:\s]*(\d+(?:\.\d+)?)", analysis, re.IGNORECASE)
        if match:
            score = float(match.group(1))
            return min(max(score / 100, 0.0), 1.0) if score > 1 else score
        return 0.5
