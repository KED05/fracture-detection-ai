# Agent 修改紀錄

本文件記錄 Codex 對此醫療影像辨識系統所做的整理與部署準備。

## 專案性質

本專案是醫療辨識系統，使用 FastAPI 提供網頁服務，並以 YOLO 模型對手腕 X 光影像進行骨折辨識。辨識結果屬於輔助資訊，不應取代專業醫療診斷。

## 已完成事項

1. 將主要 FastAPI 程式整理到 `app/main.py`。
2. 新增 `app/config.py`，集中管理專案根目錄、模板路徑、輸出資料夾與模型路徑。
3. 將前端頁面移至 `app/templates/index.html`。
4. 保留根目錄 `main.py` 作為相容入口，讓 `uvicorn main:app --reload` 仍然可用。
5. 保留根目錄 `指令.py`，作為使用者原本的本機啟動指令筆記。
6. 將模型統一放在 `weight/`。
7. 將預設模型設定為 `weight/yolov11m.pt`。
8. 新增 `MODEL_PATH` 環境變數支援，方便未來切換模型。
9. 新增 `/health` 健康檢查 API，供本機確認與部署平台檢查使用。
10. 新增 `Dockerfile`、`render.yaml`、`.dockerignore` 作為部署準備。
11. 新增 `requirements.txt`，列出 FastAPI、Uvicorn、Ultralytics、OpenCV、NumPy 等依賴。
12. 調整 NumPy 版本限制，避免 Python 3.14 因 `numpy==2.1.1` 沒有合適 wheel 而嘗試本機編譯失敗。
13. 新增 `README.md` 與 `Agents.md`，讓專案結構與維護資訊更清楚。
14. 將雲端部署改成 `plan: free`，並移除 persistent disk。
15. 雲端版不再永久保存 JSON，辨識結果只回傳給前端下載。

## 目前入口

正式入口：

```text
app.main:app
```

相容入口：

```text
main:app
```

## 本機啟動

推薦：

```powershell
.\scripts\run-dev.ps1
```

手動：

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload
```

舊指令仍支援：

```powershell
uvicorn main:app --reload
```

## 驗證紀錄

已驗證下列 import 可正常載入模型：

```powershell
.\.venv\Scripts\python.exe -c "import app.main; print(app.main.app.title)"
.\.venv\Scripts\python.exe -c "import main; print(main.app.title)"
```

載入模型：

```text
weight/yolov11m.pt
```

## 維護提醒

此系統涉及醫療影像辨識，後續維護時請避免將 AI 結果包裝成確定診斷。若未來要公開部署或實際應用，應補上資料隱私、存取權限、模型版本紀錄與人工覆核流程。
