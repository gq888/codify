from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import timedelta
from .models import Token, User, UserCreate, UserUpdate, UserResponse, LoginRequest, ChatMessage, ChatResponse
from .auth import verify_password, create_access_token, verify_token
from .config import ACCESS_TOKEN_EXPIRE_MINUTES
from .agent_client import AgentService
from .user_manager import user_manager
from .database import db_manager
from typing import Optional, List

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
agent_service = AgentService()

# 移除get_user函数，直接使用user_manager

def authenticate_user(username: str, password: str):
    """验证用户身份"""
    return user_manager.authenticate_user(username, password)

def get_current_user(token: str = Depends(oauth2_scheme)):
    """获取当前登录用户"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    username = verify_token(token)
    if username is None:
        raise credentials_exception
    user = user_manager.get_user_by_username(username)
    if user is None:
        raise credentials_exception
    return user

@router.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """OAuth2 登录接口"""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login")
async def login_endpoint(login_request: LoginRequest):
    """用户登录接口"""
    user = authenticate_user(login_request.username, login_request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": user["username"]
    }

@router.post("/register", response_model=UserResponse)
async def register_user(user_create: UserCreate):
    """用户注册接口"""
    try:
        # 创建新用户
        user = user_manager.create_user(
            username=user_create.username,
            password=user_create.password,
            email=user_create.email,
            full_name=user_create.full_name,
            role=user_create.role
        )
        
        # 转换为用户响应模型
        return UserResponse(**user)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="用户注册失败"
        )

@router.get("/users/me", response_model=UserResponse)
async def read_users_me(current_user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserResponse(**current_user)

@router.get("/users", response_model=List[UserResponse])
async def get_users(skip: int = 0, limit: int = 100, current_user: dict = Depends(get_current_user)):
    """获取用户列表（管理员功能）"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    users = user_manager.get_all_users(limit=limit, offset=skip)
    return [UserResponse(**user) for user in users]

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_by_id(user_id: int, current_user: dict = Depends(get_current_user)):
    """获取指定用户信息（管理员功能）"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    user = user_manager.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return UserResponse(**user)

@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate, current_user: dict = Depends(get_current_user)):
    """更新用户信息（管理员功能）"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 检查用户是否存在
    existing_user = user_manager.get_user_by_id(user_id)
    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 更新用户信息
    success = user_manager.update_user(user_id, **user_update.dict(exclude_unset=True))
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="用户更新失败"
        )
    
    # 返回更新后的用户信息
    updated_user = user_manager.get_user_by_id(user_id)
    return UserResponse(**updated_user)

@router.delete("/users/{user_id}")
async def delete_user(user_id: int, current_user: dict = Depends(get_current_user)):
    """删除用户（管理员功能，软删除）"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 不能删除自己
    if current_user["id"] == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除当前登录用户"
        )
    
    success = user_manager.delete_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return {"message": "用户删除成功"}

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_message: ChatMessage, current_user: dict = Depends(get_current_user)):
    """处理用户对话消息"""
    try:
        # 检查用户是否有聊天权限
        if current_user.get("disabled"):
            return ChatResponse(
                response="您的账户已被禁用，无法使用聊天功能",
                status="error",
                error="账户已禁用"
            )
        
        # 调用智能体服务
        result = await agent_service.send_message(chat_message.message)
        
        if result["status"] == "success":
            return ChatResponse(
                response=result["response"],
                status="success"
            )
        else:
            return ChatResponse(
                response=result["response"],
                status="error",
                error=result.get("error")
            )
    except Exception as e:
        return ChatResponse(
            response="处理消息时出现错误",
            status="error",
            error=str(e)
        )

@router.get("/agent/health")
async def check_agent_health():
    """检查智能体服务状态"""
    is_healthy = agent_service.check_agent_health()
    return {"status": "healthy" if is_healthy else "unhealthy", "service": "agent"}

@router.post("/init-db")
async def initialize_database():
    """初始化数据库（创建默认管理员）"""
    try:
        # 创建默认管理员用户
        admin_user = user_manager.create_default_admin(
            username="admin",
            password="admin123"
        )
        
        if admin_user:
            return {"message": "数据库初始化成功，默认管理员已创建", "username": "admin", "password": "admin123"}
        else:
            return {"message": "数据库已存在或初始化失败"}
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"数据库初始化失败: {str(e)}"
        )