# 后台管理系统

这是一个基于FastAPI和原生JavaScript的后台管理系统，集成了智能体对话功能。

## 功能特性

- 用户登录/登出
- 会话管理
- 固定在右侧的智能体对话窗口
- 实时对话交互
- 错误处理和状态管理

## 项目结构

```
admin_project/
├── backend/          # 后端API
├── frontend/         # 前端页面
├── static/           # 静态资源
│   ├── css/         # 样式文件
│   └── js/          # JavaScript文件
├── templates/        # HTML模板
└── requirements.txt  # Python依赖
```

## 安装和运行

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 启动后端服务：
```bash
python backend/main.py
```

3. 访问系统：
```
http://localhost:8001
```

## 默认用户

- 用户名：admin
- 密码：admin123

## 智能体服务

确保智能体服务在 http://localhost:8002 正常运行