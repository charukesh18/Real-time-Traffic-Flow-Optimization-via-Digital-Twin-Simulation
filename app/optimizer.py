from typing import Dict, Tuple


class SignalOptimizer:
    def __init__(self, min_green: float = 0.25, max_green: float = 0.75) -> None:
        self.min_green = min_green
        self.max_green = max_green

    def next_plan(self, queues: Dict[str, float]) -> Tuple[float, float]:
        ns_pressure = queues["N_in"] + queues["S_in"]
        ew_pressure = queues["E_in"] + queues["W_in"]
        total = max(1.0, ns_pressure + ew_pressure)

        ns_ratio = ns_pressure / total
        ns_ratio = min(self.max_green, max(self.min_green, ns_ratio))
        ew_ratio = 1.0 - ns_ratio
        return ns_ratio, ew_ratio
