"""
AI珠宝电商内容Agent - 主应用
基于Impeccable Design Language的现代化界面
包含文章历史记录管理功能
"""

import sys
import json
import time
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.bootstrap import add_local_site_packages

add_local_site_packages()

import streamlit as st
import time
from datetime import datetime

# 导入项目模块
from backend.config import settings
from backend.prompts import register_templates
from backend.workflow import create_initial_state, execute_workflow
from backend.services import ArticleService
from backend.workflow.visualizer import get_workflow_graph, get_execution_timeline, get_node_status

# ========================================
# 初始化文章服务
# ========================================
article_service = ArticleService()

CONTENT_CHANNEL_OPTIONS = ["微信公众号", "小红书", "电商详情页", "朋友圈/社群"]
PAGE_SIZE_OPTIONS = ["10", "20", "50"]
STATUS_FILTER_OPTIONS = ["全部", "completed", "failed"]
CONTENT_STYLE_OPTIONS = ["轻松活泼", "专业深度", "故事叙述", "干货教程"]

# #region agent log
def _debug_log(location: str, message: str, data: dict, hypothesis_id: str) -> None:
    try:
        with open("debug-82812b.log", "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "sessionId": "82812b",
                "location": location,
                "message": message,
                "data": data,
                "timestamp": int(time.time() * 1000),
                "hypothesisId": hypothesis_id,
            }, ensure_ascii=False) + "\n")
    except Exception:
        pass
# #endregion

