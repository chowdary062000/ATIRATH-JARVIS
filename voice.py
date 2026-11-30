import threading
import time
import speech_recognition as sr
import pyttsx3

# Check if PyAudio is available (it won't be on cloud deployments)
PYAUDIO_AVAILABLE = False
try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    pass

class VoiceEngine:
    def __init__(self, on_command):
        self.on_command = on_command
        self._stop = threading.Event()
        self._thread = None
        self._speaking_lock = threading.Lock()
        self._engine = None
        try:
            self._engine = pyttsx3.init()
            self._engine.setProperty("rate", 175)
        except Exception:
            self._engine = None

    @property
    def running(self):
        return self._thread is not None and self._thread.is_alive()

    def speak(self, text: str):
        if not self._engine:
            return
        def _say():
            with self._speaking_lock:
                try:
                    self._engine.say(text[:1200])
                    self._engine.runAndWait()
                except Exception:
                    pass
        threading.Thread(target=_say, daemon=True).start()

    def start(self):
        if self.running:
            return
        if not PYAUDIO_AVAILABLE:
            self.on_command("[VOICE_ERROR] Voice input unavailable: PyAudio not installed. This is expected on cloud deployments.")
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _listen_loop(self):
        recognizer = sr.Recognizer()
        recognizer.dynamic_energy_threshold = True
        microphone = None
        try:
            microphone = sr.Microphone()
        except Exception:
            self.on_command("[VOICE_ERROR] Microphone unavailable. Check microphone permissions and PyAudio.")
            return
        with microphone as source:
            try:
                recognizer.adjust_for_ambient_noise(source, duration=1)
            except Exception:
                pass
            self.on_command("[VOICE_STATUS] Listening for the wake phrase: Hey JARVIS.")
            while not self._stop.is_set():
                try:
                    audio = recognizer.listen(source, timeout=2, phrase_time_limit=4)
                    heard = recognizer.recognize_google(audio).lower().strip()
                    if "hey jarvis" in heard or "okay jarvis" in heard or "ok jarvis" in heard:
                        self.speak("Yes, how can I help?")
                        self.on_command("[WAKE] Wake phrase detected. Listening for your instruction.")
                        try:
                            command_audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                            command = recognizer.recognize_google(command_audio)
                            if command.strip():
                                self.on_command(command.strip())
                        except sr.WaitTimeoutError:
                            self.on_command("[VOICE_STATUS] I didn't hear a command.")
                        except sr.UnknownValueError:
                            self.on_command("[VOICE_STATUS] I couldn't understand that. Please try again.")
                except sr.WaitTimeoutError:
                    continue
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as exc:
                    self.on_command(f"[VOICE_ERROR] Speech recognition service error: {exc}")
                    time.sleep(3)
                except Exception as exc:
                    self.on_command(f"[VOICE_ERROR] Voice engine error: {exc}")
                    time.sleep(2)