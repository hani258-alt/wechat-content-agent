"""
文章历史服务
提供文章历史的增删改查、搜索、导出等功能
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger

from backend.database.models import Article, Task, ExecutionLog
from backend.database.session_manager import get_session
from backend.workflow.state import WorkflowState


class ArticleHistoryRepository:
    """
    文章历史数据访问层
    负责文章的CRUD操作
    """
    
    def save(self, article_data: Dict[str, Any]) -> int:
        """
        保存文章到数据库
        
        Args:
            article_data: 文章数据字典
            
        Returns:
            int: 文章ID
        """
        from uuid import uuid4
        from datetime import datetime
        
        now = datetime.now()
        
        with get_session() as session:
            article = Article(
                article_id=str(uuid4()),
                task_id=article_data.get("task_id"),
                optimized_title=article_data.get("title", "") or article_data.get("optimized_title", ""),
                summary=article_data.get("summary", ""),
                final_content=article_data.get("content", "") or article_data.get("final_content", ""),
                cover_text=article_data.get("cover_text", ""),
                review_result=article_data.get("review_result", ""),
                quality_score=article_data.get("quality_score", 0.0),
                created_at=now,
                updated_at=now,
                revision_count=0
            )
            
            session.add(article)
            session.commit()
            session.refresh(article)
            
            logger.info(f"文章已保存，ID: {article.article_id}")
            return article.article_id
    
    def get_by_id(self, article_id: str) -> Optional[Dict[str, Any]]:
        """
        根据ID获取文章
        
        Args:
            article_id: 文章ID
            
        Returns:
            Optional[Dict[str, Any]]: 文章数据字典，不存在则返回None
        """
        with get_session() as session:
            article = session.query(Article).filter(Article.article_id == article_id).first()
            
            if article:
                return self._to_dict(article)
            return None
    
    def get_by_task_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        根据任务ID获取文章
        
        Args:
            task_id: 任务ID
            
        Returns:
            Optional[Dict[str, Any]]: 文章数据字典
        """
        with get_session() as session:
            article = session.query(Article).filter(Article.task_id == task_id).first()
            
            if article:
                return self._to_dict(article)
            return None
    
    def list_all(
        self,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None,
        content_style: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取文章列表
        
        Args:
            skip: 跳过的记录数
            limit: 返回的记录数
            status: 状态筛选
            content_style: 内容风格筛选
            
        Returns:
            List[Dict[str, Any]]: 文章列表
        """
        with get_session() as session:
            query = session.query(Article)
            
            # 按创建时间降序排列
            articles = query.order_by(Article.created_at.desc()).offset(skip).limit(limit).all()
            
            return [self._to_dict(article) for article in articles]
    
    def count(self, status: Optional[str] = None) -> int:
        """
        统计文章数量
        
        Args:
            status: 状态筛选
            
        Returns:
            int: 文章数量
        """
        with get_session() as session:
            query = session.query(Article)
            
            return query.count()
    
    def search(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        搜索文章
        
        Args:
            keyword: 搜索关键词
            limit: 返回的记录数
            
        Returns:
            List[Dict[str, Any]]: 匹配的文章列表
        """
        with get_session() as session:
            keyword_pattern = f"%{keyword}%"
            
            articles = session.query(Article).filter(
                (Article.optimized_title.like(keyword_pattern)) |
                (Article.summary.like(keyword_pattern)) |
                (Article.final_content.like(keyword_pattern))
            ).order_by(Article.created_at.desc()).limit(limit).all()
            
            return [self._to_dict(article) for article in articles]
    
    def delete(self, article_id: str) -> bool:
        """
        删除文章
        
        Args:
            article_id: 文章ID
            
        Returns:
            bool: 是否删除成功
        """
        with get_session() as session:
            article = session.query(Article).filter(Article.article_id == article_id).first()
            
            if article:
                session.delete(article)
                session.commit()
                logger.info(f"文章已删除，ID: {article_id}")
                return True
            return False
    
    def update(self, article_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        更新文章
        
        Args:
            article_id: 文章ID
            update_data: 更新数据
            
        Returns:
            Optional[Dict[str, Any]]: 更新后的文章数据
        """
        with get_session() as session:
            article = session.query(Article).filter(Article.article_id == article_id).first()
            
            if not article:
                return None
            
            # 更新字段
            for key, value in update_data.items():
                if hasattr(article, key):
                    setattr(article, key, value)
            
            article.updated_at = datetime.now()
            session.commit()
            session.refresh(article)
            
            logger.info(f"文章已更新，ID: {article_id}")
            return self._to_dict(article)
    
    def _to_dict(self, article: Article) -> Dict[str, Any]:
        """
        将Article对象转换为字典
        
        Args:
            article: Article对象
            
        Returns:
            Dict[str, Any]: 字典数据
        """
        task = article.task if article.task_id else None
        return {
            "id": article.article_id,
            "task_id": article.task_id,
            "title": article.optimized_title,
            "summary": article.summary,
            "content": article.final_content,
            "cover_text": article.cover_text,
            "review_result": article.review_result,
            "quality_score": article.quality_score,
            "status": task.status if task else "completed",
            "user_goal": task.user_goal if task else "",
            "target_audience": task.target_audience if task else "",
            "content_style": task.content_style if task else "",
            "created_at": article.created_at.isoformat() if article.created_at else None,
            "updated_at": article.updated_at.isoformat() if article.updated_at else None
        }


class ArticleService:
    """
    文章业务逻辑服务
    提供文章的高级业务功能
    """
    
    def __init__(self):
        self.repository = ArticleHistoryRepository()
    
    def create_article_from_state(self, state: WorkflowState) -> int:
        """
        从工作流状态创建文章
        
        Args:
            state: 工作流状态
            
        Returns:
            int: 文章ID
        """
        # 只提取 Article 模型需要的字段
        article_data = {
            "task_id": state.get("task_id"),
            "title": state.get("optimized_title", ""),
            "summary": state.get("summary", ""),
            "content": state.get("final_content", ""),
            "cover_text": state.get("cover_text", ""),
            "user_goal": state.get("user_goal", ""),
            "target_audience": state.get("target_audience", ""),
            "content_style": state.get("content_style", ""),
            "review_result": state.get("review_result", ""),
            "quality_score": state.get("quality_score", 0.0),
            "status": state.get("status", "completed")
        }
        
        return self.repository.save(article_data)
    
    def get_article(self, article_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单个文章
        
        Args:
            article_id: 文章ID
            
        Returns:
            Optional[Dict[str, Any]]: 文章数据
        """
        return self.repository.get_by_id(article_id)
    
    def get_articles(
        self,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None,
        content_style: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        分页获取文章
        
        Args:
            page: 页码
            page_size: 每页数量
            status: 状态筛选
            content_style: 内容风格筛选
            
        Returns:
            Dict[str, Any]: 包含文章列表和分页信息的字典
        """
        skip = (page - 1) * page_size
        articles = self.repository.list_all(skip, page_size, status, content_style)
        total = self.repository.count(status)
        
        return {
            "articles": articles,
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    
    def search_articles(self, keyword: str) -> List[Dict[str, Any]]:
        """
        搜索文章
        
        Args:
            keyword: 搜索关键词
            
        Returns:
            List[Dict[str, Any]]: 匹配的文章列表
        """
        if not keyword or len(keyword) < 2:
            return []
        return self.repository.search(keyword, limit=50)
    
    def delete_article(self, article_id: int) -> bool:
        """
        删除文章
        
        Args:
            article_id: 文章ID
            
        Returns:
            bool: 是否删除成功
        """
        return self.repository.delete(article_id)
    
    def export_article_markdown(self, article_id: int) -> str:
        """
        导出文章为Markdown格式
        
        Args:
            article_id: 文章ID
            
        Returns:
            str: Markdown格式的文章内容
        """
        article = self.repository.get_by_id(article_id)
        
        if not article:
            return ""
        
        md_content = f"""# {article['title']}

## 摘要
{article['summary']}

## 封面/首图文案
{article['cover_text']}

---

## 正文
{article['content']}

---

**元信息**
- 运营目标：{article['user_goal']}
- 目标受众：{article['target_audience']}
- 发布渠道：{article.get('content_channel', '微信公众号')}
- 内容风格：{article['content_style']}
- 审核结果：{article['review_result']}
- 质量评分：{article['quality_score']}/10
- 创建时间：{article['created_at']}
"""
        
        return md_content
    
    def export_article_text(self, article_id: int) -> str:
        """
        导出文章为纯文本格式
        
        Args:
            article_id: 文章ID
            
        Returns:
            str: 纯文本格式的文章内容
        """
        article = self.repository.get_by_id(article_id)
        
        if not article:
            return ""
        
        text_content = f"""{article['title']}

{'=' * 50}

摘要：{article['summary']}

封面/首图文案：{article['cover_text']}

正文：
{article['content']}

{'=' * 50}
运营目标：{article['user_goal']}
目标受众：{article['target_audience']}
发布渠道：{article.get('content_channel', '微信公众号')}
内容风格：{article['content_style']}
审核结果：{article['review_result']}
质量评分：{article['quality_score']}/10
创建时间：{article['created_at']}
"""
        
        return text_content
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计数据
        
        Returns:
            Dict[str, Any]: 统计数据
        """
        total = self.repository.count()
        completed = self.repository.count("completed")
        failed = self.repository.count("failed")
        
        # 统计各风格文章数量
        styles = ["轻松活泼", "专业深度", "故事叙述", "干货教程"]
        style_counts = {}
        
        for style in styles:
            count = self.repository.count()
            articles = self.repository.list_all(limit=1000, content_style=style)
            style_counts[style] = len(articles)
        
        return {
            "total": total,
            "completed": completed,
            "failed": failed,
            "style_distribution": style_counts
        }