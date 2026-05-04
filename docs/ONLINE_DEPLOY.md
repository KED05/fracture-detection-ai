# 網路上線指南

本文件說明如何把此醫療影像辨識系統部署到網路上，讓它可以像本地端一樣使用主要功能：

```text
上傳 X 光影像
執行 YOLO 骨折辨識
顯示原圖與辨識結果圖
產生 JSON 結果給前端下載
```

目前雲端版不會在伺服器端永久保存 JSON 結果，因此不需要 Render persistent disk，也比較不會因為磁碟資源要求輸入卡號。

## 建議平台

此專案不是靜態網站，而是 FastAPI + YOLO + OpenCV 的 AI 推論服務，因此建議使用支援 Docker 的平台。

目前建議：

```text
Render Web Service + Docker
```

原因：

1. 可以直接建置 `Dockerfile`。
2. 會提供公開網址，例如 `https://your-service.onrender.com`。
3. 可設定 `MODEL_PATH`。
4. 可用 `/health` 做健康檢查。
5. 不需要伺服器端保存 JSON 時，可以先用 free plan 測試。

## 目前已準備好的部署檔案

```text
Dockerfile
render.yaml
requirements.txt
.dockerignore
app/main.py
app/config.py
weight/yolov11m.pt
```

## Render 部署設定

`render.yaml` 已設定：

```yaml
services:
  - type: web
    name: fracture-detection-ai
    runtime: docker
    region: singapore
    plan: free
    healthCheckPath: /health
    envVars:
      - key: PORT
        value: 10000
      - key: MODEL_PATH
        value: weight/yolov11m.pt
```

這代表：

1. 服務會部署在新加坡區域，對台灣較近。
2. 使用 Docker 建置。
3. 使用 `weight/yolov11m.pt` 作為預設模型。
4. 辨識 JSON 只回傳給前端，不在伺服器端永久保存。
5. 使用 free plan 測試，不設定 persistent disk。

## 上線流程

### 1. 推送專案到 GitHub

目前 repository：

```text
https://github.com/KED05/fracture-detection-ai
```

### 2. 到 Render 建立 Blueprint

1. 登入 Render。
2. 選擇 `New`。
3. 選擇 `Blueprint`。
4. 連接 GitHub repository。
5. 選擇 `KED05/fracture-detection-ai`。
6. Branch 選 `main`。
7. Blueprint path 使用預設 `render.yaml`。
8. 確認設定後建立服務。

### 3. 等待 Build 與 Deploy

Render 會：

1. 讀取 `Dockerfile`。
2. 安裝 `requirements.txt`。
3. 複製 `app/`、`weight/` 等專案檔案。
4. 啟動：

```text
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### 4. 測試公開網址

部署完成後，Render 會提供公開網址，例如：

```text
https://fracture-detection-ai.onrender.com
```

請測試：

```text
https://fracture-detection-ai.onrender.com/health
```

如果看到：

```json
{
  "status": "ok",
  "model_path": "/app/weight/yolov11m.pt"
}
```

代表服務已正常上線。

接著開啟首頁：

```text
https://fracture-detection-ai.onrender.com
```

即可像本地端一樣上傳 X 光影像並執行辨識。

## 重要限制

使用 free plan 時請注意：

1. Render 免費服務可能會休眠，第一次開啟可能需要等待啟動。
2. YOLO 模型推論需要記憶體與 CPU，若 free plan 資源不足，可能需要升級方案。
3. 雲端版目前不會永久保存 JSON 結果；JSON 只會回傳給前端下載。

## 醫療系統注意事項

此系統是醫療影像辨識服務，上線後請注意：

1. 不要將 AI 結果宣稱為最終診斷。
2. 不建議公開保存可識別病患身分的影像或資料。
3. 若未來要正式臨床使用，需要補上登入權限、資料保護、審核紀錄與醫療合規流程。
4. Render 的服務網址若公開分享，任何知道網址的人都可能使用，因此正式使用前建議加入帳號登入或存取限制。

