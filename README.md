# Fracture Detection AI

FastAPI + YOLO wrist X-ray fracture detection service.

## Project Structure

```text
archive/
|-- app/
|   |-- main.py              # FastAPI routes and inference API
|   |-- config.py            # Project paths and MODEL_PATH handling
|   `-- templates/
|       `-- index.html       # Web UI
|-- docs/
|   |-- DEPLOY.md            # Deployment guide
|   `-- agent.md             # Change log from Codex
|-- downloaded_json/         # Prediction JSON output
|-- scripts/
|   `-- run-dev.ps1          # Local development launcher
|-- weight/
|   |-- yolov11m.pt          # Default model
|   |-- yolo26n.pt
|   `-- yolov8m.pt
|-- Dockerfile
|-- render.yaml
|-- requirements.txt
`-- main.py                  # Compatibility entrypoint
```

## Run Locally

```powershell
.\scripts\run-dev.ps1
```

Or manually:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload
```

## Deploy Online

See:

```text
docs/ONLINE_DEPLOY.md
```

The old command still works because root `main.py` re-exports the app:

```powershell
uvicorn main:app --reload
```

## Model Selection

The default model is:

```text
weight/yolov11m.pt
```

To use another model, set `MODEL_PATH`:

```powershell
$env:MODEL_PATH = "weight/yolo26n.pt"
python -m uvicorn app.main:app --reload
```
