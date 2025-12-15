import os
import uuid
import mysql.connector
from mysql.connector import Error
from contextlib import contextmanager
from typing import Optional, Dict, Any
import logging
import secrets

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.connection_config = {
            'host': os.getenv('DB_HOST', '127.0.0.1'),
            'port': int(os.getenv('DB_PORT', 3306)),
            'user': os.getenv('DB_USERNAME', 'root'),
            'password': os.getenv('DB_PASSWORD', 'root'),
            'database': os.getenv('DB_DATABASE', 'admin_system'),
            'charset': 'utf8mb4',
            'autocommit': True
        }
        
        # dify数据库配置（共用相同的连接参数，只切换数据库名）
        self.dify_config = self.connection_config.copy()
        self.dify_config['database'] = 'dify'
        
        self._test_connection()
        self._test_dify_connection()
        self._create_tables()
    
    def _test_connection(self):
        """测试数据库连接"""
        try:
            connection = mysql.connector.connect(**self.connection_config)
            if connection.is_connected():
                logger.info("数据库连接成功")
            connection.close()
        except Error as e:
            logger.error(f"数据库连接失败: {e}")
            raise
    
    def _test_dify_connection(self):
        """测试dify数据库连接"""
        try:
            connection = mysql.connector.connect(**self.dify_config)
            if connection.is_connected():
                logger.info("dify数据库连接成功")
            connection.close()
        except Error as e:
            logger.error(f"dify数据库连接失败: {e}")
            raise
    
    def _create_tables(self):
        """创建必要的表结构"""
        create_users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE,
            hashed_password VARCHAR(255) NOT NULL,
            full_name VARCHAR(100),
            role VARCHAR(20) DEFAULT 'user',
            disabled BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            last_login TIMESTAMP NULL,
            INDEX idx_username (username),
            INDEX idx_email (email)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        create_roles_table = """
        CREATE TABLE IF NOT EXISTS roles (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(50) UNIQUE NOT NULL,
            description VARCHAR(255),
            permissions JSON,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_name (name)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        create_user_roles_table = """
        CREATE TABLE IF NOT EXISTS user_roles (
            user_id INT,
            role_id INT,
            assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, role_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                cursor.execute(create_users_table)
                cursor.execute(create_roles_table)
                cursor.execute(create_user_roles_table)
                
                # 插入默认角色
                self._insert_default_roles(cursor)
                
                connection.commit()
                logger.info("数据库表创建成功")
        except Error as e:
            logger.error(f"创建数据库表失败: {e}")
            raise
    
    def _insert_default_roles(self, cursor):
        """插入默认角色"""
        default_roles = [
            ('admin', '系统管理员', '{"manage_users": true, "manage_system": true, "chat_access": true}'),
            ('user', '普通用户', '{"chat_access": true, "manage_profile": true}'),
            ('guest', '访客', '{"chat_access": false, "read_only": true}')
        ]
        
        for name, description, permissions in default_roles:
            cursor.execute(
                "INSERT IGNORE INTO roles (name, description, permissions) VALUES (%s, %s, %s)",
                (name, description, permissions)
            )
    
    @contextmanager
    def get_connection(self):
        """获取数据库连接的上下文管理器"""
        connection = None
        try:
            connection = mysql.connector.connect(**self.connection_config)
            yield connection
        except Error as e:
            logger.error(f"数据库连接错误: {e}")
            if connection:
                connection.rollback()
            raise
        finally:
            if connection and connection.is_connected():
                connection.close()
    
    @contextmanager
    def get_dify_connection(self):
        """获取dify数据库连接的上下文管理器"""
        connection = None
        try:
            connection = mysql.connector.connect(**self.dify_config)
            yield connection
        except Error as e:
            logger.error(f"dify数据库连接错误: {e}")
            if connection:
                connection.rollback()
            raise
        finally:
            if connection and connection.is_connected():
                connection.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> Optional[list]:
        """执行查询语句"""
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                cursor.execute(query, params)
                result = cursor.fetchall()
                cursor.close()
                return result
        except Error as e:
            logger.error(f"查询执行失败: {e}")
            raise
    
    def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """执行更新语句"""
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                cursor.execute(query, params)
                affected_rows = cursor.rowcount
                connection.commit()
                cursor.close()
                return affected_rows
        except Error as e:
            logger.error(f"更新执行失败: {e}")
            raise
    
    def execute_dify_query(self, query: str, params: Optional[tuple] = None) -> Optional[list]:
        """执行dify数据库查询语句"""
        try:
            with self.get_dify_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                cursor.execute(query, params)
                result = cursor.fetchall()
                cursor.close()
                return result
        except Error as e:
            logger.error(f"dify查询执行失败: {e}")
            raise
    
    def execute_dify_update(self, query: str, params: Optional[tuple] = None) -> int:
        """执行dify数据库更新语句"""
        try:
            with self.get_dify_connection() as connection:
                cursor = connection.cursor()
                cursor.execute(query, params)
                affected_rows = cursor.rowcount
                connection.commit()
                cursor.close()
                return affected_rows
        except Error as e:
            logger.error(f"dify更新执行失败: {e}")
            raise
    
    def get_all_agents(self) -> list:
        """获取所有智能体数据"""
        query = "SELECT id, name, description FROM apps"
        return self.execute_dify_query(query)
    
    def check_and_create_token(self, agent_id: str) -> dict:
        """检查并创建智能体的Token"""
        # 检查是否存在token
        query = "SELECT * FROM api_tokens WHERE app_id = %s"
        tokens = self.execute_dify_query(query, (agent_id,))
        
        if tokens:
            return {"exists": True, "token": tokens[0]["token"]}
        
        # 创建新token
        token = secrets.token_urlsafe(32)
        new_id = str(uuid.uuid4())
        fixed_tenant_id = "b099ac23-a4f4-4dce-93f3-4bf73ff9127d"
        insert_query = "INSERT INTO api_tokens (id, app_id, type, token, tenant_id) VALUES (%s, %s, %s, %s, %s)"
        self.execute_dify_update(insert_query, (new_id, agent_id, "app", token, fixed_tenant_id))
        
        return {"exists": False, "token": token}

# 创建全局数据库管理器实例
db_manager = DatabaseManager()