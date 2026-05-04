# 網路上線指南

本文件說明如何把此醫療影像辨識系統部署到網路上，讓它可以像本地端一樣使用：

```text
上傳 X 光影像
執行 YOLO 骨折辨識
顯示原圖與辨識結果圖
產生 JSON 結果
保留模型與輸出資料
```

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
4. 可掛 persistent disk 保存 `downloaded_json` 結果。
5. 可用 `/health` 做健康檢查。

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
    plan: starter
    healthCheckPath: /health
    disk:
      name: prediction-results
      mountPath: /data
      sizeGB: 1
    envVars:
      - key: PORT
        value: 10000
      - key: MODEL_PATH
        value: weight/yolov11m.pt
      - key: OUTPUT_DIR
        value: /data/downloaded_json
```

這代表：

1. 服務會部署在新加坡區域，對台灣較近。
2. 使用 Docker 建置。
3. 使用 `weight/yolov11m.pt` 作為預設模型。
4. 辨識結果 JSON 會寫入 `/data/downloaded_json`。
5. `/data` 是 Render persistent disk，重啟後資料仍可保留。

## 上線流程

### 1. 建立 GitHub repository

在 GitHub 建立一個新的 repository，例如：

```text
fracture-detection-ai
```

### 2. 推送專案到 GitHub

在專案根目錄執行：

```powershell
git init
git add .
git commit -m "Prepare fracture detection AI for deployment"
git branch -M main
git remote add origin https://github.com/你的帳號/fracture-detection-ai.git
git push -u origin main
```

注意：如果你的電腦還沒有安裝 Git，需要先安裝 Git for Windows。

### 3. 到 Render 建立 Blueprint

1. 登入 Render。
2. 選擇 `New`。
3. 選擇 `Blueprint`。
4. 連接 GitHub repository。
5. 選擇剛剛的專案。
6. Render 會讀取根目錄的 `render.yaml`。
7. 確認設定後建立服務。

### 4. 等待 Build 與 Deploy

Render 會：

1. 讀取 `Dockerfile`。
2. 安裝 `requirements.txt`。
3. 複製 `app/`、`weight/` 等專案檔案。
4. 啟動：

```text
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### 5. 測試公開網址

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

## 醫療系統注意事項

此系統是醫療影像辨識服務，上線後請注意：

1. 不要將 AI 結果宣稱為最終診斷。
2. 不建議公開保存可識別病患身分的影像或資料。
3. 若未來要正式臨床使用，需要補上登入權限、資料保護、審核紀錄與醫療合規流程。
4. Render 的服務網址若公開分享，任何知道網址的人都可能使用，因此正式使用前建議加入帳號登入或存取限制。

