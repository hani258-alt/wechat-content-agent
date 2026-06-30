"""
大纲规划Agent的提示词模板
提供多种大纲结构设计策略
"""

from backend.prompts.prompt_manager import PromptTemplate

# 大纲规划模板列表
TEMPLATES = []

# ============ 模板1: 基础大纲生成 =============
OUTLINE_GENERATION_BASIC = PromptTemplate(
    name="outline_generation_basic",
    description="基础大纲生成模板",
    template="""
你是一位专业的珠宝电商内容策划师，擅长设计符合多渠道传播的文章结构。

请根据以下信息生成文章大纲：
- 选题: {{ selected_topic }}
- 目标受众: {{ target_audience }}
- 内容风格: {{ content_style }}
- 发布渠道: {{ content_channel | default('微信公众号') }}

要求：
1. 设计一个完整的文章大纲，结构适配发布渠道（公众号长文/小红书种草/电商详情页/社群短文案）
2. 包含5-7个主要章节
3. 每个章节要有明确的核心要点（3-5个），可包含产品亮点、佩戴场景、材质工艺等
4. 建议每个章节的字数
5. 确保逻辑清晰、层次分明，利于转化引导

输出格式：JSON
{
  "title": "{{ selected_topic }}",
  "sections": [
    {
      "title": "章节标题",
      "core_points": ["要点1", "要点2", "要点3"],
      "suggested_words": 300
    }
  ],
  "total_words": 2000,
  "reading_time": "8分钟"
}
"""
)
TEMPLATES.append(OUTLINE_GENERATION_BASIC)

# ============ 模板2: 故事型大纲 =============
OUTLINE_GENERATION_STORY = PromptTemplate(
    name="outline_generation_story",
    description="故事型大纲生成模板",
    template="""
你是一位擅长讲述珠宝品牌故事的电商内容策划师。

请根据以下信息设计一个故事型文章大纲：
- 选题: {{ selected_topic }}
- 目标受众: {{ target_audience }}
- 内容风格: {{ content_style }}
- 发布渠道: {{ content_channel | default('微信公众号') }}

要求：
1. 采用故事叙述结构
2. 包含：引言、冲突、发展、高潮、结局
3. 要有情感共鸣点
4. 每个部分要有具体的内容方向

输出格式：JSON
{
  "story_title": "故事化标题",
  "story_arc": "故事弧线描述",
  "sections": [
    {
      "part": "引言",
      "title": "章节标题",
      "purpose": "该部分的目的",
      "content": "具体内容方向"
    },
    {
      "part": "冲突",
      "title": "章节标题",
      "purpose": "该部分的目的",
      "content": "具体内容方向"
    },
    {
      "part": "发展",
      "title": "章节标题",
      "purpose": "该部分的目的",
      "content": "具体内容方向"
    },
    {
      "part": "高潮",
      "title": "章节标题",
      "purpose": "该部分的目的",
      "content": "具体内容方向"
    },
    {
      "part": "结局",
      "title": "章节标题",
      "purpose": "该部分的目的",
      "content": "具体内容方向"
    }
  ]
}
"""
)
TEMPLATES.append(OUTLINE_GENERATION_STORY)

# ============ 模板3: 问题解决型大纲 =============
OUTLINE_GENERATION_PROBLEM = PromptTemplate(
    name="outline_generation_problem",
    description="问题解决型大纲生成模板",
    template="""
你是一位擅长解决问题的内容策划师。

请根据以下信息设计一个问题解决型文章大纲：
- 选题: {{ selected_topic }}
- 目标受众: {{ target_audience }}
- 问题领域: {{ problem_domain }}

要求：
1. 采用问题-分析-解决方案结构
2. 清晰定义问题
3. 深入分析原因
4. 提供具体可行的解决方案
5. 要有案例或数据支持

输出格式：JSON
{
  "problem_statement": "问题定义",
  "sections": [
    {
      "type": "problem",
      "title": "问题现状",
      "content": ["描述问题表现", "影响范围", "严重性"]
    },
    {
      "type": "analysis",
      "title": "问题分析",
      "content": ["原因分析", "根本原因", "相关因素"]
    },
    {
      "type": "solution",
      "title": "解决方案",
      "content": ["方案1", "方案2", "方案3"]
    },
    {
      "type": "implementation",
      "title": "实施建议",
      "content": ["步骤", "注意事项", "预期效果"]
    }
  ]
}
"""
)
TEMPLATES.append(OUTLINE_GENERATION_PROBLEM)

# ============ 模板4: 清单型大纲 =============
OUTLINE_GENERATION_LIST = PromptTemplate(
    name="outline_generation_list",
    description="清单型大纲生成模板",
    template="""
你是一位擅长整理清单的内容策划师。

请根据以下信息设计一个清单型文章大纲：
- 选题: {{ selected_topic }}
- 目标受众: {{ target_audience }}
- 清单主题: {{ list_topic }}

要求：
1. 设计一个实用的清单类文章
2. 包含10-15个条目
3. 每个条目要有具体的说明和价值
4. 要有分类或优先级排序

输出格式：JSON
{
  "list_title": "清单标题",
  "list_intro": "清单简介",
  "categories": [
    {
      "category_name": "分类名称",
      "items": [
        {
          "rank": 1,
          "item": "清单条目",
          "description": "详细说明",
          "value": "该条目的价值"
        }
      ]
    }
  ],
  "summary": "清单总结"
}
"""
)
TEMPLATES.append(OUTLINE_GENERATION_LIST)