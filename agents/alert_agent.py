"""异常感知 Agent — 告警聚合 + 上下文收集"""

from agents.base_agent import BaseAgent, AgentResult


class AlertAgent(BaseAgent):
    """收到告警后，自动收集相关上下文信息"""

    def __init__(self, llm_model: str = "gpt-4"):
        super().__init__(name="AlertAgent", llm_model=llm_model)

    def run(self, context: dict) -> AgentResult:
        alert = context.get("alert", {})
        service = alert.get("service", "unknown")
        time_start = alert.get("time_start")
        time_end = alert.get("time_end")

        # 并行收集上下文
        context_info = {
            "service": service,
            "alert_type": alert.get("type"),
            "severity": alert.get("severity"),
            "time_window": f"{time_start} ~ {time_end}",
            "error_rate": self.call_tool("metrics_query", metric="error_rate", service=service),
            "latency_p99": self.call_tool("metrics_query", metric="latency_p99", service=service),
            "pod_status": self.call_tool("kubectl_get_pods", namespace="prod", label=f"app={service}"),
            "recent_logs": self.call_tool("loki_query", service=service, window="15m"),
            "recent_deploys": self.call_tool("git_recent_commits", repo=service, days=1),
        }

        return AgentResult(
            success=True,
            summary=f"[AlertAgent] 告警上下文已收集: {service}",
            detail=context_info,
        )
