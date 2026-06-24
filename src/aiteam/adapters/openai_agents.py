"""Adapter for OpenAI Agents SDK (https://platform.openai.com/docs/guides/agents)."""
from __future__ import annotations

import os
from typing import Any

from .base import AdapterInfo, AdapterStatus, DelegationResult, ExternalAgentAdapter


class OpenAIAgentsAdapter(ExternalAgentAdapter):
    """Delegates tasks to OpenAI Agents SDK."""

    @property
    def name(self) -> str:
        return "openai-agents"

    @property
    def display_name(self) -> str:
        return "OpenAI Agents SDK"

    async def check_availability(self) -> bool:
        try:
            import openai  # noqa: F401
            return bool(os.environ.get("OPENAI_API_KEY"))
        except ImportError:
            return False

    async def delegate(self, task: str, context: dict[str, Any] | None = None) -> DelegationResult:
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI()
            # Simple completion delegation — extend for full Agents SDK when available
            response = await client.chat.completions.create(
                model=context.get("model", "gpt-4o") if context else "gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": context.get("system", "You are a helpful assistant.") if context else "You are a helpful assistant.",
                    },
                    {"role": "user", "content": task},
                ],
            )
            return DelegationResult(
                success=True,
                output=response.choices[0].message.content or "",
                metadata={
                    "model": response.model,
                    "usage": response.usage.model_dump() if response.usage else {},
                },
            )
        except Exception as e:
            return DelegationResult(success=False, output="", error=str(e))

    def get_info(self) -> AdapterInfo:
        has_key = bool(os.environ.get("OPENAI_API_KEY"))
        return AdapterInfo(
            name=self.name,
            display_name=self.display_name,
            version="1.0",
            status=AdapterStatus.AVAILABLE if has_key else AdapterStatus.UNAVAILABLE,
            capabilities=["tool_use", "multi_agent", "streaming", "function_calling"],
            config={"requires_env": "OPENAI_API_KEY"},
        )
