"""根因分析 Agent — 假设驱动的长链推理"""

from agents.base_agent import BaseAgent, AgentResult, Hypothesis


class RCAAgent(BaseAgent):
    """基于 "假设 → 验证 → 排除 → 结论" 链路的根因分析"""

    def __init__(self, llm_model: str = "gpt-4"):
        super().__init__(name="RCAAgent", llm_model=llm_model)

    def diagnose(
        self,
        service: str,
        time_window: tuple[str, str],
        hypotheses: list[str] | None = None,
    ) -> AgentResult:
        """执行根因诊断"""
        if hypotheses is None:
            hypotheses = [
                "new version defect",
                "resource exhaustion",
                "slow SQL / connection pool",
                "downstream timeout",
                "config change",
            ]

        hyps = [Hypothesis(id=f"H{i+1}", description=h) for i, h in enumerate(hypotheses)]

        # 逐假设验证
        for hyp in hyps:
            evidence = self._verify_hypothesis(hyp, service, time_window)
            hyp.evidence = evidence
            hyp.verified = len(evidence) > 0

        verified = [h for h in hyps if h.verified]
        unverified = [h for h in hyps if not h.verified]

        best = max(verified, key=lambda h: len(h.evidence)) if verified else None

        return AgentResult(
            success=best is not None,
            summary=f"[RCAAgent] 根因: {best.description if best else '未确定'}",
            detail={
                "root_cause": best.description if best else None,
                "confidence": min(0.5 + len(best.evidence) * 0.1, 0.99) if best else 0.0,
                "evidence_chain": best.evidence if best else [],
                "verified_hypotheses": [h.description for h in verified],
                "excluded_hypotheses": [h.description for h in unverified],
            },
            hypotheses=hyps,
        )

    def _verify_hypothesis(self, hyp: Hypothesis, service: str, window: tuple) -> list[str]:
        """根据假设类型调用对应工具验证"""
        evidence = []
        h = hyp.description.lower()

        if "defect" in h or "version" in h:
            deploy_changes = self.call_tool("git_diff_metrics", service=service, window=window)
            if deploy_changes:
                evidence.append(f"发布后指标变化: {deploy_changes}")

        if "resource" in h or "cpu" in h or "memory" in h:
            resource = self.call_tool("metrics_query", metric="resource_usage", service=service)
            if resource:
                evidence.append(f"资源使用: {resource}")

        if "sql" in h or "connection" in h or "pool" in h:
            db_status = self.call_tool("db_slow_queries", service=service, window=window)
            if db_status:
                evidence.append(f"数据库状态: {db_status}")

        if "downstream" in h or "timeout" in h:
            trace = self.call_tool("trace_analysis", service=service, window=window)
            if trace:
                evidence.append(f"下游调用分析: {trace}")

        if "config" in h or "change" in h:
            config_changes = self.call_tool("configmap_diff", service=service, window=window)
            if config_changes:
                evidence.append(f"配置变更: {config_changes}")

        return evidence

    def run(self, context: dict) -> AgentResult:
        return self.diagnose(
            service=context["service"],
            time_window=context["time_window"],
            hypotheses=context.get("hypotheses"),
        )
