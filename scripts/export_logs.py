"""
日志导出工具
将 JSON Lines 格式的日志导出为 CSV 或其他格式
"""
import argparse
import json
import csv
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

from loguru import logger


def load_jsonl(file_path: Path) -> List[Dict[str, Any]]:
    """
    加载 JSON Lines 文件

    Args:
        file_path: 文件路径

    Returns:
        日志条目列表
    """
    logs = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                logs.append(json.loads(line))
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse line: {e}")
    return logs


def filter_logs(
    logs: List[Dict[str, Any]],
    start_date: str = None,
    end_date: str = None,
    request_id: str = None,
) -> List[Dict[str, Any]]:
    """
    过滤日志

    Args:
        logs: 日志列表
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        request_id: 请求 ID

    Returns:
        过滤后的日志列表
    """
    filtered = logs

    # 按日期过滤
    if start_date:
        start_dt = datetime.fromisoformat(start_date)
        filtered = [
            log
            for log in filtered
            if datetime.fromisoformat(log.get("timestamp", "")) >= start_dt
        ]

    if end_date:
        end_dt = datetime.fromisoformat(end_date)
        filtered = [
            log
            for log in filtered
            if datetime.fromisoformat(log.get("timestamp", "")) <= end_dt
        ]

    # 按 request_id 过滤
    if request_id:
        filtered = [log for log in filtered if log.get("request_id") == request_id]

    return filtered


def export_to_csv(logs: List[Dict[str, Any]], output_file: Path) -> None:
    """
    导出为 CSV 格式

    Args:
        logs: 日志列表
        output_file: 输出文件路径
    """
    if not logs:
        logger.warning("No logs to export")
        return

    # 提取所有可能的字段
    all_fields = set()
    for log in logs:
        all_fields.update(log.keys())

    # 排序字段（优先显示重要字段）
    priority_fields = [
        "timestamp",
        "request_id",
        "question",
        "answer",
        "latency_ms",
        "error_code",
    ]
    other_fields = sorted(all_fields - set(priority_fields))
    fields = [f for f in priority_fields if f in all_fields] + other_fields

    # 写入 CSV
    with open(output_file, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()

        for log in logs:
            # 将复杂对象转换为字符串
            row = {}
            for field in fields:
                value = log.get(field, "")
                if isinstance(value, (list, dict)):
                    value = json.dumps(value, ensure_ascii=False)
                row[field] = value
            writer.writerow(row)

    logger.info(f"Exported {len(logs)} logs to {output_file}")


def export_to_json(logs: List[Dict[str, Any]], output_file: Path) -> None:
    """
    导出为 JSON 格式

    Args:
        logs: 日志列表
        output_file: 输出文件路径
    """
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)

    logger.info(f"Exported {len(logs)} logs to {output_file}")


def main():
    parser = argparse.ArgumentParser(description="导出 RAG 系统日志")
    parser.add_argument(
        "--input",
        type=str,
        default="./data/logs",
        help="日志目录路径",
    )
    parser.add_argument(
        "--output",
        type=str,
        required=True,
        help="输出文件路径",
    )
    parser.add_argument(
        "--format",
        type=str,
        choices=["csv", "json"],
        default="csv",
        help="输出格式",
    )
    parser.add_argument(
        "--start-date",
        type=str,
        help="开始日期 (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--end-date",
        type=str,
        help="结束日期 (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--request-id",
        type=str,
        help="请求 ID",
    )

    args = parser.parse_args()

    input_dir = Path(args.input)
    output_file = Path(args.output)

    if not input_dir.exists():
        logger.error(f"日志目录不存在: {input_dir}")
        sys.exit(1)

    # 查找所有 JSONL 日志文件
    log_files = list(input_dir.glob("rag_queries_*.jsonl"))

    if not log_files:
        logger.error(f"在 {input_dir} 中未找到日志文件")
        sys.exit(1)

    logger.info(f"找到 {len(log_files)} 个日志文件")

    # 加载所有日志
    all_logs = []
    for log_file in log_files:
        logs = load_jsonl(log_file)
        all_logs.extend(logs)
        logger.info(f"从 {log_file.name} 加载了 {len(logs)} 条日志")

    # 过滤日志
    filtered_logs = filter_logs(
        all_logs,
        start_date=args.start_date,
        end_date=args.end_date,
        request_id=args.request_id,
    )

    logger.info(f"过滤后剩余 {len(filtered_logs)} 条日志")

    if not filtered_logs:
        logger.warning("没有日志需要导出")
        sys.exit(0)

    # 导出日志
    try:
        if args.format == "csv":
            export_to_csv(filtered_logs, output_file)
        elif args.format == "json":
            export_to_json(filtered_logs, output_file)

        logger.info(f"✅ 导出完成: {output_file}")

    except Exception as e:
        logger.error(f"❌ 导出失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
