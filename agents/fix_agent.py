"""修复 Agent — 分级修复方案生成"""

from agents.base_agent import BaseAgent, AgentResult


class FixAgent(BaseAgent):
    """根据根因生成 L1/L2/L3 分级修复方案"""

    def __init__(self, llm_model: str = "gpt-4"):
        super().__init__(name="FixAgent", llm_model=llm_model)

    def _build_fix_map(self) -> dict:
        return {
            "new version defect": {
                "L1_stopgap": "回滚到上一稳定版本",
                "L2_mitigation": "限流 + 降级非关键路径",
                "L3_long_term": "修复缺陷 → 灰度发布 → 全量",
            },
            "resource exhaustion": {
                "L1_stopgap": "HPA 扩容 + 清理无效连接",
                "L2_mitigation": "调大资源 Limit → 观察",
                "L3_long_term": "优化内存使用 + 设置合理 Request/Limit",
            },
            "slow SQL / connection pool": {
                "L1_stopgap": "重启连接池 + kill 慢查询",
                "L2_mitigation": "增加连接池大小 + 添加索引",
                "L3_long_term": "SQL 优化 + 读写分离 + 连接池参数调优",
            },
            "downstream timeout": {
                "L1_stopgap": "熔断下游 + 返回降级数据",
                "L2_mitigation": "调大超时 + 加缓存",
                "L3_long_term": "异步解耦 + 消息队列削峰",
            },
            "config change": {
                "L1_stopgap": "回滚配置变更",
                "L2_mitigation": "灰度配置 → 逐步放开",
                "L3_long_term": "配置变更审批流程 + 自动回滚策略",
            },
        }

    def run(self, context: dict) -> AgentResult:
        root_cause = context.get("root_cause", "unknown")
        fix_map = self._build_fix_map()

        plan = fix_map.get(root_cause, {
            "L1_stopgap": "重启异常 Pod + 通知值班",
            "L2_mitigation": "限流保护 + 扩容",
            "L3_long_term": "事后复盘 + 补充监控",
        })

        return AgentResult(
            success=True,
            summary=f"[FixAgent] 已生成修复方案: {root_cause}",
            detail={
                "root_cause": root_cause,
                "fix_plan": plan,
                "requires_approval": True if "回滚" in str(plan) else False,
            },
        )
