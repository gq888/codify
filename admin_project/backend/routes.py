from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import timedelta
from .models import Token, User, LoginRequest, ChatMessage, ChatResponse
from .auth import verify_password, create_access_token, verify_token
from .config import ACCESS_TOKEN_EXPIRE_MINUTES, USERS
from .agent_client import AgentService
from typing import Optional

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
agent_service = AgentService()

def get_user(username: str):
    if username in USERS:
        user_dict = USERS[username]
        return User(**user_dict)
    return None

def authenticate_user(username: str, password: str):
    user = get_user(username)
    if not user:
        return False
    if not verify_password(password, USERS[username]["hashed_password"]):
        return False
    return user

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    username = verify_token(token)
    if username is None:
        raise credentials_exception
    user = get_user(username)
    if user is None:
        raise credentials_exception
    return user

@router.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login")
async def login_endpoint(login_request: LoginRequest):
    user = authenticate_user(login_request.username, login_request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": user.username
    }

@router.get("/users/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_message: ChatMessage, current_user: User = Depends(get_current_user)):
    """处理用户对话消息"""
    try:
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