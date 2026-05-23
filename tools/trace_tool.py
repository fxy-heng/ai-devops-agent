"""链路追踪工具 — Jaeger"""


def trace_analysis(service: str, window: str = "15m") -> dict:
    """分析调用链路（模拟）"""
    return {
        "root_span": f"GET /api/{service}/orders",
        "total_duration_ms": 3200,
        "spans": [
            {"service": service, "operation": "handle_request", "duration_ms": 3100, "status": "error"},
            {"service": "mysql-db", "operation": "SELECT orders", "duration_ms": 2800, "status": "ok"},
            {"service": "redis-cache", "operation": "GET cache", "duration_ms": 50, "status": "ok"},
            {"service": "user-service", "operation": "GET /user/info", "duration_ms": 100, "status": "ok"},
        ],
        "bottleneck": "mysql-db SELECT orders (2800ms)",
    }
