"""
文章数据访问层
提供对articles表的增删改查操作
"""

from datetime import datetime
from typing import List, Optional
from uuid import uuid4
from sqlalchemy import desc
from sqlalchemy.orm import Session

from backend.database.models import Article


class ArticleRepository:
    """
    文章数据访问层
    """

    def __init__(self, db: Session):
        """
        初始化文章仓库

        Args:
            db: SQLAlchemy会话对象
        """
        self.db = db

    def create_article(self, task_id: str) -> Article:
        """
        创建新文章记录

        Args:
            task_id: 关联的任务ID

        Returns:
            Article: 创建的文章对象
        """
        now = datetime.now()
        article = Article(
            article_id=str(uuid4()),
            task_id=task_id,
            created_at=now,
            updated_at=now,
            revision_count=0
        )
        self.db.add(article)
        self.db.commit()
        self.db.refresh(article)
        return article

    def get_article(self, article_id: str) -> Optional[Article]:
        """
        根据文章ID获取文章

        Args:
            article_id: 文章ID

        Returns:
            Optional[Article]: 文章对象，如果不存在则返回None
        """
        return self.db.query(Article).filter(Article.article_id == article_id).first()

    def get_articles_by_task(self, task_id: str) -> List[Article]:
        """
        获取任务关联的所有文章

        Args:
            task_id: 任务ID

        Returns:
            List[Article]: 文章列表
        """
        return self.db.query(Article).filter(Article.task_id == task_id).all()

    def update_article_outline(self, article_id: str, outline: str) -> Optional[Article]:
        """
        更新文章大纲

        Args:
            article_id: 文章ID
            outline: 大纲内容

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.outline = outline
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def update_article_topic(self, article_id: str, topic: str) -> Optional[Article]:
        """
        更新文章选题

        Args:
            article_id: 文章ID
            topic: 选题内容

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.selected_topic = topic
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def update_draft_content(self, article_id: str, content: str) -> Optional[Article]:
        """
        更新文章初稿

        Args:
            article_id: 文章ID
            content: 初稿内容

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.draft_content = content
            article.word_count = len(content) if content else 0
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def update_title(self, article_id: str, title: str) -> Optional[Article]:
        """
        更新优化后的标题

        Args:
            article_id: 文章ID
            title: 优化后的标题

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.optimized_title = title
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def update_final_content(self, article_id: str, content: str) -> Optional[Article]:
        """
        更新最终文章内容

        Args:
            article_id: 文章ID
            content: 最终内容

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.final_content = content
            article.word_count = len(content) if content else 0
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def update_summary(self, article_id: str, summary: str) -> Optional[Article]:
        """
        更新文章摘要

        Args:
            article_id: 文章ID
            summary: 摘要内容

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.summary = summary
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def update_cover_text(self, article_id: str, cover_text: str) -> Optional[Article]:
        """
        更新封面文案

        Args:
            article_id: 文章ID
            cover_text: 封面文案

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.cover_text = cover_text
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def update_review_result(
        self,
        article_id: str,
        result: str,
        feedback: str = ""
    ) -> Optional[Article]:
        """
        更新审核结果

        Args:
            article_id: 文章ID
            result: 审核结果（通过/不通过）
            feedback: 审核反馈

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.review_result = result
            article.review_feedback = feedback
            if result == "不通过":
                article.revision_count += 1
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def update_quality_score(self, article_id: str, score: float) -> Optional[Article]:
        """
        更新质量评分

        Args:
            article_id: 文章ID
            score: 质量评分

        Returns:
            Optional[Article]: 更新后的文章对象，如果不存在则返回None
        """
        article = self.get_article(article_id)
        if article:
            article.quality_score = score
            article.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(article)
        return article

    def get_all_articles(self, limit: int = 100) -> List[Article]:
        """
        获取所有文章，按创建时间降序排列

        Args:
            limit: 返回数量限制

        Returns:
            List[Article]: 文章列表
        """
        return self.db.query(Article).order_by(desc(Article.created_at)).limit(limit).all()

    def get_completed_articles(self, limit: int = 100) -> List[Article]:
        """
        获取已完成的文章

        Args:
            limit: 返回数量限制

        Returns:
            List[Article]: 已完成的文章列表
        """
        return self.db.query(Article)\
            .filter(Article.review_result == "通过")\
            .order_by(desc(Article.created_at))\
            .limit(limit)\
            .all()

    def delete_article(self, article_id: str) -> bool:
        """
        删除文章

        Args:
            article_id: 文章ID

        Returns:
            bool: 是否删除成功
        """
        article = self.get_article(article_id)
        if article:
            self.db.delete(article)
            self.db.commit()
            return True
        return False

    def count_articles(self) -> int:
        """
        统计文章总数

        Returns:
            int: 文章数量
        """
        return self.db.query(Article).count()