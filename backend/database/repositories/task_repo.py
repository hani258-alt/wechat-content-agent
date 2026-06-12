"""
任务数据访问层
提供对tasks表的增删改查操作
"""

from datetime import datetime
from typing import List, Optional
from uuid import uuid4
from sqlalchemy import desc
from sqlalchemy.orm import Session

from backend.database.models import Task


class TaskRepository:
    """
    任务数据访问层
    """

    def __init__(self, db: Session):
        """
        初始化任务仓库

        Args:
            db: SQLAlchemy会话对象
        """
        self.db = db

    def create_task(
        self,
        user_goal: str,
        target_audience: Optional[str] = None,
        content_style: Optional[str] = None
    ) -> Task:
        """
        创建新任务

        Args:
            user_goal: 用户运营目标
            target_audience: 目标受众
            content_style: 内容风格

        Returns:
            Task: 创建的任务对象
        """
        now = datetime.now()
        task = Task(
            task_id=str(uuid4()),
            user_goal=user_goal,
            target_audience=target_audience,
            content_style=content_style,
            status="pending",
            current_agent="",
            created_at=now,
            updated_at=now
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_task(self, task_id: str) -> Optional[Task]:
        """
        根据任务ID获取任务

        Args:
            task_id: 任务ID

        Returns:
            Optional[Task]: 任务对象，如果不存在则返回None
        """
        return self.db.query(Task).filter(Task.task_id == task_id).first()

    def update_task_status(self, task_id: str, status: str) -> Optional[Task]:
        """
        更新任务状态

        Args:
            task_id: 任务ID
            status: 新状态

        Returns:
            Optional[Task]: 更新后的任务对象，如果不存在则返回None
        """
        task = self.get_task(task_id)
        if task:
            task.status = status
            task.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(task)
        return task

    def update_task_agent(self, task_id: str, agent_name: str) -> Optional[Task]:
        """
        更新当前执行的Agent

        Args:
            task_id: 任务ID
            agent_name: Agent名称

        Returns:
            Optional[Task]: 更新后的任务对象，如果不存在则返回None
        """
        task = self.get_task(task_id)
        if task:
            task.current_agent = agent_name
            task.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(task)
        return task

    def complete_task(self, task_id: str) -> Optional[Task]:
        """
        完成任务

        Args:
            task_id: 任务ID

        Returns:
            Optional[Task]: 更新后的任务对象，如果不存在则返回None
        """
        task = self.get_task(task_id)
        if task:
            task.status = "completed"
            task.completed_at = datetime.now()
            task.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(task)
        return task

    def fail_task(self, task_id: str, error_message: str) -> Optional[Task]:
        """
        标记任务失败

        Args:
            task_id: 任务ID
            error_message: 错误信息

        Returns:
            Optional[Task]: 更新后的任务对象，如果不存在则返回None
        """
        task = self.get_task(task_id)
        if task:
            task.status = "failed"
            task.error_message = error_message
            task.completed_at = datetime.now()
            task.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(task)
        return task

    def get_tasks_by_status(self, status: str) -> List[Task]:
        """
        根据状态获取任务列表

        Args:
            status: 任务状态

        Returns:
            List[Task]: 任务列表
        """
        return self.db.query(Task).filter(Task.status == status).all()

    def get_all_tasks(self, limit: int = 100) -> List[Task]:
        """
        获取所有任务，按创建时间降序排列

        Args:
            limit: 返回数量限制

        Returns:
            List[Task]: 任务列表
        """
        return self.db.query(Task).order_by(desc(Task.created_at)).limit(limit).all()

    def delete_task(self, task_id: str) -> bool:
        """
        删除任务

        Args:
            task_id: 任务ID

        Returns:
            bool: 是否删除成功
        """
        task = self.get_task(task_id)
        if task:
            self.db.delete(task)
            self.db.commit()
            return True
        return False

    def count_tasks_by_status(self, status: str) -> int:
        """
        统计指定状态的任务数量

        Args:
            status: 任务状态

        Returns:
            int: 任务数量
        """
        return self.db.query(Task).filter(Task.status == status).count()

    def get_running_tasks(self) -> List[Task]:
        """
        获取正在运行的任务

        Returns:
            List[Task]: 正在运行的任务列表
        """
        return self.db.query(Task).filter(Task.status == "running").all()