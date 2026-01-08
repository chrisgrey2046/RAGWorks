"""
RAG Pipeline 主模块
端到端的 RAG 问答流程
"""
import time
import uuid
from typing import Dict, Any, List, Optional
from loguru import logger

from src.core.config import config
from src.core.llm import llm_service
from src.core.vector_store import vector_store
from src.core.logger import rag_logger
from src.pipeline.document_processor import document_processor
from src.pipeline.retriever import retriever
from src.pipeline.prompt_manager import prompt_manager


class RAGPipeline:
    """RAG 问答管道"""

    def __init__(
        self,
        llm=None,
        vector_store_instance=None,
        retriever_instance=None,
        prompt_manager_instance=None,
    ):
        """
        初始化 RAG 管道

        Args:
            llm: LLM 服务实例
            vector_store_instance: 向量数据库实例
            retriever_instance: 检索器实例
            prompt_manager_instance: Prompt 管理器实例
        """
        self.llm = llm or llm_service
        self.vector_store = vector_store_instance or vector_store
        self.retriever = retriever_instance or retriever
        self.prompt_manager = prompt_manager_instance or prompt_manager

        logger.info("Initialized RAGPipeline")

    def ingest_documents(self, file_path: str, is_directory: bool = False) -> Dict[str, Any]:
        """
        索引文档

        Args:
            file_path: 文件或目录路径
            is_directory: 是否为目录

        Returns:
            索引结果统计
        """
        start_time = time.time()

        # 处理文档
        if is_directory:
            documents = document_processor.process_directory(file_path)
        else:
            documents = document_processor.process_document(file_path)

        if not documents:
            logger.warning("No documents to ingest")
            return {"success": False, "message": "No documents to ingest"}

        # 准备数据
        texts = [doc["text"] for doc in documents]
        ids = [doc["chunk_id"] for doc in documents]
        metadatas = [
            {
                "doc_id": doc["doc_id"],
                "chunk_index": doc["chunk_index"],
                "offset": str(doc["offset"]),
                "char_count": doc["char_count"],
            }
            for doc in documents
        ]

        # 添加到向量数据库
        try:
            self.vector_store.add_documents(texts=texts, metadatas=metadatas, ids=ids)

            ingest_time = time.time() - start_time

            result = {
                "success": True,
                "document_count": len(set(doc["doc_id"] for doc in documents)),
                "chunk_count": len(documents),
                "ingest_time_seconds": ingest_time,
            }

            logger.info(f"Ingestion completed: {result}")
            return result

        except Exception as e:
            logger.error(f"Ingestion failed: {e}")
            return {"success": False, "message": str(e)}

    def query(
        self,
        question: str,
        top_k: int = None,
        score_threshold: float = 0.0,
        prompt_version: str = "rag_prompt_v1",
    ) -> Dict[str, Any]:
        """
        执行 RAG 问答

        Args:
            question: 用户问题
            top_k: 检索数量
            score_threshold: 相似度阈值
            prompt_version: Prompt 版本

        Returns:
            问答结果
        """
        request_id = str(uuid.uuid4())[:8]
        start_time = time.time()

        try:
            # 1. 检索相关文档
            retrieval_start = time.time()
            retrieved_chunks = self.retriever.retrieve(
                query=question,
                top_k=top_k,
                score_threshold=score_threshold,
            )
            retrieval_time_ms = (time.time() - retrieval_start) * 1000

            # 检查是否检索到结果
            if not retrieved_chunks:
                logger.warning(f"No chunks retrieved for question: {question}")
                return {
                    "request_id": request_id,
                    "answer": "资料中未找到相关信息",
                    "sources": [],
                    "confidence": {"type": "empty_retrieval", "value": 0.0},
                    "latency_ms": (time.time() - start_time) * 1000,
                    "retrieval_time_ms": retrieval_time_ms,
                    "error_code": "empty_retrieval",
                }

            # 记录检索日志
            rag_logger.log_retrieval(
                request_id=request_id,
                question=question,
                retrieved_chunks=retrieved_chunks,
                top_k=top_k or config.top_k,
                retrieval_time_ms=retrieval_time_ms,
            )

            # 2. 构建 Prompt
            prompt = self.prompt_manager.build_rag_prompt(
                question=question,
                context_chunks=retrieved_chunks,
                template_name=prompt_version,
            )

            # 计算上下文 token 数
            context_tokens = self.llm.count_tokens(prompt)

            # 3. 调用 LLM 生成答案
            generation_result = self.llm.generate(prompt)

            answer = generation_result["text"]
            tokens_in = generation_result["tokens_in"]
            tokens_out = generation_result["tokens_out"]
            generation_latency_ms = generation_result["latency_ms"]

            # 4. 构建返回结果
            sources = [
                {
                    "doc_id": chunk.get("metadata", {}).get("doc_id", "unknown"),
                    "chunk_id": chunk.get("chunk_id", ""),
                    "offset": chunk.get("metadata", {}).get("offset", ""),
                    "score": round(chunk.get("score", 0.0), 3),
                }
                for chunk in retrieved_chunks
            ]

            total_latency_ms = (time.time() - start_time) * 1000

            result = {
                "request_id": request_id,
                "answer": answer,
                "sources": sources,
                "confidence": {
                    "type": "retrieval_score",
                    "value": round(retrieved_chunks[0]["score"], 3) if retrieved_chunks else 0.0,
                },
                "latency_ms": round(total_latency_ms, 2),
                "retrieval_time_ms": round(retrieval_time_ms, 2),
                "generation_time_ms": round(generation_latency_ms, 2),
            }

            # 记录查询日志
            rag_logger.log_query(
                request_id=request_id,
                question=question,
                answer=answer,
                sources=sources,
                latency_ms=total_latency_ms,
                retrieval_hits=[
                    {"chunk_id": c["chunk_id"], "score": c["score"]} for c in retrieved_chunks
                ],
                context_tokens=context_tokens,
                prompt_version=prompt_version,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
            )

            logger.info(f"Query completed: request_id={request_id}, latency={total_latency_ms:.2f}ms")

            return result

        except Exception as e:
            logger.error(f"Query failed: {e}")

            # 记录错误日志
            rag_logger.log_error(
                request_id=request_id,
                error_type="query_error",
                error_message=str(e),
                context={"question": question, "prompt_version": prompt_version},
            )

            return {
                "request_id": request_id,
                "answer": f"抱歉，处理您的问题时出现错误: {str(e)}",
                "sources": [],
                "confidence": {"type": "error", "value": 0.0},
                "latency_ms": (time.time() - start_time) * 1000,
                "error_code": "query_error",
            }

    def get_stats(self) -> Dict[str, Any]:
        """
        获取系统统计信息

        Returns:
            统计信息
        """
        return {
            "total_documents": self.vector_store.get_collection_count(),
            "vector_store_name": self.vector_store.collection_name,
        }


# 全局 RAG Pipeline 实例
rag_pipeline = RAGPipeline()
