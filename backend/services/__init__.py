"""
服务模块
提供业务逻辑层封装

导出:
    - ArticleService: 文章业务服务
    - ArticleHistoryRepository: 文章历史数据访问层
"""

# 导出服务
from backend.services.article_service import (
    ArticleService,
    ArticleHistoryRepository
)

__all__ = [
    "ArticleService",
    "ArticleHistoryRepository"
]