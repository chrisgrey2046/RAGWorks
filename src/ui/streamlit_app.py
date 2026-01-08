"""
Streamlit 调试界面
"""
import streamlit as st
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.core.config import config
from src.pipeline.rag_pipeline import rag_pipeline
from src.core.vector_store import vector_store

# 页面配置
st.set_page_config(
    page_title="RAGWorks - 调试界面",
    page_icon="🔍",
    layout="wide",
)

# 标题
st.title("🔍 RAGWorks - RAG 问答助手")
st.markdown("基于 Gemini 的 RAG 学习项目 | [GitHub](https://github.com/chrisgrey2046/RAGWorks)")

# 侧边栏 - 系统配置
with st.sidebar:
    st.header("⚙️ 系统配置")

    # 显示系统统计
    stats = rag_pipeline.get_stats()
    st.metric("已索引文档数", stats["total_documents"])

    st.divider()

    # RAG 参数调整
    st.subheader("检索参数")
    top_k = st.slider("Top-K", min_value=1, max_value=10, value=config.top_k, step=1)
    score_threshold = st.slider(
        "相似度阈值", min_value=0.0, max_value=1.0, value=0.0, step=0.05
    )

    st.subheader("生成参数")
    temperature = st.slider(
        "Temperature", min_value=0.0, max_value=1.0, value=config.temperature, step=0.1
    )

    st.subheader("Prompt 版本")
    prompt_version = st.selectbox("选择 Prompt", ["rag_prompt_v1"])

    st.divider()

    # 文档上传
    st.subheader("📄 文档管理")

    if st.button("重置向量数据库", type="secondary"):
        vector_store.reset()
        st.success("向量数据库已重置")
        st.rerun()

# 主界面 - Tab 布局
tab1, tab2, tab3 = st.tabs(["💬 问答", "📊 检索详情", "ℹ️ 系统信息"])

# Tab 1: 问答界面
with tab1:
    st.header("问答界面")

    # 输入问题
    question = st.text_input(
        "请输入您的问题：",
        placeholder="例如：什么是 RAG？",
        key="question_input",
    )

    col1, col2 = st.columns([1, 5])

    with col1:
        ask_button = st.button("🚀 提问", type="primary", use_container_width=True)

    with col2:
        clear_button = st.button("🗑️ 清空", use_container_width=True)

    if clear_button:
        st.rerun()

    # 执行查询
    if ask_button and question:
        with st.spinner("正在思考..."):
            # 执行 RAG 查询
            result = rag_pipeline.query(
                question=question,
                top_k=top_k,
                score_threshold=score_threshold,
                prompt_version=prompt_version,
            )

            # 显示答案
            st.subheader("📝 答案")
            st.markdown(f"**{result['answer']}**")

            # 显示元信息
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("总耗时", f"{result['latency_ms']:.0f} ms")
            with col2:
                st.metric("检索耗时", f"{result.get('retrieval_time_ms', 0):.0f} ms")
            with col3:
                st.metric("生成耗时", f"{result.get('generation_time_ms', 0):.0f} ms")

            # 显示来源
            if result.get("sources"):
                st.subheader("📚 引用来源")
                for i, source in enumerate(result["sources"]):
                    with st.expander(f"来源 {i+1}: {source['doc_id']} (相似度: {source['score']:.3f})"):
                        st.text(f"Chunk ID: {source['chunk_id']}")
                        st.text(f"Offset: {source['offset']}")

            # 置信度
            st.subheader("🎯 置信度")
            confidence = result.get("confidence", {})
            st.progress(confidence.get("value", 0.0))
            st.text(f"类型: {confidence.get('type', 'unknown')}, 分数: {confidence.get('value', 0.0):.3f}")

            # 保存结果到 session state
            st.session_state["last_result"] = result

# Tab 2: 检索详情
with tab2:
    st.header("检索详情")

    if "last_result" in st.session_state:
        result = st.session_state["last_result"]

        st.subheader("检索到的文档块")

        sources = result.get("sources", [])
        if sources:
            for i, source in enumerate(sources):
                st.markdown(f"**文档块 {i+1}**")
                st.json(source)
        else:
            st.info("没有检索到相关文档")

    else:
        st.info("请先在「问答」标签页提问")

# Tab 3: 系统信息
with tab3:
    st.header("系统信息")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("模型配置")
        st.text(f"LLM: {config.gemini_model}")
        st.text(f"Embedding: {config.gemini_embedding_model}")
        st.text(f"Temperature: {config.temperature}")
        st.text(f"Max Output Tokens: {config.max_output_tokens}")

    with col2:
        st.subheader("RAG 配置")
        st.text(f"Chunk Size: {config.chunk_size}")
        st.text(f"Chunk Overlap: {config.chunk_overlap}")
        st.text(f"Top-K: {config.top_k}")
        st.text(f"Max Context Tokens: {config.max_context_tokens}")

    st.divider()

    st.subheader("向量数据库")
    st.text(f"集合名称: {vector_store.collection_name}")
    st.text(f"持久化目录: {vector_store.persist_dir}")
    st.text(f"文档数量: {vector_store.get_collection_count()}")

    st.divider()

    st.subheader("关于")
    st.markdown("""
    **RAGWorks** 是一个学习导向的 RAG（Retrieval-Augmented Generation）问答助手项目。

    **核心特性：**
    - ✅ 基于 Gemini API 的 LLM 和 Embedding
    - ✅ Chroma 向量数据库
    - ✅ 可调试的 Streamlit UI
    - ✅ 完整的评估框架
    - ✅ 结构化日志记录

    **技术栈：**
    - LLM: Google Gemini
    - Embedding: Gemini Embedding
    - Vector DB: Chroma
    - UI: Streamlit
    - Evaluation: Custom Metrics

    **作者:** Chris Grey
    """)

# Footer
st.divider()
st.caption("RAGWorks v1.0 | 2024 | 学习型 RAG 项目")
