"""
检索器模块
负责向量检索和结果排序
"""
import time
from typing import List, Dict, Any, Optional
from loguru import logger

from src.core.config import config
from src.core.vector_store import vector_store


class Retriever:
    """检索器"""

    def __init__(self, vector_store_instance=None, top_k: int = None):
        """
        初始化检索器

        Args:
            vector_store_instance: 向量数据库实例
            top_k: 检索数量
        """
        self.vector_store = vector_store_instance or vector_store
        self.top_k = top_k or config.top_k

        logger.info(f"Initialized Retriever: top_k={self.top_k}")

    def retrieve(
        self,
        query: str,
        top_k: int = None,
        score_threshold: float = 0.0,
        filter_dict: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        执行检索

        Args:
            query: 查询文本
            top_k: 检索数量
            score_threshold: 相似度阈值
            filter_dict: 元数据过滤条件

        Returns:
            检索结果列表
        """
        top_k = top_k or self.top_k

        start_time = time.time()

        # 执行向量检索
        results = self.vector_store.search(query=query, top_k=top_k, filter_dict=filter_dict)

        # 过滤低分结果
        filtered_results = [r for r in results if r["score"] >= score_threshold]

        retrieval_time_ms = (time.time() - start_time) * 1000

        logger.debug(
            f"Retrieved {len(filtered_results)}/{len(results)} chunks " f"(threshold={score_threshold:.2f}) in {retrieval_time_ms:.2f}ms"
        )

        return filtered_results

    def rerank(self, query: str, chunks: List[Dict[str, Any]], top_k: int = None) -> List[Dict[str, Any]]:
        """
        重排序检索结果（Stage 2 功能，当前为占位符）

        Args:
            query: 查询文本
            chunks: 检索到的文档块
            top_k: 返回数量

        Returns:
            重排序后的结果
        """
        # TODO: 在 Stage 2 实现基于 Cross-Encoder 的重排序
        logger.debug("Reranking not implemented yet, returning original order")
        return chunks[: top_k or self.top_k]

    def get_retrieval_stats(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        获取检索统计信息

        Args:
            results: 检索结果

        Returns:
            统计信息
        """
        if not results:
            return {"count": 0, "avg_score": 0.0, "max_score": 0.0, "min_score": 0.0}

        scores = [r["score"] for r in results]

        return {
            "count": len(results),
            "avg_score": sum(scores) / len(scores),
            "max_score": max(scores),
            "min_score": min(scores),
        }


# 全局检索器实例
retriever = Retriever()
