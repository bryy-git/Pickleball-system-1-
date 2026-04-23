from datetime import date as date_cls, datetime, timedelta

from model.customer_model import CustomerModel
from model.reservation_model import ReservationModel
from database.db_connection import DBConnection


class ReservationController:
    SERVICE_RATES = {
        "Court Rental": 150.0,
        "Coaching": 100.0,
        "Open Play": 200.0
    }
    OPEN_HOUR = 6
    CLOSE_HOUR = 22

    # =========================
    # CREATE RESERVATIONS
    # =========================

    def save_customer_reservation(self, name, contact, date, time, service, duration_hours, paddle_qty=0):
        return self._save_reservation(
            name, contact, date, time, service, duration_hours, paddle_qty, "Pending"
        )

    def save_admin_reservation(self, name, contact, date, time, service, duration_hours, paddle_qty=0):
        return self._save_reservation(
            name, contact, date, time, service, duration_hours, paddle_qty, "Confirmed"
        )

    def _save_reservation(self, name, contact, date, time, service, duration_hours, paddle_qty, status):
        if not name or not contact or not date or not time or not service:
            return {
                "success": False,
                "message": "Please fill in all required fields."
            }

        # Check if customer exists
        customer = CustomerModel.get_customer_by_name_and_contact(name, contact)

        if customer:
            customer_id = customer["customer_id"]
        else:
            customer_id = CustomerModel.create_customer(name, contact)

        try:
            duration_hours = int(duration_hours)
        except ValueError:
            return {
                "success": False,
                "message": "Duration must be a number."
            }

        try:
            paddle_qty = int(paddle_qty)
        except ValueError:
            return {
                "success": False,
                "message": "Paddle quantity must be a number."
            }

        if duration_hours <= 0:
            return {
                "success": False,
                "message": "Number of hours must be at least 1."
            }

        try:
            normalized_date = self.normalize_date(date)
        except ValueError:
            return {
                "success": False,
                "message": "Date must be in YYYY-MM-DD format."
            }

        try:
            normalized_time = self.normalize_time_input(time)
        except ValueError as error:
            return {
                "success": False,
                "message": str(error)
            }

        if not self.is_slot_available(normalized_date, normalized_time, duration_hours):
            return {
                "success": False,
                "message": "Selected date and time is already booked or outside business hours."
            }

        if paddle_qty < 0:
            return {
                "success": False,
                "message": "Paddle quantity cannot be negative."
            }

        # Save reservation
        reservation_id = ReservationModel.create_reservation(
            customer_id,
            normalized_date,
            normalized_time,
            service,
            duration_hours,
            paddle_qty,
            status
        )

        return {
            "success": True,
            "message": f"Reservation saved as {status}.",
            "reservation_id": reservation_id
        }

    # =========================
    # PRICING LOGIC
    # =========================

    @classmethod
    def calculate_total_amount(cls, service, duration_hours):
        hourly_rate = cls.SERVICE_RATES.get(service)

        if hourly_rate is None:
            raise ValueError("Invalid service selected.")

        try:
            duration_hours = int(duration_hours)
        except (TypeError, ValueError):
            raise ValueError("Number of hours must be a number.")

        if duration_hours <= 0:
            raise ValueError("Number of hours must be at least 1.")

        return round(hourly_rate * duration_hours, 2)

    @classmethod
    def get_total_for_reservation(cls, reservation_id):
        reservation = ReservationModel.get_reservation_by_id(reservation_id)

        if not reservation:
            raise ValueError("Reservation ID does not exist.")

        return cls.calculate_total_amount(
            reservation["service"],
            reservation["duration_hours"]
        )

    # =========================
    # FOR PAYMENT PAGE
    # =========================

    def get_reservations_for_payment(self):
        reservations = ReservationModel.get_reservations_for_payment()

        for reservation in reservations:
            try:
                reservation["amount"] = self.calculate_total_amount(
                    reservation["service"],
                    reservation["duration_hours"]
                )
            except ValueError:
                reservation["amount"] = 0.0

        return reservations

    def get_latest_reservation_id(self):
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT reservation_id FROM reservations ORDER BY reservation_id DESC LIMIT 1"
        cursor.execute(query)
        result = cursor.fetchone()

        cursor.close()
        conn.close()

        if result:
            return result["reservation_id"]
        return None

    # =========================
    # FETCH & UPDATE
    # =========================

    def get_all_reservations(self):
        return ReservationModel.get_all_reservations()

    # =========================
    # AVAILABILITY LOGIC
    # =========================

    @classmethod
    def normalize_date(cls, raw_date):
        return datetime.strptime(raw_date.strip(), "%Y-%m-%d").date().isoformat()

    @classmethod
    def normalize_time_input(cls, raw_time):
        value = raw_time.strip()

        if not value:
            raise ValueError("Time is required.")

        if ":" in value:
            parts = value.split(":")

            if len(parts) == 2:
                hour, minute = parts
                second = "00"
            elif len(parts) == 3:
                hour, minute, second = parts
            else:
                raise ValueError("Time must be a valid hour slot.")

            if not (hour.isdigit() and minute.isdigit() and second.isdigit()):
                raise ValueError("Time must contain numbers only.")

            hour = int(hour)
            minute = int(minute)
            second = int(second)
        else:
            digits = "".join(character for character in value if character.isdigit())

            if len(digits) not in (3, 4):
                raise ValueError("Use a time code like 600, 900, or 1300.")

            hour = int(digits[:-2])
            minute = int(digits[-2:])
            second = 0

        if minute != 0 or second != 0:
            raise ValueError("Only whole-hour bookings are allowed.")

        if hour < cls.OPEN_HOUR or hour >= cls.CLOSE_HOUR:
            raise ValueError("Time must be between 06:00 and 21:00.")

        return f"{hour:02d}:00:00"

    @classmethod
    def _hour_from_time(cls, raw_time):
        return int(str(raw_time).split(":")[0])

    @classmethod
    def get_active_reservations(cls):
        reservations = ReservationModel.get_active_reservations()
        normalized = []

        for reservation in reservations:
            try:
                reservation_date = cls.normalize_date(str(reservation["date"]))
                reservation_time = cls.normalize_time_input(str(reservation["time"]))
                duration = int(reservation.get("duration_hours", 1) or 1)
            except (ValueError, TypeError):
                continue

            normalized.append(
                {
                    "date": reservation_date,
                    "time": reservation_time,
                    "duration_hours": duration
                }
            )

        return normalized

    @classmethod
    def _build_reserved_ranges(cls, active_reservations=None):
        reserved_ranges = {}

        if active_reservations is None:
            active_reservations = cls.get_active_reservations()

        for reservation in active_reservations:
            date_key = reservation["date"]
            start_hour = cls._hour_from_time(reservation["time"])
            end_hour = start_hour + reservation["duration_hours"]
            reserved_ranges.setdefault(date_key, []).append((start_hour, end_hour))

        return reserved_ranges

    @classmethod
    def is_slot_available(cls, reservation_date, reservation_time, duration_hours, reserved_ranges=None):
        start_hour = cls._hour_from_time(reservation_time)
        end_hour = start_hour + duration_hours

        if end_hour > cls.CLOSE_HOUR:
            return False

        if reserved_ranges is None:
            reserved_ranges = cls._build_reserved_ranges()

        for existing_start, existing_end in reserved_ranges.get(reservation_date, []):
            overlaps = start_hour < existing_end and existing_start < end_hour
            if overlaps:
                return False

        return True

    @classmethod
    def get_available_time_slots(cls, reservation_date, duration_hours, reserved_ranges=None):
        try:
            duration_hours = int(duration_hours)
        except (TypeError, ValueError):
            duration_hours = 1

        if duration_hours <= 0:
            return []

        try:
            reservation_date = cls.normalize_date(reservation_date)
        except ValueError:
            return []

        slots = []
        last_start_hour = cls.CLOSE_HOUR - duration_hours

        for hour in range(cls.OPEN_HOUR, last_start_hour + 1):
            db_time = f"{hour:02d}:00:00"
            if cls.is_slot_available(reservation_date, db_time, duration_hours, reserved_ranges):
                slots.append(
                    {
                        "code": f"{hour}00",
                        "db_time": db_time,
                        "display": datetime.strptime(db_time, "%H:%M:%S").strftime("%I:%M %p")
                    }
                )

        return slots

    @classmethod
    def get_available_dates(cls, duration_hours, days_ahead=45, start_date=None, reserved_ranges=None):
        try:
            duration_hours = int(duration_hours)
        except (TypeError, ValueError):
            duration_hours = 1

        if duration_hours <= 0:
            return set()

        if start_date is None:
            start_date = date_cls.today()

        if reserved_ranges is None:
            reserved_ranges = cls._build_reserved_ranges()

        available_dates = set()

        for offset in range(days_ahead):
            current_date = (start_date + timedelta(days=offset)).isoformat()
            if cls.get_available_time_slots(current_date, duration_hours, reserved_ranges):
                available_dates.add(current_date)

        return available_dates

    def confirm_reservation(self, reservation_id):
        ReservationModel.update_status(reservation_id, "Confirmed")
        return {
            "success": True,
            "message": "Reservation confirmed."
        }

    def cancel_reservation(self, reservation_id):
        ReservationModel.update_status(reservation_id, "Cancelled")
        return {
            "success": True,
            "message": "Reservation cancelled."
        }
