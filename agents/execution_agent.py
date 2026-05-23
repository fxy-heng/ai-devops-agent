"""执行 Agent — 安全执行 + 审批门禁 + 审计日志"""

import logging
from datetime import datetime

from agents.base_agent import BaseAgent, AgentResult

logger = logging.getLogger(__name__)


class ExecutionAgent(BaseAgent):
    """分级执行运维操作，高风险操作需人工审批"""

    RISK_LEVELS = {
        "restart_pod": "L1",
        "scale_up": "L1",
        "clear_cache": "L1",
        "traffic_limit": "L2",
        "degrade": "L2",
        "rollback_version": "L3",
        "modify_db_config": "L3",
        "scale_core_service": "L3",
    }

    def __init__(self, llm_model: str = "gpt-4"):
        super().__init__(name="ExecutionAgent", llm_model=llm_model)
        self.audit_log: list[dict] = []

    def run(self, context: dict) -> AgentResult:
        action = context.get("action", {})
        action_type = action.get("type", "unknown")
        risk = self.RISK_LEVELS.get(action_type, "L3")

        executed = []
        pending_approval = []

        if risk == "L1":
            result = self._execute(action)
            executed.append(result)
        elif risk == "L2":
            if context.get("approved_by"):
                result = self._execute(action)
                executed.append(result)
            else:
                pending_approval.append({"action": action, "risk": "L2", "reason": "需单人审批"})
        else:  # L3
            approvals = context.get("approvals", [])
            if len(approvals) >= 2:
                result = self._execute(action)
                executed.append(result)
            else:
                pending_approval.append({"action": action, "risk": "L3", "reason": "需双人审批"})

        self._audit(action_type, risk, executed, pending_approval)

        return AgentResult(
            success=len(executed) > 0,
            summary=f"[ExecutionAgent] 执行: {len(executed)}, 待审批: {len(pending_approval)}",
            detail={
                "executed": executed,
                "pending_approval": pending_approval,
                "audit_log": self.audit_log[-1] if self.audit_log else None,
            },
        )

    def _execute(self, action: dict) -> dict:
        """实际执行操作（此处为模拟）"""
        logger.info(f"[EXEC] {action['type']}: {action.get('params', {})}")
        return {
            "action": action["type"],
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "rollback_cmd": action.get("rollback_cmd", "N/A"),
        }

    def _audit(self, action_type: str, risk: str, executed: list, pending: list):
        self.audit_log.append({
            "time": datetime.now().isoformat(),
            "action": action_type,
            "risk_level": risk,
            "executed": executed,
            "pending": pending,
            "operator": "ai-devops-agent",
        })
