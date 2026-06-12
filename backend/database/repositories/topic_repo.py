"""
选题数据访问层
提供对topics表的增删改查操作
"""

from datetime import datetime
from typing import List, Optional
from uuid import uuid4
from sqlalchemy.orm import Session

from backend.database.models import Topic


class TopicRepository:
    """
    选题数据访问层
    """

    def __init__(self, db: Session):
        """
        初始化选题仓库

        Args:
            db: SQLAlchemy会话对象
        """
        self.db = db

    def create_topic(
        self,
        task_id: str,
        topic_title: str,
        recommendation_reason: str = "",
        expected_effect: str = "",
        is_selected: bool = False
    ) -> Topic:
        """
        创建选题记录

        Args:
            task_id: 任务ID
            topic_title: 选题标题
            recommendation_reason: 推荐理由
            expected_effect: 预期效果
            is_selected: 是否被选中

        Returns:
            Topic: 创建的选题对象
        """
        topic = Topic(
            topic_id=str(uuid4()),
            task_id=task_id,
            topic_title=topic_title,
            recommendation_reason=recommendation_reason,
            expected_effect=expected_effect,
            is_selected=is_selected,
            created_at=datetime.now()
        )
        self.db.add(topic)
        self.db.commit()
        self.db.refresh(topic)
        return topic

    def get_topic(self, topic_id: str) -> Optional[Topic]:
        """
        根据选题ID获取选题

        Args:
            topic_id: 选题ID

        Returns:
            Optional[Topic]: 选题对象，如果不存在则返回None
        """
        return self.db.query(Topic).filter(Topic.topic_id == topic_id).first()

    def get_topics_by_task(self, task_id: str) -> List[Topic]:
        """
        获取任务关联的所有选题

        Args:
            task_id: 任务ID

        Returns:
            List[Topic]: 选题列表
        """
        return self.db.query(Topic)\
            .filter(Topic.task_id == task_id)\
            .order_by(Topic.created_at)\
            .all()

    def select_topic(self, topic_id: str) -> Optional[Topic]:
        """
        选择选题

        Args:
            topic_id: 选题ID

        Returns:
            Optional[Topic]: 更新后的选题对象
        """
        # 先取消该任务下所有选题的选中状态
        topics = self.db.query(Topic).filter(Topic.task_id == self.get_topic(topic_id).task_id).all()
        for topic in topics:
            topic.is_selected = False

        # 然后选中指定选题
        topic = self.get_topic(topic_id)
        if topic:
            topic.is_selected = True
            self.db.commit()
            self.db.refresh(topic)
        return topic

    def delete_topic(self, topic_id: str) -> bool:
        """
        删除选题

        Args:
            topic_id: 选题ID

        Returns:
            bool: 是否删除成功
        """
        topic = self.get_topic(topic_id)
        if topic:
            self.db.delete(topic)
            self.db.commit()
            return True
        return False

    def delete_topics_by_task(self, task_id: str) -> int:
        """
        删除任务关联的所有选题

        Args:
            task_id: 任务ID

        Returns:
            int: 删除的记录数量
        """
        count = self.db.query(Topic)\
            .filter(Topic.task_id == task_id)\
            .delete()
        self.db.commit()
        return count

    def get_selected_topic(self, task_id: str) -> Optional[Topic]:
        """
        获取任务的选中选题

        Args:
            task_id: 任务ID

        Returns:
            Optional[Topic]: 选中的选题，如果没有选中则返回None
        """
        return self.db.query(Topic)\
            .filter(Topic.task_id == task_id)\
            .filter(Topic.is_selected == True)\
            .first()