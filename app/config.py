from pathlib import Path
import os


APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
TEMPLATE_PATH = APP_DIR / "templates" / "index.html"
OUTPUT_DIR = PROJECT_ROOT / "downloaded_json"


def resolve_project_path(path_value: str) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    return PROJECT_ROOT / path


MODEL_PATH = resolve_project_path(os.getenv("MODEL_PATH", "weight/yolov11m.pt"))
OUTPUT_DIR = resolve_project_path(os.getenv("OUTPUT_DIR", "downloaded_json"))
