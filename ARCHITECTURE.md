# RAGWorks 项目架构

## 📁 项目结构

```
RAGWorks/
├── src/                          # 源代码目录
│   ├── core/                     # 核心模块
│   │   ├── __init__.py
│   │   ├── config.py            # 配置管理（API keys, 模型参数）
│   │   ├── embedding.py         # Embedding 服务封装（Gemini）
│   │   ├── llm.py               # LLM 服务封装（Gemini）
│   │   ├── vector_store.py      # 向量数据库抽象层（Chroma）
│   │   └── logger.py            # 日志系统
│   │
│   ├── pipeline/                 # RAG 管道
│   │   ├── __init__.py
│   │   ├── document_processor.py  # 文档加载与切分
│   │   ├── retriever.py          # 检索器（向量检索 + 重排序）
│   │   ├── rag_pipeline.py       # 端到端 RAG 流程
│   │   └── prompt_manager.py     # Prompt 模板管理
│   │
│   ├── evaluation/               # 评估模块
│   │   ├── __init__.py
│   │   ├── metrics.py           # 评估指标（Faithfulness, Relevance）
│   │   ├── benchmark.py         # 基准测试集管理
│   │   └── evaluator.py         # 自动评估器
│   │
│   └── ui/                       # 用户界面
│       ├── __init__.py
│       └── streamlit_app.py     # Streamlit 调试界面
│
├── data/                         # 数据目录
│   ├── sample_docs/             # 示例文档（TXT/Markdown）
│   ├── chroma_db/               # Chroma 向量数据库（.gitignore）
│   └── logs/                    # 运行日志（.gitignore）
│
├── prompts/                      # Prompt 模板
│   ├── rag_prompt_v1.txt        # RAG 生成 Prompt（版本化）
│   └── judge_prompt.txt         # LLM Judge Prompt
│
├── config/                       # 配置文件
│   ├── model_config.yaml        # 模型参数配置
│   └── eval_benchmark.json      # 评估基准问题集
│
├── tests/                        # 单元测试
│   ├── __init__.py
│   ├── test_embedding.py
│   ├── test_retriever.py
│   └── test_pipeline.py
│
├── scripts/                      # 工具脚本
│   ├── ingest_documents.py      # 文档索引脚本
│   ├── run_evaluation.py        # 评估脚本
│   └── export_logs.py           # 日志导出工具
│
├── .env.example                  # 环境变量模板
├── .gitignore
├── requirements.txt              # Python 依赖
├── README.md                     # 项目说明
├── ARCHITECTURE.md               # 本文件
└── PRD.md                        # 产品需求文档
```

---

## 🏗️ 系统架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                        Streamlit UI                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ 文档上传界面  │  │ 问答调试界面  │  │ 评估结果展示  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      RAG Pipeline                                │
│                                                                   │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │   Ingest    │───▶│  Retrieve   │───▶│  Generate   │         │
│  │  文档处理    │    │   检索       │    │   生成       │         │
│  └─────────────┘    └─────────────┘    └─────────────┘         │
│         │                   │                   │                │
│         ▼                   ▼                   ▼                │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │ Doc Splitter│    │Vector Search│    │Prompt Engine│         │
│  │  (500 tok)  │    │  (top_k=5)  │    │  (v1/v2)    │         │
│  └─────────────┘    └─────────────┘    └─────────────┘         │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Core Services                               │
│                                                                   │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐        │
│  │  Embedding   │   │  Vector DB   │   │     LLM      │        │
│  │   Service    │   │   (Chroma)   │   │   Service    │        │
│  │   (Gemini)   │   │              │   │   (Gemini)   │        │
│  └──────────────┘   └──────────────┘   └──────────────┘        │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Observability Layer                           │
│                                                                   │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────┐        │
│  │   Logger     │   │  Evaluator   │   │   Metrics    │        │
│  │ (JSON logs)  │   │  (Ragas)     │   │ (Faithfulness│        │
│  │              │   │              │   │  /Relevance) │        │
│  └──────────────┘   └──────────────┘   └──────────────┘        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 数据流详解

### 1️⃣ 文档索引流程（Ingest）

```
原始文档 (TXT/MD)
    │
    ├─▶ 文档加载 (DocumentProcessor)
    │       │
    │       ├─ 清洗（去除特殊字符）
    │       └─ 元数据提取（doc_id, language）
    │
    ├─▶ 文档切分 (RecursiveCharacterTextSplitter)
    │       │
    │       ├─ chunk_size: 500 tokens
    │       ├─ overlap: 100 tokens
    │       └─ 生成 chunk_id
    │
    ├─▶ Embedding 生成 (Gemini Embedding API)
    │       │
    │       └─ 向量维度: 768
    │
    └─▶ 向量存储 (Chroma)
            │
            └─ 持久化到 data/chroma_db/
```

### 2️⃣ 问答流程（Retrieve + Generate）

