# LangServe智能体集成项目

## 🎯 项目概述

这是一个集成了多种工具的AI智能体，通过LangServe提供REST API服务。智能体具备以下功能：

- **计算器工具**: 数学表达式计算
- **天气查询工具**: 城市天气信息获取
- **时间工具**: 当前时间查询
- **搜索工具**: 信息搜索功能
- **组合任务**: 支持多工具组合使用

## 功能特性

- 🚀 基于 FastAPI 的高性能 REST API
- 🔗 集成 LangChain 的链式处理逻辑
- 🎮 提供交互式 Playground 界面
- 📊 健康检查和监控端点
- 🔧 灵活的配置管理
- 📝 完整的错误处理和日志记录

## 项目结构

```
langserve_project/
├── app/                    # 应用核心代码
│   ├── __init__.py
│   └── chain.py           # LangChain 链式逻辑
├── config/                # 配置文件
│   ├── __init__.py
│   └── settings.py        # 应用设置
├── tests/                 # 测试文件
├── main.py               # FastAPI 服务主文件
├── requirements.txt      # 项目依赖
├── .env.example         # 环境变量示例
└── README.md            # 项目文档
```

## 快速开始

### 1. 环境准备

确保您已安装 Python 3.8+，并获取 OpenAI API 密钥。

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

复制环境变量示例文件：
```bash
cp .env.example .env
```

编辑 `.env` 文件，设置您的 OpenAI API 密钥：
```
OPENAI_API_KEY=your_actual_api_key_here
```

### 4. 启动服务

```bash
python main.py
```

或使用 uvicorn 直接启动：
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 5. 访问服务

服务启动后，您可以访问：
- API 文档：http://localhost:8000/docs
- 交互式 Playground：http://localhost:8000/chain/playground
- 健康检查：http://localhost:8000/health

## API 端点

### 健康检查
```
GET /health
```

### 服务信息
```
GET /
```

### LangChain 链式处理
```
POST /chain/invoke
Content-Type: application/json

{
    "input": "您的问题"
}
```

### 批量处理
```
POST /chain/batch
Content-Type: application/json

{
    "inputs": ["问题1", "问题2", "问题3"]
}
```

### 流式处理
```
POST /chain/stream
Content-Type: application/json

{
    "input": "您的问题"
}
```

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| HOST | 服务监听地址 | 0.0.0.0 |
| PORT | 服务端口 | 8000 |
| RELOAD | 是否启用热重载 | false |
| OPENAI_API_KEY | OpenAI API 密钥 | 必填 |
| OPENAI_MODEL | 使用的模型 | gpt-3.5-turbo |
| OPENAI_TEMPERATURE | 模型温度参数 | 0.7 |
| LOG_LEVEL | 日志级别 | INFO |
| MAX_TOKENS | 最大令牌数 | 1000 |
| TIMEOUT | 请求超时时间 | 30 |

## 开发指南

### 添加新的链式逻辑

1. 在 `app/chain.py` 中添加新的处理逻辑
2. 在 `main.py` 中添加对应的路由
3. 更新 API 文档

### 测试

```bash
# 运行测试（需要安装测试依赖）
pytest tests/
```

### 代码格式化

```bash
# 格式化代码（需要安装 black）
black app/ config/ main.py
```

## 部署

### Docker 部署（可选）

可以创建 Dockerfile 进行容器化部署：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 生产环境建议

1. 使用环境变量管理敏感信息
2. 配置适当的 CORS 设置
3. 添加监控和日志记录
4. 使用进程管理器（如 supervisor）
5. 配置反向代理（如 nginx）

## 故障排除

### 常见问题

1. **API 密钥错误**：确保 OPENAI_API_KEY 设置正确
2. **端口占用**：检查端口 8000 是否被占用
3. **依赖问题**：确保所有依赖已正确安装

### 调试模式

设置环境变量启用调试模式：
```bash
export LOG_LEVEL=DEBUG
export RELOAD=true
```

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目。

## 许可证

MIT License