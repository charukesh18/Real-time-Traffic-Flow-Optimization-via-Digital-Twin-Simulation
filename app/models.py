from typing import Dict, List

from pydantic import BaseModel, Field


class ResetRequest(BaseModel):
    seed: int = Field(default=42, description="Random seed for deterministic demand.")


class RunRequest(BaseModel):
    ticks: int = Field(default=60, ge=1, le=3600)
    optimized: bool = Field(default=True)


class CompareRequest(BaseModel):
    ticks: int = Field(default=180, ge=10, le=3600)


class LinkState(BaseModel):
    link_id: str
    queue: float
    inflow: float
    outflow: float


class IntersectionPlan(BaseModel):
    intersection_id: str
    ns_green_ratio: float
    ew_green_ratio: float


class StateResponse(BaseModel):
    tick: int
    links: List[LinkState]
    plans: List[IntersectionPlan]


class KpiResponse(BaseModel):
    avg_queue: float
    total_delay: float
    throughput: float
    avg_stops: float


class CompareResponse(BaseModel):
    baseline: KpiResponse
    optimized: KpiResponse
    improvement: Dict[str, float]
