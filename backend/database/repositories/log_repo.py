"""
日志数据访问层
提供对execution_logs和agent_thoughts表的增删改查操作
"""

from datetime import datetime
from typing import List, Optional
from uuid import uuid4
from sqlalchemy import desc
from sqlalchemy.orm import Session

from backend.database.models import ExecutionLog, AgentThought


class ExecutionLogRepository:
    """
    执行日志数据访问层
    """

    def __init__(self, db: Session):
        """
        初始化日志仓库

        Args:
            db: SQLAlchemy会话对象
        """
        self.db = db

    def create_log(
        self,
        task_id: str,
        agent_name: str,
        agent_action: str = "",
        input_data: str = ""
    ) -> ExecutionLog:
        """
        创建新的执行日志

        Args:
            task_id: 任务ID
            agent_name: Agent名称
            agent_action: Agent动作
            input_data: 输入数据

        Returns:
            ExecutionLog: 创建的日志对象
        """
        now = datetime.now()
        log = ExecutionLog(
            log_id=str(uuid4()),
            task_id=task_id,
            agent_name=agent_name,
            agent_action=agent_action,
            input_data=input_data,
            status="running",
            start_time=now
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_log(self, log_id: str) -> Optional[ExecutionLog]:
        """
        根据日志ID获取日志

        Args:
            log_id: 日志ID

        Returns:
            Optional[ExecutionLog]: 日志对象，如果不存在则返回None
        """
        return self.db.query(ExecutionLog).filter(ExecutionLog.log_id == log_id).first()

    def complete_log(
        self,
        log_id: str,
        output_data: str = "",
        thought_process: str = "",
        reasoning_steps: str = "",
        token_usage: int = 0
    ) -> Optional[ExecutionLog]:
        """
        完成日志记录

        Args:
            log_id: 日志ID
            output_data: 输出数据
            thought_process: 思考过程
            reasoning_steps: 推理步骤
            token_usage: Token使用量

        Returns:
            Optional[ExecutionLog]: 更新后的日志对象
        """
        log = self.get_log(log_id)
        if log:
            log.status = "success"
            log.output_data = output_data
            log.thought_process = thought_process
            log.reasoning_steps = reasoning_steps
            log.token_usage = token_usage
            log.end_time = datetime.now()
            log.duration_ms = int((log.end_time - log.start_time).total_seconds() * 1000)
            self.db.commit()
            self.db.refresh(log)
        return log

    def fail_log(self, log_id: str, error_message: str) -> Optional[ExecutionLog]:
        """
        标记日志失败

        Args:
            log_id: 日志ID
            error_message: 错误信息

        Returns:
            Optional[ExecutionLog]: 更新后的日志对象
        """
        log = self.get_log(log_id)
        if log:
            log.status = "failed"
            log.error_message = error_message
            log.end_time = datetime.now()
            log.duration_ms = int((log.end_time - log.start_time).total_seconds() * 1000)
            self.db.commit()
            self.db.refresh(log)
        return log

    def get_logs_by_task(self, task_id: str) -> List[ExecutionLog]:
        """
        获取任务的所有日志

        Args:
            task_id: 任务ID

        Returns:
            List[ExecutionLog]: 日志列表
        """
        return self.db.query(ExecutionLog)\
            .filter(ExecutionLog.task_id == task_id)\
            .order_by(ExecutionLog.start_time)\
            .all()

    def get_logs_by_agent(self, agent_name: str, limit: int = 100) -> List[ExecutionLog]:
        """
        获取指定Agent的日志

        Args:
            agent_name: Agent名称
            limit: 返回数量限制

        Returns:
            List[ExecutionLog]: 日志列表
        """
        return self.db.query(ExecutionLog)\
            .filter(ExecutionLog.agent_name == agent_name)\
            .order_by(desc(ExecutionLog.start_time))\
            .limit(limit)\
            .all()

    def delete_log(self, log_id: str) -> bool:
        """
        删除日志

        Args:
            log_id: 日志ID

        Returns:
            bool: 是否删除成功
        """
        log = self.get_log(log_id)
        if log:
            self.db.delete(log)
            self.db.commit()
            return True
        return False


class AgentThoughtRepository:
    """
    思考链数据访问层
    """

    def __init__(self, db: Session):
        """
        初始化思考链仓库

        Args:
            db: SQLAlchemy会话对象
        """
        self.db = db

    def create_thought(
        self,
        log_id: str,
        task_id: str,
        step_number: int,
        thought_type: str = "",
        thought_content: str = ""
    ) -> AgentThought:
        """
        创建思考记录

        Args:
            log_id: 关联的日志ID
            task_id: 任务ID
            step_number: 步骤编号
            thought_type: 思考类型
            thought_content: 思考内容

        Returns:
            AgentThought: 创建的思考对象
        """
        thought = AgentThought(
            thought_id=str(uuid4()),
            log_id=log_id,
            task_id=task_id,
            step_number=step_number,
            thought_type=thought_type,
            thought_content=thought_content,
            created_at=datetime.now()
        )
        self.db.add(thought)
        self.db.commit()
        self.db.refresh(thought)
        return thought

    def get_thoughts_by_log(self, log_id: str) -> List[AgentThought]:
        """
        获取日志关联的所有思考记录

        Args:
            log_id: 日志ID

        Returns:
            List[AgentThought]: 思考记录列表
        """
        return self.db.query(AgentThought)\
            .filter(AgentThought.log_id == log_id)\
            .order_by(AgentThought.step_number)\
            .all()

    def get_thoughts_by_task(self, task_id: str) -> List[AgentThought]:
        """
        获取任务关联的所有思考记录

        Args:
            task_id: 任务ID

        Returns:
            List[AgentThought]: 思考记录列表
        """
        return self.db.query(AgentThought)\
            .filter(AgentThought.task_id == task_id)\
            .order_by(AgentThought.created_at)\
            .all()

    def delete_thoughts_by_log(self, log_id: str) -> int:
        """
        删除日志关联的所有思考记录

        Args:
            log_id: 日志ID

        Returns:
            int: 删除的记录数量
        """
        count = self.db.query(AgentThought)\
            .filter(AgentThought.log_id == log_id)\
            .delete()
        self.db.commit()
        return count