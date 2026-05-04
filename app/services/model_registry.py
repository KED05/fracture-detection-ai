from dataclasses import dataclass
from pathlib import Path

from fastapi import HTTPException
from ultralytics import YOLO

from app.config import Settings


@dataclass(frozen=True)
class ModelInfo:
    name: str
    path: Path
    size_mb: float


class ModelRegistry:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._model_infos = self._discover_models()
        self._current_model_name = self._resolve_default_model_name()
        self._current_model = self._load_model(self._current_model_name)

    def _discover_models(self) -> dict[str, ModelInfo]:
        model_infos: dict[str, ModelInfo] = {}
        for path in sorted(self.settings.weight_dir.glob(self.settings.model_file_glob)):
            model_infos[path.name] = ModelInfo(
                name=path.name,
                path=path,
                size_mb=round(path.stat().st_size / (1024 * 1024), 2),
            )
        if not model_infos:
            raise FileNotFoundError(f"No model files found in: {self.settings.weight_dir}")
        return model_infos

    def _resolve_default_model_name(self) -> str:
        if self.settings.default_model_name in self._model_infos:
            return self.settings.default_model_name
        return next(iter(self._model_infos))

    def _load_model(self, model_name: str) -> YOLO:
        model_info = self._model_infos[model_name]
        return YOLO(str(model_info.path))

    def list_models(self) -> list[ModelInfo]:
        return list(self._model_infos.values())

    def current_model_name(self) -> str:
        return self._current_model_name

    def current_model_path(self) -> Path:
        return self._model_infos[self._current_model_name].path

    def get_model(self, model_name: str | None) -> tuple[YOLO, str]:
        selected_name = model_name or self._current_model_name
        if selected_name not in self._model_infos:
            raise HTTPException(status_code=400, detail=f"Unknown model: {selected_name}")

        if selected_name != self._current_model_name:
            self._current_model = self._load_model(selected_name)
            self._current_model_name = selected_name

        return self._current_model, self._current_model_name
