"""
日志系统模块
提供结构化日志记录功能
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
from loguru import logger

from src.core.config import config


class RAGLogger:
    """RAG 系统日志记录器"""

    def __init__(self, log_dir: Optional[str] = None):
        """
        初始化日志记录器

        Args:
            log_dir: 日志目录路径
        """
        self.log_dir = Path(log_dir or config.log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # 配置 loguru
        log_file = self.log_dir / f"rag_{datetime.now().strftime('%Y%m%d')}.log"
        logger.add(
            log_file,
            rotation="500 MB",
            retention="30 days",
            level=config.log_level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
        )

        # JSON 日志文件（用于结构化分析）
        self.json_log_file = self.log_dir / f"rag_queries_{datetime.now().strftime('%Y%m%d')}.jsonl"

    def log_query(
        self,
        request_id: str,
        question: str,
        answer: str,
        sources: list,
        latency_ms: float,
        retrieval_hits: list,
        context_tokens: int,
        prompt_version: str,
        tokens_in: int,
        tokens_out: int,
        error_code: Optional[str] = None,
    ) -> None:
        """
        记录查询日志

        Args:
            request_id: 请求 ID
            question: 用户问题
            answer: 生成的答案
            sources: 引用来源
            latency_ms: 响应时间（毫秒）
            retrieval_hits: 检索命中的 chunks
            context_tokens: 上下文 token 数
            prompt_version: Prompt 版本
            tokens_in: 输入 token 数
            tokens_out: 输出 token 数
            error_code: 错误码（如有）
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id,
            "question": question,
            "answer": answer,
            "sources": sources,
            "latency_ms": latency_ms,
            "retrieval_hits": retrieval_hits,
            "context_tokens": context_tokens,
            "prompt_version": prompt_version,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "error_code": error_code,
        }

        # 写入 JSON Lines 文件
        with open(self.json_log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        # 同时记录到标准日志
        logger.info(f"Query logged: request_id={request_id}, latency={latency_ms}ms")

    def log_retrieval(
        self,
        request_id: str,
        question: str,
        retrieved_chunks: list,
        top_k: int,
        retrieval_time_ms: float,
    ) -> None:
        """
        记录检索日志

        Args:
            request_id: 请求 ID
            question: 用户问题
            retrieved_chunks: 检索到的 chunks
            top_k: 检索数量
            retrieval_time_ms: 检索耗时
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id,
            "question": question,
            "retrieved_chunks": [
                {
                    "chunk_id": chunk.get("chunk_id"),
                    "doc_id": chunk.get("doc_id"),
                    "score": chunk.get("score"),
                }
                for chunk in retrieved_chunks
            ],
            "top_k": top_k,
            "retrieval_time_ms": retrieval_time_ms,
        }

        logger.debug(f"Retrieval: {len(retrieved_chunks)} chunks in {retrieval_time_ms}ms")

    def log_error(self, request_id: str, error_type: str, error_message: str, context: Dict[str, Any]) -> None:
        """
        记录错误日志

        Args:
            request_id: 请求 ID
            error_type: 错误类型
            error_message: 错误信息
            context: 错误上下文
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id,
            "error_type": error_type,
            "error_message": error_message,
            "context": context,
        }

        logger.error(f"Error: {error_type} - {error_message}")

        # 写入错误日志文件
        error_log_file = self.log_dir / f"errors_{datetime.now().strftime('%Y%m%d')}.jsonl"
        with open(error_log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")


# 全局日志实例
rag_logger = RAGLogger()
