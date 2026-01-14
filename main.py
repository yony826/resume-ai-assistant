"""AI简历优化应用 - Streamlit主入口"""
import streamlit as st
from datetime import datetime
import config
from core.resume_parser import ResumeParser
from core.resume_optimizer import ResumeOptimizer
from core.document_generator import DocumentGenerator
from core.ai_client import AIClient
from models.resume import Resume
from models.job_description import JobDescription
from utils.file_utils import validate_file_size, validate_file_type, ensure_directory
from utils.text_utils import truncate_text, count_words


def init_session_state():
    """初始化session state"""
    if "resume" not in st.session_state:
        st.session_state.resume = None
    if "analysis_result" not in st.session_state:
        st.session_state.analysis_result = None
    if "optimization_result" not in st.session_state:
        st.session_state.optimization_result = None
    if "job_description" not in st.session_state:
        st.session_state.job_description = None


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.title("⚙️ 设置")

        st.subheader("AI模型配置")
        available_models = config.Config.get_available_models()

        if not available_models:
            st.warning("⚠️ 未配置任何API密钥，请在 .env 文件中配置")
            st.info("""
            请创建 .env 文件并配置API密钥：
            - QWEN_API_KEY=your_key
            - DEEPSEEK_API_KEY=your_key
            - DOUBAO_API_KEY=your_key
            """)
            return None

        selected_model = st.selectbox(
            "选择AI模型",
            options=list(available_models.keys()),
            format_func=lambda x: available_models[x],
            index=0
        )

        st.info(f"已选择: {available_models[selected_model]}")

        return selected_model


def render_upload_section():
    """渲染文件上传区域"""
    st.subheader("📄 上传简历")

    uploaded_file = st.file_uploader(
        "支持PDF和Word格式",
        type=["pdf", "docx"],
        help="请上传您的简历文件（PDF或Word格式）",
        label_visibility="collapsed"
    )

    if uploaded_file:
        file_size = len(uploaded_file.read())
        uploaded_file.seek(0)

        if not validate_file_size(file_size):
            st.error(f"❌ 文件过大（{file_size / 1024 / 1024:.2f}MB），最大支持10MB")
            return None

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("文件名", uploaded_file.name[:30] + "..." if len(uploaded_file.name) > 30 else uploaded_file.name)
        with col2:
            st.metric("文件大小", f"{file_size / 1024:.1f} KB")
        with col3:
            st.metric("文件类型", uploaded_file.type)

        return uploaded_file

    return None


def render_job_description_section():
    """渲染职位描述输入区域"""
    st.subheader("💼 职位描述（可选）")

    with st.expander("输入职位描述", expanded=False):
        job_title = st.text_input("职位名称", placeholder="例如：高级Python开发工程师")
        company = st.text_input("公司名称", placeholder="例如：某科技公司")
        job_desc = st.text_area(
            "职位要求描述",
            placeholder="请粘贴职位描述，包括：\n- 职位要求\n- 工作职责\n- 技能要求\n- 经验要求等",
            height=150
        )

        if job_title or job_desc:
            job_description = JobDescription(
                title=job_title,
                company=company,
                raw_text=f"职位：{job_title}\n公司：{company}\n要求：{job_desc}"
            )
            return job_description

    return None


def render_custom_requirements_section():
    """渲染自定义优化要求输入区域"""
    st.subheader("🎯 自定义优化要求（可选）")

    with st.expander("输入自定义要求", expanded=False):
        custom_req = st.text_area(
            "自定义优化指令",
            placeholder="例如：\n- 简历控制在1页以内\n- 重点突出项目经验\n- 使用更正式的语言风格\n- 强调Python和机器学习技能",
            height=150,
            help="输入您对简历优化的具体要求，AI会根据这些要求进行调整"
        )

        if custom_req:
            return custom_req.strip()

    return None


def parse_uploaded_file(uploaded_file):
    """解析上传的文件"""
    parser = ResumeParser()

    try:
        with st.spinner("正在解析简历..."):
            resume = parser.parse(
                file_content=uploaded_file.read(),
                file_type=uploaded_file.name.split(".")[-1]
            )
            resume.file_path = uploaded_file.name

            st.success(f"✅ 简历解析成功！")
            st.info(f"检测到 {count_words(resume.raw_text)} 个字符")

            return resume
    except Exception as e:
        st.error(f"❌ 简历解析失败: {str(e)}")
        return None


