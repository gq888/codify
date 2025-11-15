# 智能体命令行使用指南

本文档介绍如何直接通过命令行使用智能体，无需启动服务器。

## 快速开始

### 方法1：使用Python模块方式
```bash
python -m app.chain "你的问题"
```

### 方法2：使用执行脚本
```bash
./run_agent.py "你的问题"
```

### 方法3：直接运行chain.py
```bash
python app/chain.py "你的问题"
```

## 命令行参数

### 基本参数
- `query`: 位置参数，直接指定要查询的问题
- `--query`, `-q`: 命名参数，指定要查询的问题

### 可选参数
- `--verbose`, `-v`: 显示详细的处理过程
- `--no-color`: 禁用彩色输出，只显示纯文本
- `--help`, `-h`: 显示帮助信息

## 使用示例

### 基本查询
```bash
# 使用位置参数
python -m app.chain "什么是机器学习？"

# 使用命名参数
python -m app.chain --query "解释深度学习的基本概念"

# 使用简写参数
python -m app.chain -q "如何学习Python编程？"
```

### 详细模式
```bash
# 显示详细处理过程
python -m app.chain "请写一个Python函数" --verbose

# 同时禁用彩色输出
python -m app.chain "计算斐波那契数列" -v --no-color
```

### 管道输入
```bash
# 从其他命令接收输入
echo "什么是人工智能？" | python -m app.chain

# 从文件读取输入
cat questions.txt | python -m app.chain
```

### 交互模式
如果不提供任何查询参数，程序会进入交互模式：
```bash
# 直接运行，进入交互模式
python -m app.chain

# 或者
./run_agent.py
```

在交互模式下，您可以：
- 直接输入问题并获得回答
- 输入 `quit`、`exit` 或 `q` 退出程序
- 使用 `Ctrl+C` 中断当前操作

## 输出格式

### 默认格式（带彩色输出）
```
============================================================
智能体回复:
============================================================
[智能体的回答内容]
============================================================
```

### 纯文本格式（--no-color）
```
[智能体的回答内容]
```

## 错误处理

程序会处理以下情况：
- 未提供查询内容：显示帮助信息
- 智能体初始化失败：显示错误信息
- 处理过程中出错：显示异常信息
- 用户中断操作：优雅退出

## 高级用法

### 批量处理
```bash
# 处理多个问题（每行一个）
while IFS= read -r question; do
    echo "问题: $question"
    python -m app.chain "$question"
    echo "---"
done < questions.txt
```

### 脚本集成
```bash
# 在shell脚本中使用
#!/bin/bash
response=$(python -m app.chain "当前时间" --no-color)
echo "智能体回答: $response"
```

## 注意事项

1. **环境变量**：确保已正确配置 `.env` 文件中的必要环境变量
2. **依赖安装**：首次使用前请运行 `pip install -r requirements.txt`
3. **错误处理**：如果遇到错误，使用 `--verbose` 参数查看详细信息
4. **性能**：首次运行可能需要初始化智能体，后续调用会更快

## 故障排除

### 常见问题

1. **模块导入错误**
   - 确保在项目根目录运行命令
   - 检查 Python 路径设置

2. **智能体初始化失败**
   - 检查 `.env` 文件配置
   - 验证 API 密钥是否正确
   - 使用 `--verbose` 查看详细错误信息

3. **依赖问题**
   - 运行 `pip install -r requirements.txt` 更新依赖
   - 确保 Python 版本兼容（推荐 3.8+）

### 获取帮助
```bash
# 查看所有可用选项
python -m app.chain --help

# 使用详细模式调试
python -m app.chain "你的问题" --verbose
```