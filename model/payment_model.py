from database.db_connection import DBConnection


class PaymentModel:
    @staticmethod
    def reservation_exists(reservation_id):
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM reservations WHERE reservation_id = %s"
        cursor.execute(query, (reservation_id,))
        reservation = cursor.fetchone()

        cursor.close()
        conn.close()

        return reservation is not None

    @staticmethod
    def get_payment_by_reservation_id(reservation_id):
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM payments WHERE reservation_id = %s"
        cursor.execute(query, (reservation_id,))
        payment = cursor.fetchone()

        cursor.close()
        conn.close()

        return payment

    @staticmethod
    def save_payment(reservation_id, amount, method, status, reference_number):
        existing_payment = PaymentModel.get_payment_by_reservation_id(reservation_id)

        conn = DBConnection.get_connection()
        cursor = conn.cursor()

        if existing_payment:
            query = """
                UPDATE payments
                SET amount = %s, method = %s, status = %s, reference_number = %s
                WHERE reservation_id = %s
            """
            cursor.execute(
                query,
                (amount, method, status, reference_number, reservation_id)
            )
        else:
            query = """
                INSERT INTO payments (reservation_id, amount, method, status, reference_number)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(
                query,
                (reservation_id, amount, method, status, reference_number)
            )

        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def get_all_payments():
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                p.payment_id,
                p.reservation_id,
                c.name,
                r.date,
                r.time,
                p.amount,
                p.method,
                p.reference_number,
                p.status
            FROM payments p
            JOIN reservations r ON p.reservation_id = r.reservation_id
            JOIN customers c ON r.customer_id = c.customer_id
            ORDER BY p.payment_id DESC
        """
        cursor.execute(query)
        payments = cursor.fetchall()

        cursor.close()
        conn.close()

        return payments

    @staticmethod
    def update_payment_status(payment_id, status):
        conn = DBConnection.get_connection()
        cursor = conn.cursor()

        query = "UPDATE payments SET status = %s WHERE payment_id = %s"
        cursor.execute(query, (status, payment_id))

        conn.commit()
        cursor.close()
        conn.close()