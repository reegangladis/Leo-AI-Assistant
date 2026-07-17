import customtkinter as ctk
import shutil
import os
from tkinter import filedialog

class PluginWindow(ctk.CTkToplevel):
    """Dashboard to manage third-party plugins, showing active ones and registering new files."""
    
    def __init__(self, parent, agent):
        super().__init__(parent)
        self.parent = parent
        self.agent = agent
        
        self.title("Reegan AI - Plugins Manager")
        self.geometry("500x450")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.focus_force()

        # Title Label
        ctk.CTkLabel(
            self,
            text="🧩 Plugins Manager Dashboard",
            font=("Arial", 22, "bold")
        ).pack(pady=20)

        # Scrollable list container
        self.list_frame = ctk.CTkScrollableFrame(self, width=440, height=220)
        self.list_frame.pack(padx=20, pady=10, fill="both", expand=True)

        # Alert Notification Label
        self.alert_label = ctk.CTkLabel(self, text="", font=("Arial", 12))
        self.alert_label.pack(pady=5)

        # Actions Container
        self.actions = ctk.CTkFrame(self, fg_color="transparent")
        self.actions.pack(fill="x", pady=15)

        # Install Button
        ctk.CTkButton(
            self.actions,
            text="Install Plugin (.py)",
            fg_color="green",
            hover_color="#006400",
            width=180,
            command=self.install_plugin
        ).pack(side="left", padx=30)

        # Close Button
        ctk.CTkButton(
            self.actions,
            text="Close",
            fg_color="grey",
            width=100,
            command=self.destroy
        ).pack(side="right", padx=30)

        self.update_plugin_list()

    def update_plugin_list(self):
        """Displays currently active plugin tools inside the dashboard list."""
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        tools = self.agent.registry.list_tools()
        # Define core system tools to distinguish plugins
        core_tools = {"weather", "time", "browser", "reminder", "task", "gmail", "music", "memory", "date", "ai"}
        
        plugin_tools = [t for t in tools if t not in core_tools]
        
        if not plugin_tools:
            ctk.CTkLabel(
                self.list_frame,
                text="No third-party plugins loaded.\nStandard system tools are active.",
                font=("Arial", 14, "italic")
            ).pack(pady=40)
            return

        for idx, tool in enumerate(plugin_tools, 1):
            frame = ctk.CTkFrame(self.list_frame)
            frame.pack(fill="x", pady=5, padx=5)
            
            ctk.CTkLabel(
                frame,
                text=f"🧩  {tool.title()} Tool (Active)",
                font=("Arial", 14, "bold")
            ).pack(side="left", padx=15, pady=10)

    def install_plugin(self):
        """Presents a file picker dialog, copies selected file to plugins/ and hot-registers the tool."""
        file_path = filedialog.askopenfilename(
            title="Select Python Plugin File",
            filetypes=[("Python Scripts", "*.py")]
        )
        if not file_path:
            return

        filename = os.path.basename(file_path)
        dest = os.path.join("plugins", filename)
        
        try:
            os.makedirs("plugins", exist_ok=True)
            shutil.copy2(file_path, dest)
            
            # Hot-load modules into the active Agent ToolRegistry
            self.agent.plugin_manager.load_plugins()
            self.update_plugin_list()
            
            self.alert_label.configure(text=f"Installed {filename} successfully!", text_color="green")
        except Exception as e:
            self.alert_label.configure(text=f"Installation failed: {e}", text_color="red")
            print(f"Error copying plugin: {e}")
