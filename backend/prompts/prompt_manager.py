"""
Prompt模板管理模块
提供提示词模板的存储、加载和渲染功能
"""

from typing import Dict, Any, Optional
from jinja2 import Environment, BaseLoader, Template


class PromptTemplate:
    """
    Prompt模板类
    封装单个提示词模板的定义和渲染
    """

    def __init__(self, name: str, template: str, description: str = ""):
        """
        初始化Prompt模板

        Args:
            name: 模板名称
            template: 模板内容（支持Jinja2语法）
            description: 模板描述
        """
        self.name = name
        self.template = template
        self.description = description
        self.jinja_template = Template(template)

    def render(self, **kwargs) -> str:
        """
        渲染模板

        Args:
            **kwargs: 模板变量

        Returns:
            str: 渲染后的提示词
        """
        try:
            return self.jinja_template.render(**kwargs)
        except Exception as e:
            raise ValueError(f"模板渲染失败: {str(e)}")

    def __str__(self) -> str:
        return f"PromptTemplate(name={self.name})"


class PromptManager:
    """
    Prompt模板管理器
    负责管理所有Agent的提示词模板
    """

    def __init__(self):
        """初始化模板管理器"""
        self.templates: Dict[str, PromptTemplate] = {}

    def register_template(self, template: PromptTemplate):
        """
        注册模板

        Args:
            template: PromptTemplate对象
        """
        self.templates[template.name] = template

    def get_template(self, name: str) -> Optional[PromptTemplate]:
        """
        获取模板

        Args:
            name: 模板名称

        Returns:
            Optional[PromptTemplate]: 模板对象，如果不存在则返回None
        """
        return self.templates.get(name)

    def render_template(self, name: str, **kwargs) -> str:
        """
        渲染指定模板

        Args:
            name: 模板名称
            **kwargs: 模板变量

        Returns:
            str: 渲染后的提示词
        """
        template = self.get_template(name)
        if not template:
            raise ValueError(f"模板 {name} 不存在")
        return template.render(**kwargs)

    def list_templates(self) -> list:
        """
        获取所有模板名称列表

        Returns:
            list: 模板名称列表
        """
        return list(self.templates.keys())

    def clear_templates(self):
        """清空所有模板"""
        self.templates.clear()


# 创建全局Prompt管理器实例
prompt_manager = PromptManager()


def register_templates():
    """
    注册所有Agent的提示词模板
    这个函数应该在应用启动时调用
    """
    from backend.prompts import topic_prompts, outline_prompts
    from backend.prompts import writer_prompts, title_prompts, review_prompts

    # 注册选题生成模板
    for template in topic_prompts.TEMPLATES:
        prompt_manager.register_template(template)

    # 注册大纲规划模板
    for template in outline_prompts.TEMPLATES:
        prompt_manager.register_template(template)

    # 注册文章写作模板
    for template in writer_prompts.TEMPLATES:
        prompt_manager.register_template(template)

    # 注册标题优化模板
    for template in title_prompts.TEMPLATES:
        prompt_manager.register_template(template)

    # 注册内容审核模板
    for template in review_prompts.TEMPLATES:
        prompt_manager.register_template(template)