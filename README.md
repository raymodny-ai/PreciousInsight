# PreciousInsight 贵金属市场分析系统

PreciousInsight 是一个基于 AI 的贵金属（黄金、白银等）市场分析与预测平台。它集成了实时数据采集、LLM 智能分析、RAG 检索增强和可视化监控功能。

![Dashboard Screenshot](docs/images/dashboard_preview.png)

## 目录

1. [核心特性](#-核心特性)
2. [系统架构](#-系统架构)
3. [安装与配置](#-安装与配置)
4. [部署指南](#-部署指南)
5. [使用指南](#-使用指南)
6. [API 参考](#-api-参考)
7. [贡献指南](#-贡献指南)
8. [许可证](#-许可证)

---

## 🚀 核心特性

- **多源数据采集**: 实时监控 20+ 贵金属相关股票、ETF 和新闻。
- **LLM 智能分析**: 集成 OpenAI, Anthropic, Google 等大模型，提供深度市场洞察。
- **RAG 检索增强**: 基于向量数据库的历史回溯，提供更有依据的分析。
- **实时监控预警**: 价格突破、相关性背离等智能预警。
- **交互式 Dashboard**: 基于 Streamlit 的可视化数据看板。

---

## 🏗️ 系统架构

系统采用模块化微服务架构，主要包含以下核心层级：

### 总体架构图

```mermaid
graph TD
    User[用户] --> Dashboard[Streamlit Dashboard]
    User --> API[RESTful API]
    
    subgraph "前端层"
        Dashboard
        API
    end
    
    subgraph "应用服务层"
        Monitor[监控服务]
        Alerts[预警系统]
        LLM[LLM服务]
        Analysis[分析引擎]
    end
    
    subgraph "数据采集层"
        StockCollector[股票采集器]
        NewsScraper[新闻爬虫]
        PriceCollector[价格采集器]
    end
    
    subgraph "基础设施层"
        MySQL[(MySQL数据库)]
        Redis[(Redis缓存/队列)]
        ChromaDB[(向量数据库)]
        Celery[异步任务队列]
    end
    
    Dashboard --> API
    API --> Monitor
    API --> LLM
    API --> StockCollector
    
    StockCollector --> MySQL
    NewsScraper --> ChromaDB
    NewsScraper --> MySQL
    
    LLM --> Redis
    LLM --> ChromaDB
    LLM --> Analysis
    
    Alerts --> MySQL
    Alerts --> Redis
    
    Celery --> StockCollector
    Celery --> Analysis
    Celery --> Alerts
```

### 核心模块详解

#### 1. 数据采集层
- **StockDataCollector**: 
  - **YFinanceClient**: 获取实时报价、历史K线。
  - **AlphaVantageClient**: 备用数据源。
  - **YahooNewsScraper**: 基于 Playwright 的动态网页爬虫。
- **更新频率**: 股票价格每15分钟，新闻每30分钟，贵金属价格每5分钟。

#### 2. 智能分析层
- **LLMService**: 统一接口，支持 OpenAI, Anthropic, Google, DeepSeek。
- **RAGSystem**: 检索增强生成，使用 ChromaDB 存储历史报告和新闻向量。
- **CostTracker**: 记录 Token 使用和费用。

#### 3. 监控预警层
- **StockAlertManager**: 管理价格突破、涨跌幅、相关性背离等预警规则。
- **NotificationManager**: 支持 Email 和 Telegram 通知。

---

## 🛠️ 安装与配置

### 系统要求
- Python: 3.9+
- Docker (推荐)
- Chrome/Chromium (爬虫需要)

### 1. 获取代码
```bash
git clone https://github.com/your-repo/PreciousInsight.git
cd PreciousInsight
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
playwright install chromium
```

### 3. 配置环境变量
复制 `.env.example` 为 `.env` 并填入 API 密钥：
```bash
cp .env.example .env
```
**关键配置**: `OPENAI_API_KEY`, `DB_PASSWORD`, `REDIS_URL`。

### 4. 初始化数据库
```bash
python schema/stock_database_extension.py
```

---

## 📦 部署指南

### Docker 一键部署 (推荐)

系统使用 Docker Compose 编排以下服务：
- `api`: Flask 后端 (5000)
- `dashboard`: Streamlit 前端 (8501)
- `worker`: Celery 任务处理
- `beat`: 定时任务调度
- `redis`: 缓存与消息队列 (6379)

**启动步骤:**
```bash
docker-compose up -d
```

**查看日志:**
```bash
docker-compose logs -f
```

**停止服务:**
```bash
docker-compose down
```

### 本地开发启动
1. **启动 API**: `python app.py` (http://localhost:5000)
2. **启动 Dashboard**: `streamlit run dashboard.py` (http://localhost:8501)
3. **启动 Celery**: `celery -A celery_app worker --loglevel=info`

---

## 📖 使用指南

### 📈 Stock Monitor (股票监控)
- **实时行情**: 查看 GLD, SLV, NEM 等实时价格。
- **相关性分析**: 查看各股票与金价的相关系数。
- **图表**: 交互式 K 线图。

### 🤖 AI Assistant (AI 助手)
- **智能问答**: 提问如 "为什么今天金价下跌？"。
- **RAG 增强**: 勾选 "启用历史上下文检索" 以获得更准确回答。
- **新闻摘要**: 粘贴新闻生成简报。

### 🔔 配置预警
系统内置基础预警规则。自定义规则可通过代码添加：
```python
from NotificationSystem.stock_alert_manager import StockAlertManager, PriceBreakoutRule
manager = StockAlertManager()
manager.add_rule(PriceBreakoutRule('rule1', 'GLD', 200.0, 'above'))
```

---

## 🔌 API 参考

**基础 URL**: `http://localhost:5000/api`

### 1. 股票数据
- **GET** `/stocks/list`: 获取监控股票列表
- **GET** `/stocks/{symbol}/price`: 获取实时价格
- **GET** `/stocks/{symbol}/history`: 获取历史 K 线

### 2. LLM 分析
- **POST** `/llm/analyze`: 市场分析
  ```json
  { "prompt": "分析黄金走势", "task_type": "analysis" }
  ```
- **POST** `/llm/summarize`: 文本摘要

### 3. 相关性分析
- **GET** `/correlation/matrix`: 获取相关性矩阵

---

## 🤝 贡献指南

1. **Fork** 仓库。
2. **创建分支**: `git checkout -b feature/amazing-feature`
3. **提交更改**: `git commit -m 'Add feature'`
4. **推送**: `git push origin feature/amazing-feature`
5. **提交 PR**。

**代码规范**: 请使用 Black 格式化代码，遵循 PEP 8。

---

## 📄 许可证

MIT License
