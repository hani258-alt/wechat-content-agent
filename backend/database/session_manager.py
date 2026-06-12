"""
数据库会话管理工具
提供SQLAlchemy会话的创建和管理
"""

from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from backend.config import get_database_url


class DatabaseSessionManager:
    """
    数据库会话管理器
    负责创建和管理SQLAlchemy会话
    """

    def __init__(self, database_url: str = None):
        """
        初始化数据库会话管理器

        Args:
            database_url: 数据库连接URL，如果未提供则使用默认配置
        """
        if database_url is None:
            database_url = get_database_url()

        # 创建SQLAlchemy引擎
        self.engine = create_engine(
            database_url,
            connect_args={"check_same_thread": False}  # SQLite特定配置
        )

        # 创建会话工厂
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )

    def get_session(self) -> Session:
        """
        获取数据库会话

        Returns:
            Session: SQLAlchemy会话对象
        """
        return self.SessionLocal()

    @contextmanager
    def session_scope(self):
        """
        上下文管理器：提供一个事务范围的会话

        Usage:
            with db_manager.session_scope() as session:
                # 使用session进行数据库操作
                session.query(...)
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def init_database(self):
        """
        初始化数据库
        创建所有数据表
        """
        from backend.database.models import create_tables
        create_tables(self.engine)

    def drop_database(self):
        """
        删除数据库
        删除所有数据表
        """
        from backend.database.models import drop_tables
        drop_tables(self.engine)


# 创建全局数据库会话管理器实例
db_manager = DatabaseSessionManager()


def get_session():
    """
    获取数据库会话的上下文管理器
    用于普通的数据库操作

    Usage:
        with get_session() as session:
            session.query(...)
    """
    return db_manager.session_scope()


def get_db():
    """
    获取数据库会话的依赖函数
    用于FastAPI的依赖注入

    Usage:
        @app.get("/")
        def read_items(db: Session = Depends(get_db)):
            ...
    """
    db = db_manager.get_session()
    try:
        yield db
    finally:
        db.close()