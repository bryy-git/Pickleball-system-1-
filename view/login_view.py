import customtkinter as ctk
from tkinter import messagebox
from controller.login_controller import LoginController


class LoginView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#102b1d")

        self.parent = parent
        self.controller = LoginController()

        self.setup_ui()

    def setup_ui(self):
        self.pack(fill="both", expand=True)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_intro_panel()
        self.build_login_panel()

    def build_intro_panel(self):
        intro = ctk.CTkFrame(self, fg_color="#0c2b22", corner_radius=0)
        intro.grid(row=0, column=0, sticky="nsew")

        content = ctk.CTkFrame(intro, fg_color="transparent")
        content.place(relx=0.08, rely=0.5, anchor="w")

        ctk.CTkLabel(
            content,
            text="PICKLESTOP",
            font=("Arial Black", 44),
            text_color="#f2eee7"
        ).pack(anchor="w")

        ctk.CTkLabel(
            content,
            text="SPORTS CENTER",
            font=("Arial", 28, "bold"),
            text_color="#b5d33a"
        ).pack(anchor="w", pady=(0, 12))

        ctk.CTkLabel(
            content,
            text="Admin access for reservations,\npayments, and reports.",
            justify="left",
            font=("Arial", 20),
            text_color="#dbe3dc"
        ).pack(anchor="w", pady=(8, 30))

    
    def build_login_panel(self):
        panel = ctk.CTkFrame(self, fg_color="#163a68", corner_radius=0)
        panel.grid(row=0, column=1, sticky="nsew")

        card = ctk.CTkFrame(
            panel,
            fg_color="#1d4d7f",
            corner_radius=24,
            width=430,
            height=470
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        ctk.CTkLabel(
            card,
            text="Admin Login",
            font=("Arial", 30, "bold"),
            text_color="#f6f2eb"
        ).pack(anchor="w", padx=36, pady=(36, 8))

        ctk.CTkLabel(
            card,
            text="Sign in to access the dashboard.",
            font=("Arial", 15),
            text_color="#d4ddea"
        ).pack(anchor="w", padx=36, pady=(0, 24))

        ctk.CTkLabel(
            card,
            text="Username",
            font=("Arial", 14, "bold"),
            text_color="#eff3f8"
        ).pack(anchor="w", padx=36)

        self.username = ctk.CTkEntry(
            card,
            placeholder_text="Enter username",
            width=350,
            height=44,
            corner_radius=14
        )
        self.username.pack(anchor="w", padx=36, pady=(8, 18))

        ctk.CTkLabel(
            card,
            text="Password",
            font=("Arial", 14, "bold"),
            text_color="#eff3f8"
        ).pack(anchor="w", padx=36)

        self.password = ctk.CTkEntry(
            card,
            placeholder_text="Enter password",
            show="*",
            width=350,
            height=44,
            corner_radius=14
        )
        self.password.pack(anchor="w", padx=36, pady=(8, 28))

        ctk.CTkButton(
            card,
            text="LOGIN",
            width=350,
            height=46,
            corner_radius=16,
            fg_color="#b6d32f",
            hover_color="#d5ea5d",
            text_color="#1c2b1f",
            font=("Arial", 17, "bold"),
            command=self.login
        ).pack(anchor="w", padx=36)

        ctk.CTkButton(
            card,
            text="Back to Home",
            width=350,
            height=42,
            corner_radius=16,
            fg_color="transparent",
            hover_color="#2a578a",
            border_width=1,
            border_color="#8fa7c1",
            text_color="#f3f6fb",
            font=("Arial", 15, "bold"),
            command=self.go_back
        ).pack(anchor="w", padx=36, pady=(14, 0))

    def login(self):
        uname = self.username.get()
        pword = self.password.get()

        result = self.controller.authenticate(uname, pword)

        if result["success"]:
            self.parent.show_dashboard(result["user"])
        else:
            messagebox.showerror("Error", result["message"])

    def go_back(self):
        self.parent.show_home()
