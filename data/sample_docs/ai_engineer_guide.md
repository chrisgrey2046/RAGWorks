# AI 工程师技能图谱

## AI 工程师的角色定位

AI 工程师（AI Engineer）是连接机器学习研究和实际应用的桥梁。与机器学习研究员（ML Researcher）和数据科学家（Data Scientist）不同，AI 工程师更关注如何将 AI 能力集成到实际产品中。

## 核心技能领域

### 1. LLM 应用开发

#### Prompt Engineering

- **基础技能**：
  - Zero-shot、Few-shot Prompting
  - Chain-of-Thought（CoT）
  - Self-Consistency
  - ReAct（Reasoning + Acting）
- **进阶技能**：
  - Prompt 优化与评估
  - 动态 Prompt 生成
  - Prompt 版本管理

#### LLM API 使用

- **主流 API**：
  - OpenAI API（GPT-4、GPT-3.5）
  - Anthropic API（Claude）
  - Google Gemini API
  - 开源模型 API（Llama、Mistral 等）
- **关键概念**：
  - Token 计算与优化
  - Rate Limiting 与重试策略
  - 成本控制
  - 流式输出

### 2. RAG 系统开发

- **文档处理**：切分策略、元数据管理
- **向量检索**：Embedding 选择、相似度计算
- **Prompt 设计**：上下文组织、指令优化
- **评估方法**：Faithfulness、Relevance、Recall

### 3. Agent 开发

#### 工具调用（Tool Calling）

- Function Calling API
- 工具描述与 Schema 设计
- 错误处理与容错

#### 多步推理

- Planning 策略
- Memory 管理
- Self-Reflection

### 4. 向量数据库

#### 常用向量数据库

- **开源**：
  - Chroma：轻量级，适合原型开发
  - FAISS：Meta 开源，性能优秀
  - Milvus：分布式，适合大规模
- **商业**：
  - Pinecone：完全托管
  - Weaviate：支持多模态
  - Qdrant：高性能

#### 核心操作

- 文档索引（Indexing）
- 向量搜索（Search）
- 元数据过滤（Filtering）
- 批量操作优化

### 5. 评估与监控

#### 离线评估

- 构建基准测试集（Benchmark）
- 自动评估指标（Metrics）
- 人工评估（Human Evaluation）
- A/B 测试

#### 在线监控

- 日志记录（Logging）
- 性能指标（Latency、Throughput）
- 成本监控（Token Usage、API Cost）
- 用户反馈收集

### 6. 工程能力

#### 后端开发

- RESTful API 设计
- 异步处理（Async/Await）
- 错误处理与降级策略
- 缓存机制

#### 数据处理

- 文档解析（PDF、Word、HTML）
- 文本清洗与预处理
- 批量处理优化
- 数据版本管理

#### DevOps

- Docker 容器化
- CI/CD 流水线
- 环境配置管理
- 日志与监控

## 学习路径建议

### 阶段一：基础能力（1-2 个月）

1. **熟悉 LLM API**
   - 完成 OpenAI/Gemini API 快速入门
   - 实践基础 Prompt Engineering
   - 理解 Token、Temperature 等参数

2. **构建简单 RAG 系统**
   - 实现文档索引和检索
   - 集成向量数据库
   - 完成端到端问答

3. **学习评估方法**
   - 构建小规模测试集
   - 实现基础评估指标
   - 分析失败案例

### 阶段二：进阶能力（2-3 个月）

1. **优化 RAG 性能**
   - Hybrid Retrieval
   - Reranker 集成
   - Prompt 优化

2. **开发 Agent 系统**
   - Tool Calling 实践
   - 多步推理实现
   - Memory 管理

3. **工程化**
   - API 服务化
   - 监控系统搭建
   - 性能优化

### 阶段三：深入专业（3+ 个月）

1. **Fine-tuning**
   - LoRA、QLoRA
   - 数据准备与清洗
   - 训练与评估

2. **多模态应用**
   - 图像理解（Vision-Language）
   - 语音处理（Speech）
   - 文档理解（Document AI）

3. **生产级部署**
   - 高并发处理
   - 成本优化
   - A/B 测试框架

## 实践项目推荐

### 入门级

1. **个人知识库问答**：索引个人文档，实现问答
2. **代码助手**：基于代码库的问答系统
3. **文档总结工具**：自动生成文档摘要

### 进阶级

1. **多文档对比分析**：对比多个文档的异同
2. **客服机器人**：集成工具调用的客服系统
3. **数据分析 Agent**：自动分析数据并生成报告

### 高级

1. **企业级 RAG 平台**：支持多租户、权限管理
2. **AI 编程助手**：代码生成、重构、测试
3. **研究助手**：文献检索、总结、推理

## 面试准备

### 常见问题

1. **RAG 相关**
   - 如何处理检索失败？
   - 如何优化检索精度？
   - 如何评估 RAG 系统性能？

2. **Prompt 相关**
   - 如何设计有效的 Prompt？
   - 如何处理长上下文？
   - 如何减少 LLM 幻觉？

3. **工程相关**
   - 如何设计 API 接口？
   - 如何处理并发请求？
   - 如何控制成本？

### 项目展示要点

1. **清晰的问题定义**：解决什么问题？
2. **技术选型理由**：为什么选择这个方案？
3. **评估方法**：如何验证效果？
4. **失败案例分析**：遇到哪些问题？如何解决？
5. **未来优化方向**：还可以如何改进？

## 推荐资源

### 在线课程

- DeepLearning.AI：LangChain 系列课程
- Hugging Face：Transformers 课程
- Fast.ai：Practical Deep Learning

### 开源项目

- LangChain：LLM 应用开发框架
- LlamaIndex：RAG 框架
- AutoGPT：Agent 框架

### 技术博客

- Pinecone Blog：向量数据库与 RAG
- OpenAI Blog：LLM 应用案例
- Anthropic Blog：Claude 使用指南

---

本文档整理了 AI 工程师需要掌握的核心技能和学习路径，是 RAGWorks 项目的参考资料。
