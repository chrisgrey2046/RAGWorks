# 产品需求文档（PRD）
## 阶段一：RAG 问答助手（AI 工程师学习导向）

---

## 一、项目背景与学习目标（Why）

本项目的核心目的**不是交付一个完整商业产品**，而是通过构建一个可运行、可评估、可调试的 RAG（Retrieval-Augmented Generation）问答助手，系统性学习并验证 **AI 开发工程师（AI Engineer）在真实工作中必备的核心技能**。

### 1.1 项目定位
- 类型：**工程导向的学习型 Demo / 面试级项目**
- 形态：端到端 RAG 系统 + 可解释评估 + 可调试 UI
- 边界：小规模语料、单机运行、云端 API

### 1.2 学习成功标准（Learning Success Criteria）
当满足以下条件时，视为项目学习目标达成：
- 能清楚解释并权衡 RAG 中的关键设计选择（切分、检索、Prompt、评估）
- 能通过日志与评估指标定位 RAG 失败原因（召回不足 / 幻觉 / 上下文未使用）
- 能在面试场景下 **10 分钟内演示系统并解释架构与 trade-off**

---

## 二、能力映射（项目 → AI 工程师技能）

| 项目模块 | 对应工程能力 |
|--------|-------------|
| 文档切分与索引 | 数据预处理、语义建模 |
| 向量检索 | 信息检索基础、Embedding 理解 |
| RAG Prompt | Prompt Engineering、上下文控制 |
| JSON API 设计 | 后端工程与系统接口设计 |
| 日志与评估 | 可观测性、离线评估 |
| 失败分析 | Debug 能力、系统性思维 |

---

## 三、范围定义（Scope）

### 3.1 要做的（阶段一）
- 构建 **标准 RAG 问答管道**（Ingest → Retrieve → Generate）
- 支持结构化 JSON 输出，便于下游与评估
- 引入最小但真实的自动评估与人工校验

### 3.2 不做的（刻意不做）
- 不进行模型微调（SFT / DPO / PPO）
- 不追求高并发与线上 SLA
- 不做复杂前端与权限系统

> 说明：这些能力将在后续阶段扩展，本阶段聚焦 **“RAG 工程基本功”**。

---

## 四、目标用户与使用场景

### 4.1 目标用户
- 学习 AI / LLM 工程的个人
- 需要展示 RAG 能力的求职者

### 4.2 使用场景
- 对技术文档 / 学习资料进行问答
- 演示 RAG 系统在小语料下的效果与局限
- 对不同参数与 Prompt 进行对比实验

---

## 五、系统总体设计（方案 A）

### 5.0 技术选型与决策依据

| 模块 | 方案 | 优势 | 劣势 | 本阶段选择理由 |
|----|----|----|----|----|
| 向量库 | Chroma | 易用、内置持久化、API 友好 | 性能一般 | 适合单机学习与快速迭代 |
| 向量库（备选） | FAISS | 检索性能强 | 需自行管理持久化 | Stage 2 用于性能对比学习 |
| UI | Streamlit | 状态管理清晰 | 灵活性略低 | 适合调试型 UI |
| UI（备选） | Gradio | 快速 demo | 状态控制弱 | 可用于快速展示 |

本阶段优先选择**学习成本低、可快速调试**的方案，性能型方案留作后续对比实验。

### 5.1 架构概览

- 前端：Gradio 或 Streamlit（调试友好）
- 应用层：Python（模块化 Pipeline）
- 向量存储：Chroma / FAISS（本地持久化）
- 模型服务：云端 LLM API + Embedding API

### 5.2 数据流
1. 文档导入 → 清洗 → 切分 → Embedding → 向量库
2. 用户提问 → 向量检索 → 上下文拼接
3. Prompt 生成 → LLM 推理 → JSON 结果
4. 日志记录 → 评估与回归分析

---

## 六、核心功能设计（MVP）

### 6.1 文档处理
- 支持格式：TXT / Markdown（PDF 为可选增强）
- 切分策略（默认）：
  - Recursive Split
  - chunk_size: 500 tokens
  - overlap: 100 tokens

#### 参数选择依据
- 500 tokens：在小语料下兼顾语义完整性与检索精度
- 100 overlap：降低跨段落语义断裂风险
- 计划进行消融实验：chunk_size ∈ {256, 500, 1024}

