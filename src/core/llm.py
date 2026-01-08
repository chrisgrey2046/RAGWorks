"""
LLM 服务模块
封装 Gemini LLM API
"""
import time
from typing import Optional, Dict, Any
import google.generativeai as genai
from loguru import logger

from src.core.config import config


class GeminiLLM:
    """Gemini LLM 服务封装"""

    def __init__(self, api_key: str = None, model: str = None):
        """
        初始化 LLM 服务

        Args:
            api_key: Gemini API Key
            model: LLM 模型名称
        """
        self.api_key = api_key or config.gemini_api_key
        self.model_name = model or config.gemini_model

        # 配置 Gemini API
        genai.configure(api_key=self.api_key)

        # 初始化模型
        self.model = genai.GenerativeModel(self.model_name)

        logger.info(f"Initialized GeminiLLM with model: {self.model_name}")

    def generate(
        self,
        prompt: str,
        temperature: float = None,
        max_output_tokens: int = None,
        retry_count: int = 3,
    ) -> Dict[str, Any]:
        """
        生成文本

        Args:
            prompt: 输入 prompt
            temperature: 温度参数
            max_output_tokens: 最大输出 token 数
            retry_count: 重试次数

        Returns:
            包含生成结果和元数据的字典
        """
        temperature = temperature if temperature is not None else config.temperature
        max_output_tokens = max_output_tokens if max_output_tokens is not None else config.max_output_tokens

        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        )

        for attempt in range(retry_count):
            try:
                start_time = time.time()

                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config,
                )

                latency_ms = (time.time() - start_time) * 1000

                # 提取生成的文本
                generated_text = response.text if response.text else ""

                # 提取 token 使用情况（如果可用）
                tokens_in = 0
                tokens_out = 0
                if hasattr(response, "usage_metadata"):
                    tokens_in = getattr(response.usage_metadata, "prompt_token_count", 0)
                    tokens_out = getattr(response.usage_metadata, "candidates_token_count", 0)

                return {
                    "text": generated_text,
                    "latency_ms": latency_ms,
                    "tokens_in": tokens_in,
                    "tokens_out": tokens_out,
                    "model": self.model_name,
                }

            except Exception as e:
                logger.warning(f"Generation attempt {attempt + 1} failed: {e}")
                if attempt < retry_count - 1:
                    time.sleep(2**attempt)  # 指数退避
                else:
                    logger.error(f"Failed to generate after {retry_count} attempts")
                    raise

    def generate_with_system(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = None,
        max_output_tokens: int = None,
    ) -> Dict[str, Any]:
        """
        使用 system prompt 和 user prompt 生成文本

        Args:
            system_prompt: 系统提示
            user_prompt: 用户提示
            temperature: 温度参数
            max_output_tokens: 最大输出 token 数

        Returns:
            包含生成结果和元数据的字典
        """
        # Gemini 不直接支持 system prompt，需要拼接到 user prompt 中
        combined_prompt = f"{system_prompt}\n\n{user_prompt}"

        return self.generate(
            prompt=combined_prompt,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        )

    def count_tokens(self, text: str) -> int:
        """
        计算文本的 token 数量

        Args:
            text: 输入文本

        Returns:
            token 数量
        """
        try:
            result = self.model.count_tokens(text)
            return result.total_tokens
        except Exception as e:
            logger.warning(f"Failed to count tokens: {e}")
            # 粗略估计：1 token ≈ 4 字符
            return len(text) // 4


# 全局 LLM 实例
llm_service = GeminiLLM()
