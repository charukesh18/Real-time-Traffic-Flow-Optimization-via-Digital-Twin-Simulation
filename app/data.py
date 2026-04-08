import random
from typing import Dict


class DemandGenerator:
    def __init__(self, seed: int = 42) -> None:
        self._rng = random.Random(seed)

    def flow_for_tick(self, tick: int) -> Dict[str, float]:
        peak_wave = 1.0 + 0.4 * ((tick % 120) / 120.0)
        incident_factor = 1.4 if 60 <= (tick % 240) <= 90 else 1.0

        return {
            "N_in": self._draw(14, 4, peak_wave),
            "S_in": self._draw(12, 3, peak_wave),
            "E_in": self._draw(10, 3, incident_factor),
            "W_in": self._draw(11, 3, 1.0),
        }

    def _draw(self, base: float, spread: float, multiplier: float) -> float:
        raw = base + self._rng.uniform(-spread, spread)
        return max(0.0, raw * multiplier)
