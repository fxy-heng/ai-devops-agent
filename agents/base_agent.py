"""Agent 基类 — 统一 LLM 调用、工具注册、推理链管理。"""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class ToolCall(BaseModel):
    """单次工具调用"""
    tool: str
    params: dict
    result: Any | None = None


class Hypothesis(BaseModel):
    """推理假设"""
    id: str
    description: str
    probability: float = 0.0
    evidence: list[str] = []
    verified: bool | None = None


class AgentResult(BaseModel):
    """Agent 统一返回"""
    success: bool
    summary: str
    detail: dict = {}
    tool_calls: list[ToolCall] = []
    hypotheses: list[Hypothesis] = []


class BaseAgent(ABC):
    """Agent 基类

    每个 Agent 拥有:
    - LLM 调用能力
    - 工具注册表
    - 推理链追踪
    """

    def __init__(self, name: str, llm_model: str = "gpt-4"):
        self.name = name
        self.llm_model = llm_model
        self.tools: dict[str, callable] = {}
        self.history: list[ToolCall] = []

    def register_tool(self, name: str, func: callable):
        """注册工具到 Agent"""
        self.tools[name] = func

    def call_tool(self, tool_name: str, **params) -> Any:
        """调用工具并记录历史"""
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not registered")
        result = self.tools[tool_name](**params)
        call = ToolCall(tool=tool_name, params=params, result=result)
        self.history.append(call)
        return result

    @abstractmethod
    def run(self, context: dict) -> AgentResult:
        """执行 Agent 主逻辑"""
        ...
