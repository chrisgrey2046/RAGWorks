"""
Prompt 模板管理模块
负责加载和管理 Prompt 模板
"""
from pathlib import Path
from typing import List, Dict, Any
from loguru import logger


class PromptManager:
    """Prompt 模板管理器"""

    def __init__(self, prompt_dir: str = "./prompts"):
        """
        初始化 Prompt 管理器

        Args:
            prompt_dir: Prompt 模板目录
        """
        self.prompt_dir = Path(prompt_dir)
        self.prompt_dir.mkdir(parents=True, exist_ok=True)
        self.templates = {}

        logger.info(f"Initialized PromptManager: {self.prompt_dir}")

    def load_template(self, template_name: str) -> str:
        """
        加载 Prompt 模板

        Args:
            template_name: 模板名称（不含扩展名）

        Returns:
            模板内容
        """
        template_path = self.prompt_dir / f"{template_name}.txt"

        if not template_path.exists():
            logger.warning(f"Template not found: {template_path}")
            return self.get_default_template()

        with open(template_path, "r", encoding="utf-8") as f:
            template = f.read()

        self.templates[template_name] = template
        logger.info(f"Loaded template: {template_name}")
        return template

    def build_rag_prompt(
        self,
        question: str,
        context_chunks: List[Dict[str, Any]],
        template_name: str = "rag_prompt_v1",
    ) -> str:
        """
        构建 RAG Prompt

        Args:
            question: 用户问题
            context_chunks: 上下文文档块
            template_name: 模板名称

        Returns:
            完整的 Prompt
        """
        # 加载模板
        if template_name not in self.templates:
            self.load_template(template_name)

        template = self.templates.get(template_name, self.get_default_template())

        # 构建上下文
        context_parts = []
        for i, chunk in enumerate(context_chunks):
            doc_id = chunk.get("metadata", {}).get("doc_id", "unknown")
            chunk_id = chunk.get("chunk_id", f"chunk_{i}")
            text = chunk.get("text", "")
            score = chunk.get("score", 0.0)

            context_parts.append(f"[文档片段 {i+1}]\n来源: {doc_id} (相似度: {score:.2f})\n{text}")

        context = "\n\n".join(context_parts)

        # 填充模板
        prompt = template.format(context=context, question=question)

        return prompt

    def get_default_template(self) -> str:
        """
        获取默认 Prompt 模板

        Returns:
            默认模板
        """
        return """你是一个严谨的问答助手。

规则：
1. 仅基于【上下文】回答问题
2. 如果上下文中没有答案，明确回复"资料中未找到相关信息"
3. 回答中如引用信息，请标注对应来源

【上下文】
{context}

【问题】
{question}

【回答】
"""

    def save_template(self, template_name: str, template_content: str) -> None:
        """
        保存 Prompt 模板

        Args:
            template_name: 模板名称
            template_content: 模板内容
        """
        template_path = self.prompt_dir / f"{template_name}.txt"

        with open(template_path, "w", encoding="utf-8") as f:
            f.write(template_content)

        self.templates[template_name] = template_content
        logger.info(f"Saved template: {template_name}")


# 全局 Prompt 管理器实例
prompt_manager = PromptManager()
