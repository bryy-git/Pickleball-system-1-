import mysql.connector


class DBConnection:
    @staticmethod
    def get_connection():
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="picklestop_db",
            port=4306
        )
        return connection