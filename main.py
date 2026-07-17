import warnings
# Suppress deprecation and future warnings from packages like google.generativeai
warnings.filterwarnings("ignore", category=FutureWarning)

# Mock pywhatkit's internet connection check to support offline/sandbox execution
try:
    import pywhatkit.core.core
    pywhatkit.core.core.check_connection = lambda: None
except Exception:
    pass

from gui.main_window import VoiceAssistantGUI




def main():
    app = VoiceAssistantGUI()
    app.run()


if __name__ == "__main__":
    main()