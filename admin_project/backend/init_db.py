#!/usr/bin/env python3
"""
数据库初始化脚本
"""
import mysql.connector
from mysql.connector import Error
import os
import sys

def create_database():
    """创建数据库"""
    try:
        # 连接到MySQL服务器（不指定数据库）
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', '127.0.0.1'),
            port=int(os.getenv('DB_PORT', '3306')),
            user=os.getenv('DB_USERNAME', 'root'),
            password=os.getenv('DB_PASSWORD', 'root')
        )
        
        cursor = connection.cursor()
        
        # 创建数据库
        database_name = os.getenv('DB_DATABASE', 'admin_system')
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
        print(f"数据库 '{database_name}' 创建成功")
        
        cursor.close()
        connection.close()
        return True
        
    except Error as e:
        print(f"创建数据库失败: {e}")
        return False

if __name__ == "__main__":
    # 加载环境变量
    from dotenv import load_dotenv
    load_dotenv('/Users/qingguo/Documents/project/coz/langserve_project/.env')
    
    if create_database():
        print("数据库初始化完成")
    else:
        print("数据库初始化失败")
        sys.exit(1)