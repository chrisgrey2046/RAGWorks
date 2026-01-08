"""
基准测试集管理模块
"""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from loguru import logger


class Benchmark:
    """基准测试集管理器"""

    def __init__(self, benchmark_file: str = "./config/eval_benchmark.json"):
        """
        初始化基准管理器

        Args:
            benchmark_file: 基准测试集文件路径
        """
        self.benchmark_file = Path(benchmark_file)
        self.questions = []

        # 确保目录存在
        self.benchmark_file.parent.mkdir(parents=True, exist_ok=True)

        # 加载基准测试集
        if self.benchmark_file.exists():
            self.load_questions()

        logger.info(f"Initialized Benchmark: {len(self.questions)} questions")

    def load_questions(self) -> List[Dict[str, Any]]:
        """
        加载基准问题集

        Returns:
            问题列表
        """
        try:
            with open(self.benchmark_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.questions = data.get("questions", [])

            logger.info(f"Loaded {len(self.questions)} questions from {self.benchmark_file}")
            return self.questions

        except Exception as e:
            logger.warning(f"Failed to load benchmark: {e}")
            self.questions = []
            return []

    def save_questions(self) -> None:
        """保存基准问题集"""
        data = {
            "version": "1.0",
            "questions": self.questions,
        }

        with open(self.benchmark_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        logger.info(f"Saved {len(self.questions)} questions to {self.benchmark_file}")

    def add_question(
        self,
        question: str,
        expected_doc_ids: List[str],
        key_points: List[str],
        category: str = "general",
    ) -> None:
        """
        添加基准问题

        Args:
            question: 问题文本
            expected_doc_ids: 期望命中的文档 ID
            key_points: 关键要点
            category: 问题类别
        """
        self.questions.append(
            {
                "id": len(self.questions) + 1,
                "question": question,
                "expected_doc_ids": expected_doc_ids,
                "key_points": key_points,
                "category": category,
            }
        )

        logger.info(f"Added question: {question[:50]}...")

    def get_questions_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        根据类别获取问题

        Args:
            category: 问题类别

        Returns:
            问题列表
        """
        return [q for q in self.questions if q.get("category") == category]

    def get_question_by_id(self, question_id: int) -> Optional[Dict[str, Any]]:
        """
        根据 ID 获取问题

        Args:
            question_id: 问题 ID

        Returns:
            问题字典
        """
        for q in self.questions:
            if q.get("id") == question_id:
                return q
        return None


# 全局基准管理器实例
benchmark = Benchmark()
