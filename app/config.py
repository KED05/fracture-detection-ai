from dataclasses import dataclass
from pathlib import Path
import os


def resolve_project_path(project_root: Path, path_value: str) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    return project_root / path


@dataclass(frozen=True)
class Settings:
    project_root: Path
    app_dir: Path
    template_path: Path
    weight_dir: Path
    model_file_glob: str
    default_model_name: str | None
    max_image_edge: int


APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
WEIGHT_DIR = resolve_project_path(PROJECT_ROOT, os.getenv("WEIGHT_DIR", "weight"))
DEFAULT_MODEL_PATH = resolve_project_path(
    PROJECT_ROOT,
    os.getenv("MODEL_PATH", "weight/yolov11m.pt"),
)
DEFAULT_MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME") or DEFAULT_MODEL_PATH.name

settings = Settings(
    project_root=PROJECT_ROOT,
    app_dir=APP_DIR,
    template_path=APP_DIR / "templates" / "index.html",
    weight_dir=WEIGHT_DIR,
    model_file_glob=os.getenv("MODEL_FILE_GLOB", "*.pt"),
    default_model_name=DEFAULT_MODEL_NAME,
    max_image_edge=int(os.getenv("MAX_IMAGE_EDGE", "1600")),
)
