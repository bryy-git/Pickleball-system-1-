import customtkinter as ctk
from tkinter import ttk, messagebox

from controller.payment_controller import PaymentController
from controller.reservation_controller import ReservationController


class PaymentView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#0b1720")

        self.parent = parent
        self.payment_controller = PaymentController()
        self.reservation_controller = ReservationController()
        self.summary_labels = {}

        self.setup_ui()
        self.refresh_all()

    def setup_ui(self):
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)
        self.configure_treeview_style()

        header = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 14))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Payment Management",
            font=("Arial", 28, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 4))

        ctk.CTkLabel(
            header,
            text="Collect exact payments, verify GCash references, and review the payment history.",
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
            command=self.refresh_all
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
        summary.grid_columnconfigure((0, 1, 2), weight=1)

        for index, (key, title, color) in enumerate(
            [
                ("for_collection", "Ready for Collection", "#123725"),
                ("pending_verify", "Pending Verification", "#4b3412"),
                ("paid_total", "Paid Records", "#14304d"),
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

        top_card = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        top_card.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 14))
        top_card.grid_columnconfigure(0, weight=1)
        top_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            top_card,
            text="Reservations Ready for Payment",
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 10))

        reservation_columns = (
            "Reservation ID",
            "Customer Name",
            "Date",
            "Time",
            "Service",
            "Hours",
            "Amount",
            "Reservation Status",
            "Payment Status"
        )

        top_table = ctk.CTkFrame(top_card, fg_color="transparent")
        top_table.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        top_table.grid_columnconfigure(0, weight=1)
        top_table.grid_rowconfigure(0, weight=1)

        self.reservation_tree = ttk.Treeview(top_table, columns=reservation_columns, show="headings", height=8)
        for column, width in zip(reservation_columns, [100, 150, 95, 90, 120, 65, 90, 140, 140]):
            self.reservation_tree.heading(column, text=column)
            self.reservation_tree.column(column, width=width, anchor="center")

        reservation_scroll = ttk.Scrollbar(top_table, orient="vertical", command=self.reservation_tree.yview)
        self.reservation_tree.configure(yscrollcommand=reservation_scroll.set)
        self.reservation_tree.grid(row=0, column=0, sticky="nsew")
        reservation_scroll.grid(row=0, column=1, sticky="ns")
        self.reservation_tree.bind("<<TreeviewSelect>>", self.fill_payment_form_from_selection)

        form_card = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        form_card.grid(row=3, column=0, sticky="ew", padx=24, pady=(0, 14))
        form_card.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        ctk.CTkLabel(
            form_card,
            text="Payment Entry",
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, columnspan=5, sticky="w", padx=18, pady=(16, 10))

        self.reservation_id_entry = ctk.CTkEntry(form_card, placeholder_text="Reservation ID", height=40)
        self.reservation_id_entry.grid(row=1, column=0, sticky="ew", padx=10, pady=8)

        self.amount_entry = ctk.CTkEntry(form_card, placeholder_text="Amount", height=40)
        self.amount_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=8)

        self.method_option = ctk.CTkOptionMenu(
            form_card,
            values=["Cash", "GCash"],
            height=40,
            command=self.on_method_change
        )
        self.method_option.grid(row=1, column=2, sticky="ew", padx=10, pady=8)
        self.method_option.set("Cash")

        self.reference_entry = ctk.CTkEntry(form_card, placeholder_text="GCash Reference Number", height=40)
        self.reference_entry.grid(row=1, column=3, sticky="ew", padx=10, pady=8)

        form_actions = ctk.CTkFrame(form_card, fg_color="transparent")
        form_actions.grid(row=1, column=4, sticky="ew", padx=10, pady=8)
        form_actions.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            form_actions,
            text="Save Payment",
            height=40,
            corner_radius=14,
            fg_color="#1b8f5a",
            hover_color="#22a568",
            command=self.save_payment
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            form_actions,
            text="Clear",
            height=40,
            corner_radius=14,
            fg_color="#2c3945",
            hover_color="#415362",
            command=self.clear_fields
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

        bottom_card = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        bottom_card.grid(row=4, column=0, sticky="nsew", padx=24, pady=(0, 24))
        bottom_card.grid_columnconfigure(0, weight=1)
        bottom_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            bottom_card,
            text="Payment Records",
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 10))

        payment_columns = (
            "Payment ID",
            "Reservation ID",
            "Customer Name",
            "Date",
            "Time",
            "Amount",
            "Method",
            "Reference No.",
            "Status"
        )

        bottom_table = ctk.CTkFrame(bottom_card, fg_color="transparent")
        bottom_table.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        bottom_table.grid_columnconfigure(0, weight=1)
        bottom_table.grid_rowconfigure(0, weight=1)

        self.payment_tree = ttk.Treeview(bottom_table, columns=payment_columns, show="headings", height=10)
        for column, width in zip(payment_columns, [90, 100, 150, 95, 85, 90, 85, 140, 140]):
            self.payment_tree.heading(column, text=column)
            self.payment_tree.column(column, width=width, anchor="center")

        payment_scroll = ttk.Scrollbar(bottom_table, orient="vertical", command=self.payment_tree.yview)
        self.payment_tree.configure(yscrollcommand=payment_scroll.set)
        self.payment_tree.grid(row=0, column=0, sticky="nsew")
        payment_scroll.grid(row=0, column=1, sticky="ns")

        footer_actions = ctk.CTkFrame(bottom_card, fg_color="transparent")
        footer_actions.grid(row=2, column=0, sticky="e", padx=18, pady=(0, 16))

        ctk.CTkButton(
            footer_actions,
            text="Verify",
            width=120,
            height=38,
            corner_radius=14,
            fg_color="#1b8f5a",
            hover_color="#22a568",
            command=self.verify_selected
        ).grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            footer_actions,
            text="Reject",
            width=120,
            height=38,
            corner_radius=14,
            fg_color="#b44a57",
            hover_color="#ca5d6a",
            command=self.reject_selected
        ).grid(row=0, column=1, padx=6)

        self.on_method_change("Cash")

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

    def load_reservations_for_payment(self):
        for row in self.reservation_tree.get_children():
            self.reservation_tree.delete(row)

        reservations = self.reservation_controller.get_reservations_for_payment()
        ready_for_collection = 0
        pending_verify = 0

        for reservation in reservations:
            if reservation["payment_status"] == "Pending Verification":
                pending_verify += 1
            else:
                ready_for_collection += 1

            self.reservation_tree.insert(
                "",
                "end",
                values=(
                    reservation["reservation_id"],
                    reservation["name"],
                    reservation["date"],
                    reservation["time"],
                    reservation["service"],
                    reservation["duration_hours"],
                    f"{reservation['amount']:.2f}",
                    reservation["reservation_status"],
                    reservation["payment_status"]
                )
            )

        self.summary_labels["for_collection"].configure(text=str(ready_for_collection))
        self.summary_labels["pending_verify"].configure(text=str(pending_verify))

    def fill_payment_form_from_selection(self, _event=None):
        selected = self.reservation_tree.selection()
        if not selected:
            return

        values = self.reservation_tree.item(selected[0], "values")
        self.reservation_id_entry.delete(0, "end")
        self.reservation_id_entry.insert(0, values[0])

        self.amount_entry.delete(0, "end")
        self.amount_entry.insert(0, values[6])

        if values[8] == "Pending Verification":
            self.method_option.set("GCash")
            self.on_method_change("GCash")
        else:
            self.method_option.set("Cash")
            self.on_method_change("Cash")

    def on_method_change(self, method):
        if method == "Cash":
            self.reference_entry.configure(state="normal")
            self.reference_entry.delete(0, "end")
            self.reference_entry.configure(state="disabled")
        else:
            self.reference_entry.configure(state="normal")

    def save_payment(self):
        result = self.payment_controller.save_payment(
            self.reservation_id_entry.get().strip(),
            self.amount_entry.get().strip(),
            self.method_option.get().strip(),
            self.reference_entry.get().strip()
        )

        if result["success"]:
            messagebox.showinfo("Success", result["message"])
            self.clear_fields()
            self.refresh_all()
        else:
            messagebox.showerror("Error", result["message"])

    def load_payments(self):
        for row in self.payment_tree.get_children():
            self.payment_tree.delete(row)

        payments = self.payment_controller.get_all_payments()
        paid_total = 0

        for payment in payments:
            if payment["status"] == "Paid":
                paid_total += 1

            self.payment_tree.insert(
                "",
                "end",
                values=(
                    payment["payment_id"],
                    payment["reservation_id"],
                    payment["name"],
                    payment["date"],
                    payment["time"],
                    payment["amount"],
                    payment["method"],
                    payment["reference_number"],
                    payment["status"]
                )
            )

        self.summary_labels["paid_total"].configure(text=str(paid_total))

    def get_selected_payment_id(self):
        selected = self.payment_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a payment first.")
            return None
        return self.payment_tree.item(selected[0], "values")[0]

    def verify_selected(self):
        payment_id = self.get_selected_payment_id()
        if payment_id is None:
            return
        result = self.payment_controller.verify_payment(payment_id)
        messagebox.showinfo("Success", result["message"])
        self.refresh_all()

    def reject_selected(self):
        payment_id = self.get_selected_payment_id()
        if payment_id is None:
            return
        result = self.payment_controller.reject_payment(payment_id)
        messagebox.showinfo("Success", result["message"])
        self.refresh_all()

    def clear_fields(self):
        self.reservation_id_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")
        self.method_option.set("Cash")
        self.reference_entry.configure(state="normal")
        self.reference_entry.delete(0, "end")
        self.on_method_change("Cash")

    def refresh_all(self):
        self.load_reservations_for_payment()
        self.load_payments()

    def go_back(self):
        self.parent.show_dashboard(self.parent.current_user)
