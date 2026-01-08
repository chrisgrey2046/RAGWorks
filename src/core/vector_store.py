"""
向量数据库模块
封装 Chroma 向量数据库操作
"""
from typing import List, Dict, Any, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings
from loguru import logger

from src.core.config import config
from src.core.embedding import embedding_service


class ChromaVectorStore:
    """Chroma 向量数据库封装"""

    def __init__(self, persist_dir: str = None, collection_name: str = "rag_documents"):
        """
        初始化向量数据库

        Args:
            persist_dir: 持久化目录
            collection_name: 集合名称
        """
        self.persist_dir = Path(persist_dir or config.chroma_persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name

        # 初始化 Chroma 客户端
        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir),
            settings=Settings(anonymized_telemetry=False),
        )

        # 获取或创建集合
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},  # 使用余弦相似度
        )

        logger.info(f"Initialized ChromaVectorStore: {self.collection_name} at {self.persist_dir}")

    def add_documents(
        self,
        texts: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str],
    ) -> None:
        """
        添加文档到向量数据库

        Args:
            texts: 文档文本列表
            metadatas: 元数据列表
            ids: 文档 ID 列表
        """
        if not texts:
            logger.warning("No documents to add")
            return

        if len(texts) != len(metadatas) or len(texts) != len(ids):
            raise ValueError("texts, metadatas, and ids must have the same length")

        logger.info(f"Adding {len(texts)} documents to vector store...")

        # 生成 embeddings
        embeddings = []
        for i, text in enumerate(texts):
            try:
                embedding = embedding_service.embed_text(text)
                embeddings.append(embedding)
            except Exception as e:
                logger.error(f"Failed to embed document {ids[i]}: {e}")
                raise

        # 添加到 Chroma
        self.collection.add(
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids,
        )

        logger.info(f"Successfully added {len(texts)} documents")

    def search(
        self,
        query: str,
        top_k: int = None,
        filter_dict: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        向量检索

        Args:
            query: 查询文本
            top_k: 返回结果数量
            filter_dict: 元数据过滤条件

        Returns:
            检索结果列表
        """
        top_k = top_k or config.top_k

        # 生成查询 embedding
        query_embedding = embedding_service.embed_query(query)

        # 执行检索
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter_dict,
            include=["documents", "metadatas", "distances"],
        )

        # 格式化结果
        formatted_results = []
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                formatted_results.append(
                    {
                        "chunk_id": results["ids"][0][i],
                        "text": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "score": 1 - results["distances"][0][i],  # 转换为相似度分数
                        "distance": results["distances"][0][i],
                    }
                )

        logger.debug(f"Retrieved {len(formatted_results)} documents for query")
        return formatted_results

    def delete_collection(self) -> None:
        """删除集合"""
        self.client.delete_collection(name=self.collection_name)
        logger.info(f"Deleted collection: {self.collection_name}")

    def get_collection_count(self) -> int:
        """获取集合中的文档数量"""
        return self.collection.count()

    def reset(self) -> None:
        """重置集合（删除所有文档）"""
        self.delete_collection()
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(f"Reset collection: {self.collection_name}")


# 全局向量数据库实例
vector_store = ChromaVectorStore()
