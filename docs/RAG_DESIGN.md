# RAG 設計文件

## RAG 流程

```
[使用者問題] → [Embedder 產 query 向量]
            → [VectorStore top-k 檢索]
            → [組裝 prompt（system + 知識片段 + 問題）]
            → [LLM 生成]
            → [SSE 串流回前端]
```

## 切塊策略（Splitter）

採用 LangChain 的 `RecursiveCharacterTextSplitter`：
- 預設 `chunk_size=800`、`chunk_overlap=100`
- 切割優先序：`\n\n` > `\n` > 中文句號 > 英文句號 > 空白 > 字元

**為何不直接按固定字元切？**
固定字元切會把「上下文連動的句子」切斷，例如：
> 「印刷機鋼板每 100 片清潔一次。**清潔使用** ← 切在這行」

導致檢索到「使用無塵紙...」時看不到上文「清潔」這個 anchor。

## 嵌入模型（Embedder）

- 預設 `nomic-embed-text` (Ollama)：開源、品質好、免費、本地跑
- 替代：OpenAI `text-embedding-3-small`（雲端、付費、品質更高）

⚠️ Embedder 一旦選定不可隨意更換 — 不同模型的向量空間不相容，
若要更換需 **重新嵌入所有文件**。

## 向量庫（VectorStore）

ChromaDB persistent client：
- 距離度量：cosine（適合 sentence embedding）
- 過濾：用 metadata `where` 條件（例如 `{"tag": "manufacturing"}`）
- 規模：< 10M chunks 體驗仍順暢，超過建議改 Qdrant / pgvector

## 檢索品質

### Top-k 選擇
- `top_k=4` 是大多數場景的甜點
- 太大：context window 浪費、雜訊增加
- 太小：召回不足

### MMR (Maximal Marginal Relevance)
若相似片段很多（例如同一段在多份文件出現），單純 top-k 會塞重複內容。
MMR 在「相關性」與「多樣性」間取平衡，未來可開啟。

### Hybrid Search（未實作但留位）
進階優化：把 BM25（關鍵字）和向量檢索結果合併。
對「序號 / 規格 / 縮寫」這類關鍵字命中率特別有效。

## Prompt 設計

三條鐵則寫在 system prompt：
1. **只能根據檢索片段回答**
2. **答不出來明說「沒有相關資訊」**
3. **每個關鍵事實必須附 `[doc:N]` 引用**

### 為什麼必須引用？
- 讓使用者驗證答案來源（信任）
- 讓 evaluator 能自動檢測「答案是否真的在檢索片段中」（hallucination test）
- 讓客服回頭可追溯到 SOP 條目

## 評估指標

### 檢索層
- **Recall@k**：top-k 中是否包含正確答案所在的 chunk
- **MRR**（Mean Reciprocal Rank）：正確 chunk 的平均排名倒數
- **檢索延遲**：p50 / p95（典型應 < 50ms）

### 生成層
- **Faithfulness**：答案是否完全由 context 支撐（不幻覺）
- **Answer Relevancy**：答案是否真的在回答問題
- **Citation Accuracy**：引用的 doc 是否真的支持該句

## 取捨清單

| 決策 | 採用 | 理由 |
|---|---|---|
| 預設 LLM | Ollama | 零 API key，跑得起來 |
| 向量庫 | Chroma | 嵌入式，零部署 |
| Embedding | nomic-embed-text | 開源 + 中文表現好 |
| 切塊器 | Recursive | 保語意 |
| Streaming | SSE | 比 WebSocket 簡單，HTTP 友善 |
| Async | FastAPI + httpx async | 高併發 |

## 可擴充方向

- **Re-ranker**：top-k 取 20，再用 cross-encoder 重排取前 4
- **Query rewriting**：把使用者口語化問題改寫成檢索友善 query
- **Multi-query**：同一問題生成多個不同版本的 query 增加召回
- **Conversational memory**：把對話歷史也當作檢索的一部分
- **Tool calling**：當 RAG 答不出來時，呼叫真實 API（庫存查詢、訂單查詢）
