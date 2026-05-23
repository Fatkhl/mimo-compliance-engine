"""MiMo API Client — Handles communication with Xiaomi MiMo inference API."""

import asyncio
import logging
from dataclasses import dataclass
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

MIMO_API_BASE = "https://api.mimo.xiaomi.com/v1"


@dataclass
class TokenUsage:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


@dataclass
class MiMoResponse:
    content: dict
    usage: TokenUsage
    reasoning_steps: int
    model: str


class MiMoClient:
    """
    Client for Xiaomi MiMo inference API.
    
    Supports chain-of-thought reasoning, multi-step analysis,
    and high-throughput token consumption for compliance workloads.
    """

    def __init__(self, api_key: str, model: str = "mimo-7b-reasoning", base_url: str = None):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url or MIMO_API_BASE
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            timeout=120.0,
        )
        self.total_tokens_used = 0

    async def reason(
        self,
        prompt: str,
        chain_of_thought: bool = True,
        max_tokens: int = 8192,
        temperature: float = 0.1,
    ) -> MiMoResponse:
        """
        Send a reasoning request to MiMo.
        
        Args:
            prompt: The analysis prompt
            chain_of_thought: Enable step-by-step reasoning
            max_tokens: Maximum output tokens
            temperature: Sampling temperature (low = more deterministic)
        """
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a compliance analysis expert. Think step by step. Output valid JSON.",
                },
                {"role": "user", "content": prompt},
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "extra": {"chain_of_thought": chain_of_thought},
        }

        try:
            response = await self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()

            usage = TokenUsage(
                prompt_tokens=data["usage"]["prompt_tokens"],
                completion_tokens=data["usage"]["completion_tokens"],
                total_tokens=data["usage"]["total_tokens"],
            )
            self.total_tokens_used += usage.total_tokens

            return MiMoResponse(
                content=data["choices"][0]["message"]["content"],
                usage=usage,
                reasoning_steps=data.get("usage", {}).get("reasoning_steps", 1),
                model=self.model,
            )
        except Exception as e:
            logger.error(f"MiMo API error: {e}")
            raise

    async def health_check(self) -> bool:
        """Check if MiMo API is accessible."""
        try:
            resp = await self.client.get("/models")
            return resp.status_code == 200
        except Exception:
            return False

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
