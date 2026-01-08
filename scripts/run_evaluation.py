"""
评估脚本
运行 RAG 系统评估
"""
import argparse
import json
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.evaluation.evaluator import evaluator
from src.evaluation.benchmark import benchmark
from loguru import logger


def main():
    parser = argparse.ArgumentParser(description="运行 RAG 系统评估")
    parser.add_argument(
        "--benchmark",
        type=str,
        default="./config/eval_benchmark.json",
        help="基准测试集文件路径",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="检索数量",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="./evaluation_results",
        help="评估结果输出目录",
    )
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        help="只评估特定类别的问题 (factual, reasoning, locational, negative)",
    )

    args = parser.parse_args()

    # 加载基准测试集
    benchmark_path = Path(args.benchmark)
    if not benchmark_path.exists():
        logger.error(f"基准测试集文件不存在: {benchmark_path}")
        sys.exit(1)

    benchmark.benchmark_file = benchmark_path
    benchmark.load_questions()

    if not benchmark.questions:
        logger.error("基准测试集为空")
        sys.exit(1)

    # 过滤问题（如果指定了类别）
    questions_to_evaluate = benchmark.questions
    if args.category:
        questions_to_evaluate = benchmark.get_questions_by_category(args.category)
        if not questions_to_evaluate:
            logger.error(f"没有找到类别为 '{args.category}' 的问题")
            sys.exit(1)

    logger.info(f"准备评估 {len(questions_to_evaluate)} 个问题...")

    # 运行评估
    try:
        report = evaluator.evaluate_pipeline(
            questions=questions_to_evaluate,
            top_k=args.top_k,
        )

        # 显示结果摘要
        if "summary" in report:
            summary = report["summary"]
            logger.info("\n" + "=" * 60)
            logger.info("📊 评估结果摘要")
            logger.info("=" * 60)
            logger.info(f"总问题数: {report['total_questions']}")
            logger.info(f"评估耗时: {report['evaluation_time_seconds']:.2f} 秒")
            logger.info("-" * 60)
            logger.info(f"平均忠实度: {summary.get('avg_faithfulness', 'N/A')}")
            logger.info(f"平均相关性: {summary.get('avg_relevance', 'N/A')}")
            logger.info(f"平均上下文精度: {summary.get('avg_context_precision', 'N/A')}")
            logger.info(f"平均召回率@K: {summary.get('avg_recall_at_k', 'N/A')}")
            logger.info("-" * 60)
            logger.info(f"平均延迟: {summary.get('avg_latency_ms', 'N/A')} ms")
            logger.info(f"P50 延迟: {summary.get('p50_latency_ms', 'N/A')} ms")
            logger.info(f"P95 延迟: {summary.get('p95_latency_ms', 'N/A')} ms")
            logger.info("=" * 60)

        # 显示失败案例
        failed_results = [r for r in report.get("results", []) if "error" in r]
        if failed_results:
            logger.warning(f"\n⚠️  {len(failed_results)} 个问题评估失败:")
            for result in failed_results:
                logger.warning(f"  - 问题 {result['question_id']}: {result.get('error', 'Unknown error')}")

        # 显示低分案例
        low_score_results = [
            r
            for r in report.get("results", [])
            if "error" not in r
            and (
                r["metrics"]["faithfulness"] < 0.5
                or r["metrics"]["relevance"] < 0.5
            )
        ]
        if low_score_results:
            logger.warning(f"\n⚠️  {len(low_score_results)} 个问题得分较低 (< 0.5):")
            for result in low_score_results:
                logger.warning(
                    f"  - 问题 {result['question_id']}: "
                    f"忠实度={result['metrics']['faithfulness']}, "
                    f"相关性={result['metrics']['relevance']}"
                )

        logger.info(f"\n✅ 评估完成！详细报告已保存到: {args.output}")

    except Exception as e:
        logger.error(f"❌ 评估过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
