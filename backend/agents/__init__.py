"""
Agent模块
包含所有Agent的实现

导出:
    - BaseAgent: Agent基类
    - TopicAgent: 选题生成Agent
    - OutlineAgent: 大纲规划Agent
    - WriterAgent: 文章写作Agent
    - TitleAgent: 标题优化Agent
    - ReviewAgent: 内容审核Agent
    - ManagerAgent: 流程调度Agent
"""

# 导出基类
from backend.agents.base_agent import BaseAgent

# 导出各Agent
from backend.agents.topic_agent import TopicAgent
from backend.agents.outline_agent import OutlineAgent
from backend.agents.writer_agent import WriterAgent
from backend.agents.title_agent import TitleAgent
from backend.agents.review_agent import ReviewAgent
from backend.agents.manager_agent import ManagerAgent

__all__ = [
    "BaseAgent",
    "TopicAgent",
    "OutlineAgent",
    "WriterAgent",
    "TitleAgent",
    "ReviewAgent",
    "ManagerAgent"
]