def display_resume_info(resume: Resume):
    """显示简历信息"""
    with st.expander("📋 简历信息预览", expanded=False):
        col1, col2 = st.columns(2)

        with col1:
            st.write("**个人信息**")
            if resume.personal_info.name:
                st.write(f"- 姓名: {resume.personal_info.name}")
            if resume.personal_info.email:
                st.write(f"- 邮箱: {resume.personal_info.email}")
            if resume.personal_info.phone:
                st.write(f"- 电话: {resume.personal_info.phone}")

        with col2:
            st.write("**结构化信息**")
            if resume.skills:
                st.write(f"- 检测到 {len(resume.skills)} 个技能")
                st.write(f"  技能: {', '.join(resume.skills[:5])}{'...' if len(resume.skills) > 5 else ''}")
            if resume.experience:
                st.write(f"- 检测到 {len(resume.experience)} 段工作经历")

        st.divider()
        st.write("**原始内容预览**")
        st.text(truncate_text(resume.raw_text, 1000))


def display_analysis_result(analysis: dict):
    """显示分析结果"""
    st.subheader("🔍 简历分析结果")

    if "error" in analysis:
        st.error(f"❌ {analysis['error']}")
        return

    col1, col2, col3 = st.columns(3)

    with col1:
        quality_score = analysis.get("quality_score", 0)
        score_color = "🟢" if quality_score >= 80 else "🟡" if quality_score >= 60 else "🔴"
        st.metric("质量评分", f"{quality_score}/100", delta=f"{score_color}")

    with col2:
        st.metric("优点数量", len(analysis.get("strengths", [])))
    with col3:
        st.metric("问题数量", len(analysis.get("issues", [])))

    # 优点
    if analysis.get("strengths"):
        with st.expander("✅ 简历优点", expanded=True):
            for strength in analysis["strengths"]:
                st.write(f"• {strength}")

    # 问题
    if analysis.get("issues"):
        with st.expander("⚠️ 待改进问题", expanded=True):
            for issue in analysis["issues"]:
                st.write(f"• {issue}")

    # 建议
    if analysis.get("suggestions"):
        with st.expander("💡 改进建议", expanded=False):
            for suggestion in analysis["suggestions"]:
                st.write(f"• {suggestion}")


def display_optimization_result(resume: Resume, result: dict):
    """显示优化结果"""
    st.subheader("✨ 简历优化结果")

    if "error" in result:
        st.error(f"❌ {result['error']}")
        return None

    col1, col2 = st.columns(2)

    with col1:
        st.write("**优化前**")
        st.text_area("", value=truncate_text(resume.raw_text, 800), height=300, label_visibility="collapsed", disabled=True)

    with col2:
        st.write("**优化后**")
        optimized_text = result.get("optimized_resume", resume.optimized_text)
        st.text_area("", value=truncate_text(optimized_text, 800), height=300, label_visibility="collapsed", disabled=True)

    # 变更总结
    if result.get("changes_summary"):
        st.divider()
        st.write("**📝 主要变更**")
        for change in result["changes_summary"]:
            st.write(f"• **{change.get('section', '')}**: {change.get('change', '')}")

    # 改进建议
    if result.get("improvement_suggestions"):
        st.divider()
        with st.expander("💡 进一步优化建议", expanded=False):
            for suggestion in result["improvement_suggestions"]:
                st.write(f"• {suggestion}")

    return result


def render_continue_optimization_section():
    """渲染继续优化输入区域"""
    st.markdown("---")
    st.subheader("🔄 继续优化")

    with st.expander("输入新的优化要求", expanded=True):
        new_requirements = st.text_area(
            "继续调整要求",
            placeholder="例如：\n- 精简到500字以内\n- 把工作经历描述得更具体\n- 突出团队协作能力",
            height=120,
            key="continue_req"
        )

        col1, col2 = st.columns([1, 4])
        with col1:
            apply_to_original = st.checkbox("基于原始简历", value=False, help="勾选后基于原始简历重新优化，否则基于当前优化结果")

        if st.button("🚀 应用继续优化", use_container_width=True, type="primary"):
            if new_requirements:
                return new_requirements.strip(), apply_to_original
            else:
                st.warning("请输入优化要求")
                return None

    return None, False


