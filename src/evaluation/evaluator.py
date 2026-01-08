"""
评估器模块
执行 RAG 系统评估
"""
import json
import time
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
from loguru import logger

from src.evaluation.metrics import rag_metrics
from src.evaluation.benchmark import benchmark
from src.pipeline.rag_pipeline import rag_pipeline


class Evaluator:
    """RAG 系统评估器"""

    def __init__(
        self,
        pipeline=None,
        metrics=None,
        benchmark_instance=None,
        output_dir: str = "./evaluation_results",
    ):
        """
        初始化评估器

        Args:
            pipeline: RAG Pipeline 实例
            metrics: 评估指标实例
            benchmark_instance: 基准管理器实例
            output_dir: 评估结果输出目录
        """
        self.pipeline = pipeline or rag_pipeline
        self.metrics = metrics or rag_metrics
        self.benchmark = benchmark_instance or benchmark
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info("Initialized Evaluator")

    def evaluate_single_question(
        self,
        question_data: Dict[str, Any],
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """
        评估单个问题

        Args:
            question_data: 问题数据
            top_k: 检索数量

        Returns:
            评估结果
        """
        question = question_data["question"]
        expected_doc_ids = question_data.get("expected_doc_ids", [])
        key_points = question_data.get("key_points", [])

        logger.info(f"Evaluating question: {question[:50]}...")

        # 执行查询
        result = self.pipeline.query(question=question, top_k=top_k)

        # 提取结果
        answer = result.get("answer", "")
        sources = result.get("sources", [])
        retrieved_chunks = [{"metadata": {"doc_id": s["doc_id"]}} for s in sources]

        # 构建上下文（用于评估）
        context = "\n\n".join([f"来源: {s['doc_id']}" for s in sources])

        # 计算评估指标
        faithfulness = self.metrics.calculate_faithfulness(context, answer)
        relevance = self.metrics.calculate_relevance(question, answer)

        # 计算检索指标
        if expected_doc_ids:
            context_precision = self.metrics.calculate_context_precision(
                question, retrieved_chunks, expected_doc_ids
            )
            recall_at_k = self.metrics.calculate_recall_at_k(retrieved_chunks, expected_doc_ids, top_k)
        else:
            context_precision = None
            recall_at_k = None

        evaluation_result = {
            "question_id": question_data.get("id"),
            "question": question,
            "answer": answer,
            "sources": sources,
            "expected_doc_ids": expected_doc_ids,
            "key_points": key_points,
            "metrics": {
                "faithfulness": round(faithfulness, 3),
                "relevance": round(relevance, 3),
                "context_precision": round(context_precision, 3) if context_precision is not None else None,
                "recall_at_k": round(recall_at_k, 3) if recall_at_k is not None else None,
            },
            "latency_ms": result.get("latency_ms", 0),
        }

        return evaluation_result

    def evaluate_pipeline(
        self,
        questions: List[Dict[str, Any]] = None,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """
        评估整个 Pipeline

        Args:
            questions: 问题列表（如果为 None，使用基准测试集）
            top_k: 检索数量

        Returns:
            评估报告
        """
        questions = questions or self.benchmark.questions

        if not questions:
            logger.warning("No questions to evaluate")
            return {"error": "No questions to evaluate"}

        logger.info(f"Starting evaluation with {len(questions)} questions...")

        start_time = time.time()
        results = []

        for i, question_data in enumerate(questions):
            logger.info(f"Evaluating question {i+1}/{len(questions)}")

            try:
                result = self.evaluate_single_question(question_data, top_k)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to evaluate question {i+1}: {e}")
                results.append(
                    {
                        "question_id": question_data.get("id"),
                        "question": question_data["question"],
                        "error": str(e),
                    }
                )

        evaluation_time = time.time() - start_time

        # 计算汇总指标
        summary = self._calculate_summary(results)

        report = {
            "timestamp": datetime.now().isoformat(),
            "total_questions": len(questions),
            "evaluation_time_seconds": round(evaluation_time, 2),
            "summary": summary,
            "results": results,
        }

        # 保存报告
        self._save_report(report)

        logger.info(f"Evaluation completed in {evaluation_time:.2f}s")

        return report

    def _calculate_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        计算汇总指标

        Args:
            results: 评估结果列表

        Returns:
            汇总指标
        """
        valid_results = [r for r in results if "error" not in r]

        if not valid_results:
            return {}

        # 提取指标
        faithfulness_scores = [r["metrics"]["faithfulness"] for r in valid_results]
        relevance_scores = [r["metrics"]["relevance"] for r in valid_results]

        context_precision_scores = [
            r["metrics"]["context_precision"]
            for r in valid_results
            if r["metrics"]["context_precision"] is not None
        ]

        recall_scores = [
            r["metrics"]["recall_at_k"]
            for r in valid_results
            if r["metrics"]["recall_at_k"] is not None
        ]

        latencies = [r["latency_ms"] for r in valid_results]

        summary = {
            "avg_faithfulness": round(sum(faithfulness_scores) / len(faithfulness_scores), 3),
            "avg_relevance": round(sum(relevance_scores) / len(relevance_scores), 3),
            "avg_context_precision": (
                round(sum(context_precision_scores) / len(context_precision_scores), 3)
                if context_precision_scores
                else None
            ),
            "avg_recall_at_k": (
                round(sum(recall_scores) / len(recall_scores), 3) if recall_scores else None
            ),
            "avg_latency_ms": round(sum(latencies) / len(latencies), 2),
            "p50_latency_ms": round(sorted(latencies)[len(latencies) // 2], 2),
            "p95_latency_ms": round(sorted(latencies)[int(len(latencies) * 0.95)], 2),
        }

        return summary

    def _save_report(self, report: Dict[str, Any]) -> None:
        """
        保存评估报告

        Args:
            report: 评估报告
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"evaluation_report_{timestamp}.json"

        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        logger.info(f"Saved evaluation report to {report_file}")


# 全局评估器实例
evaluator = Evaluator()
