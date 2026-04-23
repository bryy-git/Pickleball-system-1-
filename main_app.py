import customtkinter as ctk

from view.home_view import HomeView
from view.login_view import LoginView
from view.dashboard_view import DashboardView
from view.customer_booking_view import CustomerBookingView
from view.reservation_list_view import ReservationListView
from view.payment_view import PaymentView
from view.report_view import ReportView


class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Picklestop System")
        self.geometry("1360x820")
        self.minsize(1180, 720)
        self.configure(fg_color="#0b1720")

        self.current_frame = None
        self.current_user = None

        self.show_home()

    def clear_frame(self):
        if self.current_frame is not None:
            self.current_frame.destroy()

    def show_home(self):
        self.clear_frame()
        self.current_frame = HomeView(self)
        self.current_frame.pack(fill="both", expand=True)

    def show_login(self):
        self.clear_frame()
        self.current_frame = LoginView(self)
        self.current_frame.pack(fill="both", expand=True)

    def show_dashboard(self, user):
        self.clear_frame()
        self.current_user = user
        self.current_frame = DashboardView(self, user)
        self.current_frame.pack(fill="both", expand=True)

    def show_customer_booking(self):
        self.clear_frame()
        self.current_frame = CustomerBookingView(self)
        self.current_frame.pack(fill="both", expand=True)

    def show_reservations(self):
        self.clear_frame()
        self.current_frame = ReservationListView(self)
        self.current_frame.pack(fill="both", expand=True)

    def show_payments(self):
        self.clear_frame()
        self.current_frame = PaymentView(self)
        self.current_frame.pack(fill="both", expand=True)

    def show_reports(self):
        self.clear_frame()
        self.current_frame = ReportView(self)
        self.current_frame.pack(fill="both", expand=True)
