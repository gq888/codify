"""
LangServe 服务主文件
用于启动和管理 LangChain 应用的 REST API 服务
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langserve import add_routes
from app.chain import get_app
import uvicorn
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def create_app() -> FastAPI:
    """创建 FastAPI 应用"""
    app = FastAPI(
        title="LangChain 问答服务",
        version="1.0.0",
        description="基于 LangChain 和 LangServe 的智能问答 API 服务",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # 配置 CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 在生产环境中应该设置具体的域名
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    return app

def setup_routes(app: FastAPI):
    """设置路由"""
    # 健康检查端点
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "langchain-qa-service"}
    
    # 根路径信息
    @app.get("/")
    async def root():
        return {
            "message": "欢迎使用 LangChain 问答服务",
            "version": "1.0.0",
            "docs": "/docs",
            "playground": "/chain/playground"
        }
    
    # 添加 LangChain 路由
    try:
        langchain_app = get_app()
        add_routes(
            app,
            langchain_app.get_chain(),
            path="/chain",
            playground_type="default"
        )
    except ValueError as e:
        if "API key is not configured" in str(e):
            print("⚠️  警告: API 密钥未配置，LangChain 路由将不可用")
            # 添加一个备用的错误处理路由
            @app.get("/chain/")
            async def chain_not_available():
                raise HTTPException(status_code=503, detail="API key is not configured")
        else:
            raise

# 创建全局应用实例
app = create_app()
setup_routes(app)

def main():
    """主函数"""
    # 获取配置
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "false").lower() == "true"
    
    # 启动服务
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload
    )

if __name__ == "__main__":
    main()