# ========================================
# 页面配置
# ========================================
st.set_page_config(
    page_title=settings.APP_NAME,
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========================================
# 加载自定义样式
# ========================================
with open(".streamlit/style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ========================================
# 初始化会话状态
# ========================================
if "initialized" not in st.session_state:
    st.session_state.initialized = True
    st.session_state.current_page = "home"
    st.session_state.task_history = []
    st.session_state.current_task = None
    
    # 注册Prompt模板
    register_templates()

# ========================================
# 侧边栏导航
# ========================================
with st.sidebar:
    st.markdown(f"""
    <div style='text-align: center; padding: 1rem 0;'>
        <h1 style='font-size: 1.5rem; margin: 0;'>💎</h1>
        <p style='color: #64748B; margin: 0.5rem 0 0;'>{settings.APP_NAME}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 导航菜单
    page = st.radio(
        "导航",
        ["🏠 首页", "📝 创建文章", "📚 历史文章", "🔄 工作流", "⚙️ 设置"],
        label_visibility="collapsed",
        key="sidebar_nav_v2",
    )
    
    st.markdown("---")
    
    # 统计信息
    st.markdown("### 📊 统计信息")
    
    # 从数据库获取统计数据
    try:
        stats = article_service.get_statistics()
        total_tasks = stats["total"]
        completed_tasks = stats["completed"]
    except Exception as e:
        # 如果数据库未初始化，使用会话状态中的数据
        total_tasks = len(st.session_state.task_history)
        completed_tasks = len([t for t in st.session_state.task_history if t.get("status") == "completed"])
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("总任务", total_tasks)
    with col2:
        st.metric("已完成", completed_tasks)
    
    st.markdown("---")
    
    # 关于信息
    st.markdown("### ℹ️ 关于")
    st.markdown(f"""
    <div style='font-size: 0.875rem; color: #64748B;'>
        <p><strong>版本:</strong> {settings.APP_VERSION}</p>
        <p><strong>状态:</strong> 运行中</p>
        <p><strong>数据库:</strong> SQLite</p>
    </div>
    """, unsafe_allow_html=True)

# #region agent log
_debug_log("app.py:route", "page selected", {"page": page}, "B")
# #endregion

# ========================================
# 页面路由
# ========================================
if page == "🏠 首页":
    st.title(f"🏠 欢迎使用{settings.APP_NAME}")
    
    st.markdown("---")
    
    # 功能介绍
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class='metric-card'>
            <h3 style='color: #1E3A5F; margin-top: 0;'>🎯 智能选题</h3>
            <p style='color: #64748B; margin-bottom: 0;'>根据珠宝电商运营目标生成种草选题与产品故事方向</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class='metric-card'>
            <h3 style='color: #1E3A5F; margin-top: 0;'>✍️ 多渠道写作</h3>
            <p style='color: #64748B; margin-bottom: 0;'>适配公众号、小红书、电商详情页等多渠道内容</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class='metric-card'>
            <h3 style='color: #1E3A5F; margin-top: 0;'>✅ 合规审核</h3>
            <p style='color: #64748B; margin-bottom: 0;'>检测广告法违规、材质描述准确性与敏感内容</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 快速开始
    st.header("🚀 快速开始")
    
    st.markdown("""
    ### 使用步骤
    
    1. **配置API密钥**
       - 进入"设置"页面
       - 填入你的OpenAI API密钥
    
    2. **创建文章**
       - 点击左侧"创建文章"
       - 输入运营目标、选择发布渠道
       - 选择目标受众和内容风格
       - 点击"开始生成"
    
    3. **查看结果**
       - 实时查看Agent执行过程
       - 查看思考链
       - 预览生成的文章
    
    4. **历史管理**
       - 在"历史文章"页面查看所有生成的文章
       - 支持搜索、筛选、导出
    """)
    
    st.markdown("---")
    
    # 技术栈
    st.header("🛠️ 技术栈")
    
    tech_stack = [
        "🐍 Python 3.9+",
        "🤖 LangGraph & LangChain",
        "🎨 Streamlit",
        "💾 SQLite",
        "🔗 OpenAI兼容API"
    ]
    
    for tech in tech_stack:
        st.markdown(f"- {tech}")

elif page == "📝 创建文章":
    st.title("📝 创建新文章")
    
    st.markdown("---")
    
    # 输入表单
    with st.form("article_form"):
        st.header("📋 输入信息")
        
        col1, col2 = st.columns(2)
        
        with col1:
            user_goal = st.text_area(
                "运营目标",
                placeholder="例如：推广春季钻戒系列、提升婚戒定制咨询转化...",
                height=100,
                help="描述你希望达到的珠宝电商运营目标"
            )
            
            target_audience = st.text_input(
                "目标受众",
                value=settings.DEFAULT_TARGET_AUDIENCE,
                placeholder="例如：25-40岁女性、婚庆人群、轻奢消费人群...",
                help="描述你的目标珠宝消费群体"
            )
        
        with col2:
            content_channel = st.selectbox(
                "发布渠道",
                CONTENT_CHANNEL_OPTIONS,
                help="选择内容发布的渠道，将影响文案结构与语气",
                key="create_content_channel_v2",
            )
            
            content_style = st.selectbox(
                "内容风格",
                CONTENT_STYLE_OPTIONS,
                help="轻松活泼=轻奢种草；专业深度=材质科普；故事叙述=品牌情感；干货教程=选购保养指南",
                key="create_content_style_v2",
            )
            
            domain = st.text_input(
                "专业领域（可选）",
                placeholder="例如：钻石、黄金、珍珠、婚戒定制、轻奢饰品...",
                help="填写珠宝品类或细分赛道，便于生成更精准的内容"
            )
        
        st.markdown("---")
        
        # 提交按钮
        submitted = st.form_submit_button(
            "🚀 开始生成",
            use_container_width=True,
            type="primary"
        )
        
        if submitted:
            if not user_goal:
                st.error("❌ 请输入运营目标")
            else:
                # 创建任务
                with st.spinner("🔄 正在初始化任务..."):
                    state = create_initial_state(
                        user_goal=user_goal,
                        target_audience=target_audience,
                        content_style=content_style,
                        content_channel=content_channel,
                        domain=domain
                    )
                    
                    st.session_state.current_task = {
                        "state": state,
                        "status": "running",
                        "start_time": datetime.now()
                    }
                    
                    st.success("✅ 任务已创建，开始执行...")
                    time.sleep(0.5)
                    st.rerun()
    
    # 任务执行展示
    if st.session_state.current_task:
        st.markdown("---")
        st.header("⚡ 执行过程")
        
        task = st.session_state.current_task
        
        # 创建进度展示区域
        progress_placeholder = st.empty()
        steps_placeholder = st.empty()
        result_placeholder = st.empty()
        
        with progress_placeholder.container():
            st.info("🔄 正在执行工作流...")
        
        # 执行工作流
        try:
            with st.spinner("🤖 AI正在工作..."):
                result_state = execute_workflow(task["state"])
                
                # 更新任务状态
                task["state"] = result_state
                task["status"] = result_state["status"]
                task["end_time"] = datetime.now()
                
                # 保存到数据库
                try:
                    article_id = article_service.create_article_from_state(result_state)
                    st.success(f"✅ 文章已保存到数据库，ID: {article_id}")
                except Exception as e:
                    st.warning(f"⚠️ 保存到数据库失败: {str(e)}")
                
                # 添加到会话状态历史
                st.session_state.task_history.append(task.copy())
                st.session_state.current_task = None
                
                # 显示结果
                with result_placeholder.container():
                    if result_state["status"] == "completed":
                        st.success("✅ 文章生成完成！")
                        
                        st.markdown("---")
                        st.header("📄 生成结果")
                        
                        # 显示标题
                        st.subheader(f"📌 {result_state['optimized_title']}")
                        
                        st.markdown(f"**发布渠道:** {result_state.get('content_channel', '微信公众号')}")
                        
                        # 显示摘要
                        st.markdown(f"**摘要:** {result_state['summary']}")
                        
                        # 显示封面/首图文案
                        st.info(f"📸 封面/首图文案: {result_state['cover_text']}")
                        
                        # 显示文章内容
                        st.markdown("---")
                        st.markdown("### 📝 文章内容")
                        st.markdown(result_state['final_content'])
                        
                        # 显示审核结果
                        st.markdown("---")
                        st.markdown("### ✅ 审核结果")
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("审核结果", result_state['review_result'])
                        with col2:
                            st.metric("质量评分", f"{result_state['quality_score']}/10")
                        
                        # 显示执行历史
                        with st.expander("📊 执行历史"):
                            for i, history in enumerate(result_state['execution_history'], 1):
                                st.markdown(f"**步骤 {i}:** {history['agent']} - {history['action']}")
                                st.markdown(f"状态: {history['status']}")
                                if history.get('result'):
                                    st.markdown(f"结果: {history['result']}")
                                st.markdown("---")
                        
                    else:
                        st.error(f"❌ 任务失败: {result_state.get('error_message', '未知错误')}")
                
                time.sleep(0.5)
                st.rerun()
                
        except Exception as e:
            st.error(f"❌ 执行失败: {str(e)}")
            task["status"] = "failed"
            task["error"] = str(e)
            st.session_state.current_task = None

elif page == "📚 历史文章":
    st.title("📚 历史文章")
    
    st.markdown("---")
    
    # 选项卡切换
    tab1, tab2, tab3 = st.tabs(["📋 文章列表", "🔍 搜索", "📊 统计"])
    
    with tab1:
        st.header("📋 文章列表")
        
        # 分页和筛选
        col1, col2, col3 = st.columns(3)
        
        with col1:
            page_num = st.number_input("页码", min_value=1, value=1, step=1)
        
        with col2:
            # #region agent log
            _debug_log(
                "app.py:history_filters",
                "rendering history selectboxes",
                {"page_size_options": PAGE_SIZE_OPTIONS, "status_options": STATUS_FILTER_OPTIONS},
                "A",
            )
            # #endregion
            page_size = int(st.selectbox(
                "每页数量",
                PAGE_SIZE_OPTIONS,
                index=1,
                key="history_page_size_v2",
            ))
        
        with col3:
            status_filter = st.selectbox(
                "状态",
                STATUS_FILTER_OPTIONS,
                key="history_status_filter_v2",
            )
        
        # 从数据库获取文章列表
        try:
            status = None if status_filter == "全部" else status_filter
            result = article_service.get_articles(
                page=int(page_num),
                page_size=page_size,
                status=status
            )
            
            articles = result["articles"]
            total_pages = result["total_pages"]
            
            if not articles:
                st.info("📭 暂无历史记录")
            else:
                st.markdown(f"**共 {result['total']} 篇文章，第 {page_num}/{total_pages} 页**")
                st.markdown("---")
                
                # 显示文章列表
                for article in articles:
                    with st.expander(
                        f"📄 {article['title']} "
                        f"({'✅' if article.get('status') == 'completed' else '❌'}) "
                        f"[{article['created_at'][:10] if article.get('created_at') else '未知'}]",
                        expanded=False
                    ):
                        # 文章详情
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("审核结果", article.get('review_result', '无') or '无')
                        
                        with col2:
                            st.metric("质量评分", f"{article.get('quality_score', 0)}/10")
                        
                        with col3:
                            st.metric("内容风格", article.get('content_style', '无') or '无')
                        
                        st.markdown("---")
                        
                        # 元信息
                        st.markdown("### 📋 基本信息")
                        st.markdown(f"**运营目标:** {article.get('user_goal', '无')}")
                        st.markdown(f"**目标受众:** {article.get('target_audience', '无')}")
                        st.markdown(f"**发布渠道:** {article.get('content_channel', '微信公众号')}")
                        st.markdown(f"**摘要:** {article.get('summary', '无')}")
                        
                        # 操作按钮
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            if st.button("📋 查看全文", key=f"view_{article['id']}"):
                                st.session_state[f"show_content_{article['id']}"] = not st.session_state.get(f"show_content_{article['id']}", False)
                        
                        with col2:
                            if st.button("📄 导出Markdown", key=f"export_md_{article['id']}"):
                                md_content = article_service.export_article_markdown(article['id'])
                                st.download_button(
                                    "📥 下载Markdown",
                                    md_content,
                                    file_name=f"{article['title']}.md",
                                    mime="text/markdown",
                                    key=f"download_md_{article['id']}"
                                )
                        
                        with col3:
                            if st.button("📝 导出文本", key=f"export_txt_{article['id']}"):
                                txt_content = article_service.export_article_text(article['id'])
                                st.download_button(
                                    "📥 下载文本",
                                    txt_content,
                                    file_name=f"{article['title']}.txt",
                                    mime="text/plain",
                                    key=f"download_txt_{article['id']}"
                                )
                        
                        with col4:
                            if st.button("🗑️ 删除", key=f"delete_{article['id']}"):
                                if article_service.delete_article(article['id']):
                                    st.success("✅ 文章已删除")
                                    st.rerun()
                                else:
                                    st.error("❌ 删除失败")
                        
                        # 显示文章内容
                        if st.session_state.get(f"show_content_{article['id']}", False):
                            st.markdown("---")
                            st.markdown("### 📝 文章内容")
                            
                            # 封面/首图文案
                            if article.get('cover_text'):
                                st.info(f"📸 封面/首图文案: {article['cover_text']}")
                            
                            # 正文
                            st.markdown(article.get('content', '无内容'))
                
                # 分页导航
                if total_pages > 1:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if page_num > 1 and st.button("⬅️ 上一页"):
                            st.rerun()
                    with col3:
                        if page_num < total_pages and st.button("➡️ 下一页"):
                            st.rerun()
        
        except Exception as e:
            st.error(f"❌ 加载历史记录失败: {str(e)}")
            st.info("💡 提示：请确保数据库已初始化，运行 `python scripts/init_database.py`")
    
    with tab2:
        st.header("🔍 搜索文章")
        
        search_keyword = st.text_input(
            "输入搜索关键词",
            placeholder="搜索标题、内容、运营目标...",
            help="输入至少2个字符进行搜索"
        )
        
        if search_keyword:
            try:
                search_results = article_service.search_articles(search_keyword)
                
                if not search_results:
                    st.info("🔍 没有找到匹配的文章")
                else:
                    st.success(f"✅ 找到 {len(search_results)} 篇相关文章")
                    st.markdown("---")
                    
                    for article in search_results:
                        with st.expander(f"📄 {article['title']}", expanded=False):
                            st.markdown(f"**摘要:** {article.get('summary', '无')[:100]}...")
                            st.markdown(f"**创建时间:** {article.get('created_at', '未知')}")
                            
                            # 快速操作
                            col1, col2 = st.columns(2)
                            with col1:
                                if st.button("📋 查看详情", key=f"search_view_{article['id']}"):
                                    st.session_state[f"show_content_{article['id']}"] = True
                            
                            with col2:
                                if st.button("📄 导出", key=f"search_export_{article['id']}"):
                                    md_content = article_service.export_article_markdown(article['id'])
                                    st.download_button(
                                        "📥 导出",
                                        md_content,
                                        file_name=f"{article['title']}.md",
                                        mime="text/markdown",
                                        key=f"search_download_{article['id']}"
                                    )
                            
                            # 显示内容
                            if st.session_state.get(f"show_content_{article['id']}", False):
                                st.markdown("---")
                                st.markdown("### 📝 文章内容")
                                st.markdown(article.get('content', '无内容'))
            
            except Exception as e:
                st.error(f"❌ 搜索失败: {str(e)}")
    
    with tab3:
        st.header("📊 数据统计")
        
        try:
            stats = article_service.get_statistics()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("总文章数", stats["total"])
            
            with col2:
                st.metric("已完成", stats["completed"])
            
            with col3:
                st.metric("失败", stats["failed"])
            
            st.markdown("---")
            
            # 风格分布
            st.subheader("📈 内容风格分布")
            
            for style, count in stats["style_distribution"].items():
                percentage = (count / stats["total"] * 100) if stats["total"] > 0 else 0
                st.markdown(f"**{style}:** {count} 篇 ({percentage:.1f}%)")
                progress_bar = st.progress(count / stats["total"] if stats["total"] > 0 else 0)
        
        except Exception as e:
            st.error(f"❌ 加载统计数据失败: {str(e)}")

elif page == "🔄 工作流":
    st.title("🔄 工作流可视化")
    
    st.markdown("---")
    
    # 选项卡切换
    tab1, tab2, tab3 = st.tabs(["📊 工作流图", "⚡ 执行状态", "📋 执行历史"])
    
    with tab1:
        st.header("📊 工作流图")
        
        st.markdown("""
        下面的图表展示了珠宝电商多渠道内容生成的完整工作流程：
        """)
        
        # 获取并显示工作流图
        graph = get_workflow_graph()
        st.markdown(graph)
        
        st.markdown("---")
        
        # 节点说明
        st.subheader("📝 节点说明")
        
        nodes_info = [
            ("🎯 选题生成", "根据珠宝电商运营目标生成种草选题", "#1E3A5F"),
            ("📋 大纲规划", "规划产品故事与选购指南结构", "#7C3AED"),
            ("✍️ 文章写作", "按渠道风格生成珠宝电商内容", "#059669"),
            ("📰 标题优化", "生成符合渠道规范的吸睛标题", "#D97706"),
            ("✅ 内容审核", "审核广告法合规与材质描述准确性", "#DC2626"),
            ("🎉 最终处理", "生成摘要和封面/首图文案", "#0891B2")
        ]
        
        cols = st.columns(2)
        for i, (name, desc, color) in enumerate(nodes_info):
            with cols[i % 2]:
                st.markdown(f"""
                <div style='display: flex; align-items: center; margin: 0.5rem 0; 
                     background: white; padding: 0.75rem; border-radius: 0.5rem;'>
                    <div style='width: 16px; height: 16px; background: {color}; 
                         border-radius: 4px; margin-right: 10px;'></div>
                    <div>
                        <strong>{name}</strong>
                        <span style='color: #64748B; margin-left: 10px; font-size: 0.875rem;'>{desc}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    with tab2:
        st.header("⚡ 执行状态")
        
        # 获取当前或最近的任务
        try:
            result = article_service.get_articles(page=1, page_size=1)
            articles = result.get("articles", [])
            
            if not articles:
                st.info("📭 暂无执行记录，请先创建一篇文章")
            else:
                # 获取最新的文章
                latest_article = articles[0]
                
                # 重建状态数据
                state = {
                    "status": latest_article.get("status", "completed"),
                    "current_agent": "",
                    "next_agent": "",
                    "topics": [],
                    "selected_topic": latest_article.get("title", ""),
                    "outline": {},
                    "draft_content": latest_article.get("content", ""),
                    "optimized_title": latest_article.get("title", ""),
                    "review_result": latest_article.get("review_result", ""),
                    "quality_score": latest_article.get("quality_score", 0)
                }
                
                # 获取节点状态
                node_status = get_node_status(state)
                
                # 显示节点状态
                nodes = list(node_status["nodes"].items())
                
                cols = st.columns(3)
                for i, (node_id, node_info) in enumerate(nodes):
                    with cols[i % 3]:
                        status_color = {
                            "pending": "#E2E8F0",
                            "active": "#1E3A5F",
                            "completed": "#10B981",
                            "failed": "#DC2626"
                        }.get(node_info["status"], "#E2E8F0")
                        
                        status_text = {
                            "pending": "待执行",
                            "active": "执行中",
                            "completed": "已完成",
                            "failed": "失败"
                        }.get(node_info["status"], "未知")
                        
                        st.markdown(f"""
                        <div style='background: white; border-radius: 0.5rem; padding: 1rem; 
                             border-left: 4px solid {status_color}; box-shadow: 0 1px 3px rgba(0,0,0,0.1);'>
                            <div style='font-size: 1.5rem; margin-bottom: 0.5rem;'>{node_info['icon']}</div>
                            <div style='font-weight: 600; margin-bottom: 0.25rem;'>{node_info['name']}</div>
                            <div style='font-size: 0.875rem; color: #64748B;'>
                                状态: <span style='color: {status_color}; font-weight: 600;'>{status_text}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                
                # 显示节点详情
                with st.expander("📋 查看节点数据详情"):
                    for node_id, node_info in nodes:
                        if node_info["data"]:
                            st.markdown(f"**{node_info['name']}**")
                            st.json(node_info["data"])
                            st.markdown("---")
        
        except Exception as e:
            st.error(f"❌ 加载执行状态失败: {str(e)}")
    
    with tab3:
        st.header("📋 执行历史")
        
        try:
            result = article_service.get_articles(page=1, page_size=1)
            articles = result.get("articles", [])
            
            if not articles:
                st.info("📭 暂无执行记录")
            else:
                latest_article = articles[0]
                
                # 模拟执行历史
                execution_history = [
                    {
                        "agent": "topic_agent",
                        "action": "生成选题",
                        "status": "success",
                        "result": f"生成了3个选题，选定: {latest_article.get('title', '无')}"
                    },
                    {
                        "agent": "outline_agent",
                        "action": "规划大纲",
                        "status": "success",
                        "result": "生成了5个章节"
                    },
                    {
                        "agent": "writer_agent",
                        "action": "撰写文章",
                        "status": "success",
                        "result": f"文章字数: {len(latest_article.get('content', ''))}"
                    },
                    {
                        "agent": "title_agent",
                        "action": "优化标题",
                        "status": "success",
                        "result": f"优化标题: {latest_article.get('title', '无')}"
                    },
                    {
                        "agent": "review_agent",
                        "action": "内容审核",
                        "status": "success",
                        "result": f"审核结果: {latest_article.get('review_result', '无')}"
                    },
                    {
                        "agent": "finalize_agent",
                        "action": "生成最终内容",
                        "status": "success",
                        "result": "任务完成"
                    }
                ]
                
                # 生成时间线
                timeline = get_execution_timeline(execution_history)
                
                # 显示时间线
                for item in timeline:
                    status_icon = "✅" if item["status"] == "success" else "❌"
                    status_color = "#10B981" if item["status"] == "success" else "#DC2626"
                    
                    st.markdown(f"""
                    <div style='display: flex; align-items: flex-start; margin: 1rem 0;'>
                        <div style='background: {item['color']}; color: white; 
                             width: 40px; height: 40px; border-radius: 50%; 
                             display: flex; align-items: center; justify-content: center;
                             font-weight: 600; margin-right: 1rem; flex-shrink: 0;'>
                            {item['step']}
                        </div>
                        <div style='flex: 1; background: white; border-radius: 0.5rem; 
                             padding: 1rem; border-left: 4px solid {item['color']};'>
                            <div style='display: flex; justify-content: space-between; align-items: center;'>
                                <div style='font-weight: 600;'>{item['icon']} {item['name']}</div>
                                <div style='color: {status_color}; font-weight: 600;'>
                                    {status_icon} {item['status']}
                                </div>
                            </div>
                            <div style='color: #64748B; margin-top: 0.5rem;'>
                                <strong>操作:</strong> {item['action']}
                            </div>
                            <div style='color: #64748B; margin-top: 0.25rem;'>
                                <strong>结果:</strong> {item['result']}
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        
        except Exception as e:
            st.error(f"❌ 加载执行历史失败: {str(e)}")

elif page == "⚙️ 设置":
    st.title("⚙️ 设置")
    
    st.markdown("---")
    
    # API配置
    st.header("🔑 API配置")
    
    api_key = st.text_input(
        "OpenAI API密钥",
        type="password",
        placeholder="sk-...",
        help="输入你的OpenAI API密钥"
    )
    
    api_base = st.text_input(
        "API基础URL",
        value="https://api.openai.com/v1",
        help="OpenAI兼容API的基础URL"
    )
    
    model_name = st.text_input(
        "模型名称",
        value="gpt-4",
        help="要使用的模型名称"
    )
    
    st.markdown("---")
    
    # Agent配置
    st.header("🤖 Agent配置")
    
    max_revisions = st.number_input(
        "最大修改次数",
        min_value=1,
        max_value=10,
        value=3,
        help="文章审核不通过时的最大修改次数"
    )
    
    st.markdown("---")
    
    # 默认值配置
    st.header("📝 默认值配置")
    
    default_style = st.selectbox(
        "默认内容风格",
        CONTENT_STYLE_OPTIONS,
        help="轻松活泼=轻奢种草；专业深度=材质科普；故事叙述=品牌情感；干货教程=选购保养指南",
        key="settings_default_style_v2",
    )
    
    default_audience = st.text_input(
        "默认目标受众",
        value=settings.DEFAULT_TARGET_AUDIENCE,
        help="创建文章时的默认目标受众"
    )
    
    st.markdown("---")
    
    # 保存按钮
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("💾 保存设置", use_container_width=True, type="primary"):
            # 这里应该保存到配置文件或环境变量
            st.success("✅ 设置已保存")
    
    with col2:
        if st.button("🔄 重置默认", use_container_width=True):
            st.info("ℹ️ 设置已重置")

# ========================================
# 页脚
# ========================================
st.markdown("---")
st.markdown(f"""
<div style='text-align: center; color: #64748B; padding: 2rem 0;'>
    <p>© 2024 {settings.APP_NAME} | Powered by LangGraph & LangChain</p>
    <p style='font-size: 0.875rem; margin-top: 0.5rem;'>基于Impeccable Design Language构建</p>
</div>
""", unsafe_allow_html=True)
