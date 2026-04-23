from database.db_connection import DBConnection


class UserModel:
    @staticmethod
    def login(username, password):
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM users WHERE username=%s AND password=%s"
        cursor.execute(query, (username, password))

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        return user