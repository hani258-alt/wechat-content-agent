"""
数据库模型定义
使用SQLAlchemy ORM定义数据库表结构
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

# 创建基类
Base = declarative_base()


class Task(Base):
    """
    任务表
    存储每次文章生成的任务记录
    """
    __tablename__ = "tasks"

    task_id = Column(String, primary_key=True)
    user_goal = Column(Text, nullable=False)
    target_audience = Column(String)
    content_style = Column(String)
    status = Column(String, nullable=False)
    current_agent = Column(String)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime)
    error_message = Column(Text)

    # 关系定义
    articles = relationship("Article", back_populates="task")
    topics = relationship("Topic", back_populates="task")
    execution_logs = relationship("ExecutionLog", back_populates="task")
    workflow_states = relationship("WorkflowState", back_populates="task")


class Article(Base):
    """
    文章表
    存储生成的文章内容
    """
    __tablename__ = "articles"

    article_id = Column(String, primary_key=True)
    task_id = Column(String, ForeignKey("tasks.task_id"), nullable=False)
    selected_topic = Column(Text)
    outline = Column(Text)
    draft_content = Column(Text)
    optimized_title = Column(Text)
    final_content = Column(Text)
    summary = Column(Text)
    cover_text = Column(Text)
    review_result = Column(String)
    review_feedback = Column(Text)
    revision_count = Column(Integer, default=0)
    word_count = Column(Integer)
    quality_score = Column(Float)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)

    # 关系定义
    task = relationship("Task", back_populates="articles")


class Topic(Base):
    """
    选题表
    存储每次生成的选题列表
    """
    __tablename__ = "topics"

    topic_id = Column(String, primary_key=True)
    task_id = Column(String, ForeignKey("tasks.task_id"), nullable=False)
    topic_title = Column(Text, nullable=False)
    recommendation_reason = Column(Text)
    expected_effect = Column(Text)
    is_selected = Column(Boolean, default=False)
    created_at = Column(DateTime, nullable=False)

    # 关系定义
    task = relationship("Task", back_populates="topics")


class ExecutionLog(Base):
    """
    执行日志表
    存储Agent执行过程的详细日志
    """
    __tablename__ = "execution_logs"

    log_id = Column(String, primary_key=True)
    task_id = Column(String, ForeignKey("tasks.task_id"), nullable=False)
    agent_name = Column(String, nullable=False)
    agent_action = Column(String)
    input_data = Column(Text)
    output_data = Column(Text)
    thought_process = Column(Text)
    reasoning_steps = Column(Text)
    status = Column(String, nullable=False)
    error_message = Column(Text)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime)
    duration_ms = Column(Integer)
    token_usage = Column(Integer)

    # 关系定义
    task = relationship("Task", back_populates="execution_logs")
    thoughts = relationship("AgentThought", back_populates="execution_log")


class AgentThought(Base):
    """
    思考链表
    存储每个Agent的详细思考过程
    """
    __tablename__ = "agent_thoughts"

    thought_id = Column(String, primary_key=True)
    log_id = Column(String, ForeignKey("execution_logs.log_id"), nullable=False)
    task_id = Column(String, ForeignKey("tasks.task_id"), nullable=False)
    step_number = Column(Integer, nullable=False)
    thought_type = Column(String)
    thought_content = Column(Text)
    created_at = Column(DateTime, nullable=False)

    # 关系定义
    execution_log = relationship("ExecutionLog", back_populates="thoughts")


class WorkflowState(Base):
    """
    工作流状态表
    存储LangGraph工作流的完整状态快照
    """
    __tablename__ = "workflow_states"

    state_id = Column(String, primary_key=True)
    task_id = Column(String, ForeignKey("tasks.task_id"), nullable=False)
    state_data = Column(Text, nullable=False)
    checkpoint_data = Column(Text)
    created_at = Column(DateTime, nullable=False)

    # 关系定义
    task = relationship("Task", back_populates="workflow_states")


def create_tables(engine):
    """
    创建所有数据表

    Args:
        engine: SQLAlchemy引擎对象
    """
    Base.metadata.create_all(engine)


def drop_tables(engine):
    """
    删除所有数据表

    Args:
        engine: SQLAlchemy引擎对象
    """
    Base.metadata.drop_all(engine)