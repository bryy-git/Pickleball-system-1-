import customtkinter as ctk
from main_app import MainApp

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")

    app = MainApp()
    app.mainloop()
