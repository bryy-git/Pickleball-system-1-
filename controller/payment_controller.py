from model.payment_model import PaymentModel
from controller.reservation_controller import ReservationController


class PaymentController:
    def save_payment(self, reservation_id, amount, method, reference_number):
        if reservation_id is None or reservation_id == "":
            return {
                "success": False,
                "message": "Reservation ID is required."
            }

        if not method:
            return {
                "success": False,
                "message": "Payment method is required."
            }

        try:
            reservation_id = int(reservation_id)
        except ValueError:
            return {
                "success": False,
                "message": "Reservation ID must be a number."
            }

        if not PaymentModel.reservation_exists(reservation_id):
            return {
                "success": False,
                "message": "Reservation ID does not exist."
            }

        try:
            expected_amount = ReservationController.get_total_for_reservation(reservation_id)
        except ValueError as e:
            return {
                "success": False,
                "message": str(e)
            }

        try:
            amount = float(amount)
        except ValueError:
            return {
                "success": False,
                "message": "Amount must be a valid number."
            }

        if amount < 0:
            return {
                "success": False,
                "message": "Amount cannot be negative."
            }

        if round(amount, 2) != round(expected_amount, 2):
            return {
                "success": False,
                "message": f"Exact payment required. Expected amount is {expected_amount:.2f}."
            }

        if method == "Cash":
            status = "Paid"
            reference_number = None
        elif method == "GCash":
            if not reference_number:
                return {
                    "success": False,
                    "message": "Reference number is required for GCash."
                }
            status = "Pending Verification"
        else:
            return {
                "success": False,
                "message": "Invalid payment method."
            }

        try:
            PaymentModel.save_payment(
                reservation_id,
                amount,
                method,
                status,
                reference_number
            )
        except Exception as e:
            return {
                "success": False,
                "message": str(e)
            }

        return {
            "success": True,
            "message": "Payment saved successfully."
        }

    def get_all_payments(self):
        return PaymentModel.get_all_payments()

    def verify_payment(self, payment_id):
        PaymentModel.update_payment_status(payment_id, "Paid")
        return {
            "success": True,
            "message": "Payment verified successfully."
        }

    def reject_payment(self, payment_id):
        PaymentModel.update_payment_status(payment_id, "Rejected")
        return {
            "success": True,
            "message": "Payment rejected."
        }

    def get_expected_amount(self, reservation_id):
        if reservation_id is None or reservation_id == "":
            return {
                "success": False,
                "message": "Reservation ID is required."
            }

        try:
            reservation_id = int(reservation_id)
        except ValueError:
            return {
                "success": False,
                "message": "Reservation ID must be a number."
            }

        try:
            amount = ReservationController.get_total_for_reservation(reservation_id)
        except ValueError as e:
            return {
                "success": False,
                "message": str(e)
            }

        return {
            "success": True,
            "amount": amount
        }
