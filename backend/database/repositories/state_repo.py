"""
工作流状态数据访问层
提供对workflow_states表的增删改查操作
"""

from datetime import datetime
from typing import List, Optional
from uuid import uuid4
from sqlalchemy import desc
from sqlalchemy.orm import Session

from backend.database.models import WorkflowState


class WorkflowStateRepository:
    """
    工作流状态数据访问层
    """

    def __init__(self, db: Session):
        """
        初始化工作流状态仓库

        Args:
            db: SQLAlchemy会话对象
        """
        self.db = db

    def create_state(self, task_id: str, state_data: str, checkpoint_data: str = "") -> WorkflowState:
        """
        创建工作流状态记录

        Args:
            task_id: 任务ID
            state_data: 状态数据（JSON格式）
            checkpoint_data: 检查点数据

        Returns:
            WorkflowState: 创建的状态对象
        """
        state = WorkflowState(
            state_id=str(uuid4()),
            task_id=task_id,
            state_data=state_data,
            checkpoint_data=checkpoint_data,
            created_at=datetime.now()
        )
        self.db.add(state)
        self.db.commit()
        self.db.refresh(state)
        return state

    def get_state(self, state_id: str) -> Optional[WorkflowState]:
        """
        根据状态ID获取状态

        Args:
            state_id: 状态ID

        Returns:
            Optional[WorkflowState]: 状态对象，如果不存在则返回None
        """
        return self.db.query(WorkflowState).filter(WorkflowState.state_id == state_id).first()

    def get_latest_state(self, task_id: str) -> Optional[WorkflowState]:
        """
        获取任务的最新状态

        Args:
            task_id: 任务ID

        Returns:
            Optional[WorkflowState]: 最新的状态对象，如果不存在则返回None
        """
        return self.db.query(WorkflowState)\
            .filter(WorkflowState.task_id == task_id)\
            .order_by(desc(WorkflowState.created_at))\
            .first()

    def get_states_by_task(self, task_id: str) -> List[WorkflowState]:
        """
        获取任务的所有状态记录

        Args:
            task_id: 任务ID

        Returns:
            List[WorkflowState]: 状态记录列表
        """
        return self.db.query(WorkflowState)\
            .filter(WorkflowState.task_id == task_id)\
            .order_by(WorkflowState.created_at)\
            .all()

    def delete_state(self, state_id: str) -> bool:
        """
        删除状态记录

        Args:
            state_id: 状态ID

        Returns:
            bool: 是否删除成功
        """
        state = self.get_state(state_id)
        if state:
            self.db.delete(state)
            self.db.commit()
            return True
        return False

    def delete_states_by_task(self, task_id: str) -> int:
        """
        删除任务的所有状态记录

        Args:
            task_id: 任务ID

        Returns:
            int: 删除的记录数量
        """
        count = self.db.query(WorkflowState)\
            .filter(WorkflowState.task_id == task_id)\
            .delete()
        self.db.commit()
        return count