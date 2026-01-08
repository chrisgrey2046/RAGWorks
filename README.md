# RAGWorks

<div align="center">

![RAG](https://img.shields.io/badge/RAG-Powered-blue)
![Python](https://img.shields.io/badge/Python-3.11-green)
![Gemini](https://img.shields.io/badge/LLM-Gemini-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

**一个学习导向的 RAG（Retrieval-Augmented Generation）问答助手项目**

[特性](#-特性) • [快速开始](#-快速开始) • [架构](#-架构) • [使用指南](#-使用指南) • [评估](#-评估) • [文档](#-文档)

</div>

---

## 📖 项目简介

RAGWorks 是一个 **工程导向的学习型 RAG 项目**，旨在帮助 AI 工程师系统性地学习和掌握 RAG 系统的核心技能。

### 🎯 项目定位

- **类型**: 工程导向的学习型 Demo / 面试级项目
- **形态**: 端到端 RAG 系统 + 可解释评估 + 可调试 UI
- **边界**: 小规模语料、单机运行、云端 API

### 💡 学习目标

通过本项目，你将学会:

✅ RAG 系统的端到端实现
✅ 文档处理、向量检索、Prompt 工程
✅ 评估方法论与失败分析
✅ 可观测性与调试技巧
✅ 真实工程中的设计权衡

---

## ✨ 特性

### 核心功能

- 🔍 **向量检索**: 基于 Chroma 的高效向量检索
- 🤖 **LLM 生成**: 集成 Google Gemini API
- 📄 **文档处理**: 支持 TXT、Markdown 格式
- 🎨 **调试 UI**: 基于 Streamlit 的可视化调试界面
- 📊 **评估框架**: 完整的自动评估与人工校验流程
- 📝 **结构化日志**: JSON Lines 格式的可分析日志

### 技术栈

| 组件 | 技术选型 |
|------|---------|
| LLM | Google Gemini (gemini-pro) |
| Embedding | Gemini Embedding (embedding-001) |
| Vector DB | Chroma (轻量级、内置持久化) |
| UI | Streamlit (状态管理清晰) |
| Evaluation | Custom Metrics (LLM-as-Judge) |
| Logging | Loguru + JSON Lines |

---

## 🚀 快速开始

### 前置要求

- Python 3.11+
- Gemini API Key ([获取地址](https://makersuite.google.com/app/apikey))

### 1. 克隆项目

```bash
git clone https://github.com/chrisgrey2046/RAGWorks.git
cd RAGWorks
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 Gemini API Key:

```bash
GEMINI_API_KEY=your_api_key_here
```

### 4. 索引示例文档

```bash
python scripts/ingest_documents.py --input data/sample_docs/ --reset
```

输出示例:
```
✅ 索引完成！
  文档数量: 3
  文档块数量: 45
  耗时: 12.34 秒
```

### 5. 启动 UI

```bash
streamlit run src/ui/streamlit_app.py
```

访问 http://localhost:8501 即可开始使用！

---

## 🏗️ 架构

### 项目结构

```
RAGWorks/
├── src/                          # 源代码
│   ├── core/                     # 核心模块
│   │   ├── config.py            # 配置管理
│   │   ├── embedding.py         # Embedding 服务
│   │   ├── llm.py               # LLM 服务
│   │   ├── vector_store.py      # 向量数据库
│   │   └── logger.py            # 日志系统
│   │
│   ├── pipeline/                 # RAG 管道
│   │   ├── document_processor.py  # 文档处理
│   │   ├── retriever.py          # 检索器
│   │   ├── rag_pipeline.py       # RAG 主流程
│   │   └── prompt_manager.py     # Prompt 管理
│   │
│   ├── evaluation/               # 评估模块
│   │   ├── metrics.py           # 评估指标
│   │   ├── benchmark.py         # 基准管理
│   │   └── evaluator.py         # 评估器
│   │
│   └── ui/                       # 用户界面
│       └── streamlit_app.py     # Streamlit 应用
│
├── data/                         # 数据目录
│   ├── sample_docs/             # 示例文档
│   ├── chroma_db/               # 向量数据库（.gitignore）
│   └── logs/                    # 运行日志（.gitignore）
│
├── prompts/                      # Prompt 模板
│   ├── rag_prompt_v1.txt        # RAG 生成 Prompt
│   └── judge_prompt.txt         # LLM Judge Prompt
│
├── config/                       # 配置文件
│   └── eval_benchmark.json      # 评估基准问题集
│
├── scripts/                      # 工具脚本
│   ├── ingest_documents.py      # 文档索引
│   ├── run_evaluation.py        # 运行评估
│   └── export_logs.py           # 日志导出
│
├── ARCHITECTURE.md               # 架构文档
├── PRD.md                        # 产品需求文档
└── README.md                     # 本文件
```

### 数据流

```
用户问题
    ↓
[问题 Embedding] → Gemini Embedding API
    ↓
[向量检索] → Chroma Vector Store
    ↓
[上下文构建] → Prompt Manager
    ↓
[LLM 生成] → Gemini LLM API
    ↓
[结构化输出] → JSON Response
    ↓
[日志记录] → JSON Lines
```

---

## 📚 使用指南

### 文档索引

索引单个文件:
```bash
python scripts/ingest_documents.py --input path/to/document.md
```

索引整个目录:
```bash
python scripts/ingest_documents.py --input path/to/docs/ --reset
```

参数说明:
- `--input`: 输入文件或目录路径（必需）
- `--reset`: 重置向量数据库（删除现有数据）

### 问答查询

#### 使用 UI（推荐）

```bash
streamlit run src/ui/streamlit_app.py
```

UI 功能:
- 💬 实时问答
- 🔍 查看检索到的文档块
- ⚙️ 调整检索参数（top_k、score_threshold）
- 📊 查看响应时间和置信度
- 🎛️ 切换 Prompt 版本

#### 使用 Python API

```python
from src.pipeline.rag_pipeline import rag_pipeline

# 执行查询
result = rag_pipeline.query(
    question="什么是 RAG？",
    top_k=5,
    score_threshold=0.0,
    prompt_version="rag_prompt_v1"
)

print(f"答案: {result['answer']}")
print(f"来源: {result['sources']}")
print(f"耗时: {result['latency_ms']} ms")
```

### 评估系统

运行完整评估:
```bash
python scripts/run_evaluation.py
```

评估特定类别:
```bash
python scripts/run_evaluation.py --category factual
```

参数说明:
- `--benchmark`: 基准测试集文件路径（默认: `config/eval_benchmark.json`）
- `--top-k`: 检索数量（默认: 5）
- `--category`: 问题类别（factual, reasoning, locational, negative）
- `--output`: 评估结果输出目录（默认: `evaluation_results/`）

评估指标:
- **Faithfulness**: 答案是否基于上下文（0-1）
- **Relevance**: 答案是否回答了问题（0-1）
- **Context Precision**: 检索到的文档是否相关（0-1）
- **Recall@K**: 相关文档的召回率（0-1）

### 日志导出

导出为 CSV:
```bash
python scripts/export_logs.py --output logs.csv --format csv
```

导出为 JSON:
```bash
python scripts/export_logs.py --output logs.json --format json
```

按日期过滤:
```bash
python scripts/export_logs.py --output logs.csv \
  --start-date 2024-01-01 \
  --end-date 2024-01-31
```

---

## 📊 评估

### 基准测试集

项目包含 20 个精心设计的测试问题，覆盖:

- **事实型问题**（Factual）: 定义、概念
- **推理型问题**（Reasoning）: 对比、分析
- **定位型问题**（Locational）: 特定内容查找
- **负样本**（Negative）: 文档中不存在的答案

### 评估流程

1. **自动评估**: 使用 LLM-as-Judge 方法自动评分
2. **人工校验**: 抽样对比自动评分与人类判断
3. **失败分析**: 系统性分析失败案例
4. **迭代优化**: 基于评估结果改进系统

### 示例报告

```
📊 评估结果摘要
============================================================
总问题数: 20
评估耗时: 245.67 秒
------------------------------------------------------------
平均忠实度: 0.856
平均相关性: 0.892
平均上下文精度: 0.734
平均召回率@K: 0.812
------------------------------------------------------------
平均延迟: 2450.23 ms
P50 延迟: 2123.45 ms
P95 延迟: 3876.12 ms
============================================================
```

---

## 🔧 配置

### 环境变量 (.env)

```bash
# Gemini API
GEMINI_API_KEY=your_api_key

# 模型配置
GEMINI_MODEL=gemini-pro
GEMINI_EMBEDDING_MODEL=models/embedding-001

# RAG 参数
CHUNK_SIZE=500
CHUNK_OVERLAP=100
TOP_K=5
MAX_CONTEXT_TOKENS=2000

# LLM 参数
TEMPERATURE=0.1
MAX_OUTPUT_TOKENS=1024
```

### 可调参数说明

| 参数 | 说明 | 推荐值 | 影响 |
|------|------|--------|------|
| `CHUNK_SIZE` | 文档切分块大小 | 500 | 越大语义越完整，但检索粒度越粗 |
| `CHUNK_OVERLAP` | 切分重叠大小 | 100 | 减少跨块语义断裂 |
| `TOP_K` | 检索数量 | 5 | 越大召回率越高，但噪音越多 |
| `TEMPERATURE` | 生成随机性 | 0.1 | 越低越确定性，越高越多样化 |

---

## 🐛 故障排除

### 问题 1: `ModuleNotFoundError`

**原因**: Python 路径未正确配置

**解决**:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### 问题 2: Gemini API 超时

**原因**: 网络问题或 API 限流

**解决**:
- 检查网络连接
- 确认 API Key 有效
- 降低请求频率（系统已内置重试机制）

### 问题 3: 向量数据库为空

**原因**: 未索引文档或索引失败

**解决**:
```bash
python scripts/ingest_documents.py --input data/sample_docs/ --reset
```

### 问题 4: UI 无法启动

**原因**: 端口被占用或依赖缺失

**解决**:
```bash
# 检查依赖
pip install -r requirements.txt

# 指定其他端口
streamlit run src/ui/streamlit_app.py --server.port 8502
```

---

## 📖 文档

- [ARCHITECTURE.md](ARCHITECTURE.md) - 详细架构设计
- [PRD.md](PRD.md) - 产品需求文档
- [示例文档](data/sample_docs/) - 包含 RAG、AI 工程、向量数据库等主题

---

## 🛣️ 路线图

### 阶段一 ✅（当前）

- [x] 基础 RAG 管道
- [x] Chroma 向量检索
- [x] Streamlit UI
- [x] 自动评估框架

### 阶段二 🚧（规划中）

- [ ] Hybrid Retrieval（向量 + BM25）
- [ ] Reranker 集成
- [ ] FAISS 性能对比
- [ ] 多 Prompt 版本管理

### 阶段三 💡（未来）

- [ ] Multi-hop QA
- [ ] Agent 集成（Tool Calling）
- [ ] 用户反馈驱动优化
- [ ] PDF 文档支持

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

### 贡献指南

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📜 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

---

## 🙏 致谢

- [Google Gemini](https://ai.google.dev/) - LLM 和 Embedding API
- [Chroma](https://www.trychroma.com/) - 向量数据库
- [LangChain](https://www.langchain.com/) - 文本切分工具
- [Streamlit](https://streamlit.io/) - UI 框架

---

## 📧 联系方式

- GitHub: [@chrisgrey2046](https://github.com/chrisgrey2046)
- Project Link: [https://github.com/chrisgrey2046/RAGWorks](https://github.com/chrisgrey2046/RAGWorks)

---

<div align="center">

**⭐ 如果这个项目对你有帮助，请给它一个 Star！**

Made with ❤️ by Chris Grey

</div>
