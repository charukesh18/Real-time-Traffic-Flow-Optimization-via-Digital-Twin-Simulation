from typing import Dict, List


def compute_kpis(history: List[Dict[str, float]], ticks: int) -> Dict[str, float]:
    if not history:
        return {"avg_queue": 0.0, "total_delay": 0.0, "throughput": 0.0, "avg_stops": 0.0}

    avg_queue = sum(item["queue_total"] for item in history) / len(history)
    total_delay = sum(item["queue_total"] for item in history)
    throughput = sum(item["outflow_total"] for item in history)
    avg_stops = sum(item["stops"] for item in history) / len(history)

    return {
        "avg_queue": round(avg_queue, 3),
        "total_delay": round(total_delay, 3),
        "throughput": round(throughput, 3),
        "avg_stops": round(avg_stops, 3),
    }


def compare_metrics(baseline: Dict[str, float], optimized: Dict[str, float]) -> Dict[str, float]:
    improvements = {}
    for key in ("avg_queue", "total_delay", "avg_stops"):
        base = max(1e-6, baseline[key])
        improvements[key] = round((baseline[key] - optimized[key]) / base * 100.0, 2)

    base_flow = max(1e-6, baseline["throughput"])
    improvements["throughput"] = round((optimized["throughput"] - baseline["throughput"]) / base_flow * 100.0, 2)
    return improvements
