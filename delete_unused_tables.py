import mysql.connector
from mysql.connector import Error

# 数据库连接信息
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '******',
    'database': 'ai_learning_platform'
}

try:
    # 连接到数据库
    connection = mysql.connector.connect(**db_config)
    if connection.is_connected():
        cursor = connection.cursor()
        
        # 删除无用的搜索历史表
        cursor.execute("DROP TABLE IF EXISTS notification_searchhistory")
        print("已删除 notification_searchhistory 表")
        
        # 提交更改
        connection.commit()
        
        # 列出数据库中所有表，以便验证
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print("\n数据库中的表:")
        for table in tables:
            print(table[0])
            
except Error as e:
    print(f"数据库操作错误: {e}")
finally:
    if connection.is_connected():
        cursor.close()
        connection.close()
        print("\n数据库连接已关闭")