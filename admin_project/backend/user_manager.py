from typing import Optional, List, Dict, Any
from datetime import datetime
try:
    from .database import db_manager
    from .auth import get_password_hash, verify_password
except ImportError:
    from database import db_manager
    from auth import get_password_hash, verify_password
import logging

logger = logging.getLogger(__name__)

class UserManager:
    def __init__(self):
        self.db = db_manager
    
    def create_user(self, username: str, password: str, email: str = None, 
                   full_name: str = None, role: str = 'user') -> Optional[Dict[str, Any]]:
        """创建新用户"""
        try:
            # 检查用户名是否已存在
            if self.get_user_by_username(username):
                raise ValueError("用户名已存在")
            
            # 检查邮箱是否已存在
            if email and self.get_user_by_email(email):
                raise ValueError("邮箱已被使用")
            
            # 加密密码
            hashed_password = get_password_hash(password)
            
            # 插入用户数据
            query = """
            INSERT INTO users (username, email, hashed_password, full_name, role)
            VALUES (%s, %s, %s, %s, %s)
            """
            self.db.execute_update(query, (username, email, hashed_password, full_name, role))
            
            # 获取新创建的用户
            user = self.get_user_by_username(username)
            logger.info(f"用户创建成功: {username}")
            return user
            
        except ValueError as e:
            logger.warning(f"用户创建失败 - 验证错误: {e}")
            raise
        except Exception as e:
            logger.error(f"用户创建失败: {e}")
            raise
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """根据用户名获取用户信息"""
        query = """
        SELECT id, username, email, hashed_password, full_name, role, disabled, 
               created_at, updated_at, last_login
        FROM users WHERE username = %s
        """
        result = self.db.execute_query(query, (username,))
        return result[0] if result else None
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """根据邮箱获取用户信息"""
        query = """
        SELECT id, username, email, hashed_password, full_name, role, disabled, 
               created_at, updated_at, last_login
        FROM users WHERE email = %s
        """
        result = self.db.execute_query(query, (email,))
        return result[0] if result else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """根据用户ID获取用户信息"""
        query = """
        SELECT id, username, email, hashed_password, full_name, role, disabled, 
               created_at, updated_at, last_login
        FROM users WHERE id = %s
        """
        result = self.db.execute_query(query, (user_id,))
        return result[0] if result else None
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """验证用户身份"""
        user = self.get_user_by_username(username)
        if not user:
            return None
        
        if user['disabled']:
            logger.warning(f"尝试登录已禁用用户: {username}")
            return None
        
        if not verify_password(password, user['hashed_password']):
            logger.warning(f"用户密码验证失败: {username}")
            return None
        
        # 更新最后登录时间
        self.update_last_login(user['id'])
        
        logger.info(f"用户登录成功: {username}")
        return user
    
    def update_user(self, user_id: int, **kwargs) -> bool:
        """更新用户信息"""
        try:
            # 构建更新语句
            allowed_fields = ['email', 'full_name', 'role', 'disabled']
            update_fields = []
            update_values = []
            
            for field, value in kwargs.items():
                if field in allowed_fields and value is not None:
                    update_fields.append(f"{field} = %s")
                    update_values.append(value)
            
            if not update_fields:
                return False
            
            # 添加更新时间戳
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            update_values.append(user_id)
            
            query = f"""
            UPDATE users SET {', '.join(update_fields)}
            WHERE id = %s
            """
            
            affected_rows = self.db.execute_update(query, tuple(update_values))
            return affected_rows > 0
            
        except Exception as e:
            logger.error(f"用户更新失败: {e}")
            return False
    
    def update_password(self, user_id: int, new_password: str) -> bool:
        """更新用户密码"""
        try:
            hashed_password = get_password_hash(new_password)
            query = """
            UPDATE users SET hashed_password = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """
            affected_rows = self.db.execute_update(query, (hashed_password, user_id))
            return affected_rows > 0
        except Exception as e:
            logger.error(f"密码更新失败: {e}")
            return False
    
    def update_last_login(self, user_id: int) -> bool:
        """更新用户最后登录时间"""
        try:
            query = """
            UPDATE users SET last_login = CURRENT_TIMESTAMP
            WHERE id = %s
            """
            affected_rows = self.db.execute_update(query, (user_id,))
            return affected_rows > 0
        except Exception as e:
            logger.error(f"最后登录时间更新失败: {e}")
            return False
    
    def delete_user(self, user_id: int) -> bool:
        """删除用户（软删除，实际为禁用）"""
        try:
            # 首先检查用户是否存在
            user = self.get_user_by_id(user_id)
            if not user:
                return False
            
            # 如果用户已经是禁用状态，认为删除成功
            if user['disabled']:
                return True
            
            query = """
            UPDATE users SET disabled = TRUE, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """
            affected_rows = self.db.execute_update(query, (user_id,))
            
            if affected_rows > 0:
                logger.info(f"用户删除成功（软删除）: ID {user_id}, 用户名: {user['username']}")
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"用户删除失败: {e}")
            return False
    
    def get_all_users(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """获取所有用户列表"""
        query = """
        SELECT id, username, email, full_name, role, disabled, 
               created_at, updated_at, last_login
        FROM users
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """
        return self.db.execute_query(query, (limit, offset))
    
    def get_all_users_filtered(self, limit: int = 100, offset: int = 0, 
                              role: Optional[str] = None, disabled: Optional[bool] = None) -> List[Dict[str, Any]]:
        """获取所有用户列表（支持角色和状态筛选）"""
        # 基础查询
        base_query = """
        SELECT id, username, email, full_name, role, disabled, 
               created_at, updated_at, last_login
        FROM users
        WHERE 1=1
        """
        
        # 条件参数
        params = []
        
        # 添加角色筛选条件
        if role is not None and role in ['admin', 'user']:
            base_query += " AND role = %s"
            params.append(role)
        
        # 添加状态筛选条件
        if disabled is not None:
            base_query += " AND disabled = %s"
            params.append(disabled)
        
        # 添加排序和分页
        base_query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        return self.db.execute_query(base_query, tuple(params))
    
    def get_users_count(self) -> int:
        """获取用户总数"""
        query = "SELECT COUNT(*) as count FROM users"
        result = self.db.execute_query(query)
        return result[0]['count'] if result else 0
    
    def get_users_count_filtered(self, role: Optional[str] = None, disabled: Optional[bool] = None) -> int:
        """获取用户总数（支持角色和状态筛选）"""
        # 基础查询
        base_query = "SELECT COUNT(*) as count FROM users WHERE 1=1"
        
        # 条件参数
        params = []
        
        # 添加角色筛选条件
        if role is not None and role in ['admin', 'user']:
            base_query += " AND role = %s"
            params.append(role)
        
        # 添加状态筛选条件
        if disabled is not None:
            base_query += " AND disabled = %s"
            params.append(disabled)
        
        result = self.db.execute_query(base_query, tuple(params) if params else ())
        return result[0]['count'] if result else 0
    
    def get_active_users_count(self) -> int:
        """获取活跃用户数量（未禁用）"""
        query = "SELECT COUNT(*) as count FROM users WHERE disabled = FALSE"
        result = self.db.execute_query(query)
        return result[0]['count'] if result else 0
    
    def get_disabled_users_count(self) -> int:
        """获取禁用用户数量"""
        query = "SELECT COUNT(*) as count FROM users WHERE disabled = TRUE"
        result = self.db.execute_query(query)
        return result[0]['count'] if result else 0
    
    def get_admin_users_count(self) -> int:
        """获取管理员用户数量"""
        query = "SELECT COUNT(*) as count FROM users WHERE role = 'admin'"
        result = self.db.execute_query(query)
        return result[0]['count'] if result else 0
    
    def batch_delete_users(self, user_ids: List[int], current_user_id: int) -> Dict[str, int]:
        """批量删除用户（事务处理）"""
        success_count = 0
        failed_count = 0
        skipped_count = 0
        
        try:
            # 检查每个用户是否可以删除
            for user_id in user_ids:
                # 不能删除当前登录用户
                if user_id == current_user_id:
                    logger.warning(f"跳过删除当前登录用户: ID {user_id}")
                    skipped_count += 1
                    continue
                
                # 检查用户是否存在
                user = self.get_user_by_id(user_id)
                if not user:
                    logger.warning(f"用户不存在: ID {user_id}")
                    failed_count += 1
                    continue
                
                # 如果用户已经是禁用状态，认为删除成功
                if user['disabled']:
                    logger.info(f"用户已经是禁用状态: ID {user_id}, 用户名: {user['username']}")
                    success_count += 1
                    continue
                
                # 执行删除
                if self.delete_user(user_id):
                    success_count += 1
                else:
                    failed_count += 1
            
            logger.info(f"批量删除用户完成: 成功 {success_count}, 失败 {failed_count}, 跳过 {skipped_count}")
            return {
                "success": success_count,
                "failed": failed_count,
                "skipped": skipped_count,
                "total": len(user_ids)
            }
            
        except Exception as e:
            logger.error(f"批量删除用户失败: {e}")
            return {
                "success": success_count,
                "failed": failed_count,
                "skipped": skipped_count,
                "total": len(user_ids)
            }
    
    def search_users(self, search_term: str, limit: int = 100, offset: int = 0, 
                    role: Optional[str] = None, disabled: Optional[bool] = None) -> List[Dict[str, Any]]:
        """搜索用户（支持分页，新增角色和状态筛选）"""
        # 基础查询
        base_query = """
        SELECT id, username, email, full_name, role, disabled, 
               created_at, updated_at, last_login
        FROM users
        WHERE (username LIKE %s OR email LIKE %s OR full_name LIKE %s)
        """
        
        # 条件参数
        params = [f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"]
        
        # 添加角色筛选条件
        if role is not None and role in ['admin', 'user']:
            base_query += " AND role = %s"
            params.append(role)
        
        # 添加状态筛选条件
        if disabled is not None:
            base_query += " AND disabled = %s"
            params.append(disabled)
        
        # 添加排序和分页
        base_query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        return self.db.execute_query(base_query, tuple(params))
    
    def get_search_users_count(self, search_term: str, role: Optional[str] = None, 
                              disabled: Optional[bool] = None) -> int:
        """获取搜索用户数量（支持角色和状态筛选）"""
        # 基础查询
        base_query = """
        SELECT COUNT(*) as count 
        FROM users
        WHERE (username LIKE %s OR email LIKE %s OR full_name LIKE %s)
        """
        
        # 条件参数
        params = [f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"]
        
        # 添加角色筛选条件
        if role is not None and role in ['admin', 'user']:
            base_query += " AND role = %s"
            params.append(role)
        
        # 添加状态筛选条件
        if disabled is not None:
            base_query += " AND disabled = %s"
            params.append(disabled)
        
        result = self.db.execute_query(base_query, tuple(params))
        return result[0]['count'] if result else 0
    
    def create_default_admin(self, username: str = "admin", password: str = "admin123") -> Optional[Dict[str, Any]]:
        """创建默认管理员用户"""
        try:
            # 检查是否已存在管理员
            existing_admin = self.get_user_by_username(username)
            if existing_admin:
                logger.info(f"默认管理员用户已存在: {username}")
                return existing_admin
            
            # 创建管理员用户
            admin_user = self.create_user(
                username=username,
                password=password,
                email=f"{username}@admin.com",
                full_name="系统管理员",
                role="admin"
            )
            
            if admin_user:
                logger.info(f"默认管理员用户创建成功: {username}")
            
            return admin_user
            
        except Exception as e:
            logger.error(f"创建默认管理员失败: {e}")
            raise

# 创建全局用户管理器实例
user_manager = UserManager()