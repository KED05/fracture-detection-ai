import base64

import cv2
import numpy as np
from fastapi import HTTPException


def resize_for_inference(img: np.ndarray, max_image_edge: int) -> np.ndarray:
    height, width = img.shape[:2]
    longest_edge = max(height, width)
    if longest_edge <= max_image_edge:
        return img

    scale = max_image_edge / float(longest_edge)
    resized_width = max(1, int(width * scale))
    resized_height = max(1, int(height * scale))
    return cv2.resize(img, (resized_width, resized_height), interpolation=cv2.INTER_AREA)


def decode_upload_image(contents: bytes, filename: str) -> np.ndarray:
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {filename}")
    return img


def encode_image_to_base64(img: np.ndarray) -> str:
    ok, encoded_img = cv2.imencode(".jpg", img)
    if not ok:
        raise HTTPException(status_code=500, detail="Failed to encode result image")
    return base64.b64encode(encoded_img.tobytes()).decode("utf-8")
