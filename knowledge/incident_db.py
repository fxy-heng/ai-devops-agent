"""历史事故知识库 — RAG 检索"""


INCIDENT_KNOWLEDGE = [
    {
        "id": "INC-001",
        "title": "数据库连接池耗尽导致订单服务不可用",
        "root_cause": "connection pool config too small after traffic spike",
        "fix": "increase max_connections from 20 to 100, add connection timeout",
        "tags": ["connection pool", "database", "order-service"],
    },
    {
        "id": "INC-002",
        "title": "N+1 查询导致 P99 延迟飙升",
        "root_cause": "ORM lazy loading triggered N+1 queries in user list API",
        "fix": "use eager loading with joinedload, add query-level cache",
        "tags": ["slow SQL", "N+1", "ORM", "latency"],
    },
    {
        "id": "INC-003",
        "title": "内存泄漏导致 Pod 被 OOMKill",
        "root_cause": "unclosed file handles in image processing pipeline",
        "fix": "add context manager for file operations, set memory limit alert",
        "tags": ["memory leak", "OOM", "pod restart"],
    },
]


def search_incidents(query: str, top_k: int = 3) -> list[dict]:
    """搜索相似历史事故（简化关键词匹配）"""
    keywords = query.lower().split()
    results = []
    for inc in INCIDENT_KNOWLEDGE:
        score = sum(
            1 for kw in keywords
            if kw in inc["title"].lower()
            or kw in inc["root_cause"].lower()
            or any(kw in t.lower() for t in inc["tags"])
        )
        if score > 0:
            results.append({"incident": inc, "similarity": score / len(keywords)})
    results.sort(key=lambda x: x["similarity"], reverse=True)
    return results[:top_k]
