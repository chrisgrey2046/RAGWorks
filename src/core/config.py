"""
配置管理模块
负责加载和管理所有配置参数
"""
import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


@dataclass
class Config:
    """全局配置类"""

    # Gemini API
    gemini_api_key: str
    gemini_model: str = "gemini-pro"
    gemini_embedding_model: str = "models/embedding-001"

    # Vector Database
    chroma_persist_dir: str = "./data/chroma_db"

    # Logging
    log_level: str = "INFO"
    log_dir: str = "./data/logs"

    # RAG Parameters
    chunk_size: int = 500
    chunk_overlap: int = 100
    top_k: int = 5
    max_context_tokens: int = 2000

    # LLM Parameters
    temperature: float = 0.1
    max_output_tokens: int = 1024

    @classmethod
    def from_env(cls) -> "Config":
        """从环境变量加载配置"""
        return cls(
            gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-pro"),
            gemini_embedding_model=os.getenv("GEMINI_EMBEDDING_MODEL", "models/embedding-001"),
            chroma_persist_dir=os.getenv("CHROMA_PERSIST_DIR", "./data/chroma_db"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_dir=os.getenv("LOG_DIR", "./data/logs"),
            chunk_size=int(os.getenv("CHUNK_SIZE", "500")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "100")),
            top_k=int(os.getenv("TOP_K", "5")),
            max_context_tokens=int(os.getenv("MAX_CONTEXT_TOKENS", "2000")),
            temperature=float(os.getenv("TEMPERATURE", "0.1")),
            max_output_tokens=int(os.getenv("MAX_OUTPUT_TOKENS", "1024")),
        )

    def validate(self) -> None:
        """验证配置有效性"""
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is required")

        if self.chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be less than chunk_size")

        if self.top_k <= 0:
            raise ValueError("top_k must be positive")


# 全局配置实例
config = Config.from_env()
