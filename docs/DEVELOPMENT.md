# 開發規範

## 程式碼風格
- Python 3.11+，使用 `from __future__ import annotations` 不必（3.10+ 已內建）
- Type Hint 必填（包含函式參數與回傳）
- `ruff` 為 linter（取代 flake8 / isort / pylint）
- `black` 為 formatter
- 行寬 100

## 分層
```
app/api/             FastAPI router、Schema、HTTP 邏輯
app/domain/          純業務邏輯（splitter、retriever、prompt）— 不依賴 FastAPI
app/infrastructure/  外部依賴（ChromaDB、Embedder、LLM）
```
規範：`domain` 不得 import `api` / `infrastructure` 具體實作（只能用 Protocol）。

## 命名
- 模組與檔名：snake_case
- 類別：PascalCase
- 函式 / 變數：snake_case
- 常數：UPPER_SNAKE_CASE
- 私有：前綴底線 `_internal`

## Commit
Conventional Commits（feat / fix / docs / test / refactor / chore）。

## Branch
- `main`：可部署
- `feature/xxx`、`fix/xxx`

## 測試
- `pytest` + `pytest-asyncio`
- `tests/` 與 `app/` 目錄結構對齊
- Domain 模組覆蓋率 ≥ 80%
- LLM 與 Embedder 在測試中用 fake / mock，不打外部 API

## 安全
- **絕對不可** 把 `.env`、API key、真實客戶資料提交到 Git
- 上傳檔案大小限制（預設 FastAPI 沒設，建議在 Nginx / Gateway 設）
- LLM streaming 需設 timeout，避免慢請求佔用連線
- 錯誤訊息不可洩漏內部路徑與 stack trace

## 常見問題

### LLM 慢
- Ollama 跑 7B 模型在 CPU 上會慢，建議用 3B 模型（如 `llama3.2:3b`）
- 或切換到 OpenAI / Anthropic（修改 `.env`）

### 檢索不準
- 確認 chunk_size 是否合理（中文建議 500-1000）
- 確認 embedding 模型是否支援中文（`nomic-embed-text` ok）
- 用 `/api/docs/{docId}/chunks` 看實際切塊結果，常常問題在切塊
