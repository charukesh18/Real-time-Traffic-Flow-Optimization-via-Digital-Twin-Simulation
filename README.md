# Real-Time Traffic Flow Optimization via Digital Twin

This project is a lightweight MVP for adaptive traffic signal control using a digital twin simulation.

## Features

- Simulates a small traffic network with four intersections.
- Ingests synthetic "live" traffic demand in real-time ticks.
- Runs an optimization step each cycle to update signal green-split plans.
- Exposes API endpoints to start, step, monitor, and compare baseline vs optimized runs.

## Project Structure

- `app/main.py`: FastAPI application and endpoints.
- `app/models.py`: Pydantic request and response models.
- `app/simulation.py`: Digital twin simulator and traffic state update logic.
- `app/optimizer.py`: Adaptive optimizer for signal timing.
- `app/metrics.py`: KPI computations.
- `app/data.py`: Synthetic demand generator.

## Quick Start

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Run API:

   ```bash
   uvicorn app.main:app --reload
   ```

3. Open API docs:

   - [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Demo Flow

1. `POST /scenario/reset` to initialize.
2. `POST /simulate/run` with `ticks=120`.
3. `GET /state` and `GET /kpi`.
4. `POST /simulate/compare` to evaluate optimized vs fixed baseline.

## Notes

This MVP uses a simplified queue-flow model to stay hackathon-friendly and deterministic. It is designed so you can later plug in SUMO/TraCI without changing the API contract.
