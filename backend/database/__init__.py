"""
数据库模块
提供数据库连接、模型定义、数据访问等功能

导出:
    - models: 数据库模型
    - session_manager: 会话管理
    - repositories: 数据访问层
"""

# 导出模型
from backend.database.models import (
    Base,
    Task,
    Article,
    Topic,
    ExecutionLog,
    AgentThought,
    WorkflowState,
    create_tables,
    drop_tables
)

# 导出会话管理
from backend.database.session_manager import (
    DatabaseSessionManager,
    db_manager,
    get_db
)

# 导出数据访问层
from backend.database.repositories.task_repo import TaskRepository
from backend.database.repositories.article_repo import ArticleRepository
from backend.database.repositories.topic_repo import TopicRepository
from backend.database.repositories.log_repo import ExecutionLogRepository, AgentThoughtRepository
from backend.database.repositories.state_repo import WorkflowStateRepository

__all__ = [
    # 模型
    "Base",
    "Task",
    "Article",
    "Topic",
    "ExecutionLog",
    "AgentThought",
    "WorkflowState",
    "create_tables",
    "drop_tables",
    
    # 会话管理
    "DatabaseSessionManager",
    "db_manager",
    "get_db",
    
    # 数据访问层
    "TaskRepository",
    "ArticleRepository",
    "TopicRepository",
    "ExecutionLogRepository",
    "AgentThoughtRepository",
    "WorkflowStateRepository"
]