- 元数据：doc_id、chunk_id、offset、language
- 支持格式：TXT / Markdown（PDF 为可选增强）
- 切分策略（默认）：
  - Recursive Split
  - chunk_size: 500 tokens
  - overlap: 100 tokens
- 元数据：doc_id、chunk_id、offset、language

### 6.2 向量检索
- Embedding：云端高质量模型（支持多语言）
- 检索方式：Dense Vector Search
- 参数：top_k（可调）、score_threshold

### 6.3 RAG 生成与 Prompt

#### Prompt 模板示例（v1）
```text
SYSTEM:
你是一个严谨的问答助手。
规则：
1. 仅基于【上下文】回答问题
2. 如果上下文中没有答案，明确回复“资料中未找到相关信息”
3. 回答中如引用信息，请标注对应 doc_id

【上下文】
{context}

USER:
{question}
```

- Prompt 文件化管理（prompts/prompt_v1.txt）
- Prompt 变更需同步评估结果，用于回归对比
- Prompt 结构：
  - system：角色与规则
  - context：检索片段（delimiter 隔离）
  - user：问题
- 明确约束：
  - 仅基于上下文回答
  - 不确定时返回“未在资料中找到”

### 6.4 输出格式（JSON）
```json
{
  "answer": "...",
  "sources": [
    {
      "doc_id": "guide.md",
      "chunk_id": "guide-12",
      "offset": [120, 340],
      "score": 0.83
    }
  ],
  "confidence": {
    "type": "llm_judge",
    "value": 0.72,
    "method": "让独立 LLM 基于答案与上下文一致性打分"
  },
  "latency_ms": 2450
}
```

---

## 七、RAG 失败模式与可观测性

### 7.1 常见失败模式
- 检索失败：相关 chunk 未被召回（Recall 低）
- 利用失败：检索到但未被模型使用
- 生成失败：基于上下文但出现幻觉

### 7.2 对应指标

| 层级 | 指标 |
|----|----|
| 检索 | Recall@k、Top-k Similarity |
| 上下文 | Context Precision / Utilization |
| 生成 | Faithfulness / Relevance |

---

## 八、评估策略（学习导向）

### 8.1 基准集
- 10–20 条人工构造问题
- 覆盖类型：
  - 简单事实型（定义、概念）
  - 定位型（某段内容在哪）
  - 推理/总结型
  - 负样本（文档中不存在答案）
- 每条问题标注：
  - 期望命中 doc_id
  - 关键要点（bullet points）
- 10–20 条人工构造问题
- 每条问题附：期望命中文档 + 关键要点

### 8.2 自动评估
- 使用 Ragas / DeepEval
- 指标：faithfulness、relevance、context precision

### 8.3 人工校验
- 抽样 5–10 条
- 对比：模型评分 vs 人类判断

> 目的：理解“评估分数 ≠ 真实体验”的差异

---

## 九、日志与调试设计

### 9.0 错误处理与降级策略
- LLM / Embedding API 超时：最多重试 3 次（指数退避）
- 检索结果为空：返回“资料中未找到相关信息”，并记录 empty_retrieval
- Embedding 失败：终止索引流程并提示具体文件



### 9.1 日志字段
- request_id / question
- retrieval_hits（chunk_id + score）
- context_tokens / truncated_context
- prompt_version
- tokens_in / tokens_out
- latency_ms / error_code

### 9.2 调试 UI
- 展示检索 chunk
- 可查看最终 Prompt（折叠）
- 参数实时调节（top_k / temperature）

---

## 十、非功能性要求

- 响应时间：P50 ≤ 6s（小语料）
- 稳定性：50 次连续查询无崩溃
- 可复现：requirements + README

---

## 十一、里程碑（学习节奏）

- Day 1：RAG 管道最小闭环
- Day 2：评估与日志
- Day 3：调试 UI + Prompt 优化
- Day 4：失败案例分析与总结
- Day 5：部署与面试演示准备

---

## 十二、后续演进路线（非本阶段）

- Stage 2：Hybrid Retrieval + Reranker
- Stage 3：Multi-hop QA / Tool Calling
- Stage 4：用户反馈驱动的 Prompt / 检索优化

---

## 十三、最终交付物

- 可运行代码仓（含配置与日志）
- Demo UI（本地 / HF Spaces）
- 评估报告（自动 + 人工）
- 技术总结文档（设计取舍与失败分析）

> 本项目的最终价值不在于“答得多准”，而在于 **“我知道为什么它会准或不准”**。