def render_download_section(resume: Resume):
    """渲染下载区域"""
    st.subheader("📥 下载优化后的简历")

    col1, col2 = st.columns(2)

    try:
        generator = DocumentGenerator()

        # Word文档下载
        with col1:
            word_content = generator.generate_word(resume, "optimized_resume.docx")
            st.download_button(
                label="📄 下载 Word 文档",
                data=word_content,
                file_name="optimized_resume.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

        # PDF文档下载
        with col2:
            pdf_content = generator.generate_pdf(resume, "optimized_resume.pdf")
            st.download_button(
                label="📑 下载 PDF 文档",
                data=pdf_content,
                file_name="optimized_resume.pdf",
                mime="application/pdf"
            )
    except Exception as e:
        st.error(f"❌ 生成下载文件失败: {str(e)}")


def main():
    """主函数"""
    st.set_page_config(
        page_title="AI简历优化助手",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # 初始化
    init_session_state()

    # 侧边栏
    selected_model = render_sidebar()
    if not selected_model:
        return

    # 主标题
    st.title("🤖 AI简历优化助手")
    st.markdown("---")

    # 上传文件
    uploaded_file = render_upload_section()

    if uploaded_file and uploaded_file != st.session_state.get("last_uploaded_file"):
        # 解析简历
        st.session_state.resume = parse_uploaded_file(uploaded_file)
        st.session_state.last_uploaded_file = uploaded_file

        # 显示简历信息
        if st.session_state.resume:
            display_resume_info(st.session_state.resume)

    # 职位描述
    job_description = render_job_description_section()

    # 自定义优化要求
    custom_requirements = render_custom_requirements_section()

    # 操作按钮
    if st.session_state.resume:
        st.divider()
        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔍 分析简历", use_container_width=True):
                try:
                    ai_client = AIClient(selected_model)
                    optimizer = ResumeOptimizer(ai_client)

                    with st.spinner("正在分析简历..."):
                        st.session_state.analysis_result = optimizer.analyze(st.session_state.resume)

                    st.success("✅ 分析完成！")
                except Exception as e:
                    st.error(f"❌ 分析失败: {str(e)}")

        with col2:
            if st.button("✨ 优化简历", use_container_width=True):
                try:
                    ai_client = AIClient(selected_model)
                    optimizer = ResumeOptimizer(ai_client)

                    with st.spinner("正在优化简历..."):
                        st.session_state.optimization_result = optimizer.optimize(
                            st.session_state.resume,
                            job_description,
                            custom_requirements
                        )

                    st.success("✅ 优化完成！")
                except Exception as e:
                    st.error(f"❌ 优化失败: {str(e)}")

        # 显示分析结果
        if st.session_state.analysis_result:
            st.divider()
            display_analysis_result(st.session_state.analysis_result)

        # 显示优化结果
        if st.session_state.optimization_result:
            st.divider()
            display_optimization_result(st.session_state.resume, st.session_state.optimization_result)

            # 继续优化
            new_requirements, apply_to_original = render_continue_optimization_section()

            if new_requirements:
                try:
                    ai_client = AIClient(selected_model)
                    optimizer = ResumeOptimizer(ai_client)

                    # 确定优化输入：基于原始简历还是当前优化结果
                    if apply_to_original:
                        input_text = st.session_state.resume.raw_text
                    else:
                        input_text = st.session_state.optimization_result.get("optimized_resume", "")

                    with st.spinner("正在继续优化..."):
                        # 创建临时resume对象用于继续优化
                        temp_resume = Resume(raw_text=input_text)
                        continue_result = optimizer.optimize(
                            temp_resume,
                            job_description,
                            new_requirements
                        )

                    if "error" not in continue_result:
                        # 更新优化结果
                        st.session_state.optimization_result = continue_result
                        st.session_state.resume.optimized_text = continue_result.get("optimized_resume", "")
                        st.success("✅ 继续优化完成！")
                        st.rerun()
                    else:
                        st.error(f"❌ 继续优化失败: {continue_result.get('error')}")

                except Exception as e:
                    st.error(f"❌ 继续优化失败: {str(e)}")

            # 下载区域
            render_download_section(st.session_state.resume)

    # 页脚
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <small>AI简历优化助手 | 使用Streamlit构建</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
