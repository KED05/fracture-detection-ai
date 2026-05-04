from datetime import datetime
from typing import List
import base64
import json

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from ultralytics import YOLO

from app.config import MODEL_PATH, OUTPUT_DIR, TEMPLATE_PATH


app = FastAPI(title="Fracture Detection AI Server")

print("Starting server...")
if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
model = YOLO(str(MODEL_PATH))
print(f"Server ready. Loaded model: {MODEL_PATH}")


@app.get("/health")
async def health():
    return {"status": "ok", "model_path": str(MODEL_PATH)}


@app.get("/", response_class=HTMLResponse)
async def home():
    return HTMLResponse(TEMPLATE_PATH.read_text(encoding="utf-8"))


@app.post("/predict")
async def predict_fracture(files: List[UploadFile] = File(...), conf: float = 0.25):
    conf = float(max(min(conf, 0.99), 0.01))

    results_list = []
    total_detections = 0

    for file in files:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(status_code=400, detail=f"Invalid image file: {file.filename}")

        results = model.predict(img, conf=conf)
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
                confidences.append(float(conf_value))
                detections.append({
                    "xyxy": [float(x) for x in xyxy],
                    "conf": float(conf_value),
                    "class": int(cls),
                })

        best_conf = max(confidences) if confidences else 0.0
        avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

        _, encoded_img = cv2.imencode(".jpg", res_plotted)
        _, original_img = cv2.imencode(".jpg", img)

        results_list.append({
            "filename": file.filename,
            "image": base64.b64encode(encoded_img.tobytes()).decode("utf-8"),
            "original": base64.b64encode(original_img.tobytes()).decode("utf-8"),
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
        "total_files": len(files),
        "total_detections": total_detections,
        "results": results_list,
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json_filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.json"
    json_path = OUTPUT_DIR / json_filename
    json_path.write_text(json.dumps(json_data, ensure_ascii=False, indent=2), encoding="utf-8")

    return JSONResponse({
        "json_filename": json_filename,
        "json_path": str(json_path),
        "json_data": json_data,
        "summary": {
            "total_files": len(files),
            "total_detections": total_detections,
            "threshold": conf,
        },
    })
