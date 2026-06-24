"""External AI agent framework adapters — MCP tools."""
from __future__ import annotations

import asyncio
import json
from typing import Any

from fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    """Register all external-agent MCP tools."""

    @mcp.tool()
    def external_agent_list() -> dict[str, Any]:
        """列出所有已注册的外部AI Agent适配器及其可用状态。

        返回注册表中所有适配器的信息，包括名称、版本、状态和能力列表。
        """
        from aiteam.adapters import registry

        all_infos = registry.list_all()

        async def _check_available():
            return await registry.list_available()

        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Already in async context — use a thread
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, registry.list_available())
                    available_infos = future.result(timeout=10)
            else:
                available_infos = loop.run_until_complete(registry.list_available())
        except Exception:
            available_infos = []

        available_names = {info.name for info in available_infos}

        return {
            "total": len(all_infos),
            "available_count": len(available_infos),
            "adapters": [
                {
                    "name": info.name,
                    "display_name": info.display_name,
                    "version": info.version,
                    "status": info.status,
                    "capabilities": info.capabilities,
                    "is_available": info.name in available_names,
                    "config": info.config,
                }
                for info in all_infos
            ],
        }

    @mcp.tool()
    def external_agent_delegate(
        adapter_name: str,
        task: str,
        context_json: str = "",
    ) -> dict[str, Any]:
        """将任务委派给指定的外部AI Agent框架执行。

        Args:
            adapter_name: 适配器名称，如 "openai-agents" 或 "crewai"
            task: 要委派的任务描述
            context_json: 可选的JSON字符串，传递给适配器的上下文参数
                         (例如 model, system prompt, role 等)
        """
        from aiteam.adapters import registry

        adapter = registry.get(adapter_name)
        if adapter is None:
            return {
                "success": False,
                "error": f"适配器 '{adapter_name}' 未找到。请先调用 external_agent_register_defaults 注册默认适配器。",
                "output": "",
            }

        context: dict[str, Any] | None = None
        if context_json.strip():
            try:
                context = json.loads(context_json)
            except json.JSONDecodeError as e:
                return {
                    "success": False,
                    "error": f"context_json 解析失败: {e}",
                    "output": "",
                }

        async def _delegate():
            return await adapter.delegate(task, context)

        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, adapter.delegate(task, context))
                    result = future.result(timeout=120)
            else:
                result = loop.run_until_complete(adapter.delegate(task, context))
        except Exception as e:
            return {"success": False, "error": str(e), "output": ""}

        return {
            "success": result.success,
            "output": result.output,
            "metadata": result.metadata,
            "error": result.error,
            "adapter": adapter_name,
        }

    @mcp.tool()
    def external_agent_status(adapter_name: str) -> dict[str, Any]:
        """检查指定外部AI Agent适配器的可用状态。

        Args:
            adapter_name: 适配器名称，如 "openai-agents" 或 "crewai"
        """
        from aiteam.adapters import registry

        adapter = registry.get(adapter_name)
        if adapter is None:
            return {
                "found": False,
                "available": False,
                "error": f"适配器 '{adapter_name}' 未注册。",
            }

        info = adapter.get_info()

        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, adapter.check_availability())
                    available = future.result(timeout=10)
            else:
                available = loop.run_until_complete(adapter.check_availability())
        except Exception as e:
            return {
                "found": True,
                "available": False,
                "error": str(e),
                "info": {
                    "name": info.name,
                    "display_name": info.display_name,
                    "status": info.status,
                    "capabilities": info.capabilities,
                    "config": info.config,
                },
            }

        return {
            "found": True,
            "available": available,
            "info": {
                "name": info.name,
                "display_name": info.display_name,
                "version": info.version,
                "status": info.status,
                "capabilities": info.capabilities,
                "config": info.config,
            },
        }

    @mcp.tool()
    def external_agent_register_defaults() -> dict[str, Any]:
        """注册所有内置的外部AI Agent适配器（OpenAI Agents SDK、CrewAI）到注册表。

        这是使用外部适配器的第一步，调用后可通过 external_agent_list 查看注册状态。
        """
        from aiteam.adapters import registry
        from aiteam.adapters.openai_agents import OpenAIAgentsAdapter
        from aiteam.adapters.crewai_adapter import CrewAIAdapter

        adapters = [
            OpenAIAgentsAdapter(),
            CrewAIAdapter(),
        ]

        registered = []
        for adapter in adapters:
            registry.register(adapter)
            registered.append(adapter.name)

        return {
            "registered": registered,
            "total": len(registered),
            "message": f"已注册 {len(registered)} 个适配器: {', '.join(registered)}。请调用 external_agent_list 查看可用状态。",
        }
