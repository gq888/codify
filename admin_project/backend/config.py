# 后端配置文件
SECRET_KEY = "your-secret-key-here-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# 智能体服务配置
AGENT_SERVICE_URL = "http://localhost:8002"
CHAIN_INVOKE_ENDPOINT = "/chain/invoke"

# 用户数据（生产环境应使用数据库）
USERS = {
    "admin": {
        "username": "admin",
        "hashed_password": "$2b$12$CBrbcHkNmed.7iusWTZorOm.FPAlModmiHiyZrsI.ClgrzoDLBmE6",  # admin123
        "disabled": False,
    }
}