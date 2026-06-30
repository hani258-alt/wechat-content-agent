# AI珠宝电商内容Agent

基于LangGraph和LangChain的智能珠宝电商多渠道内容Agent，模拟真实电商运营人员工作流程，自动生成适配微信公众号、小红书、电商详情页等渠道的高质量内容。

## 📋 项目概述

AI珠宝电商内容Agent是一个真实可运行的AI Agent系统，能够：
- 分析珠宝电商运营目标（新品推广、节庆营销、婚戒定制等）
- 自动生成种草选题与产品故事方向
- 规划符合多渠道传播的文章结构
- 生成完整的珠宝电商营销内容
- 按渠道优化标题吸引度
- 生成摘要和封面/首图文案
- 自动进行广告法与材质描述合规审核
- 输出最终可用内容（不直连微信/小红书/电商平台 API）

> **说明**：本工具专注于内容生成与导出，不包含微信公众号、小红书或电商平台的发布接口。

## 🛠️ 技术栈

| 技术 | 用途 |
|------|------|
| Python 3.9+ | 编程语言 |
| LangGraph | 工作流编排 |
| LangChain | Agent框架 |
| OpenAI API | 大语言模型 |
| Streamlit | 前端界面 |
| SQLite | 数据存储 |
| SQLAlchemy | ORM框架 |

## 📁 项目结构

```
AI公众号运营agent/
├── backend/                    # 后端代码
│   ├── agents/                # Agent实现
│   │   ├── base_agent.py     # Agent基类
│   │   ├── topic_agent.py    # 选题生成
│   │   ├── outline_agent.py  # 大纲规划
│   │   ├── writer_agent.py   # 文章写作
│   │   ├── title_agent.py    # 标题优化
│   │   ├── review_agent.py    # 内容审核
│   │   └── manager_agent.py   # 流程调度
│   ├── core/                  # 核心模块
│   │   ├── llm_client.py     # LLM客户端
│   │   └── utils.py          # 工具函数
│   ├── database/              # 数据库
│   │   ├── models.py         # 数据模型
│   │   ├── session_manager.py # 会话管理
│   │   └── repositories/     # 数据访问层
│   ├── prompts/              # Prompt模板
│   │   ├── prompt_manager.py # 模板管理
│   │   └── *_prompts.py      # 各Agent模板
│   ├── services/             # 业务服务
│   │   └── article_service.py # 文章服务
│   ├── workflow/            # 工作流
│   │   ├── state.py         # 状态定义
│   │   ├── nodes.py         # 节点定义
│   │   ├── graph.py         # 图构建
│   │   └── visualizer.py    # 可视化
│   └── config.py            # 配置管理
├── frontend/                  # 前端代码
│   ├── app.py               # 主应用
│   └── workflow_page.py     # 工作流页面
├── scripts/                  # 脚本
│   ├── init_database.py     # 数据库初始化
│   └── check_env.py         # 环境检查
├── data/                     # 数据目录
├── docs/                     # 文档
├── .streamlit/               # Streamlit配置
│   ├── config.toml          # 主题配置
│   └── style.css            # 自定义样式
├── .env.example              # 环境变量示例
└── requirements.txt          # 依赖列表
```

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd AI公众号运营agent

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑.env文件，填入你的配置
nano .env
```

**必需配置：**
```env
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_API_BASE=https://api.openai.com/v1
```

**可选配置：**
```env
MODEL_NAME=gpt-4
TEMPERATURE=0.7
MAX_TOKENS=2000
```

### 3. 初始化数据库

```bash
python scripts/init_database.py
```

### 4. 检查环境

```bash
python scripts/check_env.py
```

### 5. 启动应用

```bash
streamlit run frontend/app.py
```

应用将在浏览器中打开，通常为 `http://localhost:8501`

## � Docker部署

### 前置要求

- Docker 20.10+
- Docker Compose 2.0+

### 1. 配置环境变量

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑.env文件，填入你的配置
nano .env
```

**必需配置：**
```env
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_API_BASE=https://api.openai.com/v1
```

### 2. 构建并启动容器

```bash
# 构建并启动（后台运行）
docker-compose up --build -d
```

### 3. 查看容器状态

```bash
# 查看运行中的容器
docker ps

# 查看应用日志
docker logs ai-wechat-agent
```

### 4. 访问应用

打开浏览器访问：`http://localhost:8501`

### 5. 停止容器

```bash
# 停止容器
docker-compose down

# 停止并删除数据卷
docker-compose down -v
```

### Docker Compose配置说明

项目已包含完整的 `docker-compose.yml` 配置，主要配置项：

| 配置项 | 说明 |
|--------|------|
| 端口映射 | `8501:8501` (Streamlit默认端口) |
| 数据持久化 | `./data:/app/data` |
| 日志持久化 | `./logs:/app/logs` |
| 重启策略 | `unless-stopped` |

### 环境变量配置

通过 `docker-compose.yml` 传递的环境变量：

