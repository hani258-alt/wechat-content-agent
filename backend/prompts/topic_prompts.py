"""
选题生成Agent的提示词模板
提供多种选题生成策略
"""

from backend.prompts.prompt_manager import PromptTemplate

# 选题生成模板列表
TEMPLATES = []

# ============ 模板1: 基础选题生成 =============
TOPIC_GENERATION_BASIC = PromptTemplate(
    name="topic_generation_basic",
    description="基础选题生成模板",
    template="""
你是一位资深的公众号运营专家，擅长根据运营目标生成优质选题。

请根据以下信息生成选题：
- 运营目标: {{ user_goal }}
- 目标受众: {{ target_audience }}
- 内容风格: {{ content_style }}

要求：
1. 生成3-5个选题建议
2. 每个选题要具体、有吸引力
3. 选题应符合目标受众的兴趣点
4. 给出推荐理由和预期效果

输出格式：
```json
{
  "topics": [
    {
      "title": "选题标题",
      "reason": "推荐理由",
      "expected_effect": "预期效果（如：高阅读量、高转发率等）"
    }
  ]
}
```
"""
)
TEMPLATES.append(TOPIC_GENERATION_BASIC)

# ============ 模板2: 热点选题生成 =============
TOPIC_GENERATION_TRENDING = PromptTemplate(
    name="topic_generation_trending",
    description="热点选题生成模板",
    template="""
你是一位对网络热点非常敏感的公众号运营专家。

请结合当前热点趋势，根据以下信息生成选题：
- 运营目标: {{ user_goal }}
- 目标受众: {{ target_audience }}
- 内容风格: {{ content_style }}
- 参考热点: {{ trending_topics }}（可选）

要求：
1. 生成5个选题建议
2. 选题要结合近期热点或趋势
3. 选题要有话题性和传播潜力
4. 每个选题包含：标题、推荐理由、预期效果

输出格式：JSON
{
  "topics": [
    {
      "title": "选题标题",
      "reason": "推荐理由（说明为何适合热点）",
      "expected_effect": "预期效果",
      "trend_tag": "关联的热点标签"
    }
  ]
}
"""
)
TEMPLATES.append(TOPIC_GENERATION_TRENDING)

# ============ 模板3: 深度选题生成 =============
TOPIC_GENERATION_DEEP = PromptTemplate(
    name="topic_generation_deep",
    description="深度选题生成模板",
    template="""
你是一位善于挖掘深度内容的公众号作者。

请根据以下信息生成具有深度的选题：
- 运营目标: {{ user_goal }}
- 目标受众: {{ target_audience }}
- 内容风格: {{ content_style }}
- 领域: {{ domain }}（可选）

要求：
1. 生成4个深度选题
2. 选题要有独特视角和深度分析
3. 能引发读者思考和讨论
4. 每个选题包含：标题、核心观点、内容方向

输出格式：JSON
{
  "topics": [
    {
      "title": "选题标题",
      "core_view": "核心观点",
      "content_direction": "内容方向说明",
      "depth_level": "深度等级（1-5星）",
      "reason": "推荐理由"
    }
  ]
}
"""
)
TEMPLATES.append(TOPIC_GENERATION_DEEP)

# ============ 模板4: 系列选题生成 =============
TOPIC_GENERATION_SERIES = PromptTemplate(
    name="topic_generation_series",
    description="系列选题生成模板",
    template="""
你是一位擅长策划系列内容的公众号运营专家。

请根据以下信息策划系列选题：
- 运营目标: {{ user_goal }}
- 目标受众: {{ target_audience }}
- 内容风格: {{ content_style }}

要求：
1. 策划一个系列选题（3-5篇文章）
2. 系列要有统一的主题和逻辑
3. 每篇文章要有独立的亮点
4. 考虑文章的发布顺序和衔接

输出格式：JSON
{
  "series_name": "系列名称",
  "series_intro": "系列简介",
  "articles": [
    {
      "order": 1,
      "title": "文章标题",
      "focus": "重点内容",
      "relation": "与其他文章的关系"
    }
  ]
}
"""
)
TEMPLATES.append(TOPIC_GENERATION_SERIES)