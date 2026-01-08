"""
文档索引脚本
用于将文档批量索引到向量数据库
"""
import argparse
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.pipeline.rag_pipeline import rag_pipeline
from loguru import logger


def main():
    parser = argparse.ArgumentParser(description="索引文档到向量数据库")
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="输入文件或目录路径",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="重置向量数据库（删除所有现有数据）",
    )

    args = parser.parse_args()

    input_path = Path(args.input)

    if not input_path.exists():
        logger.error(f"输入路径不存在: {input_path}")
        sys.exit(1)

    # 重置数据库（如果需要）
    if args.reset:
        logger.info("重置向量数据库...")
        from src.core.vector_store import vector_store
        vector_store.reset()

    # 索引文档
    try:
        is_directory = input_path.is_dir()

        logger.info(f"开始索引: {input_path}")

        result = rag_pipeline.ingest_documents(
            file_path=str(input_path),
            is_directory=is_directory,
        )

        if result["success"]:
            logger.info(
                f"✅ 索引完成！\n"
                f"  文档数量: {result['document_count']}\n"
                f"  文档块数量: {result['chunk_count']}\n"
                f"  耗时: {result['ingest_time_seconds']:.2f} 秒"
            )
        else:
            logger.error(f"❌ 索引失败: {result.get('message', 'Unknown error')}")
            sys.exit(1)

    except Exception as e:
        logger.error(f"❌ 索引过程出错: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
