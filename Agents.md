# Agents.md

## 專案定位

本專案是一套醫療影像辨識系統，主要用途是透過 FastAPI 建立網頁服務，讓使用者上傳手腕 X 光影像，並使用 YOLO 模型進行骨折位置辨識。

此系統目前定位為輔助辨識與展示用途，辨識結果不應直接取代專業醫師診斷。任何醫療判斷仍應由合格醫療人員依臨床情境、影像品質與其他檢查結果綜合評估。

## 目前技術架構

後端框架：

```text
FastAPI
```

模型推論：

```text
Ultralytics YOLO
```

影像處理：

```text
OpenCV
NumPy
```

前端介面：

```text
HTML / CSS / JavaScript
```

部署方式：

```text
Docker
Render Blueprint
```

## 專案結構

```text
archive/
|-- app/
|   |-- main.py              # FastAPI 路由、影像上傳與 YOLO 推論流程
|   |-- config.py            # 專案路徑、模型路徑與環境變數設定
|   |-- __init__.py
|   `-- templates/
|       `-- index.html       # 醫療影像辨識網頁介面
|-- docs/
|   |-- DEPLOY.md            # 部署說明
|   `-- agent.md             # Agent 修改紀錄
|-- downloaded_json/         # 每次辨識後輸出的 JSON 結果
|-- scripts/
|   `-- run-dev.ps1          # 本機開發啟動腳本
|-- weight/
|   |-- yolov11m.pt          # 目前預設模型
|   |-- yolo26n.pt           # 其他可切換模型
|   `-- yolov8m.pt           # 其他可切換模型
|-- Dockerfile               # Docker 部署設定
|-- render.yaml              # Render Blueprint 設定
|-- requirements.txt         # Python 套件需求
|-- main.py                  # 相容舊指令的入口
|-- README.md                # 專案說明
|-- Agents.md                # 本文件
`-- 指令.py                  # 使用者保留的本機啟動指令筆記
```

## 重要入口

正式結構化入口：

```text
app.main:app
```

相容舊版啟動方式的入口：

```text
main:app
```

根目錄的 `main.py` 目前只做一件事：

```python
from app.main import app
```

這樣可以讓舊指令仍然可用：

```powershell
uvicorn main:app --reload
```

同時也支援較清楚的新啟動方式：

```powershell
python -m uvicorn app.main:app --reload
```

## 模型管理

目前預設模型放在：

```text
weight/yolov11m.pt
```

程式會透過環境變數 `MODEL_PATH` 讀取模型路徑。如果沒有設定 `MODEL_PATH`，就會自動使用：

```text
weight/yolov11m.pt
```

可切換成其他模型，例如：

```powershell
$env:MODEL_PATH = "weight/yolo26n.pt"
python -m uvicorn app.main:app --reload
```

注意：部署到 Docker 或 Linux 環境時，檔名大小寫會被嚴格區分，因此模型檔名已統一使用小寫：

```text
yolov11m.pt
```

## API 功能

首頁：

```text
GET /
```

回傳醫療影像辨識網頁介面。

健康檢查：

```text
GET /health
```

回傳服務狀態與目前載入的模型路徑。此 API 也用於 Render 部署時的健康檢查。

影像辨識：

```text
POST /predict
```

接收多張影像檔，使用 YOLO 模型推論，回傳：

```text
原始影像 base64
標註後影像 base64
偵測數量
每個偵測框座標
信心分數
JSON 結果檔名
```

每次辨識結果也會儲存到：

```text
downloaded_json/
```

## 本機啟動方式

推薦使用：

```powershell
.\scripts\run-dev.ps1
```

手動啟動：

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload
```

保留的舊指令：

```powershell
uvicorn main:app --reload
```

`指令.py` 已依照需求保留，作為本機啟動指令筆記。

## 部署設定

已新增部署相關檔案：

```text
Dockerfile
render.yaml
.dockerignore
requirements.txt
docs/DEPLOY.md
docs/ONLINE_DEPLOY.md
```

Docker 啟動指令目前使用：

```text
uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

Render 設定使用：

```text
runtime: docker
region: singapore
healthCheckPath: /health
MODEL_PATH=weight/yolov11m.pt
OUTPUT_DIR=/data/downloaded_json
```

## 已完成的整理事項

1. 將主要 FastAPI 程式從根目錄整理到 `app/main.py`。
2. 新增 `app/config.py` 管理路徑與 `MODEL_PATH`。
3. 將前端頁面移到 `app/templates/index.html`。
4. 保留根目錄 `main.py`，避免舊啟動指令失效。
5. 保留根目錄 `指令.py`，作為使用者原本的啟動筆記。
6. 將模型統一放在 `weight/`。
7. 將預設模型改為 `weight/yolov11m.pt`。
8. 新增 `/health` 健康檢查 API。
9. 新增 Docker 與 Render 部署設定。
10. 新增 `README.md` 說明專案結構。
11. 新增 `scripts/run-dev.ps1` 作為本機開發啟動腳本。
12. 調整 `requirements.txt`，避免 Python 3.14 安裝 `numpy==2.1.1` 時需要本機編譯。

## 注意事項

本專案涉及醫療影像辨識，後續修改時應特別注意：

1. 不要把 AI 辨識結果描述成最終醫療診斷。
2. 保留模型版本、模型檔名與推論門檻設定紀錄。
3. 避免在公開部署環境儲存可識別病患身分的資料。
4. 若未來要實際臨床使用，需補上資料保護、權限控管、醫療合規與人工覆核流程。
5. 若更換模型，應同步更新 `MODEL_PATH`、文件與部署環境變數。
