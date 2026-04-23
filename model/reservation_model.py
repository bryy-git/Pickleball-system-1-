from database.db_connection import DBConnection


class ReservationModel:
    @staticmethod
    def ensure_duration_column():
        conn = DBConnection.get_connection()
        cursor = conn.cursor()

        cursor.execute("SHOW COLUMNS FROM reservations LIKE 'duration_hours'")
        column = cursor.fetchone()

        if not column:
            cursor.execute(
                """
                ALTER TABLE reservations
                ADD COLUMN duration_hours INT NOT NULL DEFAULT 1 AFTER time
                """
            )
            conn.commit()

        cursor.close()
        conn.close()

    @staticmethod
    def get_reservations_for_payment():
        ReservationModel.ensure_duration_column()
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                r.reservation_id,
                c.name,
                r.date,
                r.time,
                r.service,
                r.duration_hours,
                r.status AS reservation_status,
                IFNULL(p.status, 'Unpaid') AS payment_status
            FROM reservations r
            JOIN customers c ON r.customer_id = c.customer_id
            LEFT JOIN payments p ON r.reservation_id = p.reservation_id
            WHERE r.status IN ('Pending', 'Confirmed')
            ORDER BY r.date, r.time
        """
        cursor.execute(query)
        reservations = cursor.fetchall()

        cursor.close()
        conn.close()

        return reservations

    @staticmethod
    def get_reservation_by_id(reservation_id):
        ReservationModel.ensure_duration_column()
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT reservation_id, service, duration_hours, paddle_qty, status
            FROM reservations
            WHERE reservation_id = %s
        """
        cursor.execute(query, (reservation_id,))
        reservation = cursor.fetchone()

        cursor.close()
        conn.close()

        return reservation

    @staticmethod
    def check_existing_reservation(date, time):
        ReservationModel.ensure_duration_column()
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT * FROM reservations
            WHERE date = %s AND time = %s AND status IN ('Pending', 'Confirmed')
        """
        cursor.execute(query, (date, time))
        reservation = cursor.fetchone()

        cursor.close()
        conn.close()

        return reservation

    @staticmethod
    def create_reservation(customer_id, date, time, service, duration_hours, paddle_qty, status):
        ReservationModel.ensure_duration_column()
        conn = DBConnection.get_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO reservations (customer_id, date, time, service, duration_hours, paddle_qty, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        values = (customer_id, date, time, service, duration_hours, paddle_qty, status)
        cursor.execute(query, values)
        conn.commit()
        reservation_id = cursor.lastrowid

        cursor.close()
        conn.close()

        return reservation_id

    @staticmethod
    def get_all_reservations():
        ReservationModel.ensure_duration_column()
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                r.reservation_id,
                c.name,
                c.contact,
                r.date,
                r.time,
                r.service,
                r.duration_hours,
                r.paddle_qty,
                r.status,
                IFNULL(p.status, 'Unpaid') AS payment_status
            FROM reservations r
            JOIN customers c ON r.customer_id = c.customer_id
            LEFT JOIN payments p ON r.reservation_id = p.reservation_id
            ORDER BY r.date, r.time
        """
        cursor.execute(query)
        reservations = cursor.fetchall()

        cursor.close()
        conn.close()

        return reservations

    @staticmethod
    def get_active_reservations():
        ReservationModel.ensure_duration_column()
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT date, time, duration_hours, status
            FROM reservations
            WHERE status IN ('Pending', 'Confirmed')
            ORDER BY date, time
        """
        cursor.execute(query)
        reservations = cursor.fetchall()

        cursor.close()
        conn.close()

        return reservations

    @staticmethod
    def update_status(reservation_id, status):
        conn = DBConnection.get_connection()
        cursor = conn.cursor()

        query = "UPDATE reservations SET status = %s WHERE reservation_id = %s"
        cursor.execute(query, (status, reservation_id))
        conn.commit()

        cursor.close()
        conn.close()
