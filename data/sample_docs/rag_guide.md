# RAG 系统入门指南

## 什么是 RAG？

RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合了信息检索和大语言模型生成能力的技术架构。它通过在生成答案前先检索相关文档，来提高答案的准确性和可靠性。

## RAG 的核心组件

### 1. 文档处理与索引

文档处理是 RAG 系统的第一步，主要包括：

- **文档加载**：支持多种格式（TXT、Markdown、PDF、Word 等）
- **文本清洗**：去除特殊字符、多余空格等
- **文档切分**：将长文档切分为较小的块（chunks）
  - 常用参数：chunk_size（块大小）、overlap（重叠大小）
  - 推荐值：chunk_size=500-1000 tokens，overlap=100-200 tokens

### 2. 向量化与存储

将文档块转换为向量表示，并存储到向量数据库中：

- **Embedding 模型**：将文本转换为高维向量
  - 常用模型：OpenAI embeddings、Gemini embeddings、BGE 系列
- **向量数据库**：存储和检索向量
  - 轻量级：Chroma、FAISS
  - 生产级：Pinecone、Weaviate、Qdrant

### 3. 检索器（Retriever）

检索器负责找到与用户问题最相关的文档块：

- **检索方式**：
  - Dense Retrieval：基于向量相似度（如余弦相似度）
  - Sparse Retrieval：基于关键词匹配（如 BM25）
  - Hybrid Retrieval：结合 Dense 和 Sparse
- **检索参数**：
  - top_k：返回前 k 个最相关的结果
  - score_threshold：相似度阈值

### 4. 生成器（Generator）

使用大语言模型基于检索到的上下文生成答案：

- **Prompt 设计**：
  - System Prompt：定义角色和规则
  - Context：检索到的相关文档
  - User Question：用户的问题
- **生成参数**：
  - temperature：控制生成的随机性（0-1）
  - max_tokens：最大生成长度

## RAG 的工作流程

1. **用户提问**：用户输入问题
2. **问题向量化**：将问题转换为向量
3. **向量检索**：在向量数据库中搜索相似文档
4. **上下文构建**：将检索到的文档组织成上下文
5. **LLM 生成**：基于上下文生成答案
6. **返回结果**：将答案和引用来源返回给用户

## RAG 的优势

- **减少幻觉**：答案基于真实文档，降低模型编造信息的风险
- **可追溯性**：可以追溯答案的来源
- **知识更新**：无需重新训练模型，只需更新文档库
- **领域适应**：可以针对特定领域构建知识库

## RAG 的挑战

### 检索失败

- **问题**：相关文档未被检索到
- **原因**：embedding 质量差、chunk 切分不当、检索参数设置不合理
- **解决方案**：优化 embedding 模型、调整 chunk 策略、使用 Hybrid Retrieval

### 利用失败

- **问题**：检索到相关文档但模型未使用
- **原因**：Prompt 设计不当、上下文过长、信息淹没
- **解决方案**：优化 Prompt、使用 Reranker、控制上下文长度

### 生成失败

- **问题**：基于上下文但仍然产生幻觉
- **原因**：模型能力不足、Prompt 约束不够
- **解决方案**：使用更强大的模型、增强 Prompt 约束

## RAG 评估方法

### 检索层面

- **Recall@K**：相关文档的召回率
- **Precision**：检索结果的精确度
- **MRR（Mean Reciprocal Rank）**：相关文档排名的倒数平均值

### 生成层面

- **Faithfulness（忠实度）**：答案是否基于上下文
- **Relevance（相关性）**：答案是否回答了问题
- **Context Precision**：上下文的精确度
- **Context Utilization**：上下文的利用率

## 最佳实践

1. **从简单开始**：先实现基础的 Dense Retrieval，再考虑优化
2. **重视评估**：建立评估基准，量化系统性能
3. **可观测性**：记录日志，便于调试和分析
4. **迭代优化**：基于失败案例持续改进

## 进阶方向

- **Hybrid Retrieval**：结合多种检索方法
- **Reranker**：对检索结果进行重排序
- **Multi-hop QA**：支持多轮推理
- **Agent 集成**：结合工具调用能力

---

本文档是 RAGWorks 项目的一部分，用于演示 RAG 系统的基本概念和实现方法。
