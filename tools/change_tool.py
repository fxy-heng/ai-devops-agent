"""变更查询工具 — Git / K8s ConfigMap / CI/CD"""

from datetime import datetime, timedelta


def git_recent_commits(repo: str, days: int = 1) -> list[dict]:
    """查询最近发布（模拟）"""
    return [
        {
            "repo": repo,
            "commit": "a1b2c3d",
            "author": "dev-team",
            "message": "feat: upgrade connection pool to v2.0",
            "timestamp": (datetime.now() - timedelta(hours=2)).isoformat(),
        }
    ]


def configmap_diff(service: str, window: str = "1d") -> dict:
    """查询 ConfigMap 变更"""
    return {"changed": False, "diff": None}


def git_diff_metrics(service: str, window: str = "1d") -> dict:
    """比对发布前后指标"""
    return {
        "deploy_time": (datetime.now() - timedelta(hours=2)).isoformat(),
        "before": {"error_rate": 0.5, "latency_p99": 200},
        "after": {"error_rate": 12.7, "latency_p99": 3200},
        "files_changed": ["connection_pool.py", "db_config.py"],
    }
