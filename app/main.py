from fastapi import FastAPI

from app.metrics import compare_metrics, compute_kpis
from app.models import (
    CompareRequest,
    CompareResponse,
    KpiResponse,
    ResetRequest,
    RunRequest,
    StateResponse,
)
from app.simulation import DigitalTwin

app = FastAPI(title="Traffic Twin API", version="0.1.0")
TWIN = DigitalTwin(seed=42)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/scenario/reset")
def reset_scenario(request: ResetRequest) -> dict:
    TWIN.reset(seed=request.seed)
    return {"message": "scenario reset", "seed": request.seed}


@app.post("/simulate/step", response_model=StateResponse)
def step_simulation(request: RunRequest) -> StateResponse:
    TWIN.step(optimized=request.optimized)
    tick, links, plans = TWIN.get_state_payload()
    return StateResponse(tick=tick, links=links, plans=plans)


@app.post("/simulate/run", response_model=KpiResponse)
def run_simulation(request: RunRequest) -> KpiResponse:
    TWIN.run(ticks=request.ticks, optimized=request.optimized)
    kpis = compute_kpis(TWIN.state.history, ticks=request.ticks)
    return KpiResponse(**kpis)


@app.get("/state", response_model=StateResponse)
def get_state() -> StateResponse:
    tick, links, plans = TWIN.get_state_payload()
    return StateResponse(tick=tick, links=links, plans=plans)


@app.get("/kpi", response_model=KpiResponse)
def get_kpi() -> KpiResponse:
    kpis = compute_kpis(TWIN.state.history, ticks=max(1, TWIN.state.tick))
    return KpiResponse(**kpis)


@app.post("/simulate/compare", response_model=CompareResponse)
def compare_run(request: CompareRequest) -> CompareResponse:
    baseline = DigitalTwin(seed=42)
    baseline.run(ticks=request.ticks, optimized=False)
    baseline_kpi = compute_kpis(baseline.state.history, ticks=request.ticks)

    optimized = DigitalTwin(seed=42)
    optimized.run(ticks=request.ticks, optimized=True)
    optimized_kpi = compute_kpis(optimized.state.history, ticks=request.ticks)

    improvement = compare_metrics(baseline_kpi, optimized_kpi)
    return CompareResponse(
        baseline=KpiResponse(**baseline_kpi),
        optimized=KpiResponse(**optimized_kpi),
        improvement=improvement,
    )
