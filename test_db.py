from database.db_connection import DBConnection


try:
    conn = DBConnection.get_connection()
    print("Database connection successful!")
    conn.close()
except Exception as e:
    print("Connection failed:")
    print(e)