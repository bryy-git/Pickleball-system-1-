import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from database.db_connection import DBConnection


class DashboardView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color="#0b1720")

        self.parent = parent
        self.user = user
        self.chart_canvas = None
        self.metric_cards = {}

        self.setup_ui()
        self.refresh_dashboard()

    def setup_ui(self):
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure(0, weight=5)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(1, weight=1)

        self.build_header()
        self.build_main_content()

    def build_header(self):
        header = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(24, 14))
        header.grid_columnconfigure(0, weight=1)

        username = self.user.get("username", "Admin")
        full_name = self.user.get("full_name") or "Operations Team"

        ctk.CTkLabel(
            header,
            text=f"Welcome back, {username}",
            font=("Arial", 30, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=24, pady=(20, 2))

        ctk.CTkLabel(
            header,
            text=f"{full_name} | Picklestop admin command center",
            font=("Arial", 14),
            text_color="#a9bfd0"
        ).grid(row=1, column=0, sticky="w", padx=24, pady=(0, 18))

        action_bar = ctk.CTkFrame(header, fg_color="transparent")
        action_bar.grid(row=0, column=1, rowspan=2, sticky="e", padx=20)

        actions = [
            ("Reservations", "#1b8f5a", "#22a568", self.open_reservation_list, "#f4f6f8"),
            ("Payments", "#265f94", "#2f73b2", self.open_payments, "#f4f6f8"),
            ("Reports", "#d79921", "#ebb23c", self.open_reports, "#18222d"),
            ("Logout", "#2c3945", "#415362", self.logout, "#f4f6f8"),
        ]

        for index, (label, fg, hover, command, text_color) in enumerate(actions):
            ctk.CTkButton(
                action_bar,
                text=label,
                width=140 if label != "Logout" else 120,
                height=42,
                corner_radius=16,
                fg_color=fg,
                hover_color=hover,
                text_color=text_color,
                command=command
            ).grid(row=0, column=index, padx=6)

    def build_main_content(self):
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=1, column=0, sticky="nsew", padx=(24, 12), pady=(0, 24))
        left.grid_columnconfigure((0, 1), weight=1)
        left.grid_rowconfigure(2, weight=1)

        metric_specs = [
            ("total_reservations", "Total Reservations", "#133425"),
            ("confirmed", "Confirmed Bookings", "#14304d"),
            ("pending_payments", "Pending Payments", "#4b3412"),
            ("revenue", "Revenue Collected", "#34204d"),
        ]

        for index, (key, title, color) in enumerate(metric_specs):
            card = ctk.CTkFrame(left, fg_color=color, corner_radius=22)
            card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=8, pady=8)
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 14, "bold"),
                text_color="#c9d7e1"
            ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 4))

            value_label = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 30, "bold"),
                text_color="#f6f7f8"
            )
            value_label.grid(row=1, column=0, sticky="w", padx=18, pady=(0, 2))

            hint_label = ctk.CTkLabel(
                card,
                text="",
                font=("Arial", 12),
                text_color="#99aebb"
            )
            hint_label.grid(row=2, column=0, sticky="w", padx=18, pady=(0, 16))

            self.metric_cards[key] = {"value": value_label, "hint": hint_label}

        chart_card = ctk.CTkFrame(left, fg_color="#102533", corner_radius=22)
        chart_card.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=8, pady=8)
        chart_card.grid_rowconfigure(1, weight=1)
        chart_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            chart_card,
            text="Reservation Status Snapshot",
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 2))

        self.chart_host = ctk.CTkFrame(chart_card, fg_color="transparent")
        self.chart_host.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 10))

        side = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        side.grid(row=1, column=1, sticky="nsew", padx=(12, 24), pady=(0, 24))
        side.grid_columnconfigure(0, weight=1)
        side.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            side,
            text="Operational Highlights",
            font=("Arial", 20, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 8))

        self.highlights_box = ctk.CTkTextbox(
            side,
            fg_color="#0e1f2c",
            corner_radius=18,
            border_width=0,
            text_color="#d9e4eb",
            font=("Arial", 14),
            wrap="word"
        )
        self.highlights_box.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 18))

        quick_actions = ctk.CTkFrame(side, fg_color="#0e1f2c", corner_radius=18)
        quick_actions.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        quick_actions.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            quick_actions,
            text="Quick Actions",
            font=("Arial", 16, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 10))

        for index, (label, command) in enumerate(
            [
                ("Open Reservation Queue", self.open_reservation_list),
                ("Review Pending Payments", self.open_payments),
                ("Open Analytics Report", self.open_reports),
            ],
            start=1,
        ):
            ctk.CTkButton(
                quick_actions,
                text=label,
                height=40,
                corner_radius=14,
                fg_color="#1e6aa8",
                hover_color="#247dc8",
                command=command
            ).grid(row=index, column=0, sticky="ew", padx=16, pady=(0, 10))

    def get_dashboard_stats(self):
        conn = DBConnection.get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_reservations,
                SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) AS confirmed_count,
                SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending_count,
                SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_count
            FROM reservations
            """
        )
        reservation_stats = cursor.fetchone() or {}

        cursor.execute(
            """
            SELECT
                SUM(CASE WHEN status = 'Pending Verification' THEN 1 ELSE 0 END) AS pending_payments,
                SUM(CASE WHEN status = 'Paid' THEN amount ELSE 0 END) AS revenue
            FROM payments
            """
        )
        payment_stats = cursor.fetchone() or {}

        cursor.execute(
            """
            SELECT service, COUNT(*) AS total
            FROM reservations
            GROUP BY service
            ORDER BY total DESC
            LIMIT 1
            """
        )
        top_service = cursor.fetchone()

        cursor.close()
        conn.close()

        return {
            "total_reservations": reservation_stats.get("total_reservations") or 0,
            "confirmed": reservation_stats.get("confirmed_count") or 0,
            "pending": reservation_stats.get("pending_count") or 0,
            "cancelled": reservation_stats.get("cancelled_count") or 0,
            "pending_payments": payment_stats.get("pending_payments") or 0,
            "revenue": float(payment_stats.get("revenue") or 0),
            "top_service": top_service["service"] if top_service else "No bookings yet",
        }

    def refresh_dashboard(self):
        stats = self.get_dashboard_stats()

        self.metric_cards["total_reservations"]["value"].configure(text=str(stats["total_reservations"]))
        self.metric_cards["total_reservations"]["hint"].configure(
            text=f"{stats['pending']} pending | {stats['cancelled']} cancelled"
        )

        self.metric_cards["confirmed"]["value"].configure(text=str(stats["confirmed"]))
        self.metric_cards["confirmed"]["hint"].configure(text=f"Top service: {stats['top_service']}")

        self.metric_cards["pending_payments"]["value"].configure(text=str(stats["pending_payments"]))
        self.metric_cards["pending_payments"]["hint"].configure(text="Payments waiting for admin review")

        self.metric_cards["revenue"]["value"].configure(text=f"PHP {stats['revenue']:.2f}")
        self.metric_cards["revenue"]["hint"].configure(text="Paid transactions only")

        self.render_status_chart(stats)
        self.update_highlights(stats)

    def render_status_chart(self, stats):
        if self.chart_canvas is not None:
            self.chart_canvas.get_tk_widget().destroy()

        labels = ["Pending", "Confirmed", "Cancelled"]
        values = [stats["pending"], stats["confirmed"], stats["cancelled"]]
        colors = ["#f0b43c", "#26b36b", "#dd5f68"]

        fig, ax = plt.subplots(figsize=(5.8, 2.8), facecolor="#102533")
        ax.bar(labels, values, color=colors, width=0.55)
        ax.set_facecolor("#102533")
        ax.tick_params(axis="x", colors="#d7e1e8", labelsize=10)
        ax.tick_params(axis="y", colors="#9eb3c0", labelsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#476172")
        ax.spines["bottom"].set_color("#476172")
        ax.set_ylabel("Count", color="#d7e1e8")
        ax.set_title("Current reservation distribution", color="#f4f6f8", pad=10)

        for index, value in enumerate(values):
            ax.text(index, value + 0.1, str(value), ha="center", color="#f4f6f8", fontsize=10)

        fig.tight_layout()

        self.chart_canvas = FigureCanvasTkAgg(fig, master=self.chart_host)
        self.chart_canvas.draw()
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)
        plt.close(fig)

    def update_highlights(self, stats):
        lines = [
            f"Total reservations recorded: {stats['total_reservations']}.",
            f"Confirmed bookings: {stats['confirmed']}. Pending bookings: {stats['pending']}.",
            f"Payments waiting for verification: {stats['pending_payments']}.",
            f"Revenue already collected: PHP {stats['revenue']:.2f}.",
            f"Most booked service right now: {stats['top_service']}.",
        ]

        self.highlights_box.configure(state="normal")
        self.highlights_box.delete("1.0", "end")
        self.highlights_box.insert("end", "\n\n".join(lines))
        self.highlights_box.configure(state="disabled")

    def open_reservation_list(self):
        self.parent.show_reservations()

    def open_payments(self):
        self.parent.show_payments()

    def open_reports(self):
        self.parent.show_reports()

    def logout(self):
        self.parent.show_login()