```
用户问题
    │
    ├─▶ 问题 Embedding (Gemini)
    │
    ├─▶ 向量检索 (Chroma)
    │       │
    │       ├─ 相似度计算（Cosine Similarity）
    │       ├─ Top-K 召回（默认 k=5）
    │       └─ 返回 chunks + scores
    │
    ├─▶ 上下文构建 (PromptManager)
    │       │
    │       ├─ 拼接检索片段
    │       ├─ 添加分隔符
    │       └─ Token 截断（max_context_tokens）
    │
    ├─▶ LLM 生成 (Gemini)
    │       │
    │       ├─ System Prompt（角色 + 规则）
    │       ├─ Context（检索内容）
    │       └─ User Question
    │
    └─▶ 结构化输出 (JSON)
            │
            ├─ answer: 生成的答案
            ├─ sources: 引用来源（doc_id + score）
            ├─ confidence: 置信度（LLM Judge）
            └─ latency_ms: 响应时间
```

### 3️⃣ 评估流程（Evaluation）

```
评估基准集 (eval_benchmark.json)
    │
    ├─▶ 批量问答 (RAG Pipeline)
    │       │
    │       └─ 生成答案 + 日志
    │
    ├─▶ 自动评估 (Ragas/DeepEval)
    │       │
    │       ├─ Faithfulness（忠实度）
    │       ├─ Relevance（相关性）
    │       └─ Context Precision（上下文精度）
    │
    ├─▶ 人工校验（抽样）
    │       │
    │       └─ 对比自动评分 vs 人类判断
    │
    └─▶ 评估报告
            │
            ├─ 指标汇总
            ├─ 失败案例分析
            └─ Prompt 版本对比
```

---

## 🧩 核心模块说明

### 1. Core Layer（核心层）

| 模块 | 职责 | 关键类/函数 |
|------|------|------------|
| `config.py` | 配置管理 | `Config`, `load_config()` |
| `embedding.py` | Embedding 服务 | `GeminiEmbedding`, `embed_text()`, `embed_batch()` |
| `llm.py` | LLM 服务 | `GeminiLLM`, `generate()`, `generate_with_retry()` |
| `vector_store.py` | 向量数据库 | `ChromaVectorStore`, `add_documents()`, `search()` |
| `logger.py` | 日志系统 | `RAGLogger`, `log_query()`, `log_retrieval()` |

### 2. Pipeline Layer（管道层）

| 模块 | 职责 | 关键类/函数 |
|------|------|------------|
| `document_processor.py` | 文档处理 | `DocumentProcessor`, `load_and_split()` |
| `retriever.py` | 检索器 | `Retriever`, `retrieve()`, `rerank()` |
| `rag_pipeline.py` | RAG 主流程 | `RAGPipeline`, `query()`, `ingest()` |
| `prompt_manager.py` | Prompt 管理 | `PromptManager`, `build_prompt()`, `load_template()` |

### 3. Evaluation Layer（评估层）

| 模块 | 职责 | 关键类/函数 |
|------|------|------------|
| `metrics.py` | 评估指标 | `calculate_faithfulness()`, `calculate_relevance()` |
| `benchmark.py` | 基准管理 | `Benchmark`, `load_questions()`, `add_result()` |
| `evaluator.py` | 评估器 | `Evaluator`, `evaluate_pipeline()`, `generate_report()` |

---

## 🔧 技术选型理由

| 组件 | 选择 | 理由 |
|------|------|------|
| **LLM** | Gemini | 免费额度充足，支持中文，API 稳定 |
| **Embedding** | Gemini Embedding | 与 LLM 同源，多语言支持好 |
| **向量库** | Chroma | 轻量级，内置持久化，API 友好 |
| **UI** | Streamlit | 状态管理清晰，适合调试型界面 |
| **评估** | Ragas | 专为 RAG 设计，指标全面 |
| **日志** | JSON Lines | 结构化，易于分析与可视化 |

---

## 📊 关键设计决策

### 1. 文档切分策略
- **选择**: RecursiveCharacterTextSplitter
- **参数**: chunk_size=500, overlap=100
- **理由**: 在小语料下平衡语义完整性与检索精度

### 2. 检索策略
- **阶段一**: Dense Vector Search（纯向量检索）
- **未来**: Hybrid Search（向量 + BM25）+ Reranker

### 3. Prompt 设计
- **版本化管理**: prompts/rag_prompt_v1.txt
- **核心约束**: 仅基于上下文回答，不确定时明确拒绝

### 4. 评估方法
- **自动评估**: Ragas（Faithfulness, Relevance, Context Precision）
- **人工校验**: 抽样 5-10 条，对比自动评分

---

## 🚀 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env，填入 GEMINI_API_KEY

# 3. 索引文档
python scripts/ingest_documents.py --input data/sample_docs/

# 4. 启动 UI
streamlit run src/ui/streamlit_app.py

# 5. 运行评估
python scripts/run_evaluation.py
```

---

## 📈 后续演进路线

- **Stage 2**: Hybrid Retrieval + Reranker
- **Stage 3**: Multi-hop QA / Tool Calling
- **Stage 4**: 用户反馈驱动优化

---

## 📝 学习目标映射

| 模块 | 学习目标 |
|------|---------|
| `document_processor.py` | 理解文档切分对检索的影响 |
| `retriever.py` | 掌握向量检索与相似度计算 |
| `rag_pipeline.py` | 理解 RAG 端到端流程 |
| `prompt_manager.py` | 学习 Prompt Engineering |
| `evaluator.py` | 掌握 RAG 评估方法论 |
| `streamlit_app.py` | 学习可观测性与调试 UI |

---

**项目价值**: 不在于"答得多准"，而在于**"我知道为什么它会准或不准"**。
