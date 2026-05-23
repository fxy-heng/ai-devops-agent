"""时间线 Agent — 将分散事件重建为时间线，识别因果链"""

from agents.base_agent import BaseAgent, AgentResult


class TimelineAgent(BaseAgent):
    """把告警、日志、发布、指标异常等事件按时间排序，识别级联关系"""

    def __init__(self, llm_model: str = "gpt-4"):
        super().__init__(name="TimelineAgent", llm_model=llm_model)

    def run(self, context: dict) -> AgentResult:
        events = []

        # 收集各类事件
        deploys = self.call_tool("change_query", service=context["service"], window=context["time_window"])
        events.extend(deploys)

        metric_anomalies = self.call_tool("metrics_anomalies", service=context["service"], window=context["time_window"])
        events.extend(metric_anomalies)

        pod_events = self.call_tool("kubectl_get_events", namespace="prod", service=context["service"])
        events.extend(pod_events)

        # 按时间排序
        events.sort(key=lambda e: e["timestamp"])

        # 识别因果关系
        causal_chain = self._infer_causality(events)

        return AgentResult(
            success=True,
            summary=f"[TimelineAgent] 时间线已重建，发现 {len(causal_chain)} 个因果环节",
            detail={
                "events": events,
                "causal_chain": causal_chain,
            },
        )

    def _infer_causality(self, events: list[dict]) -> list[dict]:
        """基于时间邻近性和领域规则推断因果链"""
        # 简化实现：相邻事件可能在因果上有关系
        chain = []
        for i in range(len(events) - 1):
            chain.append({
                "cause": events[i]["description"],
                "effect": events[i + 1]["description"],
                "lag_seconds": (events[i + 1]["timestamp"] - events[i]["timestamp"]).total_seconds(),
            })
        return chain
