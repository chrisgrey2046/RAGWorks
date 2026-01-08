"""
评估指标模块
实现 RAG 评估指标
"""
from typing import Dict, Any, List
from loguru import logger

from src.core.llm import llm_service


class RAGMetrics:
    """RAG 评估指标"""

    def __init__(self, llm=None):
        """
        初始化评估指标

        Args:
            llm: LLM 服务实例
        """
        self.llm = llm or llm_service

    def calculate_faithfulness(self, context: str, answer: str) -> float:
        """
        计算忠实度（答案是否基于上下文）

        Args:
            context: 上下文
            answer: 生成的答案

        Returns:
            忠实度分数 (0-1)
        """
        # 使用 LLM 作为 Judge
        prompt = f"""请评估以下答案是否完全基于提供的上下文，没有添加额外信息或产生幻觉。

【上下文】
{context}

【答案】
{answer}

请只输出一个 0-1 之间的数字，表示忠实度分数：
- 1.0: 完全基于上下文，没有额外信息
- 0.5: 部分基于上下文，有少量额外信息
- 0.0: 完全不基于上下文或严重幻觉

分数："""

        try:
            result = self.llm.generate(prompt, temperature=0.0)
            score_text = result["text"].strip()

            # 提取数字
            score = float(score_text.split()[0])
            return max(0.0, min(1.0, score))

        except Exception as e:
            logger.warning(f"Failed to calculate faithfulness: {e}")
            return 0.5

    def calculate_relevance(self, question: str, answer: str) -> float:
        """
        计算相关性（答案是否回答了问题）

        Args:
            question: 问题
            answer: 生成的答案

        Returns:
            相关性分数 (0-1)
        """
        prompt = f"""请评估以下答案是否直接回答了用户的问题。

【问题】
{question}

【答案】
{answer}

请只输出一个 0-1 之间的数字，表示相关性分数：
- 1.0: 完全回答了问题
- 0.5: 部分回答了问题
- 0.0: 完全没有回答问题

分数："""

        try:
            result = self.llm.generate(prompt, temperature=0.0)
            score_text = result["text"].strip()

            score = float(score_text.split()[0])
            return max(0.0, min(1.0, score))

        except Exception as e:
            logger.warning(f"Failed to calculate relevance: {e}")
            return 0.5

    def calculate_context_precision(
        self,
        question: str,
        retrieved_chunks: List[Dict[str, Any]],
        ground_truth_doc_ids: List[str],
    ) -> float:
        """
        计算上下文精度（检索到的文档是否相关）

        Args:
            question: 问题
            retrieved_chunks: 检索到的文档块
            ground_truth_doc_ids: 期望的文档 ID 列表

        Returns:
            精度分数 (0-1)
        """
        if not retrieved_chunks or not ground_truth_doc_ids:
            return 0.0

        # 计算检索到的相关文档数量
        retrieved_doc_ids = [chunk.get("metadata", {}).get("doc_id", "") for chunk in retrieved_chunks]

        relevant_count = sum(1 for doc_id in retrieved_doc_ids if doc_id in ground_truth_doc_ids)

        precision = relevant_count / len(retrieved_chunks)
        return precision

    def calculate_recall_at_k(
        self,
        retrieved_chunks: List[Dict[str, Any]],
        ground_truth_doc_ids: List[str],
        k: int = 5,
    ) -> float:
        """
        计算 Recall@K（相关文档的召回率）

        Args:
            retrieved_chunks: 检索到的文档块
            ground_truth_doc_ids: 期望的文档 ID 列表
            k: 检索数量

        Returns:
            召回率 (0-1)
        """
        if not ground_truth_doc_ids:
            return 0.0

        retrieved_doc_ids = [
            chunk.get("metadata", {}).get("doc_id", "") for chunk in retrieved_chunks[:k]
        ]

        relevant_count = sum(1 for doc_id in ground_truth_doc_ids if doc_id in retrieved_doc_ids)

        recall = relevant_count / len(ground_truth_doc_ids)
        return recall


# 全局评估指标实例
rag_metrics = RAGMetrics()
