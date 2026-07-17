from faster_whisper import WhisperModel
import speech_recognition as sr


class WhisperSTT:

    def __init__(self):

        print("Loading Whisper model...")

        # tiny, base, small
        self.model = WhisperModel(
            "base",
            device="cpu",
            compute_type="int8"
        )

        self.recognizer = sr.Recognizer()

        print("Whisper Loaded Successfully!")

    def listen(self):

        with sr.Microphone() as source:

            print("\nSpeak...")

            self.recognizer.adjust_for_ambient_noise(
                source,
                duration=1
            )

            audio = self.recognizer.record(
                source,
                duration=5
            )

        audio_bytes = audio.get_wav_data()

        with open("temp_audio.wav", "wb") as file:
            file.write(audio_bytes)

        segments, info = self.model.transcribe(
            "temp_audio.wav",
            beam_size=5
        )

        text = ""

        for segment in segments:
            text += segment.text

        return text.strip()