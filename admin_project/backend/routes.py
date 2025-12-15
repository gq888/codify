from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import timedelta
try:
    from .models import Token, User, UserCreate, UserUpdate, UserResponse, LoginRequest, ChatMessage, ChatResponse
    from .auth import verify_password, create_access_token, verify_token
    from .config import ACCESS_TOKEN_EXPIRE_MINUTES
    from .agent_client import AgentService
    from .user_manager import user_manager
    from .database import db_manager
except ImportError:
    from models import Token, User, UserCreate, UserUpdate, UserResponse, LoginRequest, ChatMessage, ChatResponse
    from auth import verify_password, create_access_token, verify_token
    from config import ACCESS_TOKEN_EXPIRE_MINUTES
    from agent_client import AgentService
    from user_manager import user_manager
    from database import db_manager
from typing import Optional, List, Dict, Any
import logging
import json
import asyncio
import sys
import aiohttp

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
agent_service = AgentService()
logger = logging.getLogger(__name__)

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
        "code": 200,
        "msg": "登录成功",
        "data": {
            "access_token": access_token,
            "token_type": "bearer",
            "username": user["username"]
        }
    }

@router.post("/register", response_model=UserResponse)
async def register_user(user_create: UserCreate):
    """用户注册接口"""
    try:
        # 数据验证
        if not user_create.username or len(user_create.username) < 3:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名长度至少为3个字符"
            )
        
        if not user_create.email or '@' not in user_create.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱格式不正确"
            )
        
        if not user_create.password or len(user_create.password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="密码长度至少为6个字符"
            )
        
        if user_create.role not in ["admin", "user"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户角色必须是 'admin' 或 'user'"
            )
        
        # 检查用户名和邮箱是否已存在
        existing_user = user_manager.get_user_by_username(user_create.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
        
        existing_email = user_manager.get_user_by_email(user_create.email)
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已存在"
            )
        
        # 创建新用户
        user = user_manager.create_user(
            username=user_create.username,
            password=user_create.password,
            email=user_create.email,
            full_name=user_create.full_name,
            role=user_create.role
        )
        
        # 转换为用户响应模型
        logger.info(f"用户注册成功: {user_create.username} (ID: {user['id']})")
        return UserResponse(**user)
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"用户注册失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="用户注册失败"
        )

@router.get("/users/me", response_model=UserResponse)
async def read_users_me(current_user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserResponse(**current_user)

@router.get("/users", response_model=Dict[str, Any])
async def get_users(
    skip: int = 0, 
    limit: int = 100, 
    search: Optional[str] = None,
    role: Optional[str] = None,
    disabled: Optional[bool] = None,
    current_user: dict = Depends(get_current_user)
):
    """获取用户列表（管理员功能）- 支持搜索、角色筛选、状态筛选和分页"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 验证角色参数
    if role is not None and role not in ["admin", "user"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="角色参数必须是 'admin' 或 'user'"
        )
    
    try:
        # 如果有搜索条件，使用搜索功能（支持角色和状态筛选）
        if search and search.strip():
            users = user_manager.search_users(
                search, limit=limit, offset=skip, role=role, disabled=disabled
            )
            total = user_manager.get_search_users_count(search, role=role, disabled=disabled)
        else:
            # 获取所有用户（支持角色和状态筛选）
            users = user_manager.get_all_users_filtered(limit=limit, offset=skip, role=role, disabled=disabled)
            total = user_manager.get_users_count_filtered(role=role, disabled=disabled)
        
        # 转换为响应模型
        user_responses = [UserResponse(**user) for user in users]
        
        return {
            "users": user_responses,
            "total": total,
            "skip": skip,
            "limit": limit,
            "search": search,
            "role": role,
            "disabled": disabled
        }
        
    except Exception as e:
        logger.error(f"获取用户列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取用户列表失败"
        )

@router.get("/users/stats")
async def get_user_stats(current_user: dict = Depends(get_current_user)):
    """获取用户统计信息（管理员功能）"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    try:
        total_users = user_manager.get_users_count()
        active_users = user_manager.get_active_users_count()
        disabled_users = user_manager.get_disabled_users_count()
        admin_users = user_manager.get_admin_users_count()
        regular_users = total_users - admin_users
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "disabled_users": disabled_users,
            "admin_users": admin_users,
            "regular_users": regular_users,
            "message": "用户统计信息获取成功"
        }
        
    except Exception as e:
        logger.error(f"获取用户统计失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户统计失败: {str(e)}"
        )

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
    
    # 数据验证
    update_data = user_update.dict(exclude_unset=True)
    
    if 'username' in update_data:
        if not update_data['username'] or len(update_data['username']) < 3:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名长度至少为3个字符"
            )
        # 检查用户名是否与其他用户冲突
        conflict_user = user_manager.get_user_by_username(update_data['username'])
        if conflict_user and conflict_user['id'] != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
    
    if 'email' in update_data:
        if not update_data['email'] or '@' not in update_data['email']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱格式不正确"
            )
        # 检查邮箱是否与其他用户冲突
        conflict_email = user_manager.get_user_by_email(update_data['email'])
        if conflict_email and conflict_email['id'] != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已存在"
            )
    
    if 'role' in update_data and update_data['role'] not in ["admin", "user"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户角色必须是 'admin' 或 'user'"
        )
    
    # 更新用户信息
    success = user_manager.update_user(user_id, **update_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="用户更新失败"
        )
    
    # 返回更新后的用户信息
    updated_user = user_manager.get_user_by_id(user_id)
    logger.info(f"用户更新成功: {updated_user['username']} (ID: {user_id})")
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

