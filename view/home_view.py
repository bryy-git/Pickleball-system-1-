import customtkinter as ctk


class HomeView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#102b1d")

        self.parent = parent
        self.setup_ui()

    def setup_ui(self):
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_sidebar()
        self.build_main_panel()

    def build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color="#0a2c23"
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(2, weight=1)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="ew", padx=16, pady=(26, 20))

        ctk.CTkLabel(
            brand,
            text="PICKLESTOP",
            font=("Arial Black", 26),
            text_color="#f3f1e8"
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand,
            text="SPORTS CENTER",
            font=("Arial", 14, "bold"),
            text_color="#b5d33a"
        ).pack(anchor="w", pady=(2, 0))

        nav = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav.grid(row=1, column=0, sticky="ew", padx=8)
        nav.grid_columnconfigure(0, weight=1)

        nav_items = [
            ("Home", True, None),
            ("Admin Login", False, self.go_to_login),
            ("Book a Court", False, self.go_to_booking),
            ("About Us", False, None),
            ("Contact", False, None),
        ]

        for index, (label, active, command) in enumerate(nav_items):
            button = ctk.CTkButton(
                nav,
                text=label,
                height=48,
                anchor="w",
                corner_radius=12,
                font=("Arial", 17, "bold" if active else "normal"),
                fg_color="#567f1e" if active else "transparent",
                hover_color="#284536",
                text_color="#eef3dd" if active else "#ebeee6",
                border_width=0,
                command=command
            )
            button.grid(row=index, column=0, sticky="ew", pady=6)

        footer = ctk.CTkFrame(sidebar, fg_color="#12382d", corner_radius=18)
        footer.grid(row=3, column=0, sticky="ew", padx=10, pady=(10, 14))

        ctk.CTkLabel(
            footer,
            text="Open Daily",
            font=("Arial", 17, "bold"),
            text_color="#f6f1df"
        ).pack(anchor="w", padx=16, pady=(14, 2))

        ctk.CTkLabel(
            footer,
            text="6:00 AM - 10:00 PM",
            font=("Arial", 13),
            text_color="#d7ddd4"
        ).pack(anchor="w", padx=16, pady=(0, 14))

        ctk.CTkLabel(
            sidebar,
            text="(c) 2026 Picklestop Sports Center",
            font=("Arial", 11),
            text_color="#b8c3bd"
        ).grid(row=4, column=0, sticky="w", padx=12, pady=(0, 14))

    def build_main_panel(self, ):
        main = ctk.CTkFrame(self, fg_color="#143b2d", corner_radius=0)
        main.grid(row=0, column=1, sticky="nsew")
        main.grid_rowconfigure(1, weight=1)
        main.grid_columnconfigure(0, weight=1)

        self.build_top_bar(main)
        self.build_hero_content(main)
        self.build_feature_strip(main)

    def build_top_bar(self, parent):
        top_bar = ctk.CTkFrame(parent, fg_color="#1b3558", corner_radius=20, height=88)
        top_bar.grid(row=0, column=0, sticky="ew", padx=28, pady=(24, 12))
        top_bar.grid_propagate(False)

        venue = ctk.CTkFrame(top_bar, fg_color="transparent")
        venue.pack(anchor="w", padx=28, pady=16)

        ctk.CTkLabel(
            venue,
            text="Picklestop Sports Center",
            font=("Arial", 22, "bold"),
            text_color="#f5f3ec"
        ).pack(anchor="w")

        ctk.CTkLabel(
            venue,
            text="Talisay, Calatagan",
            font=("Arial", 15),
            text_color="#d5dde8"
        ).pack(anchor="w", pady=(4, 0))

    def build_hero_content(self, parent):
        body = ctk.CTkFrame(parent, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=34, pady=(10, 14))

        ctk.CTkLabel(
            body,
            text="Welcome to",
            font=("Arial", 26, "bold"),
            text_color="#b6d22d"
        ).pack(anchor="w")

        ctk.CTkLabel(
            body,
            text="PICKLESTOP",
            font=("Arial Black", 58),
            text_color="#f3efe8"
        ).pack(anchor="w", pady=(4, 0))

        ctk.CTkLabel(
            body,
            text="SPORTS CENTER",
            font=("Arial", 34, "bold"),
            text_color="#b7d22f"
        ).pack(anchor="w", pady=(0, 6))

        ctk.CTkLabel(
            body,
            text="Reserve your court and enjoy the game!",
            font=("Arial", 17),
            text_color="#f0f4fa"
        ).pack(anchor="w", pady=(10, 22))

        cards = ctk.CTkFrame(body, fg_color="transparent")
        cards.pack(anchor="w")

        self.build_action_card(
            cards,
            0,
            "ADMIN LOGIN",
            "Access the management\ndashboard",
            "LOGIN NOW",
            "#0f5a45",
            "#12b85a",
            self.go_to_login
        )
        self.build_action_card(
            cards,
            1,
            "BOOK RESERVATION",
            "Reserve a court\nor make a booking",
            "BOOK NOW",
            "#24457b",
            "#efb219",
            self.go_to_booking
        )

    def build_action_card(self, parent, column, title, subtitle, button_text, fg_color, border_color, command):
        card = ctk.CTkFrame(
            parent,
            width=300,
            height=240,
            corner_radius=22,
            fg_color=fg_color,
            border_width=2,
            border_color=border_color
        )
        card.grid(row=0, column=column, padx=(0, 24), sticky="nw")
        card.grid_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 20, "bold"),
            text_color="#f4f1e9"
        ).pack(anchor="w", padx=28, pady=(52, 10))

        ctk.CTkLabel(
            card,
            text=subtitle,
            justify="left",
            font=("Arial", 14),
            text_color="#dce4eb"
        ).pack(anchor="w", padx=28)

        ctk.CTkButton(
            card,
            text=button_text,
            width=180,
            height=42,
            corner_radius=18,
            fg_color="#b5d32d" if "LOGIN" in button_text else "#f2b51b",
            hover_color="#d5ea5d" if "LOGIN" in button_text else "#ffca4b",
            text_color="#1b2b1f",
            font=("Arial", 16, "bold"),
            command=command
        ).pack(anchor="w", padx=28, pady=(22, 0))

    def build_feature_strip(self, parent):
        strip = ctk.CTkFrame(parent, fg_color="transparent")
        strip.grid(row=2, column=0, sticky="ew", padx=26, pady=(0, 24))
        strip.grid_columnconfigure(0, weight=1)
        strip.grid_columnconfigure(1, weight=1)
        strip.grid_columnconfigure(2, weight=1)

        features = [
            ("1 Premium Court", "Well-maintained facilities"),
            ("Easy Online Booking", "Quick and simple process"),
            ("Open to All Skill Levels", "Everyone welcome"),
        ]

        for index, (title, subtitle) in enumerate(features):
            box = ctk.CTkFrame(strip, fg_color="#1b3558", corner_radius=18, height=84)
            box.grid(row=0, column=index, sticky="ew", padx=8)
            box.grid_propagate(False)

            ctk.CTkLabel(
                box,
                text=title,
                font=("Arial", 16, "bold"),
                text_color="#f2f2ee"
            ).pack(anchor="w", padx=18, pady=(16, 2))

            ctk.CTkLabel(
                box,
                text=subtitle,
                font=("Arial", 12),
                text_color="#d8e0ea"
            ).pack(anchor="w", padx=18, pady=(0, 12))

    def go_to_login(self):
        self.parent.show_login()

    def go_to_booking(self):
        self.parent.show_customer_booking()
