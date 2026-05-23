"""日志查询工具 — Loki / Elasticsearch"""

import random
from datetime import datetime


def loki_query(service: str, window: str = "15m", pattern: str = "ERROR") -> list[dict]:
    """查询 Loki 日志（模拟）"""
    return [
        {
            "timestamp": datetime.now().isoformat(),
            "level": "ERROR",
            "service": service,
            "message": f"[{pattern}] Connection pool exhausted for {service}",
            "pod": f"{service}-7d4f8b9c-abc12",
        }
    ]
