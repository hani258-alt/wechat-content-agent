"""
工作流可视化页面
展示工作流程、执行状态和思考链
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from backend.workflow import (
    get_workflow_graph,
    get_execution_timeline,
    get_node_status,
    get_state_summary
)
from backend.services import ArticleService


def render_workflow_page():
    """
    渲染工作流可视化页面
    """
    st.title("🔄 工作流可视化")
    
    st.markdown("---")
    
    # 选项卡切换
    tab1, tab2, tab3, tab4 = st.tabs(["📊 工作流图", "⚡ 执行状态", "📋 执行历史", "🤔 状态摘要"])
    
    with tab1:
        render_workflow_diagram()
    
    with tab2:
        render_execution_status()
    
    with tab3:
        render_execution_history()
    
    with tab4:
        render_state_summary()


def render_workflow_diagram():
    """
    渲染工作流图
    """
    st.header("📊 工作流图")
    
    st.markdown("""
    下面的图表展示了珠宝电商多渠道内容生成的完整工作流程：
    """)
    
    # 获取工作流图
    graph = get_workflow_graph()
    
    # 显示Mermaid图表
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
    
    for name, desc, color in nodes_info:
        st.markdown(f"""
        <div style='display: flex; align-items: center; margin: 0.5rem 0;'>
            <div style='width: 20px; height: 20px; background: {color}; border-radius: 4px; margin-right: 10px;'></div>
            <div>
                <strong>{name}</strong>
                <span style='color: #64748B; margin-left: 10px;'>{desc}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_execution_status():
    """
    渲染执行状态
    """
    st.header("⚡ 执行状态")
    
    # 获取当前或最近的任务
    article_service = ArticleService()
    
    try:
        result = article_service.get_articles(page=1, page_size=1)
        articles = result.get("articles", [])
        
        if not articles:
            st.info("📭 暂无执行记录")
            return
        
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
        st.subheader("🔗 节点状态")
        
        cols = st.columns(3)
        nodes = list(node_status["nodes"].items())
        
        for i, (node_id, node_info) in enumerate(nodes):
            with cols[i % 3]:
                status_color = {
                    "pending": "#E2E8F0",
                    "active": "#1E3A5F",
                    "completed": "#10B981",
                    "failed": "#DC2626"
                }.get(node_info["status"], "#E2E8F0")
                
                st.markdown(f"""
                <div style='background: white; border-radius: 0.5rem; padding: 1rem; 
                     border-left: 4px solid {status_color}; box-shadow: 0 1px 3px rgba(0,0,0,0.1);'>
                    <div style='font-size: 1.5rem; margin-bottom: 0.5rem;'>{node_info['icon']}</div>
                    <div style='font-weight: 600; margin-bottom: 0.25rem;'>{node_info['name']}</div>
                    <div style='font-size: 0.875rem; color: #64748B;'>
                        状态: <span style='color: {status_color}; font-weight: 600;'>{node_info['status']}</span>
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


def render_execution_history():
    """
    渲染执行历史
    """
    st.header("📋 执行历史")
    
    # 获取当前或最近的任务
    article_service = ArticleService()
    
    try:
        result = article_service.get_articles(page=1, page_size=1)
        articles = result.get("articles", [])
        
        if not articles:
            st.info("📭 暂无执行记录")
            return
        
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


def render_state_summary():
    """
    渲染状态摘要
    """
    st.header("🤔 状态摘要")
    
    # 获取当前或最近的任务
    article_service = ArticleService()
    
    try:
        result = article_service.get_articles(page=1, page_size=1)
        articles = result.get("articles", [])
        
        if not articles:
            st.info("📭 暂无执行记录")
            return
        
        latest_article = articles[0]
        
        # 重建状态数据
        state = {
            "task_id": f"task_{latest_article.get('id', 0)}",
            "status": latest_article.get("status", "completed"),
            "current_agent": "",
            "next_agent": "",
            "revision_count": 0,
            "user_goal": latest_article.get("user_goal", ""),
            "selected_topic": latest_article.get("title", ""),
            "optimized_title": latest_article.get("title", ""),
            "review_result": latest_article.get("review_result", ""),
            "quality_score": latest_article.get("quality_score", 0),
            "created_at": latest_article.get("created_at", ""),
            "updated_at": latest_article.get("updated_at", ""),
            "completed_at": latest_article.get("created_at", "")
        }
        
        # 获取状态摘要
        summary = get_state_summary(state)
        
        # 显示摘要
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("任务ID", summary["task_id"])
            st.metric("状态", summary["status"])
            st.metric("质量评分", f"{summary['quality_score']}/10")
        
        with col2:
            st.metric("审核结果", summary["review_result"])
            st.metric("创建时间", summary["created_at"][:10] if summary["created_at"] else "未知")
            st.metric("更新时间", summary["updated_at"][:10] if summary["updated_at"] else "未知")
        
        st.markdown("---")
        
        # 详细信息
        st.subheader("📝 详细信息")
        
        st.markdown(f"**运营目标:** {summary['user_goal']}")
        st.markdown(f"**选定选题:** {summary['selected_topic']}")
        st.markdown(f"**优化标题:** {summary['optimized_title']}")
        
        # 显示摘要和封面文案
        if latest_article.get("summary"):
            st.markdown("---")
            st.subheader("📋 摘要")
            st.markdown(latest_article["summary"])
        
        if latest_article.get("cover_text"):
            st.markdown("---")
            st.subheader("📸 封面/首图文案")
            st.info(latest_article["cover_text"])
    
    except Exception as e:
        st.error(f"❌ 加载状态摘要失败: {str(e)}")


if __name__ == "__main__":
    import streamlit as st
    render_workflow_page()