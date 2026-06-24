"""Adapter for CrewAI (https://docs.crewai.com/)."""
from __future__ import annotations

import os
from typing import Any

from .base import AdapterInfo, AdapterStatus, DelegationResult, ExternalAgentAdapter


class CrewAIAdapter(ExternalAgentAdapter):
    """Delegates tasks to CrewAI via a single-agent crew."""

    @property
    def name(self) -> str:
        return "crewai"

    @property
    def display_name(self) -> str:
        return "CrewAI"

    async def check_availability(self) -> bool:
        try:
            import crewai  # noqa: F401
            return bool(os.environ.get("OPENAI_API_KEY"))
        except ImportError:
            return False

    async def delegate(self, task: str, context: dict[str, Any] | None = None) -> DelegationResult:
        try:
            from crewai import Agent, Crew, Task

            role = (context or {}).get("role", "General Assistant")
            goal = (context or {}).get("goal", "Complete the assigned task accurately and efficiently.")
            backstory = (context or {}).get("backstory", "An experienced AI assistant capable of handling diverse tasks.")
            llm_model = (context or {}).get("model", "gpt-4o")

            agent = Agent(
                role=role,
                goal=goal,
                backstory=backstory,
                llm=llm_model,
                verbose=False,
            )

            crew_task = Task(
                description=task,
                expected_output="A thorough and accurate response to the task.",
                agent=agent,
            )

            crew = Crew(
                agents=[agent],
                tasks=[crew_task],
                verbose=False,
            )

            # CrewAI kickoff is synchronous; run in executor to avoid blocking event loop
            import asyncio
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, crew.kickoff)

            output = str(result) if result is not None else ""
            return DelegationResult(
                success=True,
                output=output,
                metadata={"adapter": self.name, "role": role},
            )
        except Exception as e:
            return DelegationResult(success=False, output="", error=str(e))

    def get_info(self) -> AdapterInfo:
        try:
            import crewai  # noqa: F401
            crewai_available = True
        except ImportError:
            crewai_available = False

        has_key = bool(os.environ.get("OPENAI_API_KEY"))
        available = crewai_available and has_key

        return AdapterInfo(
            name=self.name,
            display_name=self.display_name,
            version="1.0",
            status=AdapterStatus.AVAILABLE if available else AdapterStatus.UNAVAILABLE,
            capabilities=["multi_agent", "role_playing", "tool_use", "planning"],
            config={
                "requires_package": "crewai",
                "requires_env": "OPENAI_API_KEY",
                "package_installed": crewai_available,
            },
        )
