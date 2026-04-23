import calendar
from datetime import date as date_cls, datetime
import customtkinter as ctk
from tkinter import messagebox

from controller.payment_controller import PaymentController
from controller.reservation_controller import ReservationController


class CustomerBookingView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#0b1720")

        self.parent = parent
        self.reservation_controller = ReservationController()
        self.payment_controller = PaymentController()
        self.calendar_year = date_cls.today().year
        self.calendar_month = date_cls.today().month
        self.available_dates = set()
        self.available_slots = []
        self.time_slot_buttons = []
        self.reserved_ranges = {}
        self.selected_time_value = ""
        self.selected_service = "Court Rental"
        self.service_cards = {}
        self.service_card_labels = {}
        self.summary_value_labels = {}

        self.setup_ui()

    def setup_ui(self):
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure(0, weight=5)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(1, weight=1)

        self.build_header()
        self.build_form_panel()
        self.build_schedule_panel()

        self.refresh_availability()
        self.update_total_amount()
        self.update_service_highlight()
        self.update_booking_summary()

    def build_header(self):
        header = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(24, 14))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Book Your Picklestop Session",
            font=("Arial", 30, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 4))

        ctk.CTkLabel(
            header,
            text="Choose a service, review live availability, and submit your GCash-backed reservation in one flow.",
            font=("Arial", 14),
            text_color="#a9bfd0"
        ).grid(row=1, column=0, sticky="w", padx=22, pady=(0, 18))

        ctk.CTkButton(
            header,
            text="Back to Home",
            width=150,
            height=42,
            corner_radius=16,
            fg_color="#2c3945",
            hover_color="#415362",
            command=self.go_back
        ).grid(row=0, column=1, rowspan=2, padx=20)

    def build_form_panel(self):
        form_panel = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        form_panel.grid(row=1, column=0, sticky="nsew", padx=(24, 12), pady=(0, 24))
        form_panel.grid_columnconfigure(0, weight=1)
        form_panel.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            form_panel,
            text="Booking Details",
            font=("Arial", 22, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 10))

        content = ctk.CTkScrollableFrame(form_panel, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        content.grid_columnconfigure(0, weight=1)

        details_card = ctk.CTkFrame(content, fg_color="#0d1f2c", corner_radius=20)
        details_card.grid(row=0, column=0, sticky="ew", padx=12, pady=(8, 12))
        details_card.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            details_card,
            text="Customer Information",
            font=("Arial", 17, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(16, 10))

        self.name_entry = self.build_labeled_entry(details_card, "Full Name", 1, 0)
        self.contact_entry = self.build_labeled_entry(details_card, "Contact Number", 1, 1)

        self.date_entry = self.build_labeled_entry(details_card, "Selected Date", 3, 0, readonly=True)
        self.selected_time_entry = self.build_labeled_entry(details_card, "Selected Time", 3, 1, readonly=True)

        self.time_preview_label = ctk.CTkLabel(
            details_card,
            text="Choose a date in the calendar, then click an available slot.",
            font=("Arial", 12),
            text_color="#9eb3c0",
            justify="left"
        )
        self.time_preview_label.grid(row=5, column=0, columnspan=2, sticky="w", padx=18, pady=(0, 16))

        service_card = ctk.CTkFrame(content, fg_color="#0d1f2c", corner_radius=20)
        service_card.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 12))
        service_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            service_card,
            text="Service and Duration",
            font=("Arial", 17, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(16, 12))

        self.selected_service_label = ctk.CTkLabel(
            service_card,
            text=f"Selected Service: {self.selected_service}",
            font=("Arial", 14, "bold"),
            text_color="#9ed2ff"
        )
        self.selected_service_label.grid(row=1, column=0, sticky="w", padx=18, pady=(0, 12))

        service_rates = ctk.CTkFrame(service_card, fg_color="transparent")
        service_rates.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 12))
        service_rates.grid_columnconfigure((0, 1, 2), weight=1)

        for index, (service, rate) in enumerate(self.reservation_controller.SERVICE_RATES.items()):
            card = ctk.CTkFrame(service_rates, fg_color="#132a38", corner_radius=16)
            card.grid(row=0, column=index, sticky="ew", padx=6)
            card.grid_columnconfigure(0, weight=1)

            title = ctk.CTkLabel(
                card,
                text=service,
                font=("Arial", 14, "bold"),
                text_color="#f4f6f8"
            )
            title.grid(row=0, column=0, sticky="w", padx=14, pady=(12, 4))

            amount = ctk.CTkLabel(
                card,
                text=f"PHP {rate:.0f}/hr",
                font=("Arial", 12),
                text_color="#9ed2ff"
            )
            amount.grid(row=1, column=0, sticky="w", padx=14, pady=(0, 12))

            self.service_cards[service] = card
            self.service_card_labels[service] = (title, amount)

            card.bind("<Button-1>", lambda _event, selected_service=service: self.select_service(selected_service))
            title.bind("<Button-1>", lambda _event, selected_service=service: self.select_service(selected_service))
            amount.bind("<Button-1>", lambda _event, selected_service=service: self.select_service(selected_service))

        input_grid = ctk.CTkFrame(service_card, fg_color="transparent")
        input_grid.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 16))
        input_grid.grid_columnconfigure((0, 1), weight=1)

        self.hours_entry = self.build_labeled_entry(
            input_grid, "Number of Hours", 0, 0, bind_change=True
        )
        self.hours_entry.insert(0, "1")

        self.paddle_entry = self.build_labeled_entry(input_grid, "Paddle Quantity", 0, 1)
        self.paddle_entry.insert(0, "0")

        payment_card = ctk.CTkFrame(content, fg_color="#0d1f2c", corner_radius=20)
        payment_card.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))
        payment_card.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            payment_card,
            text="Payment Summary",
            font=("Arial", 17, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(16, 10))

        total_box = ctk.CTkFrame(payment_card, fg_color="#143726", corner_radius=18)
        total_box.grid(row=1, column=0, sticky="ew", padx=(18, 10), pady=(0, 14))
        total_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            total_box,
            text="Exact Amount Due",
            font=("Arial", 13, "bold"),
            text_color="#cfe6d8"
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 2))

        self.total_entry = ctk.CTkEntry(total_box, height=46, state="normal", font=("Arial", 22, "bold"))
        self.total_entry.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 14))
        self.total_entry.insert(0, "0.00")
        self.total_entry.configure(state="readonly")

        gcash_box = ctk.CTkFrame(payment_card, fg_color="#14304d", corner_radius=18)
        gcash_box.grid(row=1, column=1, sticky="ew", padx=(10, 18), pady=(0, 14))

        ctk.CTkLabel(
            gcash_box,
            text="GCash Receiver",
            font=("Arial", 13, "bold"),
            text_color="#d7e8f8"
        ).pack(anchor="w", padx=16, pady=(14, 2))

        ctk.CTkLabel(
            gcash_box,
            text="09568052473",
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        ).pack(anchor="w", padx=16)

        ctk.CTkLabel(
            gcash_box,
            text="John Bryan M.",
            font=("Arial", 12),
            text_color="#a9bfd0"
        ).pack(anchor="w", padx=16, pady=(0, 14))

        self.reference_entry = self.build_labeled_entry(
            payment_card, "GCash Reference Number", 2, 0, columnspan=2
        )

        self.booking_summary_card = ctk.CTkFrame(content, fg_color="#0d1f2c", corner_radius=20)
        self.booking_summary_card.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 12))
        self.booking_summary_card.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            self.booking_summary_card,
            text="Booking Preview",
            font=("Arial", 17, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(16, 10))

        summary_items = [
            ("Service", "service"),
            ("Duration", "duration"),
            ("Schedule", "schedule"),
            ("Status", "status"),
        ]

        for index, (label, key) in enumerate(summary_items, start=1):
            ctk.CTkLabel(
                self.booking_summary_card,
                text=label,
                font=("Arial", 12, "bold"),
                text_color="#89a1b3"
            ).grid(row=index, column=0, sticky="w", padx=18, pady=(0, 8))

            value = ctk.CTkLabel(
                self.booking_summary_card,
                text="-",
                font=("Arial", 13),
                text_color="#f4f6f8"
            )
            value.grid(row=index, column=1, sticky="w", padx=18, pady=(0, 8))
            self.summary_value_labels[key] = value

        button_frame = ctk.CTkFrame(content, fg_color="transparent")
        button_frame.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 18))
        button_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            button_frame,
            text="Submit Reservation",
            height=46,
            corner_radius=16,
            fg_color="#1b8f5a",
            hover_color="#22a568",
            font=("Arial", 15, "bold"),
            command=self.submit_reservation
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            button_frame,
            text="Clear Form",
            height=46,
            corner_radius=16,
            fg_color="#2c3945",
            hover_color="#415362",
            font=("Arial", 15, "bold"),
            command=self.clear_fields
        ).grid(row=0, column=1, sticky="ew", padx=(8, 0))

    def build_schedule_panel(self):
        schedule_shell = ctk.CTkFrame(self, fg_color="#102533", corner_radius=24)
        schedule_shell.grid(row=1, column=1, sticky="nsew", padx=(12, 24), pady=(0, 24))
        schedule_shell.grid_columnconfigure(0, weight=1)
        schedule_shell.grid_rowconfigure(0, weight=1)

        schedule_panel = ctk.CTkScrollableFrame(schedule_shell, fg_color="transparent")
        schedule_panel.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        schedule_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            schedule_panel,
            text="Live Availability",
            font=("Arial", 22, "bold"),
            text_color="#f4f6f8"
        ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 4))

        self.date_hint_label = ctk.CTkLabel(
            schedule_panel,
            text="Select duration first. Green dates can still fit your booking length.",
            font=("Arial", 12),
            text_color="#a9bfd0"
        )
        self.date_hint_label.grid(row=1, column=0, sticky="w", padx=22, pady=(0, 12))

        self.schedule_overview_card = ctk.CTkFrame(schedule_panel, fg_color="#0d1f2c", corner_radius=20)
        self.schedule_overview_card.grid(row=2, column=0, sticky="ew", padx=22, pady=(0, 14))
        self.schedule_overview_card.grid_columnconfigure((0, 1, 2), weight=1)

        self.available_days_value = self.build_stat_tile(
            self.schedule_overview_card, 0, "Open Dates", "#143726"
        )
        self.slots_value = self.build_stat_tile(
            self.schedule_overview_card, 1, "Visible Slots", "#14304d"
        )
        self.hours_value = self.build_stat_tile(
            self.schedule_overview_card, 2, "Business Hours", "#4b3412", "6 AM - 10 PM"
        )

        calendar_card = ctk.CTkFrame(schedule_panel, fg_color="#0d1f2c", corner_radius=20)
        calendar_card.grid(row=3, column=0, sticky="ew", padx=22, pady=(0, 14))
        calendar_card.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(calendar_card, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 8))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            header,
            text="<",
            width=38,
            height=34,
            corner_radius=14,
            fg_color="#1e6aa8",
            hover_color="#247dc8",
            command=self.show_previous_month
        ).grid(row=0, column=0)

        self.calendar_title_label = ctk.CTkLabel(
            header,
            text="",
            font=("Arial", 18, "bold"),
            text_color="#eef3dd"
        )
        self.calendar_title_label.grid(row=0, column=1)

        ctk.CTkButton(
            header,
            text=">",
            width=38,
            height=34,
            corner_radius=14,
            fg_color="#1e6aa8",
            hover_color="#247dc8",
            command=self.show_next_month
        ).grid(row=0, column=2)

        self.calendar_days_frame = ctk.CTkFrame(calendar_card, fg_color="transparent")
        self.calendar_days_frame.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 14))
        for column in range(7):
            self.calendar_days_frame.grid_columnconfigure(column, weight=1)

        slots_container = ctk.CTkFrame(schedule_panel, fg_color="#0d1f2c", corner_radius=20)
        slots_container.grid(row=4, column=0, sticky="ew", padx=22, pady=(0, 22))
        slots_container.grid_columnconfigure(0, weight=1)

        self.available_slots_label = ctk.CTkLabel(
            slots_container,
            text="Available time slots",
            font=("Arial", 16, "bold"),
            text_color="#f4f6f8"
        )
        self.available_slots_label.grid(row=0, column=0, sticky="w", padx=16, pady=(14, 4))

        self.selected_schedule_label = ctk.CTkLabel(
            slots_container,
            text="No slot selected yet.",
            font=("Arial", 12),
            text_color="#89a1b3"
        )
        self.selected_schedule_label.grid(row=1, column=0, sticky="w", padx=16, pady=(0, 10))

        self.time_slots_frame = ctk.CTkFrame(slots_container, fg_color="transparent")
        self.time_slots_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 14))

    def build_labeled_entry(self, parent, label, row, column, readonly=False, bind_change=False, columnspan=1):
        ctk.CTkLabel(
            parent,
            text=label,
            font=("Arial", 12, "bold"),
            text_color="#c9d7e1"
        ).grid(row=row, column=column, columnspan=columnspan, sticky="w", padx=10, pady=(2, 4))

        entry = ctk.CTkEntry(parent, height=42, state="readonly" if readonly else "normal")
        entry.grid(
            row=row + 1,
            column=column,
            columnspan=columnspan,
            sticky="ew",
            padx=10,
            pady=(0, 10)
        )

        if bind_change:
            entry.bind("<KeyRelease>", self.on_booking_inputs_changed)
            entry.bind("<FocusOut>", self.on_booking_inputs_changed)

        return entry

    def build_stat_tile(self, parent, column, title, color, default_value="0"):
        tile = ctk.CTkFrame(parent, fg_color=color, corner_radius=18)
        tile.grid(row=0, column=column, sticky="ew", padx=6, pady=6)

        ctk.CTkLabel(
            tile,
            text=title,
            font=("Arial", 12, "bold"),
            text_color="#d7e8f8"
        ).pack(anchor="w", padx=14, pady=(12, 4))

        value_label = ctk.CTkLabel(
            tile,
            text=default_value,
            font=("Arial", 18, "bold"),
            text_color="#f4f6f8"
        )
        value_label.pack(anchor="w", padx=14, pady=(0, 12))
        return value_label

    def update_total_amount(self, _event=None):
        service = self.selected_service
        duration_hours = self.hours_entry.get().strip() or "1"

        try:
            total_amount = self.reservation_controller.calculate_total_amount(service, duration_hours)
            display_value = f"{total_amount:.2f}"
        except ValueError:
            display_value = "0.00"

        self.total_entry.configure(state="normal")
        self.total_entry.delete(0, "end")
        self.total_entry.insert(0, display_value)
        self.total_entry.configure(state="readonly")

        self.update_service_highlight()
        self.update_booking_summary()

    def on_booking_inputs_changed(self, _event=None):
        self.update_total_amount()
        self.refresh_availability()

    def update_service_highlight(self):
        selected_service = self.selected_service
        for service, card in self.service_cards.items():
            title, amount = self.service_card_labels[service]
            if service == selected_service:
                card.configure(fg_color="#1b8f5a", border_width=2, border_color="#b7e5c2")
                title.configure(text_color="#f4f6f8")
                amount.configure(text_color="#dff7ea")
            else:
                card.configure(fg_color="#132a38", border_width=0)
                title.configure(text_color="#f4f6f8")
                amount.configure(text_color="#9ed2ff")

    def select_service(self, service):
        self.selected_service = service
        self.selected_service_label.configure(text=f"Selected Service: {service}")
        self.on_booking_inputs_changed()

    def update_booking_summary(self):
        service = self.selected_service or "-"
        duration = self.hours_entry.get().strip() or "-"
        date_value = self.date_entry.get().strip()
        time_value = self.selected_time_entry.get().strip()

        if date_value and time_value:
            schedule = f"{date_value} | {time_value}"
            status = "Ready for payment and submission"
        elif date_value:
            schedule = f"{date_value} | Choose a time"
            status = "Date selected"
        else:
            schedule = "Pick a date and time"
            status = "Waiting for schedule"

        self.summary_value_labels["service"].configure(text=service)
        self.summary_value_labels["duration"].configure(text=f"{duration} hour(s)")
        self.summary_value_labels["schedule"].configure(text=schedule)
        self.summary_value_labels["status"].configure(text=status)

    def update_schedule_overview(self):
        self.available_days_value.configure(text=str(len(self.available_dates)))
        self.slots_value.configure(text=str(len(self.available_slots)))
        self.update_booking_summary()

    def set_readonly_entry(self, entry, value):
        entry.configure(state="normal")
        entry.delete(0, "end")
        entry.insert(0, value)
        entry.configure(state="readonly")

    def refresh_availability(self):
        duration_hours = self.hours_entry.get().strip() or "1"
        active_reservations = self.reservation_controller.get_active_reservations()
        self.reserved_ranges = self.reservation_controller._build_reserved_ranges(active_reservations)
        self.available_dates = self.reservation_controller.get_available_dates(
            duration_hours,
            reserved_ranges=self.reserved_ranges
        )

        selected_date = self.date_entry.get().strip()
        if selected_date and selected_date not in self.available_dates:
            self.set_readonly_entry(self.date_entry, "")
            self.selected_time_value = ""
            self.set_readonly_entry(self.selected_time_entry, "")
            self.time_preview_label.configure(
                text="Selected date no longer has free slots for that duration."
            )

        self.refresh_available_slots()
        self.render_calendar_days()
        self.update_schedule_overview()

    def refresh_available_slots(self):
        for button in self.time_slot_buttons:
            button.destroy()
        self.time_slot_buttons.clear()

        selected_date = self.date_entry.get().strip()
        duration_hours = self.hours_entry.get().strip() or "1"

        self.available_slots = self.reservation_controller.get_available_time_slots(
            selected_date,
            duration_hours,
            self.reserved_ranges
        )

        if not selected_date:
            self.selected_time_value = ""
            self.set_readonly_entry(self.selected_time_entry, "")
            self.time_preview_label.configure(text="Choose a date first, then click a slot below.")
            self.available_slots_label.configure(text="Available time slots")
            self.selected_schedule_label.configure(text="No slot selected yet.")
            return

        if not self.available_slots:
            self.selected_time_value = ""
            self.set_readonly_entry(self.selected_time_entry, "")
            self.available_slots_label.configure(text="No available time slots")
            self.time_preview_label.configure(text="Pick another date or reduce the number of hours.")
            self.selected_schedule_label.configure(text=f"{selected_date} is full for the current duration.")
            return

        self.available_slots_label.configure(text=f"Available time slots for {selected_date}")
        self.selected_schedule_label.configure(text="Choose one of the highlighted start times below.")

        for index, slot in enumerate(self.available_slots):
            button = ctk.CTkButton(
                self.time_slots_frame,
                text=slot["display"],
                width=126,
                height=40,
                corner_radius=14,
                fg_color="#173549",
                hover_color="#1e6aa8",
                command=lambda selected_slot=slot: self.select_time_slot(selected_slot)
            )
            button.grid(row=index // 3, column=index % 3, padx=6, pady=6, sticky="ew")
            self.time_slot_buttons.append(button)

        self.validate_selected_time(show_empty_hint=True)

    def select_time_slot(self, slot):
        self.selected_time_value = slot["db_time"]
        self.set_readonly_entry(self.selected_time_entry, slot["display"])
        self.time_preview_label.configure(text=f"Selected time: {slot['display']}")
        self.selected_schedule_label.configure(text=f"Selected slot: {slot['display']}")

        for button in self.time_slot_buttons:
            if button.cget("text") == slot["display"]:
                button.configure(fg_color="#1b8f5a", hover_color="#22a568")
            else:
                button.configure(fg_color="#173549", hover_color="#1e6aa8")

        self.update_booking_summary()

    def validate_selected_time(self, show_empty_hint=False):
        if not self.selected_time_value:
            if show_empty_hint:
                self.time_preview_label.configure(text="Click one of the available time slots below.")
            self.update_booking_summary()
            return None

        matching_slot = next(
            (slot for slot in self.available_slots if slot["db_time"] == self.selected_time_value),
            None
        )

        if matching_slot is None:
            self.selected_time_value = ""
            self.set_readonly_entry(self.selected_time_entry, "")
            self.time_preview_label.configure(text="Selected time is no longer available. Choose another slot.")
            self.selected_schedule_label.configure(text="Selected slot expired. Pick another one.")
            self.update_booking_summary()
            return None

        self.set_readonly_entry(self.selected_time_entry, matching_slot["display"])
        self.time_preview_label.configure(text=f"Selected time: {matching_slot['display']}")
        self.selected_schedule_label.configure(text=f"Selected slot: {matching_slot['display']}")
        self.update_booking_summary()
        return matching_slot["db_time"]

    def render_calendar_days(self):
        for widget in self.calendar_days_frame.winfo_children():
            widget.destroy()

        self.calendar_title_label.configure(
            text=f"{calendar.month_name[self.calendar_month]} {self.calendar_year}"
        )

        for column, day_name in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
            ctk.CTkLabel(
                self.calendar_days_frame,
                text=day_name,
                font=("Arial", 12, "bold"),
                text_color="#d7e8f8"
            ).grid(row=0, column=column, padx=4, pady=(8, 6))

        today = date_cls.today()
        month_days = calendar.monthcalendar(self.calendar_year, self.calendar_month)

        for row_index, week in enumerate(month_days, start=1):
            for column_index, day_number in enumerate(week):
                if day_number == 0:
                    ctk.CTkLabel(self.calendar_days_frame, text="").grid(
                        row=row_index,
                        column=column_index,
                        padx=4,
                        pady=4
                    )
                    continue

                current_date = date_cls(self.calendar_year, self.calendar_month, day_number)
                date_string = current_date.isoformat()
                is_past = current_date < today
                is_available = date_string in self.available_dates and not is_past
                is_selected = self.date_entry.get().strip() == date_string

                button = ctk.CTkButton(
                    self.calendar_days_frame,
                    text=str(day_number),
                    width=48,
                    height=38,
                    corner_radius=14,
                    fg_color="#1b8f5a" if is_selected else "#2d8f57" if is_available else "#36414b",
                    hover_color="#22a568" if is_available else "#36414b",
                    text_color="#f4f6f8" if is_available else "#9aa7b4",
                    state="normal" if is_available else "disabled",
                    command=lambda selected_date=date_string: self.select_date_from_calendar(selected_date)
                )
                button.grid(row=row_index, column=column_index, padx=4, pady=4)

    def select_date_from_calendar(self, selected_date):
        self.set_readonly_entry(self.date_entry, selected_date)
        self.refresh_available_slots()
        self.render_calendar_days()
        self.update_booking_summary()

    def show_previous_month(self):
        first_visible_month = date_cls.today().replace(day=1)
        current_month = date_cls(self.calendar_year, self.calendar_month, 1)

        if current_month <= first_visible_month:
            return

        if self.calendar_month == 1:
            self.calendar_month = 12
            self.calendar_year -= 1
        else:
            self.calendar_month -= 1

        self.render_calendar_days()

    def show_next_month(self):
        if self.calendar_month == 12:
            self.calendar_month = 1
            self.calendar_year += 1
        else:
            self.calendar_month += 1

        self.render_calendar_days()

    def submit_reservation(self):
        name = self.name_entry.get().strip()
        contact = self.contact_entry.get().strip()
        date = self.date_entry.get().strip()
        time = self.validate_selected_time()
        service = self.selected_service
        duration_hours = self.hours_entry.get().strip()
        paddle_qty = self.paddle_entry.get().strip()
        reference_number = self.reference_entry.get().strip()

        if time is None:
            messagebox.showerror("Error", "Please choose a valid available time slot.")
            return

        try:
            total_amount = self.reservation_controller.calculate_total_amount(service, duration_hours)
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        if not reference_number:
            messagebox.showerror("Error", "GCash reference number is required.")
            return

        reservation_result = self.reservation_controller.save_customer_reservation(
            name, contact, date, time, service, duration_hours, paddle_qty
        )

        if not reservation_result["success"]:
            messagebox.showerror("Error", reservation_result["message"])
            return

        reservation_id = self.reservation_controller.get_latest_reservation_id()

        payment_result = self.payment_controller.save_payment(
            reservation_id=reservation_id,
            amount=total_amount,
            method="GCash",
            reference_number=reference_number
        )

        if not payment_result["success"]:
            messagebox.showerror("Error", payment_result["message"])
            return

        messagebox.showinfo(
            "Success",
            f"Reservation submitted successfully.\nHours: {duration_hours}\nExact payment: {total_amount:.2f}\nWaiting for admin confirmation and payment verification."
        )

        self.clear_fields()

    def clear_fields(self):
        self.name_entry.delete(0, "end")
        self.contact_entry.delete(0, "end")
        self.set_readonly_entry(self.date_entry, "")
        self.selected_time_value = ""
        self.set_readonly_entry(self.selected_time_entry, "")
        self.hours_entry.delete(0, "end")
        self.hours_entry.insert(0, "1")
        self.paddle_entry.delete(0, "end")
        self.paddle_entry.insert(0, "0")
        self.reference_entry.delete(0, "end")
        self.selected_schedule_label.configure(text="No slot selected yet.")
        self.selected_service = "Court Rental"
        self.selected_service_label.configure(text=f"Selected Service: {self.selected_service}")
        self.refresh_availability()
        self.update_total_amount()

    def go_back(self):
        self.parent.show_home()
