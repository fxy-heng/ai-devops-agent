# AI DevOps Agent — 自主运维与故障根因分析平台

让 AI Agent 参与线上系统的**异常感知 → 故障诊断 → 根因分析 → 修复建议 → 事故复盘**全流程，降低复杂云原生系统的运维成本。

## 核心痛点

在微服务和 Kubernetes 环境中，一次线上故障通常涉及多类异构信息：

| 信息类型 | 示例 |
|---------|------|
| 日志 | 错误堆栈、业务日志 |
| 监控指标 | CPU、内存、错误率、延迟 |
| 链路追踪 | Span、Trace 拓扑 |
| K8s 事件 | Pod 重启、OOMKill、探针失败 |
| 数据库 | 慢查询、连接池、锁等待 |
| 配置变更 | ConfigMap、环境变量 |
| CI/CD | 发布记录、版本 diff |

**传统排障痛点**：故障定位慢、信息分散、依赖专家经验、不同值班人员处理不一致、复盘文档整理成本高。

## 架构概览

```
┌─────────────────────────────────────────────────────────┐
│                     Alert Gateway                        │
│  (Prometheus AlertManager / PagerDuty / 飞书 / 钉钉)     │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│                 Multi-Agent Orchestrator                 │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │ Alert    │  │Timeline  │  │   RCA    │  │  Fix    │ │
│  │ Agent    │  │ Agent    │  │  Agent   │  │  Agent  │ │
│  │(异常感知)│  │(时间线)  │  │(根因分析)│  │(修复)   │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬────┘ │
│       │              │              │              │     │
│  ┌────┴─────┐  ┌────┴─────┐  ┌────┴─────┐  ┌────┴────┐ │
│  │Execution │  │  Log     │  │ Metrics  │  │ Change  │ │
│  │ Agent    │  │  Agent   │  │  Agent   │  │  Agent  │ │
│  │(执行)    │  │(日志)    │  │(指标)    │  │(变更)   │ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │              Tool Layer (MCP / API)              │   │
│  │  kubectl │ Loki │ Prometheus │ Jaeger │ MySQL   │   │
│  │  Git API │ LDAP │  CMDB      │  CI/CD │  Slack  │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## 核心流程

```mermaid
sequenceDiagram
    participant A as Alert
    participant O as Orchestrator
    participant AL as Alert Agent
    participant TL as Timeline Agent
    participant RC as RCA Agent
    participant FX as Fix Agent
    participant EX as Execution Agent

    A->>O: 告警触发 (P1 故障)
    O->>AL: 收集上下文
    AL-->>O: 异常服务/时间窗口/关键指标
    O->>TL: 重建事件时间线
    TL-->>O: 发布→异常→级联→告警 时间线
    O->>RC: 根因分析（假设-验证）
    RC-->>O: 根因 + 证据链 + 置信度
    O->>FX: 生成修复方案
    FX-->>O: 止血方案 + 长期方案
    O->>EX: 执行低风险操作
    EX-->>O: 执行结果 + 审计日志
    O->>A: 事故复盘文档
```

## 根因分析推理链

RCA Agent 采用 **假设驱动** 的长链推理：

```
1. 提出候选假设
   ├── H₁: 新版本代码缺陷
   ├── H₂: 资源不足 (CPU/内存)
   ├── H₃: 慢 SQL / 连接池耗尽
   ├── H₄: 下游依赖超时
   └── H₅: 配置变更引入

2. 逐假设验证（工具调用）
   H₁ → 比对发布前后错误率 → P(error|deploy)=0.92 ✓
   H₂ → 查 Pod 资源使用率 → 未达 limit ✗
   H₃ → 查 DB 连接数+慢查询 → 连接池满 ✓
   H₄ → 查 Trace 下游延迟 → 正常 ✗
   H₅ → 查 ConfigMap 变更 → 无变更 ✗

3. 结论
   根因: 新版本连接池配置不当 (置信度 0.89)
   证据: 发布后5min连接数饱和 + 慢查询堆积 + Pod重启
```

## 修复方案分级

| 级别 | 类型 | 示例 | 审批 |
|------|------|------|------|
| L1 | 自动执行 | 扩容 Pod、重启实例 | 无需审批 |
| L2 | 半自动 | 限流、降级、切流量 | 单人确认 |
| L3 | 人工执行 | 回滚版本、改DB配置 | 双人审批 |

## 项目结构

```
ai-devops-agent/
├── agents/                  # Agent 定义
│   ├── base_agent.py        # Agent 基类 (LLM + 工具注册)
│   ├── alert_agent.py       # 告警聚合与异常感知
│   ├── timeline_agent.py    # 事件时间线重建
│   ├── rca_agent.py         # 根因分析（假设驱动推理）
│   ├── fix_agent.py         # 修复方案生成
│   └── execution_agent.py   # 安全执行与审计
├── tools/                   # 工具层
│   ├── log_tool.py          # 日志查询 (Loki/ES)
│   ├── metrics_tool.py      # 指标查询 (Prometheus)
│   ├── trace_tool.py        # 链路查询 (Jaeger)
│   └── change_tool.py       # 变更查询 (Git/K8s)
├── knowledge/               # 知识库
│   └── incident_db.py       # 历史事故知识库 (RAG)
├── config/
│   └── settings.yaml        # 全局配置
├── docs/
│   └── architecture.md      # 详细架构文档
└── requirements.txt
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 配置 LLM 和工具端点
cp config/settings.yaml.example config/settings.yaml
# 编辑 settings.yaml，填入 API keys 和端点地址

# 启动 Agent 编排器
python -m agents.orchestrator
```

## Agent 示例

```python
from agents.rca_agent import RCAAgent

agent = RCAAgent(llm="gpt-4", tools=["kubectl", "prometheus", "loki", "jaeger"])

result = agent.diagnose(
    service="order-service",
    time_window=("2026-05-23 14:00", "2026-05-23 14:30"),
    hypotheses=[
        "new version defect",
        "resource exhaustion",
        "slow SQL / connection pool",
        "downstream timeout",
        "config change",
    ],
)

print(f"Root Cause: {result.root_cause}")
print(f"Confidence: {result.confidence}")
print(f"Evidence Chain: {result.evidence_chain}")
print(f"Fix Plan: {result.fix_plan}")
```

## License

MIT
