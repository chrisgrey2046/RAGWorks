"""
Embedding 服务模块
封装 Gemini Embedding API
"""
import time
from typing import List, Union
import google.generativeai as genai
from loguru import logger

from src.core.config import config


class GeminiEmbedding:
    """Gemini Embedding 服务封装"""

    def __init__(self, api_key: str = None, model: str = None):
        """
        初始化 Embedding 服务

        Args:
            api_key: Gemini API Key
            model: Embedding 模型名称
        """
        self.api_key = api_key or config.gemini_api_key
        self.model = model or config.gemini_embedding_model

        # 配置 Gemini API
        genai.configure(api_key=self.api_key)

        logger.info(f"Initialized GeminiEmbedding with model: {self.model}")

    def embed_text(self, text: str, retry_count: int = 3) -> List[float]:
        """
        对单个文本生成 embedding

        Args:
            text: 输入文本
            retry_count: 重试次数

        Returns:
            embedding 向量
        """
        for attempt in range(retry_count):
            try:
                result = genai.embed_content(
                    model=self.model,
                    content=text,
                    task_type="retrieval_document",
                )
                return result["embedding"]

            except Exception as e:
                logger.warning(f"Embedding attempt {attempt + 1} failed: {e}")
                if attempt < retry_count - 1:
                    time.sleep(2**attempt)  # 指数退避
                else:
                    logger.error(f"Failed to embed text after {retry_count} attempts")
                    raise

    def embed_query(self, query: str, retry_count: int = 3) -> List[float]:
        """
        对查询文本生成 embedding（使用 retrieval_query 任务类型）

        Args:
            query: 查询文本
            retry_count: 重试次数

        Returns:
            embedding 向量
        """
        for attempt in range(retry_count):
            try:
                result = genai.embed_content(
                    model=self.model,
                    content=query,
                    task_type="retrieval_query",
                )
                return result["embedding"]

            except Exception as e:
                logger.warning(f"Query embedding attempt {attempt + 1} failed: {e}")
                if attempt < retry_count - 1:
                    time.sleep(2**attempt)
                else:
                    logger.error(f"Failed to embed query after {retry_count} attempts")
                    raise

    def embed_batch(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """
        批量生成 embeddings

        Args:
            texts: 文本列表
            batch_size: 批次大小

        Returns:
            embedding 向量列表
        """
        embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            logger.info(f"Processing batch {i // batch_size + 1}/{(len(texts) - 1) // batch_size + 1}")

            for text in batch:
                try:
                    embedding = self.embed_text(text)
                    embeddings.append(embedding)
                except Exception as e:
                    logger.error(f"Failed to embed text in batch: {e}")
                    # 使用零向量作为占位符
                    embeddings.append([0.0] * 768)

        return embeddings

    def get_embedding_dimension(self) -> int:
        """
        获取 embedding 维度

        Returns:
            embedding 维度
        """
        # Gemini embedding-001 的维度是 768
        return 768


# 全局 embedding 实例
embedding_service = GeminiEmbedding()
