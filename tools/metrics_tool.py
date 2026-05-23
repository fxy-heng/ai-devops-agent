"""指标查询工具 — Prometheus"""


def metrics_query(metric: str, service: str, window: str = "15m") -> dict:
    """查询 Prometheus 指标（模拟）"""
    mock_data = {
        "error_rate": {"value": 12.7, "unit": "%", "baseline": 0.5, "anomaly": True},
        "latency_p99": {"value": 3200, "unit": "ms", "baseline": 200, "anomaly": True},
        "latency_p95": {"value": 1200, "unit": "ms", "baseline": 150, "anomaly": True},
        "cpu_usage": {"value": 85, "unit": "%", "limit": 90},
        "memory_usage": {"value": 72, "unit": "%", "limit": 80},
        "resource_usage": {"cpu": "85%", "memory": "72%", "status": "normal"},
    }
    return mock_data.get(metric, {"value": 0, "unit": "unknown"})


def metrics_anomalies(service: str, window: str = "15m") -> list[dict]:
    """检测指标异常"""
    return [
        {"timestamp": "2026-05-23T14:05:00", "metric": "error_rate", "description": f"{service} 错误率从 0.5% 飙升至 12.7%"},
        {"timestamp": "2026-05-23T14:08:00", "metric": "latency_p99", "description": f"{service} P99 延迟从 200ms 升至 3200ms"},
    ]
