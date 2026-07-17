import customtkinter as ctk
from ai.config_manager import AIConfigManager
import os

class SettingsWindow(ctk.CTkToplevel):
    """Modal window to adjust LLM provider settings, temperature, and API keys."""

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.config = AIConfigManager()

        self.title("Reegan AI - Configuration Settings")
        self.geometry("500x550")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.focus_force()

        # Title Label
        ctk.CTkLabel(
            self,
            text="⚙️ Assistant Configurations",
            font=("Arial", 22, "bold")
        ).pack(pady=20)

        # Main Scrollable Form Container
        self.form = ctk.CTkFrame(self, fg_color="transparent")
        self.form.pack(padx=30, pady=10, fill="both", expand=True)

        # 1. Provider Select
        ctk.CTkLabel(self.form, text="LLM Provider:", font=("Arial", 14, "bold")).grid(row=0, column=0, sticky="w", pady=10)
        self.provider_dropdown = ctk.CTkOptionMenu(
            self.form,
            values=["gemini", "ollama", "openai", "anthropic", "huggingface"],
            command=self.on_provider_change
        )
        self.provider_dropdown.grid(row=0, column=1, sticky="ew", padx=10, pady=10)

        # 2. Model Input
        ctk.CTkLabel(self.form, text="Model Name:", font=("Arial", 14, "bold")).grid(row=1, column=0, sticky="w", pady=10)
        self.model_entry = ctk.CTkEntry(self.form, width=200)
        self.model_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=10)

        # 3. Temperature Slider
        ctk.CTkLabel(self.form, text="Temperature:", font=("Arial", 14, "bold")).grid(row=2, column=0, sticky="w", pady=10)
        self.temp_slider = ctk.CTkSlider(self.form, from_=0.0, to=1.0, number_of_steps=10, command=self.update_temp_label)
        self.temp_slider.grid(row=2, column=1, sticky="ew", padx=10, pady=10)
        self.temp_label = ctk.CTkLabel(self.form, text="0.7")
        self.temp_label.grid(row=2, column=2, padx=5)

        # 4. Top P Slider
        ctk.CTkLabel(self.form, text="Top P:", font=("Arial", 14, "bold")).grid(row=3, column=0, sticky="w", pady=10)
        self.topp_slider = ctk.CTkSlider(self.form, from_=0.0, to=1.0, number_of_steps=10, command=self.update_topp_label)
        self.topp_slider.grid(row=3, column=1, sticky="ew", padx=10, pady=10)
        self.topp_label = ctk.CTkLabel(self.form, text="0.9")
        self.topp_label.grid(row=3, column=2, padx=5)

        # 5. Max Tokens
        ctk.CTkLabel(self.form, text="Max Tokens:", font=("Arial", 14, "bold")).grid(row=4, column=0, sticky="w", pady=10)
        self.tokens_entry = ctk.CTkEntry(self.form, width=200)
        self.tokens_entry.grid(row=4, column=1, sticky="ew", padx=10, pady=10)

        # 6. API Key Input
        ctk.CTkLabel(self.form, text="API Key Override:", font=("Arial", 14, "bold")).grid(row=5, column=0, sticky="w", pady=10)
        self.apikey_entry = ctk.CTkEntry(self.form, width=200, show="*")
        self.apikey_entry.grid(row=5, column=1, sticky="ew", padx=10, pady=10)

        self.form.columnconfigure(1, weight=1)

        # Load Current Configurations
        self.load_settings()

        # Action Buttons Container
        self.actions = ctk.CTkFrame(self, height=60, fg_color="transparent")
        self.actions.pack(pady=20, fill="x")

        # Save Button
        ctk.CTkButton(
            self.actions,
            text="Save Settings",
            fg_color="green",
            hover_color="#006400",
            width=150,
            command=self.save_settings
        ).pack(side="left", padx=50)

        # Cancel Button
        ctk.CTkButton(
            self.actions,
            text="Cancel",
            fg_color="grey",
            width=100,
            command=self.destroy
        ).pack(side="right", padx=50)

    def load_settings(self):
        """Loads SQLite configs to form UI elements."""
        provider = self.config.get("provider")
        self.provider_dropdown.set(provider)
        
        self.model_entry.delete(0, "end")
        self.model_entry.insert(0, self.config.get("model"))
        
        temp = self.config.get("temperature")
        self.temp_slider.set(temp)
        self.temp_label.configure(text=f"{temp:.1f}")

        topp = self.config.get("top_p")
        self.topp_slider.set(topp)
        self.topp_label.configure(text=f"{topp:.1f}")
        
        self.tokens_entry.delete(0, "end")
        self.tokens_entry.insert(0, str(self.config.get("max_tokens")))

        # Check environment keys or config values
        provider_upper = provider.upper()
        if provider_upper == "GEMINI":
            env_key = os.getenv("GEMINI_API_KEY", "")
        elif provider_upper == "OPENAI":
            env_key = os.getenv("OPENAI_API_KEY", "")
        elif provider_upper == "ANTHROPIC":
            env_key = os.getenv("ANTHROPIC_API_KEY", "")
        else:
            env_key = ""
        self.apikey_entry.insert(0, env_key)

    def on_provider_change(self, choice: str):
        """Suggests default model values when provider choice is changed."""
        choice = choice.lower()
        if choice == "gemini":
            self.model_entry.delete(0, "end")
            self.model_entry.insert(0, "gemini-2.0-flash-lite")
        elif choice == "ollama":
            self.model_entry.delete(0, "end")
            self.model_entry.insert(0, "gemma:2b")
        elif choice == "openai":
            self.model_entry.delete(0, "end")
            self.model_entry.insert(0, "gpt-4o-mini")
        elif choice == "anthropic":
            self.model_entry.delete(0, "end")
            self.model_entry.insert(0, "claude-3-5-sonnet-latest")
        elif choice == "huggingface":
            self.model_entry.delete(0, "end")
            self.model_entry.insert(0, "mistralai/Mistral-7B-Instruct-v0.2")

    def update_temp_label(self, value):
        self.temp_label.configure(text=f"{float(value):.1f}")

    def update_topp_label(self, value):
        self.topp_label.configure(text=f"{float(value):.1f}")

    def save_settings(self):
        """Persists GUI input variables to SQLite configuration store."""
        provider = self.provider_dropdown.get().lower()
        self.config.set("provider", provider)
        self.config.set("model", self.model_entry.get().strip())
        self.config.set("temperature", self.temp_slider.get())
        self.config.set("top_p", self.topp_slider.get())
        self.config.set("max_tokens", self.tokens_entry.get().strip())

        # Update runtime API key in os.environ for immediate provider queries
        api_key_val = self.apikey_entry.get().strip()
        if api_key_val:
            if provider == "gemini":
                os.environ["GEMINI_API_KEY"] = api_key_val
            elif provider == "openai":
                os.environ["OPENAI_API_KEY"] = api_key_val
            elif provider == "anthropic":
                os.environ["ANTHROPIC_API_KEY"] = api_key_val

        self.destroy()
