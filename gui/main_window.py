import customtkinter as ctk
import threading
import io
import requests
import os
import time
import math
import winsound
import subprocess
import sys
import json
import numpy as np
from datetime import datetime
from PIL import Image

from core.text_to_speech import TextToSpeech
from core.whisper_stt import WhisperSTT
from core.reminder_checker import ReminderChecker
from core.proactivity_engine import ProactivityEngine

from agent.agent import Agent
from ai.conversation_manager import ConversationManager
from ai.response_formatter import ResponseFormatter
from ai.config_manager import AIConfigManager
from database.db_manager import DatabaseManager
from modules.spotify_module import SpotifyModule
from modules.task_module import TaskModule
from modules.calendar_module import CalendarModule
from gui.notification_manager import NotificationManager
from gui.notification_popup import NotificationPopup
from core.proactivity_daemon import ProactivityDaemon

class VoiceAssistantGUI:
    """The central control panel GUI dashboard for Leo AI Voice Assistant."""

    def __init__(self):
        self.config = AIConfigManager()
        self.db = DatabaseManager()
        
        # Color theme and High Contrast setting
        self.color_theme = self.config.get("color_theme") or "Blue"
        self.high_contrast = self.config.get("high_contrast") or False
        self.font_scale = float(self.config.get("font_scale") or 1.0)
        self.conv_timeout = int(self.config.get("conv_timeout") or 5)
        
        # Query SAPI5 system voices
        self.load_system_voices()
        
        # Apply themes (Coordinated dark neon glass color scheme)
        ctk.set_appearance_mode("dark")
        self.bg_window = "#0A0A10"  # Extra dark deep space
        self.bg_sidebar = "#11111E" # Translucent dark sidebar
        self.bg_panel = "#16162A"   # Translucent glass card panel
        self.border_color = "#2D2D44" # Soft border separating cards
        self.text_color = "#E2E2F0"
        
        if self.high_contrast:
            ctk.set_default_color_theme("blue")
            self.accent_color = "#FFFFFF"
            self.bg_window = "#000000"
            self.bg_sidebar = "#000000"
            self.bg_panel = "#101010"
            self.border_color = "#FFFFFF"
            self.text_color = "#FFFFFF"
        else:
            ctk.set_default_color_theme(self.color_theme.lower())
            theme_accents = {
                "Blue": "#3B82F6",   # Electric Blue
                "Green": "#10B981",  # Neon Emerald Green
                "Purple": "#8B5CF6", # Royal Purple
                "Dark": "#4B5563"    # Sleek Gray
            }
            self.accent_color = theme_accents.get(self.color_theme, "#3B82F6")

        self.window = ctk.CTk()
        self.window.title("Leo - Premium AI Desktop Platform")
        self.window.geometry("1150x750")
        self.window.minsize(1000, 680)
        self.window.configure(fg_color=self.bg_window)

        # Core services
        self.tts = TextToSpeech()
        self.stt = WhisperSTT()
        self.agent = Agent()
        self.conv_mgr = ConversationManager()
        self.spotify = SpotifyModule()
        self.reminder_checker = ReminderChecker()
        self.proactive_engine = ProactivityEngine(self.tts)

        # State flags
        self.state = "Idle"  # Idle, Listening, Thinking, Speaking, Timeout
        self.is_listening = False
        self.current_album_art_url = None
        self.active_view = "chat"
        self.timeout_remaining = 0
        self.speech_interrupt_active = False

        self.build_ui()
        self.bind_shortcuts()
        
        # Load previous conversation log
        self.load_previous_history()
        
        # Start periodic loops
        self.reminder_checker.start()
        self.window.after(1000, self.check_notifications)
        self.window.after(3000, self.update_now_playing)
        self.window.after(50, self.animate_orb)
        self.window.after(1000, self.proactive_check_loop)
        self.window.after(500, self.update_telemetry)

        # Start background proactivity daemon
        self.proactive_daemon = ProactivityDaemon(self)

        # Start background wake word listener
        threading.Thread(target=self.start_wake_word_listener, daemon=True).start()

        # Proactive Welcome brief on startup
        self.window.after(1000, self.trigger_startup_brief)

    def load_system_voices(self):
        """Spawns a quick Python subprocess to fetch system voices via pyttsx3 safely."""
        code = (
            "import pyttsx3, json\n"
            "try:\n"
            "    engine = pyttsx3.init()\n"
            "    voices = engine.getProperty('voices')\n"
            "    voice_list = [{'id': v.id, 'name': v.name} for v in voices]\n"
            "    print(json.dumps(voice_list))\n"
            "except Exception:\n"
            "    print('[]')\n"
        )
        try:
            res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=5)
            self.system_voices = json.loads(res.stdout.strip())
        except Exception as e:
            print(f"Error listing voices: {e}")
            self.system_voices = []
        self.voice_name_to_id = {v["name"]: v["id"] for v in self.system_voices}

    def load_previous_history(self):
        """Loads persistent conversation logs from SQLite at startup."""
        try:
            history = self.db.get_history(limit=30)
            if history:
                self.chat_box.configure(state="normal")
                self.chat_box.delete("1.0", "end")
                for h in history:
                    sender = h["sender"]
                    msg = h["message"]
                    self.chat_box.insert("end", f"{sender}: {msg}\n\n")
                self.chat_box.see("end")
                self.chat_box.configure(state="disabled")
        except Exception as e:
            print(f"Error loading history: {e}")

    def scaled_font(self, family, size, weight="normal"):
        """Returns a font tuple scaled by accessibility settings."""
        return (family, int(size * self.font_scale), weight)

    def bind_shortcuts(self):
        """Register keyboard shortcuts for accessibility."""
        self.window.bind("<Control-l>", lambda e: self.toggle_voice_capture())
        self.window.bind("<Control-L>", lambda e: self.toggle_voice_capture())
        self.window.bind("<Escape>", lambda e: self.trigger_speech_interrupt())

    def trigger_speech_interrupt(self):
        """Immediately interrupts Leo's speech."""
        print("Interrupt triggered!")
        self.tts.stop()
        self.set_state("Idle")
        self.append_chat("System", "Speech playback interrupted.")

    def set_state(self, state: str):
        """Updates internal state and orb appearance."""
        self.state = state
        state_colors = {
            "Idle": "#808080",
            "Listening": "#00FF00",
            "Thinking": "#FFFF00",
            "Speaking": "#FF0000",
            "Timeout": "#FF8C00"
        }
        self.status_lbl.configure(text=f"Status: {state}")
        self.status_dot.configure(text_color=state_colors.get(state, "#808080"))

    # --- UI Assembly ---
    def build_ui(self):
        """Constructs layout widgets, sidebars, and sub-panels."""
        
        # Main Grid Layout (1 row, 2 columns: Sidebar & Main Area)
        self.window.grid_rowconfigure(0, weight=1)
        self.window.grid_columnconfigure(0, weight=0, minsize=200) # Sidebar width
        self.window.grid_columnconfigure(1, weight=1)              # Content area

        # 1. Sidebar Frame
        self.sidebar = ctk.CTkFrame(self.window, fg_color=self.bg_sidebar, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        # Sidebar Logo
        logo_lbl = ctk.CTkLabel(
            self.sidebar,
            text="🦁 LEO AI",
            font=self.scaled_font("Arial", 22, "bold"),
            text_color=self.accent_color if not self.high_contrast else "#FFFFFF"
        )
        logo_lbl.pack(pady=30, padx=20)

        # Nav Buttons
        self.nav_chat_btn = ctk.CTkButton(
            self.sidebar, text="💬 LEO Chat", anchor="w",
            font=self.scaled_font("Arial", 14, "bold"),
            command=lambda: self.switch_view("chat")
        )
        self.nav_chat_btn.pack(fill="x", padx=15, pady=8)

        self.nav_task_btn = ctk.CTkButton(
            self.sidebar, text="📋 Task Board", anchor="w",
            font=self.scaled_font("Arial", 14, "bold"),
            command=lambda: self.switch_view("tasks")
        )
        self.nav_task_btn.pack(fill="x", padx=15, pady=8)

        self.nav_cal_btn = ctk.CTkButton(
            self.sidebar, text="📅 Calendar", anchor="w",
            font=self.scaled_font("Arial", 14, "bold"),
            command=lambda: self.switch_view("calendar")
        )
        self.nav_cal_btn.pack(fill="x", padx=15, pady=8)

        self.nav_mem_btn = ctk.CTkButton(
            self.sidebar, text="🧠 Memory Vault", anchor="w",
            font=self.scaled_font("Arial", 14, "bold"),
            command=lambda: self.switch_view("memory")
        )
        self.nav_mem_btn.pack(fill="x", padx=15, pady=8)

        self.nav_sett_btn = ctk.CTkButton(
            self.sidebar, text="⚙️ Settings", anchor="w",
            font=self.scaled_font("Arial", 14, "bold"),
            command=lambda: self.switch_view("settings")
        )
        self.nav_sett_btn.pack(fill="x", padx=15, pady=8)

        # Active Status panel at bottom of sidebar
        self.sidebar_footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.sidebar_footer.pack(side="bottom", fill="x", padx=15, pady=20)

        self.status_dot = ctk.CTkLabel(
            self.sidebar_footer, text="●", font=self.scaled_font("Arial", 16), text_color="#808080"
        )
        self.status_dot.pack(side="left", padx=5)

        self.status_lbl = ctk.CTkLabel(
            self.sidebar_footer, text="Status: Idle", font=self.scaled_font("Arial", 12)
        )
        self.status_lbl.pack(side="left", padx=5)

        # 2. Main Content Container
        self.content_container = ctk.CTkFrame(self.window, fg_color="transparent")
        self.content_container.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        
        # Initialize views
        self.views = {}
        self.build_chat_view()
        self.build_tasks_view()
        self.build_calendar_view()
        self.build_memory_view()
        self.build_settings_view()

        # Show initial view
        self.switch_view("chat")

    def switch_view(self, view_name: str):
        """Toggles content frames to display the selected view."""
        self.active_view = view_name
        for name, frame in self.views.items():
            if name == view_name:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()

    # --- View 1: Chat Dashboard ---
    def build_chat_view(self):
        frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.views["chat"] = frame

        # Grid: Left Column (Chat box & Input), Right Column (Orb, Widgets)
        frame.grid_columnconfigure(0, weight=3)
        frame.grid_columnconfigure(1, weight=2, minsize=320)
        frame.grid_rowconfigure(0, weight=1)

        # Left Column Frame
        chat_col = ctk.CTkFrame(frame, fg_color="transparent")
        chat_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        chat_col.grid_rowconfigure(0, weight=1)
        chat_col.grid_rowconfigure(1, weight=0)

        # Conversation log
        self.chat_box = ctk.CTkTextbox(
            chat_col,
            font=self.scaled_font("Arial", 14),
            spacing1=6,
            spacing2=6,
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        self.chat_box.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        self.chat_box.insert("end", "Leo: Hello, Boss. I am fully synchronized and ready.\n\n")
        self.chat_box.configure(state="disabled")

        # Bottom Entry Panel (ChatGPT Style)
        input_panel = ctk.CTkFrame(
            chat_col, 
            fg_color=self.bg_panel, 
            border_width=1, 
            border_color=self.border_color, 
            corner_radius=16, 
            height=80
        )
        input_panel.grid(row=1, column=0, sticky="ew")
        input_panel.grid_columnconfigure(0, weight=1)
        input_panel.grid_rowconfigure(0, weight=1)

        self.chat_entry = ctk.CTkEntry(
            input_panel,
            placeholder_text="Message Leo (Ctrl+L for Voice)...",
            font=self.scaled_font("Arial", 14),
            fg_color="transparent",
            border_width=0
        )
        self.chat_entry.grid(row=0, column=0, sticky="ew", padx=15, pady=15)
        self.chat_entry.bind("<Return>", lambda e: self.send_text_command())

        # Buttons on right of input
        btn_box = ctk.CTkFrame(input_panel, fg_color="transparent")
        btn_box.grid(row=0, column=1, sticky="ns", padx=10)

        self.mic_btn = ctk.CTkButton(
            btn_box, text="🎤 Speak", width=80,
            fg_color=self.accent_color,
            font=self.scaled_font("Arial", 12, "bold"),
            command=self.toggle_voice_capture
        )
        self.mic_btn.pack(side="left", padx=5, pady=15)

        self.send_btn = ctk.CTkButton(
            btn_box, text="Send", width=60,
            font=self.scaled_font("Arial", 12, "bold"),
            command=self.send_text_command
        )
        self.send_btn.pack(side="left", padx=5, pady=15)

        # Right Column Frame (Orb & Widgets)
        widget_col = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        widget_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        # AI Orb Container
        orb_panel = ctk.CTkFrame(
            widget_col, 
            fg_color=self.bg_panel, 
            border_width=1, 
            border_color=self.border_color, 
            corner_radius=16
        )
        orb_panel.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            orb_panel, text="Leo Core Core Matrix", font=self.scaled_font("Arial", 12, "bold"), text_color="grey"
        ).pack(pady=(10, 0))

        # Animated AI Orb Canvas
        self.orb_canvas = ctk.CTkCanvas(
            orb_panel, width=160, height=160, bg=self.bg_panel, highlightthickness=0
        )
        self.orb_canvas.pack(pady=15)

        # Weather Widget
        self.weather_panel = ctk.CTkFrame(
            widget_col, 
            fg_color=self.bg_panel, 
            border_width=1, 
            border_color=self.border_color, 
            corner_radius=16
        )
        self.weather_panel.pack(fill="x", pady=10)
        self.weather_lbl = ctk.CTkLabel(
            self.weather_panel, text="⛅ Weather Brief: Syncing...",
            font=self.scaled_font("Arial", 13), wraplength=280
        )
        self.weather_lbl.pack(padx=15, pady=15)

        # Telemetry Widget
        self.telemetry_panel = ctk.CTkFrame(
            widget_col,
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        self.telemetry_panel.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            self.telemetry_panel, text="💻 System Performance", font=self.scaled_font("Arial", 14, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        self.battery_lbl = ctk.CTkLabel(self.telemetry_panel, text="🔋 Battery: Calculating...", font=self.scaled_font("Arial", 12))
        self.battery_lbl.pack(anchor="w", padx=15, pady=(2, 0))
        self.battery_progress = ctk.CTkProgressBar(self.telemetry_panel, height=8)
        self.battery_progress.pack(fill="x", padx=15, pady=(0, 6))
        self.battery_progress.set(0.0)
        
        self.cpu_lbl = ctk.CTkLabel(self.telemetry_panel, text="⚙️ CPU Load: Calculating...", font=self.scaled_font("Arial", 12))
        self.cpu_lbl.pack(anchor="w", padx=15, pady=(2, 0))
        self.cpu_progress = ctk.CTkProgressBar(self.telemetry_panel, height=8)
        self.cpu_progress.pack(fill="x", padx=15, pady=(0, 6))
        self.cpu_progress.set(0.0)
        
        self.ram_lbl = ctk.CTkLabel(self.telemetry_panel, text="🧠 RAM Usage: Calculating...", font=self.scaled_font("Arial", 12))
        self.ram_lbl.pack(anchor="w", padx=15, pady=(2, 0))
        self.ram_progress = ctk.CTkProgressBar(self.telemetry_panel, height=8)
        self.ram_progress.pack(fill="x", padx=15, pady=(0, 6))
        self.ram_progress.set(0.0)
        
        self.storage_lbl = ctk.CTkLabel(self.telemetry_panel, text="💾 Storage (C:): Calculating...", font=self.scaled_font("Arial", 12))
        self.storage_lbl.pack(anchor="w", padx=15, pady=(2, 0))
        self.storage_progress = ctk.CTkProgressBar(self.telemetry_panel, height=8)
        self.storage_progress.pack(fill="x", padx=15, pady=(0, 6))
        self.storage_progress.set(0.0)
        
        self.network_lbl = ctk.CTkLabel(self.telemetry_panel, text="🌐 Link Speed: Querying...", font=self.scaled_font("Arial", 12))
        self.network_lbl.pack(anchor="w", padx=15, pady=(2, 10))

        # Spotify Now Playing Widget
        spotify_panel = ctk.CTkFrame(
            widget_col, 
            fg_color=self.bg_panel, 
            border_width=1, 
            border_color=self.border_color, 
            corner_radius=16
        )
        spotify_panel.pack(fill="x", pady=10)

        ctk.CTkLabel(
            spotify_panel, text="🎵 Now Playing", font=self.scaled_font("Arial", 14, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))

        self.art_label = ctk.CTkLabel(
            spotify_panel, text="[No Music Active]", width=120, height=120,
            fg_color="#2b2b2b", corner_radius=10
        )
        self.art_label.pack(pady=5)

        self.track_name_lbl = ctk.CTkLabel(
            spotify_panel, text="Idle", font=self.scaled_font("Arial", 13, "bold"), wraplength=260
        )
        self.track_name_lbl.pack(pady=2)

        self.artist_lbl = ctk.CTkLabel(
            spotify_panel, text="", font=self.scaled_font("Arial", 11), text_color="grey", wraplength=260
        )
        self.artist_lbl.pack(pady=2)

        self.music_progress = ctk.CTkProgressBar(spotify_panel, width=200)
        self.music_progress.pack(pady=10)
        self.music_progress.set(0.0)

        media_ctrls = ctk.CTkFrame(spotify_panel, fg_color="transparent")
        media_ctrls.pack(pady=5)

        self.prev_btn = ctk.CTkButton(media_ctrls, text="⏮", width=40, command=self.media_prev)
        self.prev_btn.pack(side="left", padx=5)

        self.play_btn = ctk.CTkButton(media_ctrls, text="▶", width=60, command=self.media_toggle)
        self.play_btn.pack(side="left", padx=5)

        self.next_btn = ctk.CTkButton(media_ctrls, text="⏭", width=40, command=self.media_next)
        self.next_btn.pack(side="left", padx=5)

        self.vol_ctrl = ctk.CTkSlider(spotify_panel, from_=0, to=100, width=180, command=self.media_vol_change)
        self.vol_ctrl.pack(pady=10)
        self.vol_ctrl.set(50)

        # Quick Actions
        actions_panel = ctk.CTkFrame(
            widget_col, 
            fg_color=self.bg_panel, 
            border_width=1, 
            border_color=self.border_color, 
            corner_radius=16
        )
        actions_panel.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            actions_panel, text="⚡ Quick Commands", font=self.scaled_font("Arial", 13, "bold")
        ).pack(anchor="w", padx=15, pady=8)

        act_grid = ctk.CTkFrame(actions_panel, fg_color="transparent")
        act_grid.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkButton(
            act_grid, text="Morning Brief", font=self.scaled_font("Arial", 11), width=130,
            command=lambda: self.trigger_brief_action()
        ).grid(row=0, column=0, padx=5, pady=5)

        ctk.CTkButton(
            act_grid, text="Check Gmail", font=self.scaled_font("Arial", 11), width=130,
            command=lambda: self.send_silent_command("Read unread emails")
        ).grid(row=0, column=1, padx=5, pady=5)

        ctk.CTkButton(
            act_grid, text="Break Suggest", font=self.scaled_font("Arial", 11), width=130,
            command=lambda: self.trigger_break_check()
        ).grid(row=1, column=0, padx=5, pady=5)

        ctk.CTkButton(
            act_grid, text="Clear Chat", font=self.scaled_font("Arial", 11), width=130,
            command=self.clear_chat_log
        ).grid(row=1, column=1, padx=5, pady=5)

        # Subtitle captions at bottom of chat panel
        self.caption_lbl = ctk.CTkLabel(
            chat_col, text="", font=self.scaled_font("Arial", 12, "italic"),
            text_color=self.accent_color, wraplength=550
        )
        self.caption_lbl.grid(row=2, column=0, pady=5, sticky="ew")

    # --- View 2: Tasks Manager ---
    def build_tasks_view(self):
        frame = ctk.CTkFrame(self.content_container, fg_color=self.bg_panel)
        self.views["tasks"] = frame

        ctk.CTkLabel(
            frame, text="📋 Task Dashboard Manager", font=self.scaled_font("Arial", 20, "bold")
        ).pack(pady=15, padx=20, anchor="w")

        # Split: Left (checklist), Right (Add Form)
        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=10)
        inner.grid_columnconfigure(0, weight=3)
        inner.grid_columnconfigure(1, weight=2)
        inner.grid_rowconfigure(0, weight=1)

        # Left Checklist Frame
        self.tasks_list_frame = ctk.CTkScrollableFrame(
            inner, 
            label_text="Your Active Tasks",
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        self.tasks_list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Right Add Form Frame
        form_frame = ctk.CTkFrame(
            inner, 
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        form_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(
            form_frame, text="Add New Task", font=self.scaled_font("Arial", 16, "bold")
        ).pack(pady=15, padx=15, anchor="w")

        ctk.CTkLabel(form_frame, text="Description:", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_task_desc = ctk.CTkEntry(form_frame, font=self.scaled_font("Arial", 13))
        self.new_task_desc.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(form_frame, text="Priority:", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_task_prio = ctk.CTkOptionMenu(form_frame, values=["low", "medium", "high"])
        self.new_task_prio.pack(fill="x", padx=15, pady=5)
        self.new_task_prio.set("medium")

        ctk.CTkLabel(form_frame, text="Due Date (optional):", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_task_due = ctk.CTkEntry(form_frame, placeholder_text="e.g. tomorrow, 9 PM", font=self.scaled_font("Arial", 13))
        self.new_task_due.pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            form_frame, text="Save Task", font=self.scaled_font("Arial", 13, "bold"),
            command=self.gui_add_task
        ).pack(fill="x", padx=15, pady=25)

        self.refresh_tasks_view()

    def refresh_tasks_view(self):
        """Loads and lists tasks in the scrollable checklist."""
        for widget in self.tasks_list_frame.winfo_children():
            widget.destroy()

        try:
            tasks = TaskModule.list_detailed()
        except Exception:
            tasks = []

        if not tasks:
            ctk.CTkLabel(
                self.tasks_list_frame, text="No tasks on list, Boss.",
                font=self.scaled_font("Arial", 13, "italic")
            ).pack(pady=20)
            return

        for idx, t in enumerate(tasks):
            t_row = ctk.CTkFrame(self.tasks_list_frame, fg_color="transparent")
            t_row.pack(fill="x", pady=5)

            # Checkbox
            status_var = ctk.StringVar(value="on" if t.get("status") == "completed" else "off")
            cb = ctk.CTkCheckBox(
                t_row, text=t.get("task"), font=self.scaled_font("Arial", 13),
                variable=status_var, onvalue="on", offvalue="off",
                command=lambda val=status_var, i=idx: self.gui_complete_task(i, val)
            )
            cb.pack(side="left", padx=10, fill="x", expand=True)

            # Priority Badge
            prio = t.get("priority", "medium")
            badge_colors = {"high": "#e53935", "medium": "#fb8c00", "low": "#43a047"}
            badge = ctk.CTkLabel(
                t_row, text=prio.upper(), font=self.scaled_font("Arial", 10, "bold"),
                fg_color=badge_colors.get(prio, "grey"), text_color="white",
                corner_radius=4, width=60
            )
            badge.pack(side="right", padx=5)

            # Delete Button
            del_btn = ctk.CTkButton(
                t_row, text="🗑", width=30, fg_color="#b71c1c", hover_color="#880e4f",
                command=lambda i=idx: self.gui_delete_task(i)
            )
            del_btn.pack(side="right", padx=5)

    def gui_add_task(self):
        desc = self.new_task_desc.get().strip()
        if not desc:
            return
        prio = self.new_task_prio.get()
        due = self.new_task_due.get().strip() or None
        TaskModule.add(desc, prio, due)
        self.new_task_desc.delete(0, "end")
        self.new_task_due.delete(0, "end")
        self.refresh_tasks_view()
        self.append_chat("System", f"Added task: '{desc}'")

    def gui_complete_task(self, index, var):
        if var.get() == "on":
            task_text = TaskModule.mark_completed(index)
            if task_text:
                self.append_chat("System", f"Completed task: '{task_text}'")
                threading.Thread(target=self.proactive_engine.celebrate_task_completion, args=(task_text,), daemon=True).start()
        else:
            # Mark pending
            db = DatabaseManager()
            rows = db.list_tasks()
            if 0 <= index < len(rows):
                db.update_task_status(rows[index]["id"], "pending")
        self.refresh_tasks_view()

    def gui_delete_task(self, index):
        task_text = TaskModule.remove(index)
        if task_text:
            self.append_chat("System", f"Deleted task: '{task_text}'")
        self.refresh_tasks_view()

    # --- View 3: Calendar View ---
    def build_calendar_view(self):
        frame = ctk.CTkFrame(self.content_container, fg_color=self.bg_panel)
        self.views["calendar"] = frame

        ctk.CTkLabel(
            frame, text="📅 Calendar Planner & Meeting Scheduler", font=self.scaled_font("Arial", 20, "bold")
        ).pack(pady=15, padx=20, anchor="w")

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=10)
        inner.grid_columnconfigure(0, weight=3)
        inner.grid_columnconfigure(1, weight=2)
        inner.grid_rowconfigure(0, weight=1)

        # Left events panel
        self.events_box = ctk.CTkTextbox(
            inner, 
            font=self.scaled_font("Arial", 13), 
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        self.events_box.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Right Event Creator Form
        form_frame = ctk.CTkFrame(
            inner, 
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        form_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(
            form_frame, text="Schedule Event", font=self.scaled_font("Arial", 16, "bold")
        ).pack(pady=15, padx=15, anchor="w")

        ctk.CTkLabel(form_frame, text="Event Title:", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_event_title = ctk.CTkEntry(form_frame, font=self.scaled_font("Arial", 13))
        self.new_event_title.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(form_frame, text="Start ISO Time (YYYY-MM-DDTHH:MM:SS):", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_event_time = ctk.CTkEntry(
            form_frame, placeholder_text=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            font=self.scaled_font("Arial", 13)
        )
        self.new_event_time.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(form_frame, text="Description (optional):", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_event_desc = ctk.CTkEntry(form_frame, font=self.scaled_font("Arial", 13))
        self.new_event_desc.pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            form_frame, text="Create Google Event", font=self.scaled_font("Arial", 13, "bold"),
            command=self.gui_create_event
        ).pack(fill="x", padx=15, pady=25)

        self.refresh_calendar_view()

    def refresh_calendar_view(self):
        """Fetches calendar events and renders in textbox."""
        self.events_box.configure(state="normal")
        self.events_box.delete("1.0", "end")
        self.events_box.insert("end", "Loading Calendar events...\n")
        self.events_box.configure(state="disabled")

        def run_sync():
            try:
                cal = CalendarModule()
                evs = cal.list_today_events()
            except Exception as e:
                evs = f"Google Calendar error: {e}"

            self.window.after(0, lambda: self.update_events_textbox(evs))

        threading.Thread(target=run_sync, daemon=True).start()

    def update_events_textbox(self, text):
        self.events_box.configure(state="normal")
        self.events_box.delete("1.0", "end")
        self.events_box.insert("end", text)
        self.events_box.configure(state="disabled")

    def gui_create_event(self):
        title = self.new_event_title.get().strip()
        time_iso = self.new_event_time.get().strip()
        desc = self.new_event_desc.get().strip() or None
        if not title or not time_iso:
            return

        def run_insert():
            try:
                cal = CalendarModule()
                res = cal.create_event(title, time_iso, desc)
            except Exception as e:
                res = f"Failed: {e}"
            self.window.after(0, lambda: self.append_chat("System", res))
            self.window.after(0, self.refresh_calendar_view)

        threading.Thread(target=run_insert, daemon=True).start()
        self.new_event_title.delete(0, "end")
        self.new_event_time.delete(0, "end")
        self.new_event_desc.delete(0, "end")

    # --- View 4: Memory Vault View ---
    def build_memory_view(self):
        frame = ctk.CTkFrame(self.content_container, fg_color=self.bg_panel)
        self.views["memory"] = frame

        ctk.CTkLabel(
            frame, text="🧠 Memory Database Vault", font=self.scaled_font("Arial", 20, "bold")
        ).pack(pady=15, padx=20, anchor="w")

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=10)
        inner.grid_columnconfigure(0, weight=3)
        inner.grid_columnconfigure(1, weight=2)
        inner.grid_rowconfigure(0, weight=1)

        self.memory_list = ctk.CTkScrollableFrame(
            inner, 
            label_text="Core User Profile Facts",
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        self.memory_list.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        form_frame = ctk.CTkFrame(
            inner, 
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        form_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(
            form_frame, text="Insert Fact", font=self.scaled_font("Arial", 16, "bold")
        ).pack(pady=15, padx=15, anchor="w")

        ctk.CTkLabel(form_frame, text="Fact Key (e.g. user_name):", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_mem_key = ctk.CTkEntry(form_frame, font=self.scaled_font("Arial", 13))
        self.new_mem_key.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(form_frame, text="Category:", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_mem_cat = ctk.CTkEntry(form_frame, placeholder_text="personal, preferences", font=self.scaled_font("Arial", 13))
        self.new_mem_cat.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(form_frame, text="Fact Value:", font=self.scaled_font("Arial", 12)).pack(padx=15, anchor="w")
        self.new_mem_val = ctk.CTkEntry(form_frame, font=self.scaled_font("Arial", 13))
        self.new_mem_val.pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            form_frame, text="Commit Memory", font=self.scaled_font("Arial", 13, "bold"),
            command=self.gui_add_memory
        ).pack(fill="x", padx=15, pady=25)

        self.refresh_memory_view()

    def refresh_memory_view(self):
        for widget in self.memory_list.winfo_children():
            widget.destroy()

        try:
            mems = self.db.get_all_memory()
        except Exception:
            mems = []

        if not mems:
            ctk.CTkLabel(
                self.memory_list, text="Leo's memory bank is currently empty.",
                font=self.scaled_font("Arial", 13, "italic")
            ).pack(pady=20)
            return

        for m in mems:
            row = ctk.CTkFrame(self.memory_list, fg_color="transparent")
            row.pack(fill="x", pady=6)

            text_lbl = ctk.CTkLabel(
                row, text=f"• {m['key']} ({m['category']}): {m['value']}",
                font=self.scaled_font("Arial", 13), wraplength=290, justify="left"
            )
            text_lbl.pack(side="left", padx=5)

            del_btn = ctk.CTkButton(
                row, text="🗑", width=30, fg_color="#b71c1c", hover_color="#880e4f",
                command=lambda k=m['key']: self.gui_delete_memory(k)
            )
            del_btn.pack(side="right", padx=5)

    def gui_add_memory(self):
        key = self.new_mem_key.get().strip().lower()
        cat = self.new_mem_cat.get().strip() or "general"
        val = self.new_mem_val.get().strip()
        if not key or not val:
            return
        self.db.set_memory(key, cat, val)
        self.new_mem_key.delete(0, "end")
        self.new_mem_cat.delete(0, "end")
        self.new_mem_val.delete(0, "end")
        self.refresh_memory_view()
        self.append_chat("System", f"Learned fact about Boss: '{key}' is '{val}'")

    def gui_delete_memory(self, key):
        cursor = self.db.conn.cursor()
        cursor.execute("DELETE FROM memory WHERE key = ?", (key,))
        self.db.conn.commit()
        self.refresh_memory_view()

    # --- View 5: Settings and Accessibility Panel ---
    def build_settings_view(self):
        frame = ctk.CTkScrollableFrame(
            self.content_container, 
            fg_color=self.bg_panel,
            border_width=1,
            border_color=self.border_color,
            corner_radius=16
        )
        self.views["settings"] = frame

        ctk.CTkLabel(
            frame, text="⚙️ LEO System & Accessibility Settings", font=self.scaled_font("Arial", 20, "bold")
        ).pack(pady=15, padx=20, anchor="w")

        # Provider
        ctk.CTkLabel(frame, text="LLM API Provider:", font=self.scaled_font("Arial", 13, "bold")).pack(padx=20, pady=(10, 2), anchor="w")
        self.prov_opt = ctk.CTkOptionMenu(
            frame, values=["gemini", "ollama", "openai", "anthropic", "huggingface"],
            command=self.settings_on_provider_change
        )
        self.prov_opt.pack(padx=20, fill="x", pady=5)

        # Model Name
        ctk.CTkLabel(frame, text="Model Name:", font=self.scaled_font("Arial", 13, "bold")).pack(padx=20, pady=(10, 2), anchor="w")
        self.model_ent = ctk.CTkEntry(frame, font=self.scaled_font("Arial", 13))
        self.model_ent.pack(padx=20, fill="x", pady=5)

        # Temperature
        ctk.CTkLabel(frame, text="Temperature:", font=self.scaled_font("Arial", 13, "bold")).pack(padx=20, pady=(10, 2), anchor="w")
        self.temp_slider = ctk.CTkSlider(frame, from_=0.0, to=1.0, number_of_steps=10, command=self.update_temp_lbl)
        self.temp_slider.pack(padx=20, fill="x", pady=5)
        self.temp_lbl = ctk.CTkLabel(frame, text="0.7")
        self.temp_lbl.pack(padx=20, anchor="w")

        # Reasoning Mode
        self.reasoning_var = ctk.StringVar(value="off")
        self.reason_cb = ctk.CTkCheckBox(
            frame, text="Enable Reasoning Loop (Goal -> Plan -> Reflect)", font=self.scaled_font("Arial", 13, "bold"),
            variable=self.reasoning_var, onvalue="on", offvalue="off"
        )
        self.reason_cb.pack(padx=20, pady=15, anchor="w")

        # Conversation Timeout
        ctk.CTkLabel(frame, text="Conversation Timeout (seconds):", font=self.scaled_font("Arial", 13, "bold")).pack(padx=20, pady=(10, 2), anchor="w")
        self.timeout_slider = ctk.CTkSlider(frame, from_=2.0, to=15.0, number_of_steps=13, command=self.update_timeout_lbl)
        self.timeout_slider.pack(padx=20, fill="x", pady=5)
        self.timeout_lbl = ctk.CTkLabel(frame, text="5")
        self.timeout_lbl.pack(padx=20, anchor="w")

        # System Voice Selection
        ctk.CTkLabel(frame, text="System TTS Voice Selection:", font=self.scaled_font("Arial", 13, "bold")).pack(padx=20, pady=(10, 2), anchor="w")
        voice_names = list(self.voice_name_to_id.keys()) if hasattr(self, "voice_name_to_id") else []
        if not voice_names:
            voice_names = ["Default System Voice"]
        self.voice_opt = ctk.CTkOptionMenu(frame, values=voice_names)
        self.voice_opt.pack(padx=20, fill="x", pady=5)

        # Font Scale
        ctk.CTkLabel(frame, text="Accessibility Font Scale (Requires App Restart):", font=self.scaled_font("Arial", 13, "bold")).pack(padx=20, pady=(10, 2), anchor="w")
        self.font_opt = ctk.CTkOptionMenu(frame, values=["1.0", "1.2", "1.4"])
        self.font_opt.pack(padx=20, fill="x", pady=5)

        # Theme Selector
        ctk.CTkLabel(frame, text="Color Theme (Requires App Restart):", font=self.scaled_font("Arial", 13, "bold")).pack(padx=20, pady=(10, 2), anchor="w")
        self.theme_opt = ctk.CTkOptionMenu(frame, values=["Blue", "Green", "Purple", "Dark"])
        self.theme_opt.pack(padx=20, fill="x", pady=5)

        # High Contrast
        self.contrast_var = ctk.StringVar(value="off")
        self.contrast_cb = ctk.CTkCheckBox(
            frame, text="High Contrast Stark Mode (Requires App Restart)", font=self.scaled_font("Arial", 13, "bold"),
            variable=self.contrast_var, onvalue="on", offvalue="off"
        )
        self.contrast_cb.pack(padx=20, pady=10, anchor="w")

        # Caption Mode
        self.caption_var = ctk.StringVar(value="off")
        self.caption_cb = ctk.CTkCheckBox(
            frame, text="Enable Caption Overlay (Display speech transcriptions)", font=self.scaled_font("Arial", 13, "bold"),
            variable=self.caption_var, onvalue="on", offvalue="off"
        )
        self.caption_cb.pack(padx=20, pady=10, anchor="w")

        # Voice Speed
        ctk.CTkLabel(frame, text="Voice Speed (pyttsx3 rate):", font=self.scaled_font("Arial", 13, "bold")).pack(padx=20, pady=(10, 2), anchor="w")
        self.speed_slider = ctk.CTkSlider(frame, from_=100, to=250, number_of_steps=15, command=self.update_speed_lbl)
        self.speed_slider.pack(padx=20, fill="x", pady=5)
        self.speed_lbl = ctk.CTkLabel(frame, text="175")
        self.speed_lbl.pack(padx=20, anchor="w")

        # Save Button
        ctk.CTkButton(
            frame, text="Save System Settings", font=self.scaled_font("Arial", 14, "bold"),
            fg_color="green", hover_color="#1b5e20",
            command=self.gui_save_settings
        ).pack(padx=20, pady=25, fill="x")

        self.gui_load_settings()

    def gui_load_settings(self):
        self.prov_opt.set(self.config.get("provider") or "gemini")
        self.model_ent.insert(0, self.config.get("model") or "gemini-2.0-flash-lite")
        self.temp_slider.set(float(self.config.get("temperature") or 0.7))
        self.temp_lbl.configure(text=f"{self.temp_slider.get():.1f}")
        self.reasoning_var.set("on" if self.config.get("reasoning_mode") else "off")
        
        self.timeout_slider.set(float(self.config.get("conv_timeout") or 5.0))
        self.timeout_lbl.configure(text=f"{int(self.timeout_slider.get())}")
        
        saved_voice_name = self.config.get("voice_name")
        if saved_voice_name and hasattr(self, "voice_name_to_id") and saved_voice_name in self.voice_name_to_id:
            self.voice_opt.set(saved_voice_name)
        else:
            self.voice_opt.set("Default System Voice")

        self.font_opt.set(str(self.config.get("font_scale") or "1.0"))
        self.theme_opt.set(self.config.get("color_theme") or "Blue")
        self.contrast_var.set("on" if self.config.get("high_contrast") else "off")
        self.caption_var.set("on" if self.config.get("caption_mode") else "off")
        self.speed_slider.set(int(self.config.get("voice_speed") or 175))
        self.speed_lbl.configure(text=f"{int(self.speed_slider.get())}")

    def settings_on_provider_change(self, choice: str):
        choice = choice.lower()
        self.model_ent.delete(0, "end")
        if choice == "gemini":
            self.model_ent.insert(0, "gemini-2.0-flash-lite")
        elif choice == "ollama":
            self.model_ent.insert(0, "gemma:2b")
        elif choice == "openai":
            self.model_ent.insert(0, "gpt-4o-mini")
        elif choice == "anthropic":
            self.model_ent.insert(0, "claude-3-5-sonnet-latest")
        elif choice == "huggingface":
            self.model_ent.insert(0, "mistralai/Mistral-7B-Instruct-v0.2")

    def update_temp_lbl(self, val):
        self.temp_lbl.configure(text=f"{float(val):.1f}")

    def update_speed_lbl(self, val):
        self.speed_lbl.configure(text=f"{int(val)}")

    def update_timeout_lbl(self, val):
        self.timeout_lbl.configure(text=f"{int(val)}")

    def gui_save_settings(self):
        self.config.set("provider", self.prov_opt.get())
        self.config.set("model", self.model_ent.get().strip())
        self.config.set("temperature", self.temp_slider.get())
        self.config.set("reasoning_mode", True if self.reasoning_var.get() == "on" else False)
        self.config.set("conv_timeout", int(self.timeout_slider.get()))
        
        selected_voice_name = self.voice_opt.get()
        if hasattr(self, "voice_name_to_id") and selected_voice_name in self.voice_name_to_id:
            self.config.set("voice_id", self.voice_name_to_id[selected_voice_name])
            self.config.set("voice_name", selected_voice_name)
        else:
            self.config.set("voice_id", "")
            self.config.set("voice_name", "Default System Voice")

        self.config.set("font_scale", self.font_opt.get())
        self.config.set("color_theme", self.theme_opt.get())
        self.config.set("high_contrast", True if self.contrast_var.get() == "on" else False)
        self.config.set("caption_mode", True if self.caption_var.get() == "on" else False)
        self.config.set("voice_speed", int(self.speed_slider.get()))
        self.append_chat("System", "Settings successfully written. Some settings require application restart.")

    # --- Actions Execution ---
    def trigger_brief_action(self):
        self.append_chat("System", "Generating morning brief...")
        def run_brief():
            self.set_state("Thinking")
            brief_text = self.proactive_engine.generate_daily_brief()
            self.window.after(0, lambda: self.append_chat("Leo", brief_text))
            self.set_state("Speaking")
            self.tts_speak(brief_text)
            self.set_state("Idle")
        threading.Thread(target=run_brief, daemon=True).start()

    def trigger_break_check(self):
        msg = self.proactive_engine.check_break_suggestion()
        if msg:
            self.append_chat("Leo", msg)
            threading.Thread(target=self.tts_speak, args=(msg,), daemon=True).start()
        else:
            self.append_chat("System", "Break suggestion check complete. No break needed yet.")

    def trigger_startup_brief(self):
        """Spoken greeting brief on startup."""
        self.set_state("Thinking")
        brief = self.proactive_engine.generate_daily_brief()
        self.append_chat("Leo", brief)
        self.set_state("Speaking")
        self.tts_speak(brief)
        self.set_state("Idle")

    def send_text_command(self):
        """Sends user keyboard string input to agent pipeline."""
        cmd = self.chat_entry.get().strip()
        if not cmd:
            return
        
        self.chat_entry.delete(0, "end")
        self.append_chat("You", cmd)
        self.conv_mgr.add_message("user", cmd)

        # Proactively reset break timer
        self.proactive_engine.reset_activity_timer()

        # Handle direct stop keyboard input
        if cmd.lower() in ["stop", "leo stop", "stop speaking", "cancel"]:
            self.trigger_speech_interrupt()
            return

        def process():
            self.set_state("Thinking")
            response = self.agent.run(cmd)
            self.window.after(0, lambda: self.append_chat("Leo", response))
            self.conv_mgr.add_message("assistant", response)
            self.set_state("Speaking")
            self.tts_speak(response)
            self.window.after(0, self.start_conversation_timeout_countdown)

        threading.Thread(target=process, daemon=True).start()

    def send_silent_command(self, cmd):
        self.append_chat("System", f"Command triggered: '{cmd}'")
        def process():
            self.set_state("Thinking")
            response = self.agent.run(cmd)
            self.window.after(0, lambda: self.append_chat("Leo", response))
            self.set_state("Speaking")
            self.tts_speak(response)
            self.set_state("Idle")
        threading.Thread(target=process, daemon=True).start()

    def toggle_voice_capture(self):
        if not self.is_listening:
            self.is_listening = True
            threading.Thread(target=self.start_listening, daemon=True).start()

    def start_listening(self):
        self.set_state("Listening")
        self.mic_btn.configure(state="disabled")
        
        if self.config.get("caption_mode"):
            self.window.after(0, lambda: self.caption_lbl.configure(text="Listening for voice..."))

        command = self.stt.listen()

        if not command:
            self.append_chat("Leo", "I couldn't hear anything, Boss.")
            self.set_state("Speaking")
            self.tts_speak("I couldn't hear anything, Boss.")
            self.set_state("Idle")
            self.mic_btn.configure(state="normal")
            self.is_listening = False
            return

        self.append_chat("You", command)
        self.conv_mgr.add_message("user", command)
        self.proactive_engine.reset_activity_timer()

        if self.config.get("caption_mode"):
            self.window.after(0, lambda: self.caption_lbl.configure(text=f"User: {command}"))

        if command.lower() in ["stop", "leo stop", "stop speaking", "cancel"]:
            self.trigger_speech_interrupt()
            self.mic_btn.configure(state="normal")
            self.is_listening = False
            return

        self.set_state("Thinking")
        response = self.agent.run(command)

        self.append_chat("Leo", response)
        self.conv_mgr.add_message("assistant", response)

        if self.config.get("caption_mode"):
            self.window.after(0, lambda: self.caption_lbl.configure(text=f"Leo: {response}"))

        self.set_state("Speaking")
        self.tts_speak(response)
        
        self.mic_btn.configure(state="normal")
        self.is_listening = False
        self.window.after(0, self.start_conversation_timeout_countdown)

    def start_conversation_timeout_countdown(self):
        """Starts the continuous conversation timeout window."""
        self.set_state("Timeout")
        self.timeout_remaining = self.conv_timeout
        self.run_timeout_tick()

    def run_timeout_tick(self):
        if self.state != "Timeout":
            return
        if self.timeout_remaining <= 0:
            self.set_state("Idle")
            if self.config.get("caption_mode"):
                self.caption_lbl.configure(text="")
            return
        
        self.status_lbl.configure(text=f"Continuous listening: {self.timeout_remaining}s")
        self.timeout_remaining -= 1
        self.window.after(1000, self.run_timeout_tick)

    def tts_speak(self, text: str):
        """Cleans and reads response via TextToSpeech subprocess."""
        clean_text = ResponseFormatter.clean_text_for_tts(text)
        if clean_text:
            self.tts.speak(clean_text)

    # --- Background Wake Word & Speech Interruption Loop ---
    def start_wake_word_listener(self):
        """Unified background microphone listener for wake word, continuous conversation, and speech interruption."""
        import sounddevice as sd
        from scipy.io.wavfile import write
        
        fs = 16000
        clip_duration = 1.5  # Responsive 1.5-second clip window
        wake_word_lower = "leo"
        
        while True:
            try:
                current_state = self.state
                
                # Check if we should listen in the current state
                if current_state not in ["Idle", "Timeout", "Speaking"]:
                    time.sleep(0.2)
                    continue
                
                # Record brief clip
                audio = sd.rec(
                    int(clip_duration * fs),
                    samplerate=fs,
                    channels=1,
                    dtype="int16"
                )
                sd.wait()
                
                # Verify state hasn't changed to a non-listening state during recording
                if self.state not in ["Idle", "Timeout", "Speaking"]:
                    continue
                
                # Check energy to skip dead silence
                rms = np.sqrt(np.mean(audio**2))
                if rms < 100:
                    continue
                
                filename = "temp_background.wav"
                write(filename, fs, audio)
                
                with self.stt.lock:
                    segments, info = self.stt.model.transcribe(
                        filename,
                        language="en",
                        beam_size=3,
                        vad_filter=True
                    )
                
                text = " ".join(segment.text for segment in segments).strip().lower()
                
                if os.path.exists(filename):
                    try:
                        os.remove(filename)
                    except Exception:
                        pass
                
                if not text:
                    continue
                
                print(f"[BG Listener] State: {current_state} | Heard: '{text}'")
                
                # Case 1: In SPEAKING state, check for interrupt commands
                if current_state == "Speaking":
                    interrupt_phrases = ["stop", "leo stop", "stop speaking", "cancel", "shut up"]
                    if any(phrase in text for phrase in interrupt_phrases):
                        print("Interrupt phrase heard! Stopping speech.")
                        self.window.after(0, self.trigger_speech_interrupt)
                
                # Case 2: In TIMEOUT state, treat any non-silence speech as continuous command
                elif current_state == "Timeout":
                    # Check if user says stop/cancel
                    if any(phrase in text for phrase in ["stop", "leo stop", "stop speaking", "cancel"]):
                        self.window.after(0, self.trigger_speech_interrupt)
                        continue
                    
                    # Strip wake word if spoken, but not required
                    clean_cmd = text
                    if clean_cmd.startswith("leo "):
                        clean_cmd = clean_cmd[4:]
                    elif clean_cmd.startswith("hey leo "):
                        clean_cmd = clean_cmd[8:]
                    
                    clean_cmd = clean_cmd.strip(",. ").strip()
                    if clean_cmd:
                        print(f"Continuous command: {clean_cmd}")
                        self.window.after(0, lambda cmd=clean_cmd: self.execute_chained_command(cmd))
                
                # Case 3: In IDLE state, check for wake word
                elif current_state == "Idle":
                    if wake_word_lower in text:
                        print(f"Wake word '{wake_word_lower}' detected!")
                        idx = text.find(wake_word_lower)
                        command = text[idx + len(wake_word_lower):].strip(",. ").strip()
                        self.window.after(0, lambda cmd=command: self.on_wake_word_heard(cmd))
                        
            except Exception as e:
                print(f"Background listener loop encountered error: {e}")
                time.sleep(1)

    def on_wake_word_heard(self, extracted_command=""):
        """Fires when wake word 'Leo' is heard."""
        # Stop any active speaking
        self.tts.stop()

        # Play activation beep
        try:
            winsound.Beep(2000, 150)
        except Exception:
            pass

        if extracted_command:
            print(f"Wake word chained command detected: {extracted_command}")
            self.window.after(0, lambda: self.execute_chained_command(extracted_command))
        else:
            self.window.after(0, self.toggle_voice_capture)

    def execute_chained_command(self, cmd):
        self.append_chat("You", cmd)
        self.conv_mgr.add_message("user", cmd)
        self.proactive_engine.reset_activity_timer()

        if self.config.get("caption_mode"):
            self.window.after(0, lambda: self.caption_lbl.configure(text=f"User: {cmd}"))

        if cmd.lower() in ["stop", "leo stop", "stop speaking", "cancel"]:
            self.trigger_speech_interrupt()
            return

        def process():
            self.set_state("Thinking")
            response = self.agent.run(cmd)
            self.window.after(0, lambda: self.append_chat("Leo", response))
            self.conv_mgr.add_message("assistant", response)
            
            if self.config.get("caption_mode"):
                self.window.after(0, lambda: self.caption_lbl.configure(text=f"Leo: {response}"))
                
            self.set_state("Speaking")
            self.tts_speak(response)
            self.window.after(0, self.start_conversation_timeout_countdown)

        threading.Thread(target=process, daemon=True).start()

    def run(self):
        self.window.mainloop()

    # --- Helpers ---
    def append_chat(self, sender: str, text: str):
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"{sender}: {text}\n\n")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")
        # Persistent storage for chat messages
        if sender in ["You", "Leo"]:
            try:
                self.db.add_history(sender, text)
            except Exception as e:
                print(f"Error saving to history db: {e}")

    def clear_chat_log(self):
        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.configure(state="disabled")

    def get_active_window_title(self) -> str:
        """Retrieves title of the foreground active application window using Windows ctypes API."""
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
            buff = ctypes.create_unicode_buffer(length + 1)
            ctypes.windll.user32.GetWindowTextW(hwnd, buff, length + 1)
            return buff.value or "Desktop"
        except Exception:
            return "Unknown Application"

    def get_selected_text(self) -> str:
        """Simulates Ctrl+C keypress to pull selected text into the clipboard, parses it, and restores clipboard state."""
        try:
            import pyautogui
            try:
                old_clip = self.window.clipboard_get()
            except Exception:
                old_clip = ""
            
            self.window.clipboard_clear()
            pyautogui.hotkey("ctrl", "c")
            time.sleep(0.15)
            
            try:
                selected = self.window.clipboard_get()
            except Exception:
                selected = ""
                
            # Restore previous clipboard content
            self.window.clipboard_clear()
            if old_clip:
                self.window.clipboard_append(old_clip)
                
            return selected
        except Exception:
            return ""

    def get_clipboard_text(self) -> str:
        """Gets currently stored text in system clipboard."""
        try:
            return self.window.clipboard_get()
        except Exception:
            return ""

    def check_notifications(self):
        notification = NotificationManager.get()
        if notification:
            title, message = notification
            NotificationPopup.show(title, message)
        self.window.after(1000, self.check_notifications)

    def update_telemetry(self):
        """Fetches and updates CPU, RAM, Battery, and Network status in the UI dashboard."""
        try:
            from modules.system_module import SystemModule
            
            # Battery
            bat = SystemModule.get_battery_status()
            charge = bat.get("charge", 100)
            charging = bat.get("charging", True)
            bat_text = f"🔋 Battery: {charge}% {'(Charging)' if charging else '(Discharging)'}"
            self.battery_lbl.configure(text=bat_text)
            self.battery_progress.set(charge / 100.0)
            
            # CPU
            cpu = SystemModule.get_cpu_usage()
            self.cpu_lbl.configure(text=f"⚙️ CPU Load: {cpu}%")
            self.cpu_progress.set(cpu / 100.0)
            
            # RAM
            ram = SystemModule.get_ram_usage()
            ram_pct = ram.get("percent", 30)
            ram_used = ram.get("used_gb", 4.0)
            ram_total = ram.get("total_gb", 16.0)
            self.ram_lbl.configure(text=f"🧠 RAM Usage: {ram_pct}% ({ram_used} / {ram_total} GB)")
            self.ram_progress.set(ram_pct / 100.0)
            
            # Storage
            storage = SystemModule.get_storage_usage()
            st_pct = storage.get("percent", 50)
            st_used = storage.get("used_gb", 200)
            st_total = storage.get("total_gb", 500)
            self.storage_lbl.configure(text=f"💾 Storage (C:): {st_pct}% ({st_used} / {st_total} GB)")
            self.storage_progress.set(st_pct / 100.0)
            
            # Network
            net = SystemModule.get_network_speed()
            self.network_lbl.configure(text=f"🌐 Link Speed: {net}")
            
        except Exception as e:
            print(f"Error updating telemetry GUI: {e}")
            
        # Run every 5 seconds
        self.window.after(5000, self.update_telemetry)

    def proactive_check_loop(self):
        """Runs periodic checks for break suggestion or schedules."""
        if self.state == "Idle":
            # Check for break suggestion
            msg = self.proactive_engine.check_break_suggestion()
            if msg:
                self.append_chat("Leo", msg)
                self.set_state("Speaking")
                self.tts_speak(msg)
                self.set_state("Idle")
        # Poll every 60 seconds
        self.window.after(60000, self.proactive_check_loop)

    # --- Animated AI Orb ---
    def animate_orb(self):
        """Draws a premium glowing, pulsing orb depending on Leo's state."""
        self.orb_canvas.delete("all")
        
        cx, cy = 80, 80
        t = time.time()
        
        accent = self.accent_color if not self.high_contrast else "#FFFFFF"
        
        if self.state == "Listening":
            # Glow rings (neon green)
            for r_offset in [25, 15, 5]:
                r = 30 + r_offset + math.sin(t * 12) * 8
                width = max(1, int(r_offset / 3))
                self.orb_canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#10B981", width=width)
            # Fluid waves or bouncing arcs
            for i in range(4):
                amp = math.sin(t * 15 + i * 1.5) * 12
                self.orb_canvas.create_line(cx - 50 + i * 25, cy + amp, cx - 25 + i * 25, cy - amp, fill="#34D399", width=3)
            # Center core
            self.orb_canvas.create_oval(cx-10, cy-10, cx+10, cy+10, fill="#10B981")
            
        elif self.state == "Thinking":
            # Golden/purple orbital matrix
            self.orb_canvas.create_oval(cx-40, cy-40, cx+40, cy+40, outline="#FBBF24", width=2, dash=(4, 4))
            self.orb_canvas.create_oval(cx-30, cy-30, cx+30, cy+30, outline="#8B5CF6", width=1, dash=(2, 2))
            # 4 orbiting particles
            for i in range(4):
                angle = t * 6 + (i * math.pi / 2)
                rx = cx + math.cos(angle) * (35 + i * 2)
                ry = cy + math.sin(angle) * (35 + i * 2)
                color = "#FBBF24" if i % 2 == 0 else "#C084FC"
                self.orb_canvas.create_oval(rx-5, ry-5, rx+5, ry+5, fill=color, outline="")
            # Pulsing core
            c_size = 12 + math.sin(t * 10) * 2
            self.orb_canvas.create_oval(cx-c_size, cy-c_size, cx+c_size, cy+c_size, fill="#F59E0B")
            
        elif self.state == "Speaking":
            # Audio wave pulses expanding outward (crimson/coral theme)
            for i in range(4):
                p = ((t * 2.5 + i * 0.25) % 1.0)
                r = 10 + p * 55
                color = "#EF4444" if p < 0.8 else "#F87171"
                self.orb_canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline=color, width=max(1, int(4 * (1.0 - p))))
            # Radiating wave arcs
            self.orb_canvas.create_arc(cx-30, cy-30, cx+30, cy+30, start=30, extent=120, outline="#F87171", width=3, style="arc")
            self.orb_canvas.create_arc(cx-30, cy-30, cx+30, cy+30, start=210, extent=120, outline="#F87171", width=3, style="arc")
            # Glowing core
            self.orb_canvas.create_oval(cx-14, cy-14, cx+14, cy+14, fill="#DC2626")
            
        elif self.state == "Timeout":
            # Warm countdown ring (coral orange)
            pulse = math.sin(t * 8) * 8 + 35
            self.orb_canvas.create_oval(cx-pulse, cy-pulse, cx+pulse, cy+pulse, outline="#F97316", width=3)
            # Draw countdown text in center
            self.orb_canvas.create_text(cx, cy, text=str(max(0, self.timeout_remaining)), fill="#F97316", font=self.scaled_font("Arial", 16, "bold"))
            
        else:
            # Idle breathing blue/accent aura
            pulse = math.sin(t * 2.2) * 6 + 32
            self.orb_canvas.create_oval(cx-pulse, cy-pulse, cx+pulse, cy+pulse, outline=accent, width=1)
            self.orb_canvas.create_oval(cx-(pulse-6), cy-(pulse-6), cx+(pulse-6), cy+(pulse-6), outline=accent, width=2)
            c_pulse = 12 + math.sin(t * 2.2) * 2
            self.orb_canvas.create_oval(cx-c_pulse, cy-c_pulse, cx+c_pulse, cy+c_pulse, fill=accent)
            
        # Reschedule next frame
        self.window.after(50, self.animate_orb)

    # --- Spotify Handlers (backward compatible) ---
    def update_now_playing(self):
        track = self.spotify.get_currently_playing()
        if track and "error" not in track:
            self.track_name_lbl.configure(text=track["name"])
            self.artist_lbl.configure(text=track["artist"])
            progress_pct = float(track["progress_ms"]) / max(1, float(track["duration_ms"]))
            self.music_progress.set(progress_pct)
            self.play_btn.configure(text="⏸")
            art_url = track["album_art"]
            if art_url and art_url != self.current_album_art_url:
                self.current_album_art_url = art_url
                threading.Thread(target=self.load_album_art, args=(art_url,), daemon=True).start()
            self.window.after(3000, self.update_now_playing)
        elif track and track.get("error") == "Premium required":
            self.track_name_lbl.configure(text="Premium Required")
            self.artist_lbl.configure(text="Spotify Premium subscription required")
            self.music_progress.set(0.0)
            self.play_btn.configure(text="▶")
            self.art_label.configure(text="[Premium Required]", image=None)
            self.current_album_art_url = None
            self.window.after(60000, self.update_now_playing)
        else:
            self.track_name_lbl.configure(text="Idle")
            self.artist_lbl.configure(text="")
            self.music_progress.set(0.0)
            self.play_btn.configure(text="▶")
            self.art_label.configure(text="[No Music Active]", image=None)
            self.current_album_art_url = None
            self.window.after(3000, self.update_now_playing)

    def load_album_art(self, url: str):
        try:
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                img_data = res.content
                pil_img = Image.open(io.BytesIO(img_data))
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(120, 120))
                self.window.after(0, lambda: self.art_label.configure(text="", image=ctk_img))
        except Exception as e:
            print(f"Error fetching album art: {e}")

    def media_toggle(self):
        track = self.spotify.get_currently_playing()
        if track and "error" not in track:
            self.spotify.pause()
            self.play_btn.configure(text="▶")
        else:
            self.spotify.resume()
            self.play_btn.configure(text="⏸")

    def media_prev(self):
        self.spotify.previous_track()

    def media_next(self):
        self.spotify.next_track()

    def media_vol_change(self, value):
        self.spotify.set_volume(int(value))