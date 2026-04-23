from database.db_connection import DBConnection


class CustomerModel:
    @staticmethod
    def create_customer(name, contact):
        conn = DBConnection.get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO customers (name, contact) VALUES (%s, %s)"
        cursor.execute(query, (name, contact))
        conn.commit()

        customer_id = cursor.lastrowid

        cursor.close()
        conn.close()

        return customer_id

    @staticmethod
    def get_customer_by_name_and_contact(name, contact):
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM customers WHERE name=%s AND contact=%s"
        cursor.execute(query, (name, contact))
        customer = cursor.fetchone()

        cursor.close()
        conn.close()

        return customer