from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from app.data import DemandGenerator
from app.optimizer import SignalOptimizer


@dataclass
class LinkSnapshot:
    queue: float = 0.0
    inflow: float = 0.0
    outflow: float = 0.0


@dataclass
class TwinState:
    tick: int = 0
    links: Dict[str, LinkSnapshot] = field(
        default_factory=lambda: {
            "N_in": LinkSnapshot(),
            "S_in": LinkSnapshot(),
            "E_in": LinkSnapshot(),
            "W_in": LinkSnapshot(),
        }
    )
    ns_green_ratio: float = 0.5
    ew_green_ratio: float = 0.5
    history: List[Dict[str, float]] = field(default_factory=list)


class DigitalTwin:
    def __init__(self, seed: int = 42) -> None:
        self.demand = DemandGenerator(seed=seed)
        self.optimizer = SignalOptimizer()
        self.state = TwinState()

    def reset(self, seed: int = 42) -> None:
        self.demand = DemandGenerator(seed=seed)
        self.state = TwinState()

    def step(self, optimized: bool = True) -> None:
        tick = self.state.tick
        inflow = self.demand.flow_for_tick(tick)

        for link_id, value in inflow.items():
            self.state.links[link_id].inflow = value
            self.state.links[link_id].queue += value

        if optimized:
            self.state.ns_green_ratio, self.state.ew_green_ratio = self.optimizer.next_plan(
                {k: v.queue for k, v in self.state.links.items()}
            )
        else:
            self.state.ns_green_ratio, self.state.ew_green_ratio = 0.5, 0.5

        self._discharge_queues()
        self._record_history()
        self.state.tick += 1

    def run(self, ticks: int, optimized: bool = True) -> None:
        for _ in range(ticks):
            self.step(optimized=optimized)

    def _discharge_queues(self) -> None:
        base_capacity = 18.0
        ns_capacity = base_capacity * self.state.ns_green_ratio
        ew_capacity = base_capacity * self.state.ew_green_ratio

        for link_id in ("N_in", "S_in"):
            queue = self.state.links[link_id].queue
            outflow = min(queue, ns_capacity)
            self.state.links[link_id].outflow = outflow
            self.state.links[link_id].queue = max(0.0, queue - outflow)

        for link_id in ("E_in", "W_in"):
            queue = self.state.links[link_id].queue
            outflow = min(queue, ew_capacity)
            self.state.links[link_id].outflow = outflow
            self.state.links[link_id].queue = max(0.0, queue - outflow)

    def _record_history(self) -> None:
        queue_total = sum(link.queue for link in self.state.links.values())
        outflow_total = sum(link.outflow for link in self.state.links.values())
        stops = sum(1.0 for link in self.state.links.values() if link.queue > 8.0)
        self.state.history.append(
            {
                "queue_total": queue_total,
                "outflow_total": outflow_total,
                "stops": stops,
            }
        )

    def get_state_payload(self) -> Tuple[int, List[Dict[str, float]], List[Dict[str, float]]]:
        links = []
        for link_id, snapshot in self.state.links.items():
            links.append(
                {
                    "link_id": link_id,
                    "queue": round(snapshot.queue, 3),
                    "inflow": round(snapshot.inflow, 3),
                    "outflow": round(snapshot.outflow, 3),
                }
            )

        plans = [
            {
                "intersection_id": "I1",
                "ns_green_ratio": round(self.state.ns_green_ratio, 3),
                "ew_green_ratio": round(self.state.ew_green_ratio, 3),
            }
        ]
        return self.state.tick, links, plans
