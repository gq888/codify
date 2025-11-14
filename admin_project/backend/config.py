# 后端配置文件
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# JWT配置
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# 智能体服务配置
AGENT_SERVICE_URL = os.getenv("AGENT_SERVICE_URL", "http://localhost:8002")
CHAIN_INVOKE_ENDPOINT = "/chain/invoke"

# 数据库配置
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USERNAME", "root"),
    "password": os.getenv("DB_PASSWORD", "root"),
    "database": os.getenv("DB_DATABASE", "admin_system"),
    "charset": "utf8mb4"
}

# 默认管理员配置
DEFAULT_ADMIN_USERNAME = os.getenv("DEFAULT_ADMIN_USERNAME", "admin")
DEFAULT_ADMIN_PASSWORD = os.getenv("DEFAULT_ADMIN_PASSWORD", "admin123")
DEFAULT_ADMIN_EMAIL = os.getenv("DEFAULT_ADMIN_EMAIL", "admin@admin.com")

# 用户数据（生产环境应使用数据库）- 保留向后兼容性
USERS = {
    "admin": {
        "username": "admin",
        "hashed_password": "$2b$12$CBrbcHkNmed.7iusWTZorOm.FPAlModmiHiyZrsI.ClgrzoDLBmE6",  # admin123
        "disabled": False,
    }
}