@router.post("/users/batch-delete")
async def batch_delete_users(user_ids: List[int], current_user: dict = Depends(get_current_user)):
    """批量删除用户（管理员功能，软删除）"""
    # 检查权限
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    if not user_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请选择要删除的用户"
        )
    
    # 不能删除自己
    if current_user["id"] in user_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除当前登录用户"
        )
    
    try:
        result = user_manager.batch_delete_users(user_ids, current_user["id"])
        return {
            "message": "批量删除完成",
            "success_count": result["success"],
            "failed_count": result["failed"],
            "skipped_count": result["skipped"],
            "total": result["total"]
        }
        
    except Exception as e:
        logger.error(f"批量删除用户失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="批量删除用户失败"
        )

@router.post("/chat")
async def chat_endpoint(chat_message: ChatMessage, current_user: dict = Depends(get_current_user)):
    try:
        if current_user.get("disabled"):
            return ChatResponse(
                response="您的账户已被禁用，无法使用聊天功能",
                status="error",
                error="账户已禁用",
            )

        async def event_generator():
            cmd = [
                sys.executable,
                "-m",
                "langgraph_project.cli",
                "--stream-events",
                chat_message.message,
            ]

            try:
                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=agent_service.project_root,
                )
            except Exception as exc:  # noqa: BLE001
                err_obj = {"event": "error", "error": f"无法启动智能体脚本: {exc}"}
                yield json.dumps(err_obj, ensure_ascii=False) + "\n"
                return

            try:
                assert proc.stdout is not None

                async for raw_line in proc.stdout:
                    line = raw_line.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue
                    yield line + "\n"

                if proc.stderr is not None:
                    err_text = (await proc.stderr.read()).decode("utf-8", errors="ignore").strip()
                    if err_text:
                        logger.error("LangGraph CLI stderr (/api/chat): %s", err_text)

            finally:
                try:
                    await proc.wait()
                except Exception:
                    pass

        return StreamingResponse(event_generator(), media_type="application/x-ndjson")
    except Exception as e:
        return ChatResponse(
            response="处理消息时出现错误",
            status="error",
            error=str(e),
        )


@router.get("/agents")
async def get_agents(current_user: dict = Depends(get_current_user)):
    """获取所有智能体列表"""
    try:
        agents = db_manager.get_all_agents()
        return agents
    except Exception as e:
        logger.error(f"获取智能体列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取智能体列表失败"
        )

@router.post("/agents/{agent_id}/check-token")
async def check_and_create_agent_token(agent_id: str, current_user: dict = Depends(get_current_user)):
    """检查并创建智能体的Token"""
    try:
        result = db_manager.check_and_create_token(agent_id)
        return result
    except Exception as e:
        logger.error(f"检查/创建Token失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="操作失败"
        )

