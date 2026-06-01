import MySQLdb

# 尝试连接MySQL数据库
try:
    db = MySQLdb.connect(
        host='localhost',
        user='root',
        password='******',
        db='ai_learning_platform',
        charset='utf8mb4'
    )
    print("MySQL连接成功！")
    
    # 创建游标对象
    cursor = db.cursor()
    
    # 查看所有表
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    print(f"数据库中共有 {len(tables)} 张表：")
    for table in tables:
        print(f"- {table[0]}")
    
    # 关闭连接
    cursor.close()
    db.close()
    
except Exception as e:
    print(f"MySQL连接或查询失败: {str(e)}")
