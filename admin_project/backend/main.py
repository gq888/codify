from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
try:
    from .routes import router
except ImportError:
    from routes import router
import uvicorn
import os

def create_app() -> FastAPI:
    app = FastAPI(
        title="后台管理系统",
        version="1.0.0",
        description="集成智能体对话的后台管理系统"
    )
    
    # 配置CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 挂载静态文件
    static_dir = os.path.join(os.path.dirname(__file__), "..", "static")
    templates_dir = os.path.join(os.path.dirname(__file__), "..", "templates")
    
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    
    # 注册路由
    app.include_router(router, prefix="/api")
    
    # 主页路由
    @app.get("/", response_class=HTMLResponse)
    async def read_root():
        with open(os.path.join(templates_dir, "index.html"), "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    
    @app.get("/login", response_class=HTMLResponse)
    async def login_page():
        with open(os.path.join(templates_dir, "login.html"), "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    
    return app

if __name__ == "__main__":
    app = create_app()
    uvicorn.run(app, host="0.0.0.0", port=8004)