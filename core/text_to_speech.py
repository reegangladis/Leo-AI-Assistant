import subprocess
import sys
from ai.config_manager import AIConfigManager

class TextToSpeech:

    def __init__(self):
        # We avoid initializing pyttsx3 in the parent process
        # to prevent loading the COM subsystem and causing threading/GIL crashes
        self.process = None
        self.config = AIConfigManager()

    def speak(self, text):
        # Escape quotes and backslashes for safe execution inside the python string literal
        safe_text = text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')
        
        # Load configurations
        speed = self.config.get("voice_speed")
        if speed is None:
            speed = 175
        voice_id = self.config.get("voice_id")
        if voice_id is None:
            voice_id = ""
            
        # Build Python script to run pyttsx3 in the subprocess
        code = (
            "import pyttsx3\n"
            "engine = pyttsx3.init()\n"
            f"engine.setProperty('rate', {speed})\n"
            "engine.setProperty('volume', 1.0)\n"
            "voices = engine.getProperty('voices')\n"
        )
        if voice_id:
            code += f"engine.setProperty('voice', '{voice_id}')\n"
        else:
            code += (
                "if len(voices) > 1:\n"
                "    engine.setProperty('voice', voices[1].id)\n"
            )
            
        code += (
            f'engine.say("{safe_text}")\n'
            "engine.runAndWait()\n"
        )
        
        try:
            # Run pyttsx3 inside a separate process to avoid thread conflicts
            # Redirect stdout/stderr to DEVNULL or PIPE to avoid console spam
            self.process = subprocess.Popen(
                [sys.executable, "-c", code],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            self.process.wait()
        except Exception as e:
            print(f"Subprocess TTS failed: {e}")
        finally:
            self.process = None

    def stop(self):
        if self.process:
            try:
                self.process.terminate()
                self.process.kill()
            except Exception:
                pass
            self.process = None