# 向量数据库使用指南

## 什么是向量数据库？

向量数据库（Vector Database）是专门用于存储和检索高维向量的数据库系统。在 AI 应用中，向量数据库主要用于存储文本、图像等数据的 Embedding 向量，并支持高效的相似度搜索。

## 为什么需要向量数据库？

传统的关系型数据库（如 MySQL、PostgreSQL）和 NoSQL 数据库（如 MongoDB）都不适合存储和检索高维向量数据。向量数据库的优势在于：

1. **高效的相似度搜索**：支持快速的 k-NN（k 近邻）搜索
2. **高维向量支持**：可以处理 768、1536 等高维向量
3. **可扩展性**：支持海量向量的存储和检索
4. **元数据过滤**：支持基于元数据的过滤查询

## 主流向量数据库对比

### Chroma

- **类型**：开源、嵌入式
- **优势**：
  - 安装简单，无需额外服务
  - 内置持久化支持
  - API 友好，易于上手
  - 支持 Python 和 JavaScript
- **劣势**：
  - 性能一般，不适合大规模数据
  - 功能相对简单
- **适用场景**：原型开发、小规模应用、学习测试

### FAISS

- **类型**：开源库（Meta）
- **优势**：
  - 检索性能极强
  - 支持多种索引类型（IVF、HNSW 等）
  - CPU 和 GPU 加速
- **劣势**：
  - 需要手动管理持久化
  - API 相对底层
  - 缺少分布式支持
- **适用场景**：高性能检索、研究实验、离线批处理

### Pinecone

- **类型**：商业、完全托管
- **优势**：
  - 完全托管，无需运维
  - 性能稳定
  - 支持实时更新
  - 提供 Web 控制台
- **劣势**：
  - 商业服务，有成本
  - 数据存储在云端
- **适用场景**：生产环境、快速上线、中小规模应用

### Milvus

- **类型**：开源、分布式
- **优势**：
  - 支持大规模数据
  - 分布式架构
  - 支持多种索引和距离度量
  - 云原生设计
- **劣势**：
  - 部署复杂
  - 资源消耗较大
- **适用场景**：大规模生产环境、企业级应用

### Weaviate

- **类型**：开源、可托管
- **优势**：
  - 支持多模态（文本、图像）
  - 内置 GraphQL API
  - 支持混合搜索
  - 可视化界面
- **劣势**：
  - 相对重量级
  - 学习曲线较陡
- **适用场景**：多模态应用、复杂查询场景

## 核心概念

### Embedding

Embedding 是将文本、图像等数据转换为向量表示的过程。常用的 Embedding 模型：

- **文本 Embedding**：
  - OpenAI text-embedding-ada-002（1536 维）
  - Gemini embedding-001（768 维）
  - BGE-large-zh（1024 维）
  - sentence-transformers 系列

### 相似度度量

向量数据库支持多种相似度度量方法：

1. **余弦相似度（Cosine Similarity）**
   - 范围：[-1, 1]，1 表示完全相同
   - 不受向量长度影响
   - 最常用的度量方法

2. **欧氏距离（Euclidean Distance）**
   - 范围：[0, ∞)，0 表示完全相同
   - 受向量长度影响

3. **点积（Dot Product）**
   - 范围：[-∞, ∞]
   - 结合了方向和长度信息

### 索引类型

向量数据库使用不同的索引结构来加速搜索：

1. **Flat（暴力搜索）**
   - 精确搜索，100% 准确
   - 速度慢，适合小规模数据

2. **IVF（倒排文件索引）**
   - 将向量空间划分为多个区域
   - 平衡速度和准确性
   - 适合中等规模数据

3. **HNSW（分层可导航小世界图）**
   - 基于图的索引结构
   - 速度快，准确性高
   - 适合大规模数据

## Chroma 使用示例

### 安装

```bash
pip install chromadb
```

### 基础使用

```python
import chromadb

# 创建客户端
client = chromadb.PersistentClient(path="./chroma_db")

# 创建集合
collection = client.get_or_create_collection(
    name="my_documents",
    metadata={"hnsw:space": "cosine"}
)

# 添加文档
collection.add(
    documents=["文档1内容", "文档2内容"],
    metadatas=[{"source": "doc1"}, {"source": "doc2"}],
    ids=["id1", "id2"]
)

# 查询
results = collection.query(
    query_texts=["查询内容"],
    n_results=5
)
```

### 高级功能

```python
# 使用自定义 Embedding
from chromadb.utils import embedding_functions

embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = client.get_or_create_collection(
    name="my_documents",
    embedding_function=embedding_func
)

# 元数据过滤
results = collection.query(
    query_texts=["查询内容"],
    n_results=5,
    where={"source": "doc1"}  # 只检索 source 为 doc1 的文档
)

# 更新文档
collection.update(
    ids=["id1"],
    documents=["更新后的内容"],
    metadatas=[{"source": "doc1", "updated": True}]
)

# 删除文档
collection.delete(ids=["id1"])
```

## 最佳实践

### 1. Embedding 模型选择

- **考虑因素**：
  - 语言支持（中文、英文、多语言）
  - 向量维度（越高越准确，但存储和计算成本越高）
  - 性能（生成速度）
  - 成本（API 费用）

- **推荐**：
  - 中文场景：BGE-large-zh、m3e-base
  - 英文场景：OpenAI ada-002、sentence-transformers
  - 多语言：multilingual-e5、LaBSE

### 2. 元数据设计

- **关键字段**：
  - doc_id：文档唯一标识
  - chunk_id：文档块标识
  - source：来源
  - timestamp：时间戳
  - language：语言
  - category：分类

- **用途**：
  - 过滤查询
  - 追溯来源
  - 权限控制

### 3. 数据持久化

- **Chroma**：自动持久化到本地目录
- **FAISS**：需要手动保存和加载索引
- **生产环境**：建议定期备份

### 4. 性能优化

- **批量操作**：一次插入多个文档，减少 I/O
- **索引优化**：根据数据规模选择合适的索引类型
- **缓存**：缓存热门查询结果
- **异步处理**：使用异步 API 提高吞吐量

## 常见问题

### Q1: 向量数据库如何选择？

- **小规模学习/原型**：Chroma
- **高性能要求**：FAISS、Milvus
- **快速上线/托管**：Pinecone、Weaviate
- **大规模生产**：Milvus、Qdrant

### Q2: 如何提高检索准确性？

1. 使用高质量的 Embedding 模型
2. 优化文档切分策略
3. 增加元数据过滤
4. 使用 Hybrid Search（向量 + 关键词）
5. 集成 Reranker

### Q3: 如何处理向量数据库过大？

1. 定期清理过期数据
2. 使用压缩索引（PQ、SQ）
3. 分片存储
4. 使用分布式向量数据库

### Q4: 向量检索的延迟如何优化？

1. 使用更快的索引类型（HNSW）
2. 减少检索数量（top_k）
3. 使用 GPU 加速
4. 部署到距离用户更近的区域

## 未来趋势

1. **混合搜索**：结合向量检索和传统搜索
2. **多模态支持**：统一处理文本、图像、音频
3. **实时更新**：支持更快的数据更新
4. **自动优化**：AI 驱动的索引优化
5. **边缘部署**：在设备端运行向量检索

---

本文档介绍了向量数据库的核心概念和使用方法，是 RAGWorks 项目的技术参考。
