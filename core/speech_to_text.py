import speech_recognition as sr


class SpeechToText:

    def __init__(self):
        self.recognizer = sr.Recognizer()

    def listen(self):

        try:
            with sr.Microphone() as source:

                print("Calibrating... Don't speak.")

                self.recognizer.adjust_for_ambient_noise(source, duration=2)

                print("Speak now...")

                audio = self.recognizer.listen(
                    source,
                    timeout=10,
                    phrase_time_limit=8
                )

            print("Recognizing...")

            text = self.recognizer.recognize_google(audio)

            print("Recognized:", text)

            return text

        except sr.WaitTimeoutError:
            print("WaitTimeoutError")
            return None

        except sr.UnknownValueError:
            print("UnknownValueError")
            return None

        except sr.RequestError as e:
            print("RequestError:", e)
            return None

        except Exception as e:
            print("Error:", e)
            return None