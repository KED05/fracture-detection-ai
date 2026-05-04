# Deployment

This project is a FastAPI app that runs a YOLO model for image inference.

## Deploy to Render

1. Push this folder to a GitHub repository.
2. In Render, create a new Blueprint and select the repository.
3. Render will read `render.yaml` and build the app with Docker.
4. After the deploy finishes, open the service URL and check `/health`.

The default model is `weight/yolov11m.pt`. To use another model, set the `MODEL_PATH`
environment variable, for example:

```text
MODEL_PATH=weight/yolo26n.pt
```

## Local Docker Test

```powershell
docker build -t fracture-detection-ai .
docker run --rm -p 8000:8000 fracture-detection-ai
```

Then open:

```text
http://localhost:8000
```

## App Entrypoint

The production entrypoint is:

```text
app.main:app
```

The root `main.py` is kept only for local compatibility with:

```powershell
uvicorn main:app --reload
```
