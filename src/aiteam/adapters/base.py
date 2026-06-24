"""Base classes for external AI agent framework adapters."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AdapterStatus(str, Enum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    ERROR = "error"


@dataclass
class AdapterInfo:
    name: str           # e.g. "openai-agents", "crewai", "autogen"
    display_name: str
    version: str
    status: AdapterStatus
    capabilities: list[str]  # e.g. ["tool_use", "multi_agent", "streaming"]
    config: dict[str, Any] = field(default_factory=dict)


@dataclass
class DelegationResult:
    success: bool
    output: str
    metadata: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


class ExternalAgentAdapter(ABC):
    """Base class for external AI agent framework adapters."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def display_name(self) -> str: ...

    @abstractmethod
    async def check_availability(self) -> bool: ...

    @abstractmethod
    async def delegate(self, task: str, context: dict[str, Any] | None = None) -> DelegationResult: ...

    @abstractmethod
    def get_info(self) -> AdapterInfo: ...


class AdapterRegistry:
    """Singleton registry for external agent adapters."""

    def __init__(self):
        self._adapters: dict[str, ExternalAgentAdapter] = {}

    def register(self, adapter: ExternalAgentAdapter) -> None:
        self._adapters[adapter.name] = adapter

    def get(self, name: str) -> ExternalAgentAdapter | None:
        return self._adapters.get(name)

    def list_all(self) -> list[AdapterInfo]:
        return [a.get_info() for a in self._adapters.values()]

    async def list_available(self) -> list[AdapterInfo]:
        result = []
        for adapter in self._adapters.values():
            if await adapter.check_availability():
                result.append(adapter.get_info())
        return result


registry = AdapterRegistry()
