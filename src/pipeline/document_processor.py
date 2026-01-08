"""
文档处理模块
负责文档加载、清洗和切分
"""
import hashlib
from pathlib import Path
from typing import List, Dict, Any
from langchain.text_splitter import RecursiveCharacterTextSplitter
from loguru import logger

from src.core.config import config


class DocumentProcessor:
    """文档处理器"""

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        初始化文档处理器

        Args:
            chunk_size: 切分块大小
            chunk_overlap: 切分重叠大小
        """
        self.chunk_size = chunk_size or config.chunk_size
        self.chunk_overlap = chunk_overlap or config.chunk_overlap

        # 初始化文本切分器
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " ", ""],
        )

        logger.info(f"Initialized DocumentProcessor: chunk_size={self.chunk_size}, overlap={self.chunk_overlap}")

    def load_document(self, file_path: str) -> str:
        """
        加载文档

        Args:
            file_path: 文件路径

        Returns:
            文档内容
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # 根据文件类型加载
        if file_path.suffix.lower() in [".txt", ".md", ".markdown"]:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        else:
            raise ValueError(f"Unsupported file type: {file_path.suffix}")

        logger.info(f"Loaded document: {file_path.name} ({len(content)} chars)")
        return content

    def clean_text(self, text: str) -> str:
        """
        清洗文本

        Args:
            text: 原始文本

        Returns:
            清洗后的文本
        """
        # 移除多余的空白字符
        text = "\n".join(line.strip() for line in text.split("\n"))

        # 移除多余的空行
        while "\n\n\n" in text:
            text = text.replace("\n\n\n", "\n\n")

        return text.strip()

    def split_text(self, text: str, doc_id: str) -> List[Dict[str, Any]]:
        """
        切分文本

        Args:
            text: 文本内容
            doc_id: 文档 ID

        Returns:
            切分后的文档块列表
        """
        # 切分文本
        chunks = self.text_splitter.split_text(text)

        # 构建文档块
        documents = []
        for i, chunk in enumerate(chunks):
            # 生成唯一的 chunk_id
            chunk_id = f"{doc_id}_chunk_{i}"

            # 计算 chunk 在原文中的偏移量（简化版）
            offset_start = text.find(chunk)
            offset_end = offset_start + len(chunk) if offset_start != -1 else -1

            documents.append(
                {
                    "chunk_id": chunk_id,
                    "doc_id": doc_id,
                    "text": chunk,
                    "chunk_index": i,
                    "offset": [offset_start, offset_end],
                    "char_count": len(chunk),
                }
            )

        logger.info(f"Split document {doc_id} into {len(documents)} chunks")
        return documents

    def process_document(self, file_path: str) -> List[Dict[str, Any]]:
        """
        处理文档（加载 + 清洗 + 切分）

        Args:
            file_path: 文件路径

        Returns:
            处理后的文档块列表
        """
        # 加载文档
        content = self.load_document(file_path)

        # 清洗文本
        cleaned_content = self.clean_text(content)

        # 生成 doc_id（使用文件名）
        doc_id = Path(file_path).stem

        # 切分文本
        documents = self.split_text(cleaned_content, doc_id)

        return documents

    def process_directory(self, dir_path: str) -> List[Dict[str, Any]]:
        """
        处理目录中的所有文档

        Args:
            dir_path: 目录路径

        Returns:
            所有文档块列表
        """
        dir_path = Path(dir_path)

        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {dir_path}")

        all_documents = []

        # 遍历目录中的文件
        for file_path in dir_path.glob("**/*"):
            if file_path.is_file() and file_path.suffix.lower() in [".txt", ".md", ".markdown"]:
                try:
                    documents = self.process_document(str(file_path))
                    all_documents.extend(documents)
                except Exception as e:
                    logger.error(f"Failed to process {file_path}: {e}")

        logger.info(f"Processed {len(all_documents)} chunks from {dir_path}")
        return all_documents


# 全局文档处理器实例
document_processor = DocumentProcessor()