```env
# OpenAI API配置
OPENAI_API_KEY=your-api-key
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MODEL_NAME=gpt-4

# 数据库配置
DATABASE_URL=sqlite:///./data/database.db

# 应用配置
APP_NAME=AI珠宝电商内容Agent
DEBUG=False

# 日志配置
LOG_LEVEL=INFO
```

## �📖 使用指南

### 创建文章

1. 点击侧边栏「📝 创建文章」
2. 输入运营目标（如：推广春季钻戒系列、提升婚戒定制咨询转化）
3. 选择发布渠道（微信公众号/小红书/电商详情页/朋友圈社群）
4. 选择目标受众（如：25-40岁轻奢珠宝消费者）
5. 选择内容风格（轻松活泼/专业深度/故事叙述/干货教程）
6. 填写品类领域（可选，如：钻石、珍珠、婚戒定制）
7. 点击「🚀 开始生成」
8. 等待AI完成文章生成

### 查看历史

1. 点击侧边栏「📚 历史文章」
2. 查看所有生成的文章
3. 使用搜索功能查找特定文章
4. 支持导出为Markdown或文本格式

### 工作流可视化

1. 点击侧边栏「🔄 工作流」
2. 查看完整的工作流程图
3. 查看各节点的执行状态
4. 查看执行历史时间线

## 🔧 配置说明

### Agent配置

| 参数 | 默认值 | 说明 |
|------|--------|------|
| max_revisions | 3 | 最大修改次数 |
| temperature | 0.7 | 生成温度 |
| max_tokens | 2000 | 最大token数 |

### 内容风格

| 风格 | 珠宝场景说明 |
|------|------|
| 轻松活泼 | 轻奢种草、日常佩戴分享 |
| 专业深度 | 材质/工艺科普、选购指南 |
| 故事叙述 | 品牌故事、佩戴场景、情感叙事 |
| 干货教程 | 选购步骤、保养教程、尺寸指南 |

## 🏗️ 架构设计

### Agent协作流程

```
用户输入 → ManagerAgent → TopicAgent → OutlineAgent → WriterAgent → TitleAgent → ReviewAgent → 最终内容
                          ↓            ↓            ↓            ↓            ↓
                       选题列表     大纲结构     文章初稿     优化标题     审核反馈
```

### 状态管理

使用LangGraph的StateGraph进行状态管理：
- 全局状态包含所有Agent的输入输出
- 条件边实现审核不通过时的循环修改
- 检查点机制支持状态恢复

## 📊 数据模型

### Article (文章)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| task_id | String | 任务ID |
| title | String | 标题 |
| summary | Text | 摘要 |
| content | Text | 正文内容 |
| cover_text | String | 封面文案 |
| user_goal | String | 运营目标 |
| target_audience | String | 目标受众 |
| content_style | String | 内容风格 |
| review_result | String | 审核结果 |
| quality_score | Float | 质量评分 |
| status | String | 状态 |
| created_at | DateTime | 创建时间 |

## 🧪 测试

### 运行单元测试

```bash
# 测试环境检查
python scripts/check_env.py

# 测试数据库连接
python -c "from backend.database import get_session; print('OK' if get_session() else 'FAIL')"
```

### 手动测试流程

1. 启动应用
2. 输入一个简单的运营目标
3. 观察Agent执行过程
4. 检查生成的文章质量
5. 验证数据库存储

## 🔍 常见问题

### Q: API调用失败？

A: 检查以下几点：
- API密钥是否正确配置
- API余额是否充足
- 网络连接是否正常
- API Base URL是否正确

### Q: 数据库报错？

A: 运行以下命令初始化数据库：
```bash
python scripts/init_database.py
```

### Q: 界面显示异常？

A: 尝试：
- 清除浏览器缓存
- 使用隐身模式访问
- 检查控制台错误信息

### Q: 文章生成质量不佳？

A: 调整参数：
- 增加max_tokens值
- 降低temperature值
- 选择更适合的内容风格
- 优化运营目标的描述

## 📝 开发指南

### 添加新的Agent

1. 在 `backend/agents/` 创建新的Agent文件
2. 继承 `BaseAgent` 类
3. 实现 `run()` 方法
4. 在 `backend/workflow/nodes.py` 添加节点
5. 在 `backend/workflow/graph.py` 添加边

### 添加新的Prompt模板

1. 在 `backend/prompts/` 创建模板文件
2. 使用Jinja2语法编写模板
3. 在模块中注册模板
4. 在Agent中调用模板

### 扩展数据库模型

1. 在 `backend/database/models.py` 添加模型
2. 运行 `create_tables()` 更新数据库
3. 在Repository中添加数据访问方法

## 📄 License

MIT License

## 🙏 致谢

- [LangGraph](https://github.com/langchain-ai/langgraph) - 工作流编排框架
- [LangChain](https://github.com/langchain-ai/langchain) - Agent开发框架
- [Streamlit](https://streamlit.io/) - 前端界面框架
- [Impeccable](https://github.com/pbakaus/impeccable) - 设计语言参考

## 📞 联系方式

如有问题或建议，请提交Issue。

---

**版本**: v1.0.0  
**最后更新**: 2024年