@router.websocket("/chat/ws")
async def chat_stream(websocket: WebSocket):
    await websocket.accept()
    try:
        token = websocket.query_params.get("token")
        if not token:
            await websocket.send_json({"type": "error", "code": "unauthorized", "error": "缺少认证 token"})
            await websocket.close(code=1008)
            return

        username = verify_token(token)
        if username is None:
            await websocket.send_json({"type": "error", "code": "unauthorized", "error": "登录已过期或无效"})
            await websocket.close(code=1008)
            return

        user = user_manager.get_user_by_username(username)
        if not user:
            await websocket.send_json({"type": "error", "code": "unauthorized", "error": "用户不存在"})
            await websocket.close(code=1008)
            return
        if user.get("disabled"):
            await websocket.send_json({"type": "error", "code": "forbidden", "error": "账户已禁用"})
            await websocket.close(code=1008)
            return

        init_data = await websocket.receive_json()
        message = init_data.get("message")
        if not isinstance(message, str) or not message.strip():
            await websocket.send_json({"type": "error", "code": "bad_request", "error": "message 字段不能为空"})
            await websocket.close(code=1003)
            return

        # 通过本地 LangGraph CLI 以事件流的形式获取推理过程
        cmd = [
            sys.executable,
            "-m",
            "langgraph_project.cli",
            "--stream-events",
            message,
        ]

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=agent_service.project_root,
            )
        except Exception as exc:  # noqa: BLE001
            await websocket.send_json(
                {"type": "error", "code": "internal", "error": f"无法启动智能体脚本: {exc}"}
            )
            await websocket.close(code=1011)
            return

        try:
            assert proc.stdout is not None

            async def forward_cli_events() -> None:
                async for raw_line in proc.stdout:
                    line = raw_line.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue

                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    event_type = event.get("event")
                    name = event.get("name")
                    metadata = event.get("metadata") or {}
                    node = metadata.get("langgraph_node") or name

                    if event_type in ("on_tool_start", "on_tool_end"):
                        phase = "start" if event_type == "on_tool_start" else "end"
                        tool_data = event.get("data") or {}
                        input_data = tool_data.get("input") or {}
                        try:
                            input_preview = json.dumps(input_data, ensure_ascii=False)
                        except Exception:
                            input_preview = str(input_data)
                        await websocket.send_json(
                            {
                                "type": "tool",
                                "phase": phase,
                                "tool": name,
                                "node": node,
                                "input": input_preview,
                            }
                        )

                    # 当 LangGraph 调用浏览器 JS 执行工具时，转发执行请求到前端浏览器
                    if event_type == "on_tool_start" and name == "browser_eval_js":
                        data = event.get("data") or {}
                        input_data = data.get("input") or {}
                        code = input_data.get("code") or ""

                        await websocket.send_json(
                            {
                                "type": "js_eval_request",
                                "tool": "browser_eval_js",
                                "code": code,
                            }
                        )

                    # 仅保留 on_chat_model_stream 事件，避免前端接收到 on_chain_stream 和 on_chain_end 发送的重复的消息
                    if event_type == "on_chat_model_stream" and node == "assistant":
                        data = event.get("data") or {}
                        chunk = data.get("chunk") or {}
                        if isinstance(chunk, dict):
                            content_piece = chunk.get("content") or ""
                        else:
                            content_piece = str(chunk)
                        if isinstance(content_piece, str) and not content_piece.strip():
                            content_piece = ""
                        if content_piece:
                            await websocket.send_json(
                                {
                                    "type": "token",
                                    "node": node,
                                    "content": content_piece,
                                }
                            )

            async def forward_ws_messages() -> None:
                """接收前端发来的 js_eval_result 并写入到子进程 stdin。"""

                if proc.stdin is None:
                    return

                while True:
                    try:
                        incoming = await websocket.receive_json()
                    except WebSocketDisconnect:
                        break
                    except Exception as exc:  # noqa: BLE001
                        logger.error("Error receiving WebSocket message: %s", exc)
                        break

                    msg_type = incoming.get("type")
                    if msg_type != "js_eval_result":
                        continue

                    try:
                        line = json.dumps(incoming, ensure_ascii=False) + "\n"
                        proc.stdin.write(line.encode("utf-8"))
                        await proc.stdin.drain()
                    except Exception as exc:  # noqa: BLE001
                        logger.error("Failed to write js_eval_result to CLI stdin: %s", exc)
                        break

            cli_task = asyncio.create_task(forward_cli_events())
            ws_task = asyncio.create_task(forward_ws_messages())

            done, pending = await asyncio.wait(
                {cli_task, ws_task},
                return_when=asyncio.FIRST_COMPLETED,
            )

            # 任一方向结束后，清理另一个方向
            if cli_task in done:
                # 子进程结束，关闭 WebSocket
                try:
                    await websocket.close()
                except Exception:
                    pass

            if ws_task in done and proc.returncode is None:
                # 前端 WebSocket 先关闭，终止子进程
                try:
                    proc.kill()
                except Exception:
                    pass

            for task in pending:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

            # 读取并记录 stderr 中的错误信息（如果有）
            if proc.stderr is not None:
                err_text = (await proc.stderr.read()).decode("utf-8", errors="ignore").strip()
                if err_text:
                    logger.error("LangGraph CLI stderr: %s", err_text)

        finally:
            try:
                await proc.wait()
            except Exception:
                pass

        await websocket.close()
    except WebSocketDisconnect:
        return
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "code": "internal", "error": str(e)})
        except Exception:
            pass
        await websocket.close()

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