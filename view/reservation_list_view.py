import customtkinter as ctk
from tkinter import ttk, messagebox

from controller.reservation_controller import ReservationController


class ReservationListView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#0b1720")

        self.parent = parent
        self.controller = ReservationController()
        self.summary_labels = {}

        self.setup_ui()
        self.load_reservations()

    def setup_ui(self):
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self.configure_treeview_style()

        header = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 14))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Reservation Management",
            font=("Arial", 28, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 4))

        ctk.CTkLabel(
            header,
            text="Create walk-in bookings, review reservation status, and manage payment follow-up.",
            font=("Arial", 14),
            text_color="#a9bfd0"
        ).grid(row=1, column=0, sticky="w", padx=22, pady=(0, 18))

        controls = ctk.CTkFrame(header, fg_color="transparent")
        controls.grid(row=0, column=1, rowspan=2, sticky="e", padx=20)

        ctk.CTkButton(
            controls,
            text="Refresh",
            width=120,
            height=40,
            corner_radius=14,
            fg_color="#1e6aa8",
            hover_color="#247dc8",
            command=self.load_reservations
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

        summary = ctk.CTkFrame(self, fg_color="transparent")
        summary.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 14))
        summary.grid_columnconfigure((0, 1, 2, 3), weight=1)

        for index, (key, title, color) in enumerate(
            [
                ("total", "Total", "#123725"),
                ("pending", "Pending", "#4b3412"),
                ("confirmed", "Confirmed", "#14304d"),
                ("cancelled", "Cancelled", "#4d2329"),
            ]
        ):
            card = ctk.CTkFrame(summary, fg_color=color, corner_radius=20)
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

        form_card = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        form_card.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 14))
        form_card.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(
            form_card,
            text="Add Reservation",
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, columnspan=4, sticky="w", padx=18, pady=(16, 10))

        self.name_entry = ctk.CTkEntry(form_card, placeholder_text="Customer Name", height=40)
        self.name_entry.grid(row=1, column=0, sticky="ew", padx=10, pady=8)

        self.contact_entry = ctk.CTkEntry(form_card, placeholder_text="Contact Number", height=40)
        self.contact_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=8)

        self.date_entry = ctk.CTkEntry(form_card, placeholder_text="Date (YYYY-MM-DD)", height=40)
        self.date_entry.grid(row=1, column=2, sticky="ew", padx=10, pady=8)

        self.time_entry = ctk.CTkEntry(form_card, placeholder_text="Time (HH:MM or 1300)", height=40)
        self.time_entry.grid(row=1, column=3, sticky="ew", padx=10, pady=8)

        self.service_option = ctk.CTkOptionMenu(
            form_card,
            values=["Court Rental", "Coaching", "Open Play"],
            height=40
        )
        self.service_option.grid(row=2, column=0, sticky="ew", padx=10, pady=8)

        self.hours_entry = ctk.CTkEntry(form_card, placeholder_text="Hours", height=40)
        self.hours_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=8)
        self.hours_entry.insert(0, "1")

        self.paddle_entry = ctk.CTkEntry(form_card, placeholder_text="Paddle Qty", height=40)
        self.paddle_entry.grid(row=2, column=2, sticky="ew", padx=10, pady=8)
        self.paddle_entry.insert(0, "0")

        action_strip = ctk.CTkFrame(form_card, fg_color="transparent")
        action_strip.grid(row=2, column=3, sticky="ew", padx=10, pady=8)
        action_strip.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            action_strip,
            text="Add Reservation",
            height=40,
            corner_radius=14,
            fg_color="#1b8f5a",
            hover_color="#22a568",
            command=self.add_reservation
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            action_strip,
            text="Clear",
            height=40,
            corner_radius=14,
            fg_color="#2c3945",
            hover_color="#415362",
            command=self.clear_form
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

        table_card = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        table_card.grid(row=3, column=0, sticky="nsew", padx=24, pady=(0, 24))
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            table_card,
            text="Reservation Queue",
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 10))

        columns = (
            "ID",
            "Name",
            "Contact",
            "Date",
            "Time",
            "Service",
            "Hours",
            "Paddle Qty",
            "Reservation Status",
            "Payment Status"
        )

        table_frame = ctk.CTkFrame(table_card, fg_color="transparent")
        table_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)

        widths = [60, 150, 130, 95, 95, 120, 70, 90, 140, 130]
        for column, width in zip(columns, widths):
            self.tree.heading(column, text=column)
            self.tree.column(column, width=width, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        footer_actions = ctk.CTkFrame(table_card, fg_color="transparent")
        footer_actions.grid(row=2, column=0, sticky="e", padx=18, pady=(0, 16))

        ctk.CTkButton(
            footer_actions,
            text="Confirm",
            width=130,
            height=38,
            corner_radius=14,
            fg_color="#1b8f5a",
            hover_color="#22a568",
            command=self.confirm_selected
        ).grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            footer_actions,
            text="Cancel",
            width=130,
            height=38,
            corner_radius=14,
            fg_color="#b44a57",
            hover_color="#ca5d6a",
            command=self.cancel_selected
        ).grid(row=0, column=1, padx=6)

    def configure_treeview_style(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview",
            background="#0d1f2c",
            foreground="#e6eef4",
            fieldbackground="#0d1f2c",
            borderwidth=0,
            rowheight=30
        )
        style.map("Treeview", background=[("selected", "#1e6aa8")])
        style.configure(
            "Treeview.Heading",
            background="#173549",
            foreground="#f4f6f8",
            relief="flat",
            font=("Arial", 10, "bold")
        )

    def add_reservation(self):
        result = self.controller.save_admin_reservation(
            self.name_entry.get().strip(),
            self.contact_entry.get().strip(),
            self.date_entry.get().strip(),
            self.time_entry.get().strip(),
            self.service_option.get().strip(),
            self.hours_entry.get().strip(),
            self.paddle_entry.get().strip()
        )

        if result["success"]:
            messagebox.showinfo("Success", result["message"])
            self.clear_form()
            self.load_reservations()
        else:
            messagebox.showerror("Error", result["message"])

    def load_reservations(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        reservations = self.controller.get_all_reservations()
        pending_count = 0
        confirmed_count = 0
        cancelled_count = 0

        for reservation in reservations:
            status = reservation["status"]
            if status == "Pending":
                pending_count += 1
            elif status == "Confirmed":
                confirmed_count += 1
            elif status == "Cancelled":
                cancelled_count += 1

            self.tree.insert(
                "",
                "end",
                values=(
                    reservation["reservation_id"],
                    reservation["name"],
                    reservation["contact"],
                    reservation["date"],
                    reservation["time"],
                    reservation["service"],
                    reservation["duration_hours"],
                    reservation["paddle_qty"],
                    reservation["status"],
                    reservation["payment_status"]
                )
            )

        self.summary_labels["total"].configure(text=str(len(reservations)))
        self.summary_labels["pending"].configure(text=str(pending_count))
        self.summary_labels["confirmed"].configure(text=str(confirmed_count))
        self.summary_labels["cancelled"].configure(text=str(cancelled_count))

    def get_selected_reservation_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a reservation first.")
            return None
        return self.tree.item(selected[0], "values")[0]

    def confirm_selected(self):
        reservation_id = self.get_selected_reservation_id()
        if reservation_id is None:
            return
        result = self.controller.confirm_reservation(reservation_id)
        messagebox.showinfo("Success", result["message"])
        self.load_reservations()

    def cancel_selected(self):
        reservation_id = self.get_selected_reservation_id()
        if reservation_id is None:
            return
        result = self.controller.cancel_reservation(reservation_id)
        messagebox.showinfo("Success", result["message"])
        self.load_reservations()

    def clear_form(self):
        self.name_entry.delete(0, "end")
        self.contact_entry.delete(0, "end")
        self.date_entry.delete(0, "end")
        self.time_entry.delete(0, "end")
        self.service_option.set("Court Rental")
        self.hours_entry.delete(0, "end")
        self.hours_entry.insert(0, "1")
        self.paddle_entry.delete(0, "end")
        self.paddle_entry.insert(0, "0")

    def go_back(self):
        self.parent.show_dashboard(self.parent.current_user)
