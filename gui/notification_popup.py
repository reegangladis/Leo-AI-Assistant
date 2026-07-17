import customtkinter as ctk


class NotificationPopup:

    @staticmethod
    def show(title, message):

        popup = ctk.CTkToplevel()

        popup.title(title)

        popup.geometry("350x180")

        popup.resizable(False, False)

        popup.attributes("-topmost", True)

        # Title
        title_label = ctk.CTkLabel(
            popup,
            text=f"🔔 {title}",
            font=("Arial", 22, "bold")
        )

        title_label.pack(pady=(20, 10))

        # Message
        message_label = ctk.CTkLabel(
            popup,
            text=message,
            font=("Arial", 18),
            wraplength=300
        )

        message_label.pack(pady=10)

        # OK Button
        ok_button = ctk.CTkButton(
            popup,
            text="OK",
            width=100,
            command=popup.destroy
        )

        ok_button.pack(pady=20)