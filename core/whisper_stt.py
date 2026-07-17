import os
import sounddevice as sd
import numpy as np
import threading
from scipy.io.wavfile import write
from faster_whisper import WhisperModel

class WhisperSTT:
    """Handles Whisper Speech-to-Text and continuous Wake Word background detection."""

    def __init__(self):
        print("Loading Whisper model in Core...")
        # Using base model with CPU optimization
        self.model = WhisperModel(
            "base",
            device="cpu",
            compute_type="int8"
        )
        self.lock = threading.Lock()
        self.last_command = ""
        print("Whisper Core Ready!")

    def listen(self, duration: int = 5) -> str:
        """Records microphone input for the specified duration and returns transcription."""
        fs = 16000
        print(f"Recording for {duration} seconds...")

        try:
            audio = sd.rec(
                int(duration * fs),
                samplerate=fs,
                channels=1,
                dtype="int16"
            )
            sd.wait()

            filename = "temp_rec.wav"
            write(filename, fs, audio)

            with self.lock:
                segments, info = self.model.transcribe(
                    filename,
                    language="en",
                    task="transcribe",
                    beam_size=5,
                    vad_filter=True  # Silence detection & noise reduction
                )

            text = " ".join(segment.text for segment in segments).strip()
            print("Transcription Result:", text)

            if os.path.exists(filename):
                os.remove(filename)

            return text
        except Exception as e:
            print(f"STT Error: {e}")
            return ""

    def listen_for_wake_word(self, wake_word: str = "leo", callback=None, continuous: bool = True) -> bool:
        """Listens in short clips for the wake word. If continuous is True, loops indefinitely."""
        fs = 16000
        clip_duration = 2
        wake_word_lower = wake_word.lower()
        
        if continuous:
            print(f"Wake word engine activated. Listening continuously for '{wake_word}'...")
        
        while True:
            try:
                # Record brief clip
                audio = sd.rec(
                    int(clip_duration * fs),
                    samplerate=fs,
                    channels=1,
                    dtype="int16"
                )
                sd.wait()
                
                filename = "temp_wake.wav"
                write(filename, fs, audio)
                
                # Check RMS energy to avoid transcribing dead silence
                rms = np.sqrt(np.mean(audio**2))
                if rms < 100:  # Silence threshold
                    if os.path.exists(filename):
                        try:
                            os.remove(filename)
                        except Exception:
                            pass
                    if not continuous:
                        return False
                    continue
                
                with self.lock:
                    segments, info = self.model.transcribe(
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
                
                if wake_word_lower in text:
                    print(f"🔔 Wake word '{wake_word}' detected! Full text: '{text}'")
                    # Extract command if spoken in same breath
                    idx = text.find(wake_word_lower)
                    command = text[idx + len(wake_word_lower):].strip(",. ").strip()
                    self.last_command = command
                    
                    if callback:
                        try:
                            callback(command)
                        except TypeError:
                            callback()
                    return True
                
                if not continuous:
                    return False
                    
            except Exception as e:
                print(f"Wake word listener error: {e}")
                if not continuous:
                    return False
                import time
                time.sleep(1)