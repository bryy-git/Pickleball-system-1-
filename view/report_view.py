import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from database.db_connection import DBConnection


class ReportView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#0b1720")

        self.parent = parent
        self.chart_canvas = None
        self.summary_labels = {}

        self.setup_ui()
        self.refresh_dashboard()

    def setup_ui(self):
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 14))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Reports and Analytics",
            font=("Arial", 28, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 4))

        ctk.CTkLabel(
            header,
            text="Visualize reservation status, revenue, and service demand in one screen.",
            font=("Arial", 14),
            text_color="#a9bfd0"
        ).grid(row=1, column=0, sticky="w", padx=22, pady=(0, 18))

        controls = ctk.CTkFrame(header, fg_color="transparent")
        controls.grid(row=0, column=1, rowspan=2, sticky="e", padx=20)

        ctk.CTkButton(
            controls,
            text="Refresh Charts",
            width=150,
            height=40,
            corner_radius=14,
            fg_color="#1e6aa8",
            hover_color="#247dc8",
            command=self.refresh_dashboard
        ).grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            controls,
            text="Back",
            width=120,
            height=40,
            corner_radius=14,
            fg_color="#2c3945",
            hover_color="#415362",
            command=self.go_back
        ).grid(row=0, column=1, padx=6)

        summary_row = ctk.CTkFrame(self, fg_color="transparent")
        summary_row.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 14))
        summary_row.grid_columnconfigure((0, 1, 2), weight=1)

        for index, (key, title, color) in enumerate(
            [
                ("bookings", "Total Bookings", "#123725"),
                ("paid_revenue", "Paid Revenue", "#14304d"),
                ("pending", "Pending Bookings", "#4b3412"),
            ]
        ):
            card = ctk.CTkFrame(summary_row, fg_color=color, corner_radius=20)
            card.grid(row=0, column=index, sticky="ew", padx=8)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 14, "bold"),
                text_color="#d8e4ec"
            ).pack(anchor="w", padx=18, pady=(14, 4))

            value_label = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 26, "bold"),
                text_color="#f4f6f8"
            )
            value_label.pack(anchor="w", padx=18, pady=(0, 14))
            self.summary_labels[key] = value_label

        self.chart_frame = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        self.chart_frame.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 24))
        self.chart_frame.grid_columnconfigure(0, weight=1)
        self.chart_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self.chart_frame,
            text="Performance Overview",
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 4))

    def clear_chart(self):
        for widget in self.chart_frame.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

    def get_data(self):
        conn = DBConnection.get_connection()

        query = """
            SELECT
                r.status,
                r.service,
                IFNULL(p.amount, 0) AS amount,
                IFNULL(p.status, 'Unpaid') AS payment_status
            FROM reservations r
            LEFT JOIN payments p ON r.reservation_id = p.reservation_id
        """

        df = pd.read_sql(query, conn)
        conn.close()
        return df

    def draw_chart(self, fig):
        self.clear_chart()

        self.chart_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.chart_canvas.draw()
        self.chart_canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

    def refresh_dashboard(self):
        df = self.get_data()
        total_bookings = len(df.index)
        paid_revenue = float(df.loc[df["payment_status"] == "Paid", "amount"].sum()) if not df.empty else 0.0
        pending_bookings = int((df["status"] == "Pending").sum()) if not df.empty else 0

        self.summary_labels["bookings"].configure(text=str(total_bookings))
        self.summary_labels["paid_revenue"].configure(text=f"PHP {paid_revenue:.2f}")
        self.summary_labels["pending"].configure(text=str(pending_bookings))

        self.draw_analytics(df)

    def draw_analytics(self, df):
        fig, axes = plt.subplots(2, 2, figsize=(11.5, 7), facecolor="#102533")
        axes = axes.flatten()

        for ax in axes:
            ax.set_facecolor("#0d1f2c")
            for spine in ax.spines.values():
                spine.set_color("#4a6577")
            ax.tick_params(colors="#d8e4ec")

        if df.empty:
            for ax in axes:
                ax.text(0.5, 0.5, "No data available", ha="center", va="center", color="#f4f6f8", fontsize=14)
                ax.set_xticks([])
                ax.set_yticks([])
            fig.tight_layout(pad=2.0)
            self.draw_chart(fig)
            plt.close(fig)
            return

        status_counts = df["status"].value_counts()
        axes[0].bar(status_counts.index, status_counts.values, color=["#f0b43c", "#26b36b", "#dd5f68"])
        axes[0].set_title("Reservation Status", color="#f4f6f8")
        axes[0].set_ylabel("Count", color="#d8e4ec")

        service_counts = df["service"].value_counts()
        axes[1].bar(service_counts.index, service_counts.values, color="#3da0d1")
        axes[1].set_title("Service Popularity", color="#f4f6f8")
        axes[1].tick_params(axis="x", rotation=15)

        service_income = df.groupby("service")["amount"].sum().sort_values(ascending=False)
        axes[2].plot(service_income.index, service_income.values, marker="o", linewidth=2.5, color="#9b7bff")
        axes[2].set_title("Revenue by Service", color="#f4f6f8")
        axes[2].set_ylabel("PHP", color="#d8e4ec")
        axes[2].tick_params(axis="x", rotation=15)

        axes[3].pie(
            service_counts.values,
            labels=service_counts.index,
            autopct="%1.0f%%",
            colors=["#26b36b", "#3da0d1", "#f0b43c"],
            textprops={"color": "#f4f6f8", "fontsize": 10},
        )
        axes[3].set_title("Booking Mix", color="#f4f6f8")

        fig.tight_layout(pad=2.0)
        self.draw_chart(fig)
        plt.close(fig)

    def go_back(self):
        self.parent.show_dashboard(self.parent.current_user)
