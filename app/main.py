from datetime import datetime
from typing import List

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse

from app.config import settings
from app.services.inference import decode_upload_image, encode_image_to_base64, resize_for_inference
from app.services.model_registry import ModelRegistry


app = FastAPI(title="Fracture Detection AI Server")
model_registry = ModelRegistry(settings)

print("Starting server...")
print(f"Server ready. Loaded model: {model_registry.current_model_path()}")


@app.get("/health")
async def health():
    model_info = model_registry.current_model_info()
    return {
        "status": "ok",
        "current_model": model_info.name,
        "model_path": str(model_info.path),
        "model_fingerprint": model_info.fingerprint,
    }


@app.get("/models")
async def get_models():
    return {
        "current_model": model_registry.current_model_name(),
        "models": [
            {
                "name": model_info.name,
                "size_mb": model_info.size_mb,
                "fingerprint": model_info.fingerprint,
            }
            for model_info in model_registry.list_models()
        ],
    }


@app.get("/", response_class=HTMLResponse)
async def home():
    return HTMLResponse(settings.template_path.read_text(encoding="utf-8"))


@app.post("/predict")
async def predict_fracture(
    files: List[UploadFile] = File(...),
    conf: float = 0.25,
    model_name: str | None = None,
):
    conf = float(max(min(conf, 0.99), 0.01))
    selected_model, resolved_model_name = model_registry.get_model(model_name)
    resolved_model_info = model_registry.model_info(resolved_model_name)

    results_list = []
    total_detections = 0

    for file in files:
        contents = await file.read()
        img = decode_upload_image(contents, file.filename or "uploaded-image")
        inference_img = resize_for_inference(img, settings.max_image_edge)

        try:
            results = selected_model.predict(inference_img, conf=conf, verbose=False)
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Inference failed for {file.filename}: {exc}",
            ) from exc

        result = results[0]
        res_plotted = result.plot()
        boxes = result.boxes if hasattr(result, "boxes") else None
        detection_count = len(boxes) if boxes is not None else 0
        total_detections += detection_count

        detections = []
        confidences = []
        if boxes is not None and detection_count > 0:
            xyxy_list = boxes.xyxy.tolist()
            conf_list = boxes.conf.tolist()
            cls_list = boxes.cls.tolist()
            for xyxy, conf_value, cls in zip(xyxy_list, conf_list, cls_list):
                class_id = int(cls)
                confidences.append(float(conf_value))
                detections.append({
                    "xyxy": [float(x) for x in xyxy],
                    "conf": float(conf_value),
                    "class": class_id,
                    "class_name": selected_model.names.get(class_id, str(class_id)),
                })

        best_conf = max(confidences) if confidences else 0.0
        avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

        results_list.append({
            "filename": file.filename,
            "image": encode_image_to_base64(res_plotted),
            "original": encode_image_to_base64(inference_img),
            "status": (
                f"Detected {detection_count} fracture location(s)"
                if detection_count > 0
                else "No fracture detected"
            ),
            "count": detection_count,
            "detections": detections,
            "best_conf": best_conf,
            "avg_conf": avg_conf,
        })

    json_data = {
        "timestamp": datetime.now().isoformat(),
        "threshold": conf,
        "model_name": resolved_model_name,
        "model_fingerprint": resolved_model_info.fingerprint,
        "total_files": len(files),
        "total_detections": total_detections,
        "results": results_list,
    }

    json_filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.json"

    return JSONResponse({
        "json_filename": json_filename,
        "json_path": None,
        "json_data": json_data,
        "summary": {
            "model_name": resolved_model_name,
            "model_fingerprint": resolved_model_info.fingerprint,
            "total_files": len(files),
            "total_detections": total_detections,
            "threshold": conf,
        },